# modelx: pseudo-python
# This file is part of a modelx model.
# It can be imported as a Python module, but functions defined herein
# are model formulas and may not be executable as standard Python.

"""The by-policy projection of the :mod:`~.Annuity_JP_SEC` model.

The Space is parameterized by ``idx``, the position of a model point in the table and in
every :mod:`~.Annuity_JP_SEC.Data` vector, as ``basiclife.BasicTerm_SC`` is:
``Projection[11]`` is an ItemSpace projecting the table's twelfth row, model point 12,
:mod:`~.Annuity_JP_S`'s anchor cell restated in force 420 months, at the switch, and
:func:`point_id` is its label::

    >>> Projection[11].result_cf()         # one row per month from the valuation date
    >>> Projection[11].result_pols()       # the counts, the rates and the values
    >>> Projection[11].point_id()          # 12, the row's point_id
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

This is :mod:`~.Annuity_JP_S` taught to run in force at a valuation date, as lifelib's
``basiclife.BasicTerm_SE`` extends ``basiclife.BasicTerm_S`` (JPLIB-SEC-PLAN.md §6.9), and
then made to compile, as ``basiclife.BasicTerm_SC`` is made from ``basiclife.BasicTerm_S``.
A formula of :mod:`~.Annuity_JP_S` is rewritten where it depends on where the projection
starts, where it must answer for a month before issue, where it read a policy month as
``t``, where it would hold a per-policy value as a ratio of counts, or where it reads a
rate the contract fixed at issue; every other formula is :mod:`~.Annuity_JP_S`'s own.
``products/individual_annuity/model-sec.md`` lists the rewritten cells with the reason
for each, and the defects of :mod:`~.Annuity_JP_S` this model keeps. Making it compile
changed how each cell reads its inputs and spells its codes, and no number: every model
point attribute a projection cell uses is read as a number from a ``Data`` vector, every
table as an array indexed by integers or as a number of its own, every timing, kind and
mortality table is an int code (*Codes*, below), every text column is decoded into the
number a formula branches on, the 基本年金額 is rounded toward 0 in C's numbers, and the
payout law's tuple is read a coefficient at a time (*Reporting cells*).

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
most ten years later. Everything contractual reads it, as :mod:`~.Annuity_JP_S` read
``t``: the completed policy years ``duration(t) = duration_mth(t) // 12``, so the attained
保険年齢 ``age(t) = x + duration(t)``, stepping on the 契約応当日, at which both mortality
tables are read, and the lapse table's segment and step; the anniversary months premiums
fall in; the switch at the 年金支払開始日, policy month ``n = 12 n_y``, at which the
mortality table, its best-estimate factor, the maintenance level and the count's
construction change; the instalment months ``n, n + 12, …``; the 解約控除 run-off and the
死亡給付金's 経過月数; the 契約者貸付's draw; and renewal commission from the second policy
year. :func:`end_mth` is :mod:`~.Annuity_JP_S`'s frame from issue on that clock,
``12 (n_y + k)`` on the 確定年金 and ``12 (ω - x) + 1`` on the 保証期間付終身年金.

One input reads the valuation clock instead: expense inflation, ``(1 + inflation_rate)``
to the power ``t // 12`` in :func:`inflation_factor`, stepping on each anniversary of the
valuation date, so that the maintenance charge is in valuation-date yen for every point
alike. Acquisition and the initial commission are charged per policy issued, in the issue
month, and not inflated, as in ``basiclife.BasicTerm_SE``, where :mod:`~.Annuity_JP_S`
charges them on the count at ``t = 0``.

On a point issued at ``t = 0`` with one policy, the count every point of
:mod:`~.Annuity_JP_S`'s table carries, the two clocks coincide and this model computes
what :mod:`~.Annuity_JP_S` computes: every cell the two share agrees at every argument
:mod:`~.Annuity_JP_S` evaluates in its sweep, but ``pols_if_init``, now the count already
in force at the valuation date, ``model_point``, a row of another table, and
:func:`result_pols`, which gains the month's new business beside the count.
``tests/test_model_conventions_jp.py`` asserts it cell by cell.

.. rubric:: Counts

``pols_if(t)`` is the count that weights row ``t``, the contracts with an obligation open
at the start of month ``t``: ``pols_if_at(t, BEF_DECR)``, the count carried in from
``t - 1`` (``BEF_NB``) plus the month's new business, before the month's deaths, lapses,
commutation and maturity, on both forms, in deferral and in payout. A point in force at
the valuation date opens with its ``policy_count``, :func:`pols_if_init`; one issued at or
after the valuation date opens with none, and takes its ``policy_count`` as new business
in its issue month. The count is carried **per policy counted**, :func:`pols_if_frac`, a
share of the point's ``policy_count`` that holds no count, so a count scaled moves no
per-policy value. Nothing is counted before :func:`t_entry`, the first month on the
books, and there every cash flow is zero.

The share runs :mod:`~.Annuity_JP_S`'s two chassis joined at the switch. Through the
deferral it is :mod:`~.Annuity_JP_S`'s decrement chain, death before lapse, in its
products and order. From the switch it is a closed form on the share at the switch, less
its commutation, read back from every payout month, times
``max(1{guarantee}, lives_if(t) / lives_if(n))`` on the life form: the switch's share is
the share at ``max(n, t_entry)`` on the valuation clock, the switch itself on a point
valued in deferral and the valuation instant on a point valued in payout, which holds no
share of the switch and needs none.

.. rubric:: The opening state

A point in force carries, beside its count, what :mod:`~.Annuity_JP_S` carries into the
month a point is valued at, measured at the valuation instant, the start of month 0,
before any month-0 event, each present exactly where a formula reads it:

* :func:`lives_if_init`, the annuitant's survival from issue entering month 0, which
  weights no flow in deferral and only as a ratio in payout;
* :func:`av_pp_prev_anniv_init`, the 保険料積立金 at ``d_0``, the anniversary on or before
  the valuation date, :func:`duration_init`, before its premium: one instant on an
  anniversary. :func:`av_pp` is based there and carries on by :mod:`~.Annuity_JP_S`'s
  recursion, and every :func:`av_at_m` and :func:`cv_at_m` between follows. On a point
  in payout it holds ``V(n_y)``, :mod:`~.Annuity_JP_S`'s ``av_pp(n_y)``, the fund at the
  switch before the 契約者貸付 and the 自動振替貸付 are taken from it, the 年金原資 plus
  those balances: :func:`av_at_m`'s interpolation reads it through the first payout year,
  and :func:`loan_pp` as its cap in payout;
* on the module points, at ``d_0``: :func:`apl_bal_init`, the 自動振替貸付 balance, from
  which the engagement test and the premium stop derive; :func:`loan_pp_init`, the
  契約者貸付 on a point valued after its draw; and :func:`div_acc_pp_init`, the accumulated
  契約者配当, the declared-rate history behind the 基本年金額;
* :func:`annuity_amount_pp_init`, the 基本年金額 struck at the switch, on a point valued
  after it, so that the 年金原資, the factors and the commuted value, which
  :mod:`~.Annuity_JP_S` reads only at the switch, need none; a point valued at the switch
  strikes it in month 0;
* :func:`surv_to_payout_init`, the survival to the switch, on a life-form point valued
  after it inside its guarantee, where ``max(1, L(t) / L(n))`` needs it. After the
  guarantee the denominator is :func:`lives_if_init`, so ``policy_count`` stays
  :mod:`~.Annuity_JP_S`'s count.

Each is read from the model point, never recomputed from a table, which is an assumption
from the valuation date on. No column holds the payments to date, which nothing reads, nor
the attained age, which the 契約応当日 steps.

.. rubric:: The basis fixed at issue

:mod:`~.Annuity_JP_S` reads the deferral 予定利率, the payout 予定利率 and the 契約者貸付's
rate from its pricing table, on the current issue cohort. A contract keeps the rates it
was issued on, and they move by cohort: the deferral rate moved in 2025, and is banded by
the years to annuitisation. So each point carries its own, ``int_rate_defer``,
``int_rate_payout`` and ``loan_rate``, read by :func:`int_rate_defer`,
:func:`int_rate_payout` and :func:`loan_rate`; the three rows of the pricing table are
:mod:`~.Annuity_JP_S`'s alone.

.. rubric:: The second index, and why it stays in years

As in :mod:`~.Annuity_JP_S`, every contractual value is defined at a 年単位の契約応当日, so
the value family keeps an anniversary index ``s`` in **years**: :func:`av_pp`,
:func:`db_pp`, :func:`cv_pp`, :func:`surr_charge_pp`, :func:`apl_bal`, :func:`loan_pp`
and :func:`div_acc_pp`, with ``s = 0`` at issue, on the policy clock. A benefit falling
between two anniversaries reads a monthly companion at the elapsed policy month ``u``:
:func:`av_at_m`, :func:`surr_charge_at_m`, :func:`cv_at_m` and :func:`db_at_m`. The four
balances carried from year to year are based at ``d_0``, read there from the model point,
and at and before it are the balance at ``d_0``: no earlier anniversary is read.

.. rubric:: Input data

Inputs are **external files**: plain CSVs living in the model folder's parent directory,
``products/individual_annuity/``, read at run time rather than stored inside the model.
The model folder therefore holds nothing but formulas — no ``_data/``, no IOSpec, no
embedded values — so a diff of the model shows logic changes only, and an input can be
edited or swapped without rewriting the model. This follows ``annuallife.TradLife_A``;
contrast ``basiclife.BasicTerm_S``, which keeps its inputs *inside* the model.

The consequence worth knowing: **the model is not portable on its own.** Copying the
``Annuity_JP_SEC`` folder without its parent's CSVs produces a model that reads and then
fails on first evaluation.

The six assumption tables are the files :mod:`~.Annuity_JP_S` reads, read in place; the
model point table is this model's own. Each table has a filename Reference and a reader
Cells, both on :mod:`~.Annuity_JP_SEC.Data`, reached here through the ``data`` Reference,
and a checked reading the projection asks before it reads a value:

======================  ==============================  ==============================
Reference               Cells                           File
======================  ==============================  ==============================
model_point_file        data.model_point_table()        model_point_table_sec.csv
mort_table_file         data.mort_table()               mort_table.csv
mort_anchor_file        data.mort_anchor_table()        mort_anchor_table.csv
lapse_table_file        data.lapse_rates()              lapse_table.csv
pricing_table_file      data.pricing_values()           pricing_table.csv
expense_table_file      data.expense_values()           expense_table.csv
commute_factor_file     data.commute_factor_table()     commute_factor_table.csv
======================  ==============================  ==============================

No cell here but :func:`model_point`, a reporting cell, and the label accessors that read
through it, reads the readers' DataFrames, nor any but the engine cells
:func:`pricing_basis`, :func:`expense_basis`, :func:`mort_anchor_ages` and
:func:`lapse_rate_mean`. Every other reads :mod:`~.Annuity_JP_SEC.Data`'s vectors and
arrays, one element at a time: a model point's attribute at its position,
``data.issue_age()[idx]``, decoded already into the number the formula needs, the sex into
its row of each table and the payout form and the three flags into 0 or 1; each mortality
table at its row, ``2 * table + sex_code()``, and the attained age less the row's first,
``data.mort_table_array()[row, x - first]``, and its terminal age at the row; the
graduation's anchors at the row and their place in age order; the lapse table's steps by a
loop over their count; the commutation factors at the instalments given up; and each
pricing and expense item as a number of its own. :func:`makeham_coeff` fits the payout law
and :func:`mort_rate_graduated` computes the graduated rate at its age with Python's
``math.log`` and ``math.exp``, and the death-cover table's with the builtin ``round``, the
Python calls a compiled cell keeps. ``Data``'s docstring lists them.

.. rubric:: Codes

What :mod:`~.Annuity_JP_S` spells as text, a timing, a kind or a mortality table, is here
an int Reference named as the text it replaces, the table's key in capitals, so that every
cell takes and returns C numbers. A call site reads as it did, less the quotes:
``pols_if_at(t, BEF_DECR)``, ``claims(t, DEATH)``, ``omega_age(ANNUITY_PAYOUT_2007)``.

===================  =====  ==========================================================
Reference            Value  Meaning
===================  =====  ==========================================================
BEF_NB               0      :func:`pols_if_at`: the count carried in from month t - 1
BEF_DECR             1      :func:`pols_if_at`: that count plus month t's new business
BEF_LAPSE            2      :func:`pols_if_at`: after the month's deaths, before lapse
AFT_DECR             3      :func:`pols_if_at`: the end of the month, after its decrements
BEF_PREM             4      :func:`av_pp_at`: the fund at anniversary s, before premium
AFT_PREM             5      :func:`av_pp_at`: the fund after the net premium
AFT_INT              6      :func:`av_pp_at`: the fund after a year's interest
ANNUITY              0      :func:`claims`: the instalments
DEATH                1      :func:`claims`: the 死亡給付金 on the month's deaths
LAPSE                2      :func:`claims`: the 解約返戻金 on the month's lapses
COMMUTATION          3      :func:`claims`: the commuted value at the switch
ALL                  4      :func:`claims`: the four kinds' total
DEATH_COVER_2018     0      the 死亡保険用 table, read in the deferral
ANNUITY_PAYOUT_2007  1      the 年金開始後用 table, read from the switch
===================  =====  ==========================================================

A code a cell takes indexes that cell's cache, a C array of seven codes a month for
:func:`pols_if_at` and :func:`claims`, and an anniversary for :func:`av_pp_at`, and of two
tables for the cells of a table, so codes are numbered densely from 0. Timings are one
family, numbered in the order of their instants, the count's within the month,
``BEF_NB`` before ``BEF_DECR`` as in every SEC model, then the fund's within the policy
year; kinds in :func:`result_cf`'s order, then ``ALL``, which is :mod:`~.Annuity_JP_S`'s
``kind=None``; and the tables in the order a cover reads them. A code a cell does not take
raises, ``invalid timing``, ``invalid kind`` or ``invalid table``, inside the width: the
fund's timings in :func:`pols_if_at` and the count's in :func:`av_pp_at` among them. They
are References, not cells, so the symbol map below does not list them.

.. rubric:: Reporting cells

:func:`model_point`, the label accessors :func:`sex` and :func:`payout_form`, and the
reports :func:`result_cf` and :func:`result_pols` return Python values, a table row, text
and DataFrames, for a reader and for the comparison with :mod:`~.Annuity_JP_S`, which has
every one of them but :func:`result_pols`'s new column. No cell but these calls a label
accessor or a report: every other reads the number ``Data`` decoded from the same column
instead, the sex's row and the payout form's flag. So they stay Python when the model
compiles, and every other cell returns a C ``bint``, ``long long`` or ``double``. Each
label validates its column, as :mod:`~.Annuity_JP_S`'s does, on a column ``Data`` holds
to its codes, so that it returns text or raises, and compiles to ``str``. The seven
checks, :func:`check_pols_roll_fwd`, :func:`check_lives_roll_fwd`, :func:`check_fund`,
:func:`check_cv_cap`, :func:`check_annuity_total`, :func:`check_net_cf` and
:func:`check_mort_graduation`, are reporting cells too, which no cell calls, and each
compiles to a ``bint``, a verdict over residual cells that compile.

Four cells of a text parameter compile with C signatures and dict caches, their bodies
Python, the engine cells :func:`pricing_basis`, :func:`expense_basis`,
:func:`mort_anchor_ages` and :func:`lapse_rate_mean`: :mod:`~.Annuity_JP_S`'s own, kept
for a reader who asks an item, the anchors or a mean by name, and for the comparison with
:mod:`~.Annuity_JP_S`, whose tests call them. A cell keyed by text compiles with a Python
dict for a cache, so the registry admits them by name, and no projection cell calls them:
``Data`` holds each item of the pricing and expense tables as a number of its own, the
anchors as arrays, and the lapse table's steps as rows. Two cells take or return what
:mod:`~.Annuity_JP_S`'s spelt as text or a tuple: :func:`mort_table_name` returns the
month's table as its code, and :func:`makeham_coeff` takes the coefficient's place beside
the table, ``makeham_coeff(table, k)``, :mod:`~.Annuity_JP_S`'s ``(A, B, c)`` at ``k`` 0,
1 and 2.

.. rubric:: Naming

Cells names follow lifelib wherever it has an analogue — ``pols_*`` for policy counts,
plural nouns for cash flows, ``*_rate`` for rates, ``*_pp`` for per-policy amounts,
``claims(t, kind)`` with a ``kind`` code, ``pols_if_at(t, timing)`` for the
within-month reads and ``av_pp_at(s, timing)`` for the within-year ones, and the annual /
``*_mth`` pair for a rate quoted per annum and applied per month. What running in force
adds is named as ``basiclife.BasicTerm_SE`` names it: ``duration_mth`` read from the model
point, ``policy_count``, ``pols_new_biz``, ``pols_if_at``'s ``BEF_NB`` timing,
``is_active`` and ``result_pols``'s new column. ``duration_mth_init``, the policy months
completed at the valuation date, takes ``UL_US_S``'s name; ``duration_init``, ``t_entry``
and ``end_mth`` are the library's; each opening-state cell is the cell it opens with
``_init`` added, the fund's at ``d_0`` with ``_prev_anniv_init`` as WholeLife's loan is,
and the survival to the switch ``surv_to_payout_init``; and the count's share is its name
with ``_frac`` added. What compiling adds is named as ``basiclife.BasicTerm_SC`` names
it: ``idx``, ``point_id`` and the ``Data`` vectors under their columns' names; a decoded
text column is the number it selects, ``sex_code`` the sex's row of each mortality table
and ``is_life_form`` the payout form's flag. ``t`` below is a month from the valuation
date, ``s`` an anniversary in years and ``u`` an elapsed policy month:

=================  ==========================  =======================================
Notes symbol       Cells                       Meaning
=================  ==========================  =======================================
(model point row)  model_point()               The selected model point
(none)             point_id()                  The model point's label
t                  (the index of result_cf)    Month from valuation, 0-based
(none)             duration_mth_init()         Policy months at t = 0
(none)             duration_mth(t)             Policy months at month t
d_0                duration_init()             Anniversary on or before t = 0
(none)             t_entry()                   First month on the books
(none)             is_active(t)                Whether month t is in cover
(none)             end_mth()                   Policy month cover ends at
x                  issue_age()                 契約年齢 (保険年齢) at issue
x + duration(t)    age(t)                      Attained age in month t
duration(t)        duration(t)                 Completed policy years
y(t)               policy_year(t)              Contractual policy year
(none)             sex()                       Rating factor, M or F
(sex decoded)      sex_code()                  The sex's row of each table
m                  premium_term_y()            保険料払込期間 in years
d                  defer_gap_y()               据置期間 in years
n_y = m + d        annuitisation_y()           The anniversary of the 年金支払開始日
n = 12 n_y         annuitisation_t()           The policy month of the 年金支払開始日
(none)             annuity_start_age()         保険年齢 at the 年金支払開始日
k                  payout_term_y()             確定年金 payment period in years
g                  guar_term_y()               Guarantee period, life form only
(form decoded)     is_life_form()              Whether the form is the life form
(years)            proj_years()                Policy years, the span of s
(horizon)          proj_len()                  Months to the end of cover
P                  premium_pp()                Level office annual premium
rho                db_ratio()                  Death benefit / cumulative premiums
i_d                int_rate_defer()            予定利率, deferral, fixed at issue
i_p                int_rate_payout()           予定利率, payout, fixed at issue
i_L                loan_rate()                 契約者貸付 rate, fixed at issue
beta               expense_loading()           予定事業費率 on premium
theta              annuitisation_charge()      年金支払開始時費用 on the 年金原資
NP(s)              prem_to_av_pp(s)            Net premium credited to the fund
q'(x+s)            mort_rate_pricing(s)        予定死亡率, fund recursion only
q(t)               mort_rate(t)                Best-estimate rate, annual
q_m(t)             mort_rate_mth(t)            The same, per month
(table)            mort_rate_base(t)           Table rate before the [std] factor
q(x) by age        mort_rate_at_age(table, x)  Table lookup keyed by attained age
(0.85 / 1.10)      mort_be_factor(t)           Best-estimate factor, by phase
w(t)               lapse_rate(t)               解約・失効 rate, annual
w_m(t)             lapse_rate_mth(t)           The same, per month
(table)            lapse_rate_base(t)          Table lapse rate, before dynamics
M(t)               lapse_dyn_factor(t)         Dynamic-lapse multiplier
V(s)               av_pp(s)                    保険料積立金 at anniversary s
(V at d_0)         av_pp_prev_anniv_init()     The same at d_0, read
V at month u       av_at_m(u)                  The same, interpolated [std]
(within year)      av_pp_at(s, timing)         BEF_PREM / AFT_PREM / AFT_INT
SC(s)              surr_charge_pp(s)           解約控除 at anniversary s
SC at month u      surr_charge_at_m(u)         The same, at elapsed month u
DB(s)              db_pp(s)                    死亡給付金 at anniversary s
DB at month u      db_at_m(u)                  月払保険料 x 経過月数, the clause itself
(net of loans)     db_pp_net(s), db_net_at_m   死亡給付金 less any loan balance
CV(s)              cv_pp(s)                    解約返戻金 at anniversary s
CV at month u      cv_at_m(u)                  The same, at elapsed month u
(net of loans)     cv_pp_net(s), cv_net_at_m   解約返戻金 less any loan balance
F                  annuity_fund_pp()           年金原資, V(n_y) net of the balances
adue(k, i_p)       annuity_due_factor()        Annuity-due factor, certain form
adue_life(g, i_p)  annuity_due_life_factor()   Guaranteed-plus-life factor
B                  annuity_amount_pp()         基本年金額, struck once at n
(B, read)          annuity_amount_pp_init()    The same on a point valued after n
B x 1{payment}     annuity_pp(t)               Instalment payable at the start of t
(factor table)     commute_factor(j)           年金の一括払 factor, j instalments left
(lump sum)         commute_value_pp()          Commuted value per contract
(dividend)         div_credit_pp(s)            契約者配当 declared at anniversary s
(dividend)         div_acc_pp(s)               Accumulated 契約者配当 at anniversary s
(dividend at d_0)  div_acc_pp_init()           The same at d_0, read
(none)             policy_count()              Policies the point stands for
l(0)               pols_if_init()              In force at t = 0
(none)             pols_new_biz(t)             Policies issued in month t
l(t)               pols_if(t)                  Contracts with an obligation open
(per policy)       pols_if_frac(t)             The same, as a share
(within month)     pols_if_at(t, timing)       BEF_NB / BEF_DECR / BEF_LAPSE / AFT_DECR
L(t)               lives_if(t)                 Probability the annuitant is alive
(L at t = 0)       lives_if_init()             The same at the valuation instant
L(n)               surv_to_payout_init()       The same at the switch, read
D(t)               pols_death(t)               Expected deaths in month t
W(t)               pols_lapse(t)               Expected lapses at the end of month t
(none)             pols_commute(t)             Contracts electing 年金の一括払
(none)             pols_maturity(t)            Contracts whose obligation ends
(APL)              apl_bal(s)                  自動振替貸付 balance per policy
(APL at d_0)       apl_bal_init()              The same at d_0, read
(APL)              apl_engaged(s)              Whether the APL is carrying the premium
(loan)             loan_pp(s)                  契約者貸付 balance per policy
(loan at d_0)      loan_pp_init()              The same at d_0, read
P x l(t)           premiums(t)                 Premium income, once a year
DB, CV, B, lump    claims(t, kind)             Benefit outgo by kind
ec x D(t)          claim_expenses(t)           Claim expense, its own column
E0, e_m(t)         expenses(t)                 Acquisition + maintenance
(none)             inflation_factor(t)         Expense inflation factor
c0, c_r            commissions(t)              Commission outgo
(loan advance)     policy_loans(t)             契約者貸付 advanced, an outflow
CF(t)              net_cf(t)                   Net cash flow, income positive
=================  ==========================  =======================================

Four names needed care in :mod:`~.Annuity_JP_S`, and keep their reasons here.
``av_pp`` is the 保険料積立金, which grows past cumulative premiums on the survivorship
release, and ``cv_pp`` the 解約返戻金, capped at the 死亡給付金: clipping ``av_pp`` would
destroy the 年金原資. ``pols_if`` counts contracts with an obligation open and
``lives_if`` annuitants alive: lapse separates them in deferral, and the unconditional
確定年金 in payout. Every ``*_at_m`` cell is the monthly reading of an annual contractual
quantity, and agrees with it at every anniversary. ``mort_rate_pricing`` is the
予定死亡率 inside the fund recursion alone, ``mort_rate`` the best-estimate decrement.

.. rubric:: Two mortality tables, with the margin running opposite ways

The deferral phase reads 生保標準生命表2018（死亡保険用）and the payout phase
生保標準生命表2007（年金開始後用）, and :func:`mort_table_name` switches between them at the
policy month ``n``. The death-cover table carries a margin against death, so a
best-estimate basis is 0.85 of it; the payout table one against longevity, so a
best-estimate basis is 1.10 of it. :func:`mort_be_factor` is the one place that sign lives.
Neither table is shipped: both are [std] constructions, and :func:`check_mort_graduation`
asserts that the shipped rates are still the ones the graduation produces.

.. rubric:: Modules that are off in the base run

As in :mod:`~.Annuity_JP_S`: the 保証期間付終身年金 (points 4 and 9), 年金の一括払 (point 5),
the 自動振替貸付 (point 7, engaging at the second anniversary and lapsing the contract at the
eighth), the 契約者貸付 drawn at anniversary 20, the 契約者配当 and dynamic lapse (point 8),
each a model point column, so each in-force row carries its own.

.. rubric:: The contract's bounds

:func:`proj_len` refuses, by name, what the contract does not issue and what the tables
would carry past the bounds the model is sized from, each bound a lower-case Reference a
test variant can move: an issue age outside ``issue_age_min`` to ``issue_age_max``, 20 to
55, below which :mod:`~.Annuity_JP_S` raises a bare ``KeyError`` from 18 down; a
年金支払開始日 below ``annuity_start_age_min``, 50, the payout table's first age; and a
payout table whose terminal age for the sex is above ``omega_age_max``, 126, which
lengthens the life form's cover. ``Data`` refuses what :mod:`~.Annuity_JP_S` takes
silently or raises on naming nothing: a blank or text flag, a blank rate, a count that is
not whole, a ``commute_rate`` or ``db_ratio`` outside 0 to 1, a negative ``div_rate``, a
guarantee or a certain period past the payout table's terminal age, and the 税制適格特約
claimed where its conditions fail.

The compiled model holds each bound as a C ``long long``, the four of ``Projection``,
``issue_age_min``, ``issue_age_max``, ``annuity_start_age_min`` and ``omega_age_max``,
and ``Data``'s ``future_horizon_mth``, as it holds the codes: a NaN or an infinity cannot
be set on one, and a fraction is cut as it is set, 20.5 to 20. So the refusals of a bound
that is not a whole number are modelx's alone, and the compiled model projects at the
whole number below. Its caches are sized from the bounds (``spec_sec.py``), so a bound
moved past them needs the sizes derived again and the model rebuilt: a month, an
anniversary, an age or a count of instalments past a cache raises ``IndexError`` there.

.. rubric:: Sign convention, and the absences that are product facts

:func:`net_cf` is **income positive**, the library-wide sign, so the payout rows are large
negatives. There is no premium income after 払込満了 and none once the annuity is in
payment; no lapse and no surrender value in the twelve months before the 年金支払開始日;
and no maturity benefit, because the contract annuitises.
"""

from modelx.serialize.jsonvalues import *

_formula = lambda idx: None

_bases = []

_allow_none = None

_spaces = []

# ---------------------------------------------------------------------------
# Cells

# --- the model point ---

def model_point():
    """The selected model point as a Series, row ``idx`` of
        ``model_point_table_sec.csv``: a reporting cell, which no compiled cell reads.
    """
    return data.model_point_table().iloc[idx]                        # noqa: F821


def point_id():
    """The label of the point at ``idx``, its ``point_id``, an int.

    What every refusal names the point by: ``Data.point_id`` read at the point's
    position, which refuses a label that is not a whole number below ``2**53`` in size
    when it is first read, naming every label at fault.
    """
    return int(data.point_id()[idx])                             # noqa: F821


def sex():
    """Rating factor: ``"M"`` or ``"F"``.  ``Data`` refuses any other first."""
    v = model_point()["sex"]
    if v not in ("M", "F"):
        raise ValueError("invalid sex")
    return v


def sex_code():
    """The sex as a number, 0 for M and 1 for F: the row of each mortality table's sex,
    ``Data.sex_code`` at the point's position.

    What every compiled formula reads for the sex, :func:`sex` being a label, which a
    reader asks for.
    """
    return int(data.sex_code()[idx])                             # noqa: F821


def issue_age():
    """x: the 契約年齢 (保険年齢) at issue, a whole number ``Data`` holds."""
    return int(data.issue_age()[idx])                                # noqa: F821


def premium_term_y():
    """m: the 保険料払込期間 in years."""
    return int(data.premium_term_y()[idx])                           # noqa: F821


def defer_gap_y():
    """d: the 据置期間 in years, between the last premium and the first instalment."""
    return int(data.defer_gap_y()[idx])                              # noqa: F821


def annuity_start_age():
    """The 保険年齢 at the 年金支払開始日, ``x + m + d``.

    :mod:`~.Annuity_JP_S`'s check is kept; ``Data`` refuses a row that breaks it first,
    naming the point.
    """
    v = data.annuity_start_age()[idx]                                # noqa: F821
    if v != issue_age() + premium_term_y() + defer_gap_y():
        raise ValueError("annuity_start_age is not issue_age + m + d")
    return int(v)


def premium_pp():
    """P: the level office annual premium, 年払."""
    return float(data.premium_pp()[idx])                             # noqa: F821


def payout_form():
    """``"certain"``, the 確定年金, or ``"life_guar"``, the 保証期間付終身年金."""
    v = model_point()["payout_form"]
    if v not in ("certain", "life_guar"):
        raise ValueError("invalid payout_form")
    return v


def is_life_form():
    """Whether the payout form is the 保証期間付終身年金, ``life_guar``: ``Data.is_life_form``
    at the point's position.

    What every compiled formula reads for the form, where :mod:`~.Annuity_JP_S` compares
    :func:`payout_form`, a label, with ``"certain"``: each of its ``payout_form() ==
    "certain"`` is ``not is_life_form()`` here, and its ``payout_form() == "life_guar"``
    ``is_life_form()``.
    """
    return bool(data.is_life_form()[idx])                        # noqa: F821


def payout_term_y():
    """k: the 確定年金 payment period in years."""
    return int(data.payout_term_y()[idx])                            # noqa: F821


def guar_term_y():
    """g: the guarantee period of the life form in years."""
    return int(data.guar_term_y()[idx])                              # noqa: F821


def db_ratio():
    """rho: the 死亡給付金 as a share of cumulative premiums, from 0 to 1."""
    return float(data.db_ratio()[idx])                               # noqa: F821


def tax_rider():
    """Whether the 税制適格特約 is attached [S1] [R10].

    :mod:`~.Annuity_JP_S`'s check, which no formula calls; ``Data`` refuses a point that
    claims the rider where its conditions fail, so this refuses nothing.
    """
    v = bool(data.tax_rider()[idx])                                  # noqa: F821
    if v and (premium_term_y() < 10 or annuity_start_age() < 60
              or (not is_life_form() and payout_term_y() < 10)
              or (is_life_form() and guar_term_y() < 10)):
        raise ValueError("model point does not satisfy the 税制適格特約 conditions")
    return v


def apl_on():
    """Whether the 自動振替貸付 module is switched on, read by value: ``Data`` holds the
    column to True or False, or 0 or 1."""
    return bool(data.apl_on()[idx])                                  # noqa: F821


def loan_on():
    """Whether the 契約者貸付 module is switched on, read by value as :func:`apl_on`."""
    return bool(data.loan_on()[idx])                                 # noqa: F821


def commute_rate():
    """The share electing 年金の一括払 at the 年金支払開始日, from 0 to 1."""
    return float(data.commute_rate()[idx])                           # noqa: F821


def div_rate():
    """The declared 契約者配当 rate on the fund, 0 or more."""
    return float(data.div_rate()[idx])                               # noqa: F821


def rate_new():
    """The new-business 予定利率 the dynamic lapse compares with :func:`int_rate_defer`:
    one flat rate per point."""
    return float(data.rate_new()[idx])                               # noqa: F821


# --- the opening state ---

def lives_if_init():
    """L at the valuation instant: the annuitant's survival from issue entering month 0.

    :mod:`~.Annuity_JP_S`'s ``lives_if`` at the policy month a point is valued at, read
    from the model point: 1 on a point not yet in force, which ``Data`` requires; above 0
    in deferral, where an annuitant who has died leaves no contract; and 0 on a point in
    payout inside its certain period or guarantee whose annuitant has died.
    :func:`lives_if` carries on from it.
    """
    return float(data.lives_if_init()[idx])                          # noqa: F821


def av_pp_prev_anniv_init():
    """V at d_0: the 保険料積立金 at the anniversary on or before the valuation date,
    before its premium.

    :mod:`~.Annuity_JP_S`'s ``av_pp(d_0)``, read from the model point: on an anniversary,
    the value at the valuation instant; mid-year, the value the year's interpolation and
    the next anniversary's recursion start from.  On a point in payout, ``V(n_y)``,
    :mod:`~.Annuity_JP_S`'s ``av_pp(n_y)``: the fund at the switch before the 契約者貸付
    and the 自動振替貸付 are taken from it, the 年金原資 plus those balances, which
    :func:`av_at_m` reads through the first payout year and :func:`loan_pp` as its cap in
    payout.  0 at ``d_0 = 0``, which ``Data`` requires on every row: in payout, whether a
    formula reads it turns on the tables as well as the point.
    """
    return float(data.av_pp_prev_anniv_init()[idx])                  # noqa: F821


def apl_bal_init():
    """The 自動振替貸付 balance at d_0, :mod:`~.Annuity_JP_S`'s ``apl_bal(d_0)``.

    Read from the model point, where ``Data`` holds it present on a point with ``apl_on``
    valued at its first anniversary or later, and blank on every other: NaN there, which
    no formula reads.
    """
    return float(data.apl_bal_init()[idx])                           # noqa: F821


def loan_pp_init():
    """The 契約者貸付 at d_0, :mod:`~.Annuity_JP_S`'s ``loan_pp(d_0)``, interest
    capitalised.

    Read from the model point, where ``Data`` holds it present on a point with
    ``loan_on`` valued after the draw, ``duration_mth`` above ``12 loan_draw_year``, and
    blank on every other: NaN there, which no formula reads.  History:
    :mod:`~.Annuity_JP_S` compounds it from the draw at today's rate, which carriers revise
    by cohort.
    """
    return float(data.loan_pp_init()[idx])                           # noqa: F821


def div_acc_pp_init():
    """The accumulated 契約者配当 at d_0, :mod:`~.Annuity_JP_S`'s ``div_acc_pp(d_0)``.

    The declared-rate history behind the 基本年金額: each year's declaration is the rate
    declared then, which today's ``div_rate`` does not rebuild.  Read from the model
    point, where ``Data`` holds it present on a point valued at its first anniversary or
    later and at or before the switch, and blank on every other: NaN there, which no
    formula reads.
    """
    return float(data.div_acc_pp_init()[idx])                        # noqa: F821


def annuity_amount_pp_init():
    """B on a point valued after the switch: the 基本年金額 struck at it.

    :mod:`~.Annuity_JP_S`'s ``annuity_amount_pp()``, read from the model point, where
    ``Data`` holds it present on a point valued after the switch, ``duration_mth`` above
    ``n``, and blank on every other: NaN there, which no formula reads.
    """
    return float(data.annuity_amount_pp_init()[idx])                 # noqa: F821


def surv_to_payout_init():
    """L(n) on a life-form point valued in payout inside its guarantee.

    :mod:`~.Annuity_JP_S`'s ``lives_if(n)``, the denominator of
    ``max(1, L(t) / L(n))`` while the guarantee runs, read from the model point, where
    ``Data`` holds it present on a life-form point valued after the switch and before its
    guarantee's end, and blank on every other: NaN there, which no formula reads.
    """
    return float(data.surv_to_payout_init()[idx])                    # noqa: F821


# --- the contract's dates ---

def annuitisation_y():
    """n_y = m + d: the **anniversary** at which the 年金支払開始日 falls, in policy years.

    The join between the two contracts this product really is.  Everything switches here:
    the mortality table, the sign of the best-estimate factor, the availability of
    surrender, and the direction of the cash flow.  Read off :func:`annuity_start_age`,
    as :mod:`~.Annuity_JP_S` reads it.
    """
    return annuity_start_age() - issue_age()


def annuitisation_t():
    """n = 12 n_y: the **policy month** of the 年金支払開始日, on the policy clock.

    The first instalment falls in the month ``duration_mth(t) = n``, and the deferral's
    last month is ``n - 1``.
    """
    return 12 * annuitisation_y()


def proj_years():
    """The number of policy years from issue to the end of cover, the span of ``s``.

    ``n_y + k`` on the 確定年金, and ``ω - x + 1`` on the life form, ω the payout table's
    terminal age, :mod:`~.Annuity_JP_S`'s.
    """
    if not is_life_form():
        return annuitisation_y() + payout_term_y()
    return omega_age(ANNUITY_PAYOUT_2007) - issue_age() + 1          # noqa: F821


# --- the count and the clocks ---

def policy_count():
    """The policies the model point stands for, in force at the valuation date or to be
    issued; ``basiclife.BasicTerm_SE``'s column.

    :mod:`~.Annuity_JP_S`'s count at the month a point is valued at, its ``pols_if``,
    which counts the contracts with an obligation open, on both forms.
    """
    return float(data.policy_count()[idx])                           # noqa: F821


def duration_mth_init():
    """The policy months completed at the valuation date.

    Positive for a policy in force, 0 for one issued at the valuation date, ``-k`` for one
    issued ``k`` months after it, which ``Data`` admits up to ``future_horizon_mth``.
    """
    return int(data.duration_mth()[idx])                             # noqa: F821


def duration_mth(t):
    """The policy months completed at month t: ``duration_mth_init() + t``.

    The policy clock, a closed form: no recursion runs on it.  Negative before issue.
    """
    return duration_mth_init() + t


def duration_init():
    """d_0: the anniversary on or before the valuation date,
    ``max(duration_mth_init(), 0) // 12``.

    The policy years completed at the valuation date, 0 on a point issued at or after it.
    The fund and the module balances the model point carries are measured at it, and
    :func:`av_pp`, :func:`apl_bal`, :func:`loan_pp` and :func:`div_acc_pp` are based there.
    """
    return max(duration_mth_init(), 0) // 12


def t_entry():
    """The first month the point is on the books: 0 in force, ``k`` for a policy issued
    ``k`` months after the valuation date.  Every recursion over the month is based here."""
    return max(0, -duration_mth_init())


def is_active(t):
    """Whether month t is in cover: from issue to :func:`end_mth`, on the policy clock."""
    return 0 <= duration_mth(t) < end_mth()


def end_mth():
    """The policy month cover ends at: :mod:`~.Annuity_JP_S`'s ``proj_len()``, its frame
    from issue.

    ``12 (n_y + k)`` on the 確定年金, the month after the last instalment's year; and
    ``12 (ω - x) + 1`` on the life form, its last month the first of the terminal age ω,
    where the best-estimate rate reaches 1 at the shipped factor.
    """
    if not is_life_form():
        return 12 * proj_years()
    return 12 * (omega_age(ANNUITY_PAYOUT_2007) - issue_age()) + 1   # noqa: F821


def proj_len():
    """The number of projected months from the valuation date: ``end_mth() -
    duration_mth_init()``.

    A **row count**, and so the frame's exclusive end: the frame is ``range(proj_len())``,
    and on a point issued at the valuation date it is :mod:`~.Annuity_JP_S`'s, 540 on the
    anchor cell.  Before returning it refuses, by name and in this order:

    1. a bound not a whole number, ``issue_age_min``, ``issue_age_max``,
       ``annuity_start_age_min`` and ``omega_age_max``, each printed as ``float()``;
    2. ``roll_fwd_tol`` not a finite number, which every point reads;
    3. what the contract does not issue: an issue age outside ``issue_age_min`` to
       ``issue_age_max``, an annuity start age below ``annuity_start_age_min``, and a
       payout table whose terminal age for the sex is above ``omega_age_max``;
    4. a point at or past the end of cover;
    5. a point whose every policy has left before the valuation date: one valued after the
       switch that commuted in full, and one with ``apl_on`` valued after an anniversary
       inside the 保険料払込期間 at which the 自動振替貸付 balance, :func:`apl_bal`, is above
       the 解約返戻金, :func:`cv_pp`, so that the whole in-force lapsed in that
       anniversary's month, the test :func:`lapse_rate` makes, in its order.  On the
       anniversary itself the lapse is month 0's event, and the point is projected;
    6. a 契約者貸付 above the value it is capped at, which :mod:`~.Annuity_JP_S` never
       reaches: ``loan_pp_init`` above :func:`cv_pp` at ``d_0`` in deferral, or above
       ``V(n_y)`` in payout, the fund at the switch before the balances are taken from
       it, :func:`loan_pp`'s own cap.
    """
    if not issue_age_min % 1.0 == 0.0:                               # noqa: F821
        raise ValueError(f"point_id {point_id()}: issue_age_min must be a whole number of "
                         f"years, not {float(issue_age_min)}")       # noqa: F821
    if not issue_age_max % 1.0 == 0.0:                               # noqa: F821
        raise ValueError(f"point_id {point_id()}: issue_age_max must be a whole number of "
                         f"years, not {float(issue_age_max)}")       # noqa: F821
    if not annuity_start_age_min % 1.0 == 0.0:                       # noqa: F821
        raise ValueError(f"point_id {point_id()}: annuity_start_age_min must be a whole "
                         f"number of years, not "
                         f"{float(annuity_start_age_min)}")          # noqa: F821
    if not omega_age_max % 1.0 == 0.0:                               # noqa: F821
        raise ValueError(f"point_id {point_id()}: omega_age_max must be a whole number of "
                         f"years, not {float(omega_age_max)}")       # noqa: F821
    if not roll_fwd_tol - roll_fwd_tol == 0.0:                       # noqa: F821
        raise ValueError(f"point_id {point_id()}: roll_fwd_tol must be a finite number, "
                         f"not {float(roll_fwd_tol)}")               # noqa: F821
    x = issue_age()
    if x < issue_age_min or x > issue_age_max:                       # noqa: F821
        raise ValueError(
            f"point_id {point_id()}: the issue age, {x}, is outside issue_age_min to "
            f"issue_age_max, {int(issue_age_min)} to {int(issue_age_max)}")  # noqa: F821
    start = annuity_start_age()
    if start < annuity_start_age_min:                                # noqa: F821
        raise ValueError(
            f"point_id {point_id()}: the annuity start age, {start}, is below "
            f"annuity_start_age_min, {int(annuity_start_age_min)}")  # noqa: F821
    w = omega_age(ANNUITY_PAYOUT_2007)                               # noqa: F821
    if w > omega_age_max:                                            # noqa: F821
        raise ValueError(
            f"point_id {point_id()}: the terminal age of annuity_payout_2007 for sex "
            f"{'M' if sex_code() == 0 else 'F'}, {w}, is above omega_age_max, "
            f"{int(omega_age_max)}")                                 # noqa: F821
    months = end_mth() - duration_mth_init()
    if months <= 0:
        raise ValueError(
            f"point_id {point_id()}: duration_mth {duration_mth_init()} is at or past the "
            f"end of cover, policy month {end_mth()}")
    d = duration_mth_init()
    s0 = duration_init()
    if d > annuitisation_t() and commute_rate() == 1.0:
        raise ValueError(
            f"point_id {point_id()}: commute_rate is 1, so every policy commuted at the "
            f"switch, policy month {annuitisation_t()}, before duration_mth {d}")
    if (apl_on() and d % 12 != 0 and s0 < premium_term_y()
            and apl_bal(s0) > cv_pp(s0)):
        raise ValueError(
            f"point_id {point_id()}: apl_bal_init, {apl_bal(s0)!r}, is above the cash "
            f"value at anniversary {s0}, {cv_pp(s0)!r}, so every policy lapsed in policy "
            f"month {12 * s0}, before duration_mth {d}")
    if loan_on() and d > 12 * data.loan_draw_year():                 # noqa: F821
        cap = cv_pp(s0) if s0 < annuitisation_y() else av_pp(annuitisation_y())
        if loan_pp_init() > cap:
            raise ValueError(
                f"point_id {point_id()}: loan_pp_init, {loan_pp_init()!r}, is above the "
                f"value it is capped at, {cap!r}, at anniversary {s0}")
    return months


def duration(t):
    """The number of **completed** policy years at the start of month t,
    ``duration_mth(t) // 12``: the bridge between the month and the anniversary index
    ``s``.  Negative before issue."""
    return duration_mth(t) // 12


def policy_year(t):
    """y(t) = 1 + duration(t): the contractual policy year of month t, a 1-based label,
    derived and never indexed by."""
    return 1 + duration(t)


def age(t):
    """x + duration(t): the attained 保険年齢 in month t, stepping at each 契約応当日."""
    return issue_age() + duration(t)


# --- the bases ---

def pricing_basis(item):
    """One value of the pricing and module basis, from *pricing_table.csv*, checked.

    Read through ``Data.pricing_values``, which checks the whole table first.  Its
    ``int_rate_defer``, ``int_rate_payout`` and ``loan_rate`` rows are
    :mod:`~.Annuity_JP_S`'s rates on the current issue cohort, which no cell of this model
    reads: each point carries its own.  An engine cell, which no compiled cell calls:
    ``Data`` holds each other item as a number of its own, ``Data.expense_loading`` and
    the rest, which the cells of the basis read.
    """
    return float(data.pricing_values().loc[item])                    # noqa: F821


def expense_basis(item):
    """One best-estimate cash expense or commission level, from *expense_table.csv*,
    checked through ``Data.expense_values``: an engine cell, which no compiled cell calls,
    ``Data`` holding each item as a number of its own, ``Data.expense_acq`` and the
    rest."""
    return float(data.expense_values().loc[item])                    # noqa: F821


def int_rate_defer():
    """i_d: the deferral 予定利率 the contract was issued on, the model point's
    ``int_rate_defer``.

    Fixed at issue and held by value: :mod:`~.Annuity_JP_S` reads the pricing table's rate
    on the current issue cohort, which moved from 0.60% to 1.00% in 2025.
    """
    return float(data.int_rate_defer()[idx])                         # noqa: F821


def int_rate_payout():
    """i_p: the payout 予定利率 the contract was issued on, the model point's
    ``int_rate_payout``, held by value as :func:`int_rate_defer` is."""
    return float(data.int_rate_payout()[idx])                        # noqa: F821


def loan_rate():
    """i_L: the 契約者貸付 rate of the contract's cohort, the model point's ``loan_rate``,
    held by value; :mod:`~.Annuity_JP_S` reads the pricing table's."""
    return float(data.loan_rate()[idx])                              # noqa: F821


def expense_loading():
    """beta: the 予定事業費率 on premium, a pricing loading inside the fund, the pricing
    table's item, ``Data.expense_loading``."""
    return data.expense_loading()                                    # noqa: F821


def annuitisation_charge():
    """theta: the 年金支払開始時費用, a share of the 年金原資 taken at the switch, the pricing
    table's item, ``Data.annuitisation_charge``."""
    return data.annuitisation_charge()                               # noqa: F821


# --- mortality ---

def mort_table_name(t):
    """The mortality table in month t, as its code: the 死亡保険用 table,
    ``DEATH_COVER_2018``, in deferral, and the 年金開始後用 table, ``ANNUITY_PAYOUT_2007``,
    from the switch, ``duration_mth(t) = n``; :mod:`~.Annuity_JP_S`'s returns the table's
    key, text."""
    if duration_mth(t) < annuitisation_t():
        return DEATH_COVER_2018                                      # noqa: F821
    return ANNUITY_PAYOUT_2007                                       # noqa: F821


def mort_be_factor(t):
    """The best-estimate factor on the month's table: 0.85 in deferral, 1.10 from the
    switch, on the policy clock, the pricing table's two items, ``Data``'s
    ``mort_be_factor_defer`` and ``mort_be_factor_payout``."""
    if duration_mth(t) < annuitisation_t():
        return data.mort_be_factor_defer()                           # noqa: F821
    return data.mort_be_factor_payout()                              # noqa: F821


def omega_age(table):
    """The terminal age of ``table``, a code, for this life's sex, from
    *mort_anchor_table.csv*.

    Read from ``Data.omega_age_array`` at the table and sex's row, which
    ``Data.omega_ages`` checks with the anchor table, and the rates it bounds, first.
    Every age at or past it is certain death.  The payout table's lengthens the life
    form's cover, so :func:`proj_len` refuses one above ``omega_age_max``.  A code that
    is no table raises ``invalid table``.
    """
    if not (table == DEATH_COVER_2018 or table == ANNUITY_PAYOUT_2007):  # noqa: F821
        raise ValueError("invalid table")
    return int(data.omega_age_array()[2 * table + sex_code()])       # noqa: F821


def mort_rate_at_age(table, x):
    """The table rate at attained age x: 1 at or past the terminal age, else the row of
    *mort_table.csv*.

    ``table`` is a code.  Read from ``Data.mort_table_array``, which ``Data.mort_ages``
    has checked, at the table and sex's row and the age less the row's first age,
    ``Data.mort_age_first``: the terminal age is tested first, then the first age, so
    the array is read inside the ages its file holds.  An age below the table's first,
    which a moved ``issue_age_min`` or ``annuity_start_age_min`` could reach and where
    :mod:`~.Annuity_JP_S` raised a bare ``KeyError``, is refused by name.
    """
    if x >= omega_age(table):
        return 1.0
    row = 2 * table + sex_code()
    first = data.mort_age_first()[row]                               # noqa: F821
    if x < first:
        if table == ANNUITY_PAYOUT_2007:                             # noqa: F821
            raise ValueError(
                f"point_id {point_id()}: mort_table.csv has no annuity_payout_2007 rate "
                f"at attained age {x} for sex {'M' if sex_code() == 0 else 'F'}; its "
                f"first age is {first}")
        raise ValueError(
            f"point_id {point_id()}: mort_table.csv has no death_cover_2018 rate at "
            f"attained age {x} for sex {'M' if sex_code() == 0 else 'F'}; its first age "
            f"is {first}")
    return float(data.mort_table_array()[row, x - first])            # noqa: F821


def mort_rate_base(t):
    """The month's table rate at ``age(t)``, before the best-estimate factor.

    Read in cover alone, 0 outside it: before issue the attained age is one the policy
    does not have, which :mod:`~.Annuity_JP_S` would read at a younger age or raise on
    below the table's first.
    """
    if not is_active(t):
        return 0.0
    return mort_rate_at_age(mort_table_name(t), age(t))


def mort_rate_pricing(s):
    """q'(x + s): the 予定死亡率 inside the fund recursion, 100% of the 死亡保険用 table at
    the age attained at anniversary s."""
    return mort_rate_at_age(DEATH_COVER_2018, issue_age() + s)       # noqa: F821


def mort_rate(t):
    """q(t): the best-estimate annual mortality in month t.

    ``mort_be_factor x table rate``, capped at 1 with the bound second, ``min(q, 1.0)``,
    so that a NaN stays NaN, :mod:`~.Annuity_JP_S`'s own order.  It binds at the life
    form's last row, the terminal age's rate of 1 times 1.10.  0 outside cover.
    """
    if not is_active(t):
        return 0.0
    return min(mort_be_factor(t) * mort_rate_base(t), 1.0)


def mort_rate_mth(t):
    """q_m(t): the monthly rate, ``1 - (1 - q(t))^(1/12)`` **[std]**."""
    return 1.0 - (1.0 - mort_rate(t)) ** (1.0 / 12.0)


# --- lapse ---

def lapse_rate_base(t):
    """The table lapse rate in month t, before the dynamic multiplier.

    :mod:`~.Annuity_JP_S`'s segments on the policy clock: ``pre_annuitisation``'s 0 from
    the anniversary ``n_y - 1`` on, ``defer_gap``'s rate through the 据置期間, and
    ``premium_paying``'s step curve, read at the last step at or below ``duration(t)``,
    from ``Data``'s rows of the steps, by a loop over their years in order, and its two
    rates of the other segments, each read through ``Data.lapse_rates``, which checks the
    table first.  0 outside cover: before issue no step is at or below the duration,
    where :mod:`~.Annuity_JP_S` raises.
    """
    if not is_active(t):
        return 0.0
    d = duration(t)
    if d >= annuitisation_y() - 1:
        return data.lapse_rate_pre_annuitisation()                   # noqa: F821
    if d >= premium_term_y():
        return data.lapse_rate_defer_gap()                           # noqa: F821
    step = 0
    j = 1
    while j < data.lapse_step_count() and data.lapse_step_years()[j] <= d:  # noqa: F821
        step = j
        j = j + 1
    return float(data.lapse_step_rates()[step])                      # noqa: F821


def lapse_dyn_factor(t):
    """M(t): the dynamic-lapse multiplier, ``min(cap, max(1, 1 + phi max(0, i_new -
    i_d)))`` **[std]**, on the point's own ``i_d``.

    :mod:`~.Annuity_JP_S`'s floors and cap, each its operands in its order wherever the
    value is a number, and a NaN kept where :mod:`~.Annuity_JP_S`'s ``max`` and ``min``,
    their bounds first, would lose it.
    """
    x = rate_new() - int_rate_defer()
    excess = x if x != x else max(0.0, x)
    y = 1.0 + data.lapse_dyn_phi() * excess                          # noqa: F821
    return y if y != y else min(data.lapse_dyn_cap(), max(1.0, y))   # noqa: F821


def lapse_rate(t):
    """w(t): the annual lapse rate in month t.

    :mod:`~.Annuity_JP_S`'s: on a point with the 自動振替貸付 inside the 保険料払込期間, 1
    once the balance is above the 解約返戻金 and 0 while the facility carries the premium;
    otherwise the table rate times :func:`lapse_dyn_factor`, capped at 1 with the bound
    second.  0 outside cover, where :mod:`~.Annuity_JP_S` returns the APL's 1 before
    issue.
    """
    if not is_active(t):
        return 0.0
    d = duration(t)
    if apl_on() and d < premium_term_y():
        if apl_bal(d) > cv_pp(d):
            return 1.0
        if apl_engaged(d):
            return 0.0
    return min(lapse_rate_base(t) * lapse_dyn_factor(t), 1.0)


def lapse_rate_mth(t):
    """w_m(t): the monthly lapse rate, ``1 - (1 - w(t))^(1/12)`` **[std]**."""
    return 1.0 - (1.0 - lapse_rate(t)) ** (1.0 / 12.0)


# --- the fund ---

def prem_to_av_pp(s):
    """NP(s): the net premium credited to the fund at anniversary s, ``P (1 - beta)``
    inside the 保険料払込期間."""
    return premium_pp() * (1.0 - expense_loading()) if s < premium_term_y() else 0.0


def av_pp(s):
    """V(s): the 保険料積立金 at anniversary s, before that anniversary's premium.

    :mod:`~.Annuity_JP_S`'s recursion,

        V(s) = ( V_AFT_INT(s - 1) - q'(x + s - 1) DB(s) ) / (1 - q'(x + s - 1))

    based at ``d_0``, :func:`duration_init`, where it is :func:`av_pp_prev_anniv_init`,
    and at and before which no earlier anniversary is read; 0 at issue and past the
    switch, ``s > n_y``, as :mod:`~.Annuity_JP_S`'s.  On a point in payout every
    anniversary to the switch is at or before ``d_0``, so ``V(n_y)``, the fund at the
    switch before the loan and the APL are taken from it, is the column.  The divisor is
    above 0: ``Data`` refuses a table rate of 1 at an age the recursion reads by name,
    where :mod:`~.Annuity_JP_S` divides by 0 naming nothing.
    """
    if s <= 0 or s > annuitisation_y():
        return 0.0
    if s <= duration_init():
        return av_pp_prev_anniv_init()
    q = mort_rate_pricing(s - 1)
    return (av_pp_at(s - 1, AFT_INT) - q * db_pp(s)) / (1.0 - q)     # noqa: F821


def av_pp_at(s, timing):
    """The fund inside the policy year opening at anniversary s, by ``timing``, a code.

    ``BEF_PREM`` is :func:`av_pp`, ``AFT_PREM`` adds the net premium, and ``AFT_INT`` a
    year's interest at the point's :func:`int_rate_defer`.  A timing it does not take, the
    count's among them, raises ``invalid timing``.
    """
    if timing == BEF_PREM:                                           # noqa: F821
        return av_pp(s)
    if timing == AFT_PREM:                                           # noqa: F821
        return av_pp(s) + prem_to_av_pp(s)
    if timing == AFT_INT:                                            # noqa: F821
        return av_pp_at(s, AFT_PREM) * (1.0 + int_rate_defer())      # noqa: F821
    raise ValueError("invalid timing")


def av_at_m(u):
    """V at the elapsed policy month u, linear between anniversaries **[std]**.

    It reads the fund at the anniversary closing the year, which holds no count.  Through
    the first payout year it falls from ``V(n_y)``, the fund at the switch before the loan
    and the APL are taken from it, to 0, :mod:`~.Annuity_JP_S`'s publication, kept.  0
    before issue.
    """
    s = u // 12
    r = u % 12
    if r == 0:
        return av_pp(s)
    f = r / 12.0
    return (1.0 - f) * av_pp(s) + f * av_pp(s + 1)


def db_pp(s):
    """DB(s): the 死亡給付金 at anniversary s, ``rho P min(s, m)``, :mod:`~.Annuity_JP_S`'s.
    """
    return db_ratio() * premium_pp() * min(s, premium_term_y())


def db_at_m(u):
    """The 死亡給付金 at the elapsed policy month u, 月払保険料 x 経過月数, ``rho P / 12
    min(u, 12 m)``, :mod:`~.Annuity_JP_S`'s."""
    return (db_ratio() * premium_pp() / 12.0
            * min(u, 12 * premium_term_y()))


def db_pp_net(s):
    """The 死亡給付金 at anniversary s less the loan and APL balances, floored at 0, the
    floor :mod:`~.Annuity_JP_S`'s wherever the value is a number, a NaN kept."""
    v = db_pp(s) - loan_pp(s) - apl_bal(s)
    return v if v != v else max(0.0, v)


def db_net_at_m(u):
    """The 死亡給付金 at month u less the balances at the anniversary opening its year,
    floored at 0 as :func:`db_pp_net` is."""
    v = db_at_m(u) - loan_pp(u // 12) - apl_bal(u // 12)
    return v if v != v else max(0.0, v)


def surr_charge_pp(s):
    """SC(s): the 解約控除 at anniversary s, running off linearly over
    ``surr_charge_years``, floored at 0, the floor :mod:`~.Annuity_JP_S`'s wherever the
    value is a number, a NaN kept."""
    yrs = float(data.surr_charge_years())                            # noqa: F821
    base = premium_pp() * data.surr_charge_prems()                   # noqa: F821
    r = (yrs - s) / yrs
    return base * (r if r != r else max(0.0, r))


def surr_charge_at_m(u):
    """The 解約控除 at the elapsed policy month u, run off month by month, floored as
    :func:`surr_charge_pp` is."""
    mm = 12.0 * data.surr_charge_years()                             # noqa: F821
    base = premium_pp() * data.surr_charge_prems()                   # noqa: F821
    r = (mm - u) / mm
    return base * (r if r != r else max(0.0, r))


def cv_pp(s):
    """CV(s): the 解約返戻金 at anniversary s, ``min(max(0, V - SC), DB)``.

    0 from the anniversary of the switch, where surrender is no longer available.
    :mod:`~.Annuity_JP_S`'s floor and cap wherever the value and the cap are numbers, a
    NaN in either kept, where :mod:`~.Annuity_JP_S`'s ``min`` would read a NaN cap as no
    cap.
    """
    if s >= annuitisation_y():
        return 0.0
    v = av_pp(s) - surr_charge_pp(s)
    cap = db_pp(s)
    return v if v != v else cap if cap != cap else min(max(0.0, v), cap)


def cv_at_m(u):
    """The 解約返戻金 at the elapsed policy month u, the sourced cap applied month by
    month, a NaN in the value or the cap kept; 0 from the switch, as :func:`cv_pp` is."""
    if u >= annuitisation_t():
        return 0.0
    v = av_at_m(u) - surr_charge_at_m(u)
    cap = db_at_m(u)
    return v if v != v else cap if cap != cap else min(max(0.0, v), cap)


def cv_pp_net(s):
    """The 解約返戻金 at anniversary s less the balances, floored at 0 as
    :func:`db_pp_net` is."""
    v = cv_pp(s) - loan_pp(s) - apl_bal(s)
    return v if v != v else max(0.0, v)


def cv_net_at_m(u):
    """The 解約返戻金 at month u less the balances at the anniversary opening its year,
    floored at 0 as :func:`db_pp_net` is."""
    v = cv_at_m(u) - loan_pp(u // 12) - apl_bal(u // 12)
    return v if v != v else max(0.0, v)


# --- the modules ---

def apl_engaged(s):
    """Whether the 自動振替貸付 carries the premium due at anniversary s:
    :mod:`~.Annuity_JP_S`'s test, the 解約返戻金 able to carry the balance and one more
    premium inside the 保険料払込期間."""
    if not apl_on() or s >= premium_term_y():
        return False
    return cv_pp(s) >= premium_pp() and apl_bal(s) <= cv_pp(s)


def apl_bal(s):
    """The 自動振替貸付 balance at anniversary s.

    :mod:`~.Annuity_JP_S`'s recursion, each premium the facility carried added and the
    balance compounded at ``apl_rate``, based at ``d_0``, where it is
    :func:`apl_bal_init`, and at and before which no earlier anniversary is read; 0
    without the module and at issue.
    """
    if not apl_on() or s <= 0:
        return 0.0
    if s <= duration_init():
        return apl_bal_init()
    prev = apl_bal(s - 1)
    if apl_engaged(s - 1):
        prev = prev + premium_pp()
    if prev <= 0.0:
        return 0.0
    return prev * (1.0 + data.apl_rate())                            # noqa: F821


def loan_pp(s):
    """The 契約者貸付 balance at anniversary s.

    :mod:`~.Annuity_JP_S`'s: drawn at ``loan_draw_year``, ``loan_draw_frac`` of the
    解約返戻金, then compounded at the point's :func:`loan_rate` and capped at the
    解約返戻金 in deferral and at ``V(n_y)`` in payout, the fund at the switch before the
    balances are taken from it, the bound second, a NaN in the balance or the cap kept.
    On a point valued after the draw it is based at ``d_0``, where it is
    :func:`loan_pp_init`, and at and before which no earlier anniversary is read; on one
    valued at or before it, the draw is the projection's own.
    """
    if not loan_on() or s < data.loan_draw_year():                   # noqa: F821
        return 0.0
    if (s <= duration_init()
            and duration_mth_init() > 12 * data.loan_draw_year()):   # noqa: F821
        return loan_pp_init()
    if s == data.loan_draw_year():                                   # noqa: F821
        return data.loan_draw_frac() * cv_pp(s)                      # noqa: F821
    cap = cv_pp(s) if s < annuitisation_y() else av_pp(annuitisation_y())
    return cap if cap != cap else min(loan_pp(s - 1) * (1.0 + loan_rate()), cap)


def policy_loans(t):
    """The 契約者貸付 advanced in month t, an outflow: the draw, in the policy month
    ``12 loan_draw_year``, times the count in force.  0 outside cover, tested first: where
    cover ends at the draw's anniversary, the month after cover is the draw's month, and
    no policy year is read there."""
    if not is_active(t):
        return 0.0
    if not loan_on() or duration_mth(t) != 12 * data.loan_draw_year():  # noqa: F821
        return 0.0
    return loan_pp(duration(t)) * pols_if(t)


def div_credit_pp(s):
    """The 契約者配当 declared at anniversary s, ``div_rate x V(s)``, inside the deferral.

    0 at issue and from the switch, as :mod:`~.Annuity_JP_S`'s, and before ``d_0``,
    whose declarations :func:`div_acc_pp_init` holds.
    """
    if s <= 0 or s < duration_init() or s >= annuitisation_y():
        return 0.0
    return div_rate() * av_pp(s)


def div_acc_pp(s):
    """The accumulated 契約者配当 at anniversary s.

    :mod:`~.Annuity_JP_S`'s recursion at ``div_int_rate``, based at ``d_0``, where it is
    :func:`div_acc_pp_init`, and at and before which no earlier anniversary is read; 0 at
    issue.  On a point valued after the switch it is NaN at every anniversary from 1, as
    :func:`annuity_fund_pp` is: :func:`div_acc_pp_init` is blank there, the declarations
    behind the 基本年金額 being history the model point does not hold, and no formula reads
    it, the amount struck being :func:`annuity_amount_pp_init`.
    """
    if s <= 0:
        return 0.0
    if s <= duration_init():
        return div_acc_pp_init()
    return ((div_acc_pp(s - 1) + div_credit_pp(s - 1))
            * (1.0 + data.div_int_rate()))                           # noqa: F821


# --- annuitisation ---

def annuity_fund_pp():
    """F: the 年金原資, ``V(n_y)`` less the loan and APL balances at the switch, floored
    at 0, the floor :mod:`~.Annuity_JP_S`'s wherever the value is a number, a NaN kept.

    Read at the switch alone, to strike the 基本年金額.  On a point valued after it the
    balances at the switch are history the model point does not hold, and the amount
    struck is :func:`annuity_amount_pp_init`: NaN there, which no formula reads, as
    :func:`div_acc_pp` is.  The opening state would give ``V(n_y)`` where F is meant,
    wrong wherever a loan or the APL stood at the switch, and F cannot be rebuilt, the
    loan at the switch not being held.
    """
    n = annuitisation_y()
    if duration_mth_init() > annuitisation_t():
        return data.fund_unknown()                                   # noqa: F821
    v = av_pp(n) - loan_pp(n) - apl_bal(n)
    return v if v != v else max(0.0, v)


def annuity_due_factor():
    """adue(k, i_p): the annuity-due factor of the certain form, at the point's own
    :func:`int_rate_payout`."""
    i = int_rate_payout()
    k = payout_term_y()
    if i == 0.0:
        return float(k)
    return (1.0 - (1.0 + i) ** (-k)) / i * (1.0 + i)


def annuity_due_life_factor():
    """adue_life(g, i_p): the guaranteed-plus-life annuity-due factor at 100% of the
    payout table, at the point's own :func:`int_rate_payout`, one loop to ω.

    Each year's weight is :mod:`~.Annuity_JP_S`'s ``max(1{j < g}, survival)`` wherever
    the survival is a number, a NaN kept, which the ``max`` would read as the guarantee's
    1 or 0.  A discount past the largest float raises Python's ``OverflowError``, as
    modelx does, where a compiled power would give an infinity.
    """
    i = int_rate_payout()
    g = guar_term_y()
    a0 = annuity_start_age()
    om = omega_age(ANNUITY_PAYOUT_2007)                              # noqa: F821
    total = 0.0
    surv = 1.0
    j = 0
    while a0 + j <= om:
        weight = surv if surv != surv else max(1.0 if j < g else 0.0, surv)
        base = 1.0 + i
        disc = base ** j
        if disc - disc != 0.0 and base - base == 0.0:
            raise float.__pow__(base, j)
        total += weight / disc
        surv = surv * (1.0 - mort_rate_at_age(ANNUITY_PAYOUT_2007, a0 + j))  # noqa: F821
        j = j + 1
    return total


def annuity_amount_pp():
    """B: the 基本年金額, struck once at the switch and rounded down to
    ``annuity_round_to``.

    ``(F (1 - theta) + accumulated dividend) / factor``, :mod:`~.Annuity_JP_S`'s, on a
    point valued at or before the switch; on a point valued after it,
    :func:`annuity_amount_pp_init`, the amount struck then.

    :mod:`~.Annuity_JP_S` rounds the quotient by ``annuity_round_to`` with
    ``float(int(q))``, toward 0, and this takes its whole part in C's numbers, its size
    less its fraction with its sign kept and 0.0 below 1 in size, the same double on
    every finite quotient, past ``2**63`` and below 0 among them: an ``expense_loading``
    of 1, which ``Data`` accepts, leaves the fund below 0 and a dividend declared on it
    below 0 too.  What ``int`` raises is raised in its words, ``ValueError`` on a NaN and
    ``OverflowError`` on an infinity, each checked before the arithmetic.  The factor is
    above 0: the life form's is 1 or more, and ``Data`` refuses by name a payout rate
    above 0 too small to move 1, which makes the certain form's 0, where
    :mod:`~.Annuity_JP_S` divides by 0 naming nothing.
    """
    if duration_mth_init() > annuitisation_t():
        return annuity_amount_pp_init()
    step = data.annuity_round_to()                                   # noqa: F821
    factor = (annuity_due_factor() if not is_life_form()
              else annuity_due_life_factor())
    gross = (annuity_fund_pp() * (1.0 - annuitisation_charge())
             + div_acc_pp(annuitisation_y()))
    q = gross / factor / step
    if q != q:
        raise ValueError("cannot convert float NaN to integer")
    if q - q != 0.0:
        raise OverflowError("cannot convert float infinity to integer")
    size = abs(q)
    whole = size - size % 1.0
    if whole == 0.0:
        return 0.0 * step
    if q < 0.0:
        return -whole * step
    return whole * step


def annuity_pp(t):
    """The instalment payable at the start of month t: B in the policy months ``n, n +
    12, …``, through ``k`` instalments on the certain form."""
    n = annuitisation_t()
    u = duration_mth(t)
    if u < n or (u - n) % 12 != 0:
        return 0.0
    if not is_life_form() and u >= n + 12 * payout_term_y():
        return 0.0
    return annuity_amount_pp()


def commute_factor(j):
    """The 年金の一括払 factor for j instalments left: the published table over its
    counts, ``Data.commute_factor_array`` at j, ``Data.commute_last_year`` checking it
    first, and an implied rate past it."""
    if j <= 0:
        return 0.0
    if j <= data.commute_last_year():                                # noqa: F821
        return float(data.commute_factor_array()[j])                 # noqa: F821
    i = data.commute_int_rate()                                      # noqa: F821
    return (1.0 - (1.0 + i) ** (-j)) / i * (1.0 + i)


def commute_value_pp():
    """The commuted value per contract at the switch: B times the factor for the
    instalments the election gives up."""
    j = (payout_term_y() if not is_life_form() else guar_term_y())
    return annuity_amount_pp() * commute_factor(j)


# --- the count ---

def pols_if_init():
    """The policies in force at the valuation date, before month 0's new business.

    ``policy_count()`` on a point in force, ``duration_mth_init() > 0``, and 0 on one
    issued at or after the valuation date, whose policies enter through
    :func:`pols_new_biz` in their issue month.
    """
    return policy_count() if duration_mth_init() > 0 else 0.0


def pols_new_biz(t):
    """The policies issued in month t: ``policy_count()`` in the issue month,
    ``duration_mth(t) == 0``, and 0 in every other month."""
    return policy_count() if duration_mth(t) == 0 else 0.0


def pols_if_frac(t):
    """l(t) per policy counted: the share of ``policy_count()`` in force at the start of
    month t.

    1 at :func:`t_entry`; through the deferral, to the switch's month ``tn``,
    :mod:`~.Annuity_JP_S`'s chain on the shares, its products in its order,

        l(t) = ( l(t-1) - l(t-1) q_m(t-1) ) (1 - w_m(t-1));

    and from the switch the closed form on the share at ``max(tn, t_entry)`` less its
    commutation, ``base``: ``base`` through the ``k`` instalments of the certain form, and
    ``base x max(1{guarantee}, L(t) / L(n))`` on the life form, ``L(n)`` the survival at
    the switch, :func:`lives_if` there on a point valued at or before it,
    :func:`surv_to_payout_init` on one valued inside its guarantee, and
    :func:`lives_if_init` after it, where the count is the guarantee's survivors.  The
    ratio is kept where it is NaN, which :mod:`~.Annuity_JP_S`'s ``max`` would read as
    the guarantee's 1 or 0.  0 before :func:`t_entry` and past ``t = proj_len()``.
    ``Data`` refuses by name a deferral rate of 1 the survival to the switch reads, which
    would take every life; but the survival still reaches 0 where it falls below the
    least float, every rate below 1, which only the projection computes.  The divisor 0
    there raises ``ZeroDivisionError`` in Python's words, as :mod:`~.Annuity_JP_S` raises
    it, checked before the division, where a compiled division names it otherwise.
    """
    if t < t_entry() or t > proj_len():
        return 0.0
    if t == t_entry():
        return 1.0
    n = annuitisation_t()
    u = duration_mth(t)
    if u <= n:
        prev = pols_if_frac(t - 1)
        return (prev - prev * mort_rate_mth(t - 1)) * (1.0 - lapse_rate_mth(t - 1))
    if duration_mth_init() <= n:
        tn = n - duration_mth_init()
        base = pols_if_frac(tn) - pols_if_frac(tn) * commute_rate()
    else:
        base = 1.0
    if not is_life_form():
        return base if u < n + 12 * payout_term_y() else 0.0
    guaranteed = 1.0 if u - n < 12 * guar_term_y() else 0.0
    if duration_mth_init() <= n:
        den = lives_if(n - duration_mth_init())
    elif duration_mth_init() < n + 12 * guar_term_y():
        den = surv_to_payout_init()
    else:
        den = lives_if_init()
    alive = lives_if(t)
    if den == 0.0:
        raise ZeroDivisionError("float division by zero")
    r = alive / den
    return base * (r if r != r else max(guaranteed, r))


def pols_if(t):
    """l(t): the contracts with an obligation open at the **start** of month t, the row's
    weight: ``policy_count()`` times :func:`pols_if_frac`, ``pols_if_at(t, BEF_DECR)`` on
    both forms."""
    return policy_count() * pols_if_frac(t)


def pols_if_at(t, timing):
    """The policies in force at a point inside month t, by ``timing``, a code.

    ``BEF_NB``
        before the month's new business: the count carried in from ``t - 1``.

    ``BEF_DECR``
        l(t), after new business and before any decrement; :func:`pols_if`.

    ``BEF_LAPSE``
        after the month's deaths, before lapse.

    ``AFT_DECR``
        after lapse, commutation and maturity, which is ``BEF_NB`` of month ``t + 1``:
        :mod:`~.Annuity_JP_S`'s deferral product and its payout ``pols_if(t + 1)``.

    A timing it does not take, the fund's among them, raises ``invalid timing``.
    """
    if timing == BEF_NB:                                             # noqa: F821
        return pols_if(t) - pols_new_biz(t)
    if timing == BEF_DECR:                                           # noqa: F821
        return pols_if(t)
    if timing == BEF_LAPSE:                                          # noqa: F821
        return pols_if(t) - pols_death(t)
    if timing == AFT_DECR:                                           # noqa: F821
        return pols_if_at(t + 1, BEF_NB)                             # noqa: F821
    raise ValueError("invalid timing")


def lives_if(t):
    """L(t): the annuitant's survival from issue to the start of month t.

    :func:`lives_if_init` at :func:`t_entry`, then :mod:`~.Annuity_JP_S`'s chain on the
    best-estimate monthly rates of each phase.  0 before issue, where
    :mod:`~.Annuity_JP_S`'s is 1.
    """
    if duration_mth(t) < 0:
        return 0.0
    if t <= t_entry():
        return lives_if_init()
    return lives_if(t - 1) * (1.0 - mort_rate_mth(t - 1))


def pols_death(t):
    """D(t): expected deaths in month t.

    In deferral the count times the month's rate.  In payout none on the certain form,
    whose instalments run on; on the life form none inside the guarantee but its last
    month, where every death of the guarantee falls, ``pols_if(t) - pols_if(t + 1)``,
    and the count's fall after it, floored at 0 as :mod:`~.Annuity_JP_S`'s wherever the
    value is a number, a NaN kept.  0 outside cover, where no rate is read.
    """
    if not is_active(t):
        return 0.0
    n = annuitisation_t()
    u = duration_mth(t)
    if u < n:
        return pols_if(t) * mort_rate_mth(t)
    if not is_life_form():
        return 0.0
    if u - n < 12 * guar_term_y() - 1:
        return 0.0
    v = pols_if(t) - pols_if(t + 1)
    return v if v != v else max(0.0, v)


def pols_lapse(t):
    """W(t): expected lapses at the end of month t, from the survivors of mortality; none
    from the switch, and 0 outside cover, where no rate is read."""
    if not is_active(t) or duration_mth(t) >= annuitisation_t():
        return 0.0
    return pols_if_at(t, BEF_LAPSE) * lapse_rate_mth(t)              # noqa: F821


def pols_commute(t):
    """The contracts electing 年金の一括払, in the switch's month alone."""
    if duration_mth(t) != annuitisation_t():
        return 0.0
    return pols_if(t) * commute_rate()


def pols_maturity(t):
    """The certain form's contracts whose obligation ends, in the last month of cover."""
    if is_life_form():
        return 0.0
    if duration_mth(t) != end_mth() - 1:
        return 0.0
    return pols_if(t) - pols_commute(t)


# --- cash flows ---

def premiums(t):
    """Premium income at the start of month t: ``P x l(t)`` in the anniversary months of
    the 保険料払込期間, on the policy clock, none while the 自動振替貸付 carries the
    premium or holds a balance; 0 outside cover."""
    if not is_active(t):
        return 0.0
    if duration_mth(t) % 12 != 0 or duration(t) >= premium_term_y():
        return 0.0
    d = duration(t)
    if apl_on() and (apl_engaged(d) or apl_bal(d) > 0.0):
        return 0.0
    return premium_pp() * pols_if(t)


def claims(t, kind):
    """Benefit outgo in month t, by ``kind``, a code.

    ``ANNUITY``
        the instalment on the contracts not commuting, at the start of the month.

    ``DEATH``
        the 死亡給付金 net of the balances, at the elapsed policy month ``duration_mth(t)
        + 1``, on the month's deaths.  On the life form it is paid on every death after
        the guarantee too, :mod:`~.Annuity_JP_S`'s defect, kept.

    ``LAPSE``
        the 解約返戻金 net of the balances, at the same month, on the month's lapses.

    ``COMMUTATION``
        the commuted value on the contracts electing it at the switch.

    ``ALL``
        the four's total, :mod:`~.Annuity_JP_S`'s ``claims(t)``, its ``kind=None``: 0.0
        plus each kind in turn, left to right, in :mod:`~.Annuity_JP_S`'s order, where
        :mod:`~.Annuity_JP_S` adds them with ``sum()``.  At most two kinds pay in any month
        on a point ``Data`` accepts, and the sum of two is their one rounded ``+``,
        compensated or not, so the total is :mod:`~.Annuity_JP_S`'s on every Python,
        3.11's left-to-right ``sum()`` and the compensated one from 3.12 alike.

    A death or a lapse pays nothing outside cover, where no value is read at a policy
    month the policy does not have.  A kind it does not take raises ``invalid kind``.
    """
    if kind == ALL:                                                  # noqa: F821
        return (0.0 + claims(t, ANNUITY) + claims(t, DEATH)          # noqa: F821
                + claims(t, LAPSE) + claims(t, COMMUTATION))         # noqa: F821
    if kind == ANNUITY:                                              # noqa: F821
        return annuity_pp(t) * (pols_if(t) - pols_commute(t))
    if kind == DEATH:                                                # noqa: F821
        if not is_active(t):
            return 0.0
        return db_net_at_m(duration_mth(t) + 1) * pols_death(t)
    if kind == LAPSE:                                                # noqa: F821
        if not is_active(t):
            return 0.0
        return cv_net_at_m(duration_mth(t) + 1) * pols_lapse(t)
    if kind == COMMUTATION:                                          # noqa: F821
        return commute_value_pp() * pols_commute(t)
    raise ValueError("invalid kind")


def inflation_factor(t):
    """The expense inflation factor in month t: ``(1 + pi)^floor(t/12)`` **[std]**.

    On the **valuation clock**, stepping at each anniversary of the valuation date, so
    that maintenance is in valuation-date yen for every point alike: the one input
    :mod:`~.Annuity_JP_S` reads from issue that this model reads from the valuation date.
    A power past the largest float raises Python's ``OverflowError``, as modelx does,
    where a compiled power would give an infinity.
    """
    base = 1.0 + data.inflation_rate()                               # noqa: F821
    n = t // 12
    factor = base ** n
    if factor - factor != 0.0 and base - base == 0.0:
        raise float.__pow__(base, n)
    return factor


def claim_expenses(t):
    """ec x D(t): the claim expense of month t, uninflated, on the month's deaths."""
    return data.expense_claim() * pols_death(t)                      # noqa: F821


def expenses(t):
    """E0 and e_m(t): acquisition and maintenance expense in month t **[std]**.

    ``expense_acq`` per policy issued, in the issue month, on :func:`pols_new_biz`, where
    :mod:`~.Annuity_JP_S` charges it on the count at ``t = 0``; then the phase's
    maintenance level per policy in force per month, the deferral's before the switch and
    the payout's from it, inflating on the valuation clock.  0 outside cover.
    """
    if not is_active(t):
        return 0.0
    acq = data.expense_acq() * pols_new_biz(t)                       # noqa: F821
    maint = (data.expense_maint_defer()                              # noqa: F821
             if duration_mth(t) < annuitisation_t()
             else data.expense_maint_payout())                       # noqa: F821
    return acq + maint / 12.0 * inflation_factor(t) * pols_if(t)


def commissions(t):
    """Commission outgo in month t **[std]**: the initial commission per policy issued, in
    the issue month, on :func:`pols_new_biz`, and ``comm_renewal_rate`` of premium income
    from policy year 2 to the end of the 保険料払込期間, on the policy clock.  0 outside
    cover."""
    if not is_active(t):
        return 0.0
    init = data.comm_init_rate() * premium_pp() * pols_new_biz(t)    # noqa: F821
    renew = (data.comm_renewal_rate() * premiums(t)                  # noqa: F821
             if 12 <= duration_mth(t) < 12 * premium_term_y() else 0.0)
    return init + renew


def net_cf(t):
    """CF(t): the net cash flow of month t, **income positive**."""
    return (premiums(t) - claims(t, ALL) - expenses(t) - claim_expenses(t)  # noqa: F821
            - commissions(t) - policy_loans(t))


# --- checks ---

def check_pols_roll_fwd_resid(t):
    """The in-force roll-forward residual in month t; zero everywhere.

    ``pols_if(t) - pols_if_at(t+1, BEF_NB) - deaths - lapses - commutations -
    maturities``: the count carried into month ``t + 1``, before its new business, closes
    against the month's decrements.
    """
    return (pols_if(t) - pols_if_at(t + 1, BEF_NB) - pols_death(t)   # noqa: F821
            - pols_lapse(t) - pols_commute(t) - pols_maturity(t))


def check_pols_roll_fwd():
    """True when the in-force roll-forward closes in every projected month, within
    ``roll_fwd_tol`` times ``max(policy_count(), 1)``, since the residual rounds on the
    count."""
    tol = roll_fwd_tol * max(policy_count(), 1.0)                    # noqa: F821
    return all(abs(check_pols_roll_fwd_resid(t)) <= tol for t in range(0, proj_len()))


def check_lives_roll_fwd_resid(t):
    """The survival roll-forward residual in month t; zero everywhere, and 0 before
    issue, where no life is on the books and the survival opens at :func:`lives_if_init`
    in the issue month."""
    if duration_mth(t) < 0:
        return 0.0
    return lives_if(t) - lives_if(t + 1) - lives_if(t) * mort_rate_mth(t)


def check_lives_roll_fwd():
    """True when the survival rolls forward in every projected month, within
    ``roll_fwd_tol``: a per-life quantity, so :mod:`~.Annuity_JP_S`'s tolerance."""
    return all(abs(check_lives_roll_fwd_resid(t)) <= roll_fwd_tol               # noqa: F821
               for t in range(0, proj_len()))


def check_fund_resid(s):
    """The fund recursion residual across the policy year opening at anniversary s; zero
    inside the deferral, and 0 from the switch and before ``d_0``, a year the projection
    does not make."""
    if s >= annuitisation_y() or s < duration_init():
        return 0.0
    q = mort_rate_pricing(s)
    return (av_pp_at(s, AFT_INT) - q * db_pp(s + 1)                  # noqa: F821
            - (1.0 - q) * av_pp(s + 1))


def check_fund():
    """True when the fund rolls forward in every policy year from ``d_0``, the first the
    projection makes, within ``roll_fwd_tol`` times ``max(1, F)``.

    The frame first, :func:`proj_len`, which refuses a point it does not project and a
    tolerance that is not a finite number, as every other check does before it compares;
    then True on a point valued in payout, whose fund is struck and carried as the amount
    it bought.
    """
    proj_len()
    if duration_init() >= annuitisation_y():
        return True
    scale = max(1.0, annuity_fund_pp())
    return all(abs(check_fund_resid(s)) <= roll_fwd_tol * scale           # noqa: F821
               for s in range(duration_init(), proj_years()))


def check_cv_cap_resid(t):
    """``DB - CV`` at the elapsed policy month of month t, the sourced cap; 0 from the
    switch, and before issue."""
    u = duration_mth(t)
    if u < 0 or u >= annuitisation_t():
        return 0.0
    return db_at_m(u) - cv_at_m(u)


def check_cv_cap():
    """True when the 解約返戻金 is within the 死亡給付金 in every projected month."""
    return all(check_cv_cap_resid(t) >= -roll_fwd_tol * max(              # noqa: F821
        1.0, db_pp(annuitisation_y())) for t in range(0, proj_len()))


def check_annuity_total_resid(t):
    """The instalment residual in month t: ``annuity_pp(t) - B`` in each guaranteed
    instalment month, 0 elsewhere."""
    n = annuitisation_t()
    u = duration_mth(t)
    guaranteed = (payout_term_y() if not is_life_form() else guar_term_y())
    if u < n or u >= n + 12 * guaranteed or (u - n) % 12 != 0:
        return 0.0
    return annuity_pp(t) - annuity_amount_pp()


def check_annuity_total():
    """True when every guaranteed instalment is B and those still due from the valuation
    date total B times their number.

    :mod:`~.Annuity_JP_S` sums the guaranteed months from the switch; this sums those at
    or after the valuation date, ``max(n, duration_mth_init())`` on the policy clock.
    """
    n = annuitisation_t()
    guaranteed = (payout_term_y() if payout_form() == "certain" else guar_term_y())
    months = range(max(n, duration_mth_init()), n + 12 * guaranteed)
    total = sum(annuity_pp(u - duration_mth_init()) for u in months)
    due = sum(1 for u in months if (u - n) % 12 == 0)
    scale = max(1.0, annuity_amount_pp())
    return (all(abs(check_annuity_total_resid(t)) <= roll_fwd_tol * scale  # noqa: F821
                for t in range(0, proj_len()))
            and abs(total - due * annuity_amount_pp())
            <= roll_fwd_tol * scale)                                 # noqa: F821


def check_net_cf_resid(t):
    """The residual between :func:`net_cf` and the published components; zero
    everywhere."""
    return (net_cf(t) - premiums(t) + claims(t, ANNUITY) + claims(t, DEATH)  # noqa: F821
            + claims(t, LAPSE) + claims(t, COMMUTATION) + expenses(t)  # noqa: F821
            + claim_expenses(t) + commissions(t) + policy_loans(t))


def check_net_cf():
    """True when the cash flow statement re-adds to :func:`net_cf` in every month, within
    ``roll_fwd_tol`` times ``max(1, P)`` times ``max(policy_count(), 1)``."""
    scale = max(1.0, premium_pp()) * max(policy_count(), 1.0)
    return all(abs(check_net_cf_resid(t)) <= roll_fwd_tol * scale         # noqa: F821
               for t in range(0, proj_len()))


def mort_anchor_ages(table_name):
    """The anchor ages of the table ``table_name`` names by its key, for this life's sex,
    ascending, from the anchor table ``Data.omega_ages`` checks first: an engine cell,
    which no compiled cell calls, :func:`mort_rate_graduated` reading ``Data``'s anchor
    arrays."""
    data.omega_ages()                                                # noqa: F821
    rows = data.mort_anchor_table().loc[(table_name, sex())]         # noqa: F821
    return [int(a) for a in sorted(rows["age"])]


def makeham_coeff(table, k):
    """The Makeham law's coefficient ``k`` through the three anchors of ``table``, a code,
    read in age order, the anchor table checked first: ``Data.omega_ages`` holds the
    anchors where the fit, and the rate it gives at each age
    :func:`check_mort_graduation_resid` reads, are finite numbers.

    ``k`` 0 is A, 1 is B and 2 is c: :mod:`~.Annuity_JP_S` returns the three as a tuple,
    ``(A, B, c)``, and this reads it a coefficient at a time, each computed as
    :mod:`~.Annuity_JP_S` computes it, the forces with Python's ``math.log``, the call the
    registry admits here.  It is the payout table's law, the one table
    :func:`mort_rate_graduated` fits one through: the death-cover table, whose anchors
    ``Data`` holds to no law's domain, raises ``invalid table``, as a code that is no table
    does, and a ``k`` other than 0, 1 and 2 ``invalid coefficient``.
    """
    if table != ANNUITY_PAYOUT_2007:                                 # noqa: F821
        raise ValueError("invalid table")
    if not (k == 0 or k == 1 or k == 2):
        raise ValueError("invalid coefficient")
    row = 2 + sex_code()
    x0 = data.mort_anchor_age_array()[row, 0]                        # noqa: F821
    x1 = data.mort_anchor_age_array()[row, 1]                        # noqa: F821
    mu0 = -float(math.log(1.0 - data.mort_anchor_rate_array()[row, 0]))  # noqa: F821
    mu1 = -float(math.log(1.0 - data.mort_anchor_rate_array()[row, 1]))  # noqa: F821
    mu2 = -float(math.log(1.0 - data.mort_anchor_rate_array()[row, 2]))  # noqa: F821
    h = x1 - x0
    ch = (mu2 - mu1) / (mu1 - mu0)
    c = ch ** (1.0 / float(h))
    if k == 2:
        return c
    b = (mu1 - mu0) / (c ** float(x0) * (ch - 1.0))
    if k == 1:
        return b
    return mu0 - b * c ** float(x0)


def mort_rate_graduated(table, x):
    """The rate the [std] construction gives at age x: Makeham on the payout table,
    log-linear between the anchors on the death-cover table.

    A formula of its age, as :mod:`~.Annuity_JP_S`'s, read by the graduation check alone,
    with Python's ``math.exp`` and ``math.log`` and the builtin ``round``, the calls the
    registry admits here.  ``table`` is a code.  ``Data.omega_ages`` holds its inputs
    inside its domain: the payout table's law finite at every age below ω, and on the
    death-cover table an anchor on either side of each age it interpolates, at a rate
    above 0, whose log it takes.  The death-cover anchors are read by a loop over their
    places in age order: the anchor at the age gives the table's rate, and the nearest on
    either side bound the interpolation; where there is none on one side, which no age a
    cover reads below ω leaves, it refuses by name, where :mod:`~.Annuity_JP_S`'s ``max``
    or ``min`` raised on an empty sequence.  A power of ``c`` past the largest float
    raises Python's ``OverflowError``, as modelx does, where a compiled power would give
    an infinity, and a code that is no table raises ``invalid table``.
    """
    if table == ANNUITY_PAYOUT_2007:                                 # noqa: F821
        a = makeham_coeff(table, 0)
        b = makeham_coeff(table, 1)
        c = makeham_coeff(table, 2)
        cx = c ** x
        if cx - cx != 0.0 and c - c == 0.0:
            raise float.__pow__(c, x)
        return 1.0 - float(math.exp(-(a + b * cx)))                  # noqa: F821
    if table != DEATH_COVER_2018:                                    # noqa: F821
        raise ValueError("invalid table")
    row = 2 * table + sex_code()
    lo = 0
    hi = 0
    below = False
    above = False
    j = 0
    while j < data.mort_anchor_count()[row]:                         # noqa: F821
        anchor = data.mort_anchor_age_array()[row, j]                # noqa: F821
        if anchor == x:
            return mort_rate_at_age(table, x)
        if anchor < x:
            lo = anchor
            below = True
        elif not above:
            hi = anchor
            above = True
        j = j + 1
    if not (below and above):
        raise ValueError(
            f"point_id {point_id()}: mort_anchor_table.csv has no death_cover_2018 anchor "
            f"{'below' if not below else 'above'} attained age {x} for sex "
            f"{'M' if sex_code() == 0 else 'F'}, which the interpolation reads")
    q_lo = float(math.log(mort_rate_at_age(table, lo)))              # noqa: F821
    q_hi = float(math.log(mort_rate_at_age(table, hi)))              # noqa: F821
    log_q = q_lo + (x - lo) / (hi - lo) * (q_hi - q_lo)
    rate = float(math.exp(log_q))                                    # noqa: F821
    return round(rate, 5)


def check_mort_graduation_resid(t):
    """The shipped rate less the graduated one at month t's table and age; 0 at or past
    the terminal age and outside cover."""
    if not is_active(t):
        return 0.0
    tbl = mort_table_name(t)
    x = age(t)
    if x >= omega_age(tbl):
        return 0.0
    return mort_rate_at_age(tbl, x) - mort_rate_graduated(tbl, x)


def check_mort_graduation():
    """True when the shipped rates are the graduation's in every projected month."""
    return all(abs(check_mort_graduation_resid(t)) <= 1e-15
               for t in range(0, proj_len()))


# --- result tables ---

def result_cf():
    """Result table of cash flows, indexed by the month from the valuation date, t.

    One row per projected month over ``range(proj_len())``: row ``t`` is what happens
    **during** month ``t`` from the valuation date, the same month for every point.  The
    columns are :mod:`~.Annuity_JP_S`'s.
    """
    ts = list(range(0, proj_len()))
    return pd.DataFrame(                                             # noqa: F821
        {
            "pols_if": [pols_if(t) for t in ts],
            "premiums": [premiums(t) for t in ts],
            "claims_annuity": [claims(t, ANNUITY) for t in ts],      # noqa: F821
            "claims_death": [claims(t, DEATH) for t in ts],          # noqa: F821
            "claims_lapse": [claims(t, LAPSE) for t in ts],          # noqa: F821
            "claims_commutation": [claims(t, COMMUTATION) for t in ts],  # noqa: F821
            "expenses": [expenses(t) for t in ts],
            "claim_expenses": [claim_expenses(t) for t in ts],
            "commissions": [commissions(t) for t in ts],
            "policy_loans": [policy_loans(t) for t in ts],
            "net_cf": [net_cf(t) for t in ts],
        },
        index=pd.Index(ts, name="t"),                                # noqa: F821
    )


def result_pols():
    """Policy counts, rates and values on the same frame as :func:`result_cf`.

    :mod:`~.Annuity_JP_S`'s columns with ``pols_new_biz``, the month's new business within
    ``pols_if``, second.  The four rates are read in cover alone, and the three values at
    the month's elapsed policy month, ``duration_mth(t)``, from issue: each is 0 on a row
    before issue.
    """
    ts = list(range(0, proj_len()))
    return pd.DataFrame(                                             # noqa: F821
        {
            "pols_if": [pols_if(t) for t in ts],
            "pols_new_biz": [pols_new_biz(t) for t in ts],
            "lives_if": [lives_if(t) for t in ts],
            "pols_death": [pols_death(t) for t in ts],
            "pols_lapse": [pols_lapse(t) for t in ts],
            "pols_commute": [pols_commute(t) for t in ts],
            "pols_maturity": [pols_maturity(t) for t in ts],
            "mort_rate": [mort_rate(t) if is_active(t) else 0.0 for t in ts],
            "mort_rate_mth": [mort_rate_mth(t) if is_active(t) else 0.0 for t in ts],
            "lapse_rate": [lapse_rate(t) if is_active(t) else 0.0 for t in ts],
            "lapse_rate_mth": [lapse_rate_mth(t) if is_active(t) else 0.0 for t in ts],
            "av_at_m": [av_at_m(duration_mth(t)) if is_active(t) else 0.0 for t in ts],
            "db_at_m": [db_at_m(duration_mth(t)) if is_active(t) else 0.0 for t in ts],
            "cv_at_m": [cv_at_m(duration_mth(t)) if is_active(t) else 0.0 for t in ts],
        },
        index=pd.Index(ts, name="t"),                                # noqa: F821
    )


def lapse_rate_mean(weighting="count"):
    """The mean annual lapse rate over the deferral's anniversaries from the valuation
    date, the first at or after it to ``n_y - 1``, weighted by the count in force at each
    (``"count"``) or by the fund there (``"fund"``).

    :mod:`~.Annuity_JP_S` averages over every anniversary from issue; on a point issued at
    the valuation date the two are one.  An engine cell, of a text parameter, which no
    compiled cell calls.
    """
    first = -(-max(duration_mth_init(), 0) // 12)
    ys = range(first, annuitisation_y())
    if weighting == "count":
        w = [pols_if(12 * y - duration_mth_init()) for y in ys]
    elif weighting == "fund":
        w = [av_pp(y) for y in ys]
    else:
        raise ValueError("invalid weighting")
    num = sum(wt * lapse_rate(12 * y - duration_mth_init()) for wt, y in zip(w, ys))
    den = sum(w)
    return num / den if den else 0.0


# ---------------------------------------------------------------------------
# References

data = ("Interface", ("..", "Data"), "auto")

idx = 0

BEF_NB = 0

BEF_DECR = 1

BEF_LAPSE = 2

AFT_DECR = 3

BEF_PREM = 4

AFT_PREM = 5

AFT_INT = 6

ANNUITY = 0

DEATH = 1

LAPSE = 2

COMMUTATION = 3

ALL = 4

DEATH_COVER_2018 = 0

ANNUITY_PAYOUT_2007 = 1

issue_age_min = 20

issue_age_max = 55

annuity_start_age_min = 50

omega_age_max = 126

roll_fwd_tol = 1e-10

math = ("Module", "math")

pd = ("Module", "pandas")
