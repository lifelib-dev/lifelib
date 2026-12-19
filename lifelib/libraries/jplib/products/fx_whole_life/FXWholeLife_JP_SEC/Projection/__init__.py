# modelx: pseudo-python
# This file is part of a modelx model.
# It can be imported as a Python module, but functions defined herein
# are model formulas and may not be executable as standard Python.

"""The by-policy projection of the :mod:`~.FXWholeLife_JP_SEC` model.

The Space is parameterized by ``idx``, the position of a model point in the table and in
every :mod:`~.FXWholeLife_JP_SEC.Data` vector, as ``basiclife.BasicTerm_SC`` is:
``Projection[8]`` is an ItemSpace projecting the table's ninth row, model point 9,
:mod:`~.FXWholeLife_JP_S`'s anchor cell restated in force 125 months, and
:func:`point_id` is its label::

    >>> Projection[8].result_cf()          # one row per month from the valuation date
    >>> Projection[8].result_pols()        # the counts behind it
    >>> Projection[8].point_id()           # 9, the row's point_id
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

This is :mod:`~.FXWholeLife_JP_S` taught to run in force at a valuation date, as lifelib's
``basiclife.BasicTerm_SE`` extends ``basiclife.BasicTerm_S`` (JPLIB-SEC-PLAN.md §6.5), and
then made to compile, as ``basiclife.BasicTerm_SC`` is made from ``basiclife.BasicTerm_S``.
A formula of :mod:`~.FXWholeLife_JP_S` is rewritten where it depends on where the
projection starts, where it must answer for a month outside cover, where it read a policy
month as ``t``, where it read the FX path by policy year, or where it read back to issue a
balance the policy carries; every other formula is :mod:`~.FXWholeLife_JP_S`'s own, the
caps on the mortality and the lapse rate, each with its bound second, among them.
``products/fx_whole_life/model-sec.md`` lists the rewritten cells with the reason for
each. Making it compile changed how each cell reads its inputs and spells its codes, and
no number: every model point attribute a projection cell uses is read as a number from a
``Data`` vector, every table as an array indexed by integers, the FX paths by path and
month among them, every timing and kind is an int code (*Codes*, below), every text column
is decoded into the number a formula branches on, and the one sum Python's ``sum`` took is
written out as the loop ``sum`` runs, :func:`pols_exit_total`.

.. rubric:: Two clocks

``t`` counts months from the **valuation date**, 0-based, the clock
``basiclife.BasicTerm_SE`` runs on: ``t = 0`` is the valuation month for every model
point, however old the policy, month ``t`` runs from time ``t`` to time ``t + 1``, and the
frame is ``t = 0 .. proj_len() - 1``, where :func:`proj_len` counts the months from the
valuation date to the end of cover at the terminal age. Row ``t`` is the same month for
every point, so the frames of a block line up and sum row by row.

``duration_mth(t)`` counts **policy months**, the months the policy has been in force at
time ``t``: ``duration_mth(t) = duration_mth_init() + t``, where
:func:`duration_mth_init` is read from the model point — positive for a policy in force at
the valuation date, 0 for one issued at it, ``-k`` for one issued ``k`` months later, at
most ten years later. Everything contractual reads it: the 1-based label
``policy_year(t) = duration_mth(t) // 12 + 1``, which keys the lapse table, the attained
age, the two 契約初期費用 rates, the premium term, the 自動振替貸付's window, the ten- and
twenty-year 特別積立金, the 解約控除 scale, the 積立利率適用期間 the 市場価格調整 counts in,
the 低解約返戻金 ramp, the target rider's one-year dead zone, and the commission windows.
:func:`end_mth` is :mod:`~.FXWholeLife_JP_S`'s frame from issue on that clock,
``12 (omega - x + 1)``, whose last month opens the terminal age, where every policy dies.

:func:`av_pp`, :func:`av0_pp`, :func:`cv_pp` and :func:`pols_if` keep
:mod:`~.FXWholeLife_JP_S`'s **time-point** reading: ``AV(t)`` is the fund at time ``t``,
the start of month ``t``, so the value at ``t = proj_len()``, the end of cover, is the
closing value of the frame's last month, which :func:`result_cf` publishes.

Two inputs read the valuation clock instead. Expense inflation,
``inflation_factor(t) = (1 + pi) ** (t // 12)``, steps on each anniversary of the
valuation date, so that the maintenance expense is in valuation-date terms for every point
alike. And the FX path: where :mod:`~.FXWholeLife_JP_S` reads ``fx_path_table.csv`` by
policy year, this model reads a path of ``fx_path_sec.csv`` by valuation month, each point
naming its own copy, ``fx_path_id``: the twins read :mod:`~.FXWholeLife_JP_S`'s path,
policy year ``y`` at month ``12 (y - 1)``; a point restated at month ``d`` a copy re-based
by ``d``; one issued ``k`` months on a copy re-based by ``-k`` (D7, D8). Acquisition
expense and the initial commission are charged per policy issued, in the issue month, and
not inflated, as in ``basiclife.BasicTerm_SE``.

On a point issued at ``t = 0`` the two clocks coincide and this model computes what
:mod:`~.FXWholeLife_JP_S` computes: every cell the two share agrees at every argument
:mod:`~.FXWholeLife_JP_S` evaluates in its sweep, but ``pols_if_init``, now the paying
count already in force at the valuation date, ``model_point``, a row of another table, and
:func:`result_pols`, which gains the month's new business beside the count.
``tests/test_model_conventions_jp.py`` asserts it cell by cell.

.. rubric:: Counts

Two strands carry the count, as in :mod:`~.FXWholeLife_JP_S`: the **paying** strand,
:func:`pols_payer`, and the **自動振替貸付** strand, :func:`pols_if_apl`, the policies whose
premiums the APL advances, as uklib's ``WOL_UK_SEC`` counts its paid-up policies beside
its count. ``pols_if(t)`` is the count that weights row ``t``, their sum: the count
carried in from ``t - 1`` (``BEF_NB``), plus the month's new business,
:func:`pols_new_biz`, which enters the paying strand, before the month's decrements. A
point in force at the valuation date opens its paying strand with :func:`pols_if_init`,
its ``policy_count``, and its APL strand with :func:`pols_if_apl_init`; one issued at or
after the valuation date opens with none, and takes its ``policy_count`` into the paying
strand as new business in its issue month. Each strand is based at :func:`t_entry`, the
first month on the books, and runs **one cell a month**. Nothing is counted before issue:
there every count, and so every cash flow, is zero. :mod:`~.FXWholeLife_JP_S`'s three
timings are kept, ``BEF_DECR``, ``BEF_LAPSE`` and ``AFT_DECR``, and ``BEF_NB`` is the one
running in force adds. The count carried into ``t = proj_len()``, the month after
the frame, is 0, as :mod:`~.FXWholeLife_JP_S`'s ``pols_if(proj_len())`` is: every policy
has died by the end of the terminal age, surrendered or left on the target.

.. rubric:: The opening state

A point in force carries, beside its paying count, what :mod:`~.FXWholeLife_JP_S` carries
into the month a point is valued at, measured at the valuation instant, the start of month
0, before any month-0 event:

* the **自動振替貸付 cohort**, :func:`pols_if_apl_init`, and its **average advance**,
  :func:`loan_pp_init`, count-free, so that :func:`loan_total` opens at their product;
* the **積立金**, :func:`av_pp_init`, before the month's premium and before any 特別積立金
  due at the valuation date: a point valued on its tenth or twentieth anniversary carries
  the fund before the top-up, which is month 0's first event, made at today's rate on the
  fund and its benchmark (the owner's D6 decision);
* its **予定利率 benchmark**, :func:`av0_pp_init`, the shadow fund the 増加死亡保険金額 and the
  特別積立金 are measured against: history, since :mod:`~.FXWholeLife_JP_S` rebuilds it from
  today's charge and cost-of-insurance tables, which priced no month before the valuation
  date;
* the **増加死亡保険金額 of the month before**, :func:`idb_pp_init`, the running maximum the
  ratchet holds, on a LEVEL point with the ratchet;
* and the **yen paid at issue**, :func:`premium_jpy0_init`, the base of the 目標額 and of
  the dynamic surrender on the SINGLE shape: history, at the TTM of the issue date, which no
  Reference of today's gives.

Each is read from the model point, never recomputed from a Reference, which is an
assumption from the valuation date on. ``credit_rate``, ``guar_floor`` and ``mva_delta``
keep :mod:`~.FXWholeLife_JP_S`'s names, the declared rate in force, the floor fixed at issue
and the rate move since the rate was set, as at the valuation date. What the contract
fixed at issue and the clock gives is derived, and carries no column: the 契約初期費用 rate
in force, the 解約控除, the 市場価格調整's place in its period, the 低解約返戻金 step, the
dead zone, the commission windows, the top-up dates and the prospective benchmark
:func:`av0_pro_pp`. A point in force has not converted, and :func:`proj_len` refuses one
whose yen surrender value meets the 目標額 at the valuation instant past the dead zone,
since :mod:`~.FXWholeLife_JP_S` converts it in the month before.

.. rubric:: Input data

Inputs are **external files**: plain CSVs living in the model folder's parent directory,
``products/fx_whole_life/``, read at run time rather than stored inside the model. The
model folder therefore holds nothing but formulas — no ``_data/``, no IOSpec, no embedded
values — so a diff of the model shows logic changes only, and an input can be edited or
swapped without rewriting the model. This follows ``annuallife.TradLife_A``; contrast
``basiclife.BasicTerm_S``, which keeps its inputs *inside* the model through modelx's
IOSpec machinery.

The consequence worth knowing: **the model is not portable on its own.** Copying the
``FXWholeLife_JP_SEC`` folder without its parent's CSVs produces a model that reads and
then fails on first evaluation.

Each table has a filename Reference and a reader Cells, both on
:mod:`~.FXWholeLife_JP_SEC.Data`, reached here through the ``data`` Reference:

======================  ==============================  ==========================
Reference               Cells                           File
======================  ==============================  ==========================
model_point_file        data.model_point_table()        model_point_table_sec.csv
mort_table_file         data.mort_table()               mort_table.csv
lapse_table_file        data.lapse_table()              lapse_table.csv
charge_table_file       data.charge_table()             charge_table.csv
fx_path_file            data.fx_path_table()            fx_path_sec.csv
======================  ==============================  ==========================

No cell here but :func:`model_point`, a reporting cell, and the label accessors that read
through it, reads the readers' DataFrames, nor any but the engine cell
:func:`charge_param` and the refusal of :func:`proj_len` that names a point's path by its
``fx_path_id``, text no vector holds. Every other reads :mod:`~.FXWholeLife_JP_SEC.Data`'s
vectors and arrays, one element at a time: a model point's attribute at its position,
``data.issue_age()[idx]``, decoded already into the number the formula needs; the mortality
table at the sex's row and the attained age less the table's first,
``data.mort_table_array()[sex_code(), a - data.mort_age_first()]``, and each sex's terminal
age at its row; the lapse table at the shape's row and the policy year; each charge item at
the shape's row, ``data.maint_rate()[shape_code()]``; the 低解約返戻金 ramp at the shape's row
and the completed years; and the FX path at the path's row and the month,
``data.fx_path_array()[fx_path_code(), m]``. ``Data``'s docstring lists them.

.. rubric:: Codes

What :mod:`~.FXWholeLife_JP_S` spells as text, a timing or a kind, is here an int Reference
named as the text it replaces, so that every cell takes and returns C numbers. A call site
reads as it did, less the quotes: ``pols_if_at(t, BEF_DECR)``, ``av_pp_at(t, AFT_PREM)``,
``claims(t, DEATH)``.

=================  =====  =======================================================
Reference          Value  Meaning
=================  =====  =======================================================
BEF_NB             0      :func:`pols_if_at`: the count carried in from month t - 1
BEF_DECR           1      :func:`pols_if_at`: that count plus month t's new business
BEF_LAPSE          2      :func:`pols_if_at`: after the month's deaths, before its
                          surrenders
AFT_DECR           3      :func:`pols_if_at`: the end of the month, after its
                          decrements
BEF_PREM           4      :func:`av_pp_at`: the fund at the start of month t, before
                          its premium
AFT_PREM           5      :func:`av_pp_at`: after the premium and the 契約初期費用
AFT_CHARGE_MAINT   6      :func:`av_pp_at`: after the 維持費 as well
AFT_CHARGE         7      :func:`av_pp_at`: after the three charges
AFT_INT            8      :func:`av_pp_at`: the end of the month, after its interest
                          and any 特別積立金
DEATH              0      :func:`claims`: the death and 高度障害 benefit
LAPSE              1      :func:`claims`: the surrender value, and the target's exits
                          where they surrender
ALL                2      :func:`claims`: the two kinds' total
=================  =====  =======================================================

A code a cell takes indexes that cell's cache, a C array of nine codes a month for
:func:`pols_if_at` and :func:`av_pp_at`, whose timings are one family, and as wide for
:func:`claims`, whose three kinds share the width, so codes are numbered densely from 0.
The count's timings are numbered in the order of their instants within the month,
``BEF_NB`` before ``BEF_DECR``, as in every SEC model, then :mod:`~.FXWholeLife_JP_S`'s
two others in its processing order, and the fund's five after them, in theirs; kinds in
:func:`result_cf`'s order, the order :mod:`~.FXWholeLife_JP_S` adds them in its total, and
then ``ALL``, which is :mod:`~.FXWholeLife_JP_S`'s ``kind=None``. A code a cell does not
take raises, ``invalid timing`` or ``invalid kind``: the fund's timings in the count, the
count's in the fund, and the kinds 3 to 8, inside the width, among them. They are
References, not cells, so the symbol map below does not list them.

.. rubric:: Reporting cells

:func:`model_point`, the label accessors :func:`shape`, :func:`sex`, :func:`currency`,
:func:`idb_basis` and :func:`target_action`, and the reports :func:`result_cf`,
:func:`result_pols` and :func:`result_av` return Python values, a table row, text and
DataFrames, for a reader and for the comparison with :mod:`~.FXWholeLife_JP_S`, which has
every one of them but :func:`result_pols`'s new column. No cell but these calls a label
accessor or a report: every other reads the number ``Data`` decoded from the same column
instead, the shape's row and the sex's, the uplift basis's flag and the target action's
two. So they stay Python when the model compiles, and every other cell returns a C
``bint``, ``long long`` or ``double``. Each label validates its column, as
:mod:`~.FXWholeLife_JP_S`'s do, on a column ``Data`` holds to its codes, so each returns
text on every table ``Data`` accepts and compiles to ``str``. The five checks,
:func:`check_pols_roll_fwd`, :func:`check_av_roll_fwd`, :func:`check_cv_ledger`,
:func:`check_net_cf` and :func:`check_fx_ledger`, are reporting cells too, which no cell
calls, and each compiles to a ``bint``, a verdict over residual cells that compile.

One cell of a text parameter compiles with a C signature and a dict cache, its body
Python, the engine cell :func:`charge_param`: :mod:`~.FXWholeLife_JP_S`'s own, kept for a
reader who reads the charge table by item's name and for the comparison with
:mod:`~.FXWholeLife_JP_S`, whose tests call it. No projection cell calls it, and a cell
keyed by text compiles with a Python dict for a cache, so the registry admits it by name.
Each cell that read an item reads its ``Data`` vector instead, at :func:`shape_code`.

.. rubric:: Naming

Cells names follow lifelib's ``basiclife.BasicTerm_S`` and ``savings.CashValue_SE``
wherever those models have an analogue — ``pols_*`` for policy counts, plural nouns for
cash flows, ``*_rate`` for annual rates with ``*_rate_mth`` for their monthly
equivalents, ``*_pp`` for per-policy amounts, ``claims(t, kind)`` with a ``kind`` code,
``av_pp_at(t, timing)`` and ``pols_if_at(t, timing)`` for the within-month reads. What
compiling adds is named as ``basiclife.BasicTerm_SC`` names it: ``idx``, ``point_id`` and
the ``Data`` vectors under their columns' names; a decoded text column is the number it
selects, ``shape_code`` the shape's row of the lapse table and the charge vectors,
``sex_code`` the sex's row of the mortality table and ``fx_path_code`` the path's row of
the path array, or the flag it sets, ``is_single``, ``is_prospective``, ``is_convert`` and
``is_surrender``; and :func:`pols_exit_total` is the total :func:`check_pols_roll_fwd`
took with ``sum``. The technical notes use compact actuarial symbols instead. The mapping
is:

=========================  ==============================  ==========================
Notes symbol               Cells                           Meaning
=========================  ==============================  ==========================
(model point row)          model_point()                   The selected model point
(none)                     point_id()                      The model point's label
(shape)                    shape()                         LEVEL or SINGLE
(shape decoded)            shape_code()                    The shape's row of the tables
(shape decoded)            is_single()                     Whether the shape is SINGLE
t                          (the index of result_cf)        Month from valuation, 0-based
dur(t)                     duration_mth(t)                 Policy months at time t
dur(0)                     duration_mth_init()             Policy months at t = 0
(entry)                    t_entry()                       First month on the books
(cover)                    is_active(t)                    Month t inside cover
12(omega - x + 1)          end_mth()                       Frame from issue
x                          issue_age()                     契約年齢, 満年齢 at 契約日
x + floor(dur/12)          age(t)                          Attained age in month t
(policy year, 1-based)     policy_year(t)                  floor(dur/12) + 1, a label
(none)                     sex()                           M or F
(sex decoded)              sex_code()                      The sex's row of the table
omega                      omega_age()                     Terminal age of the table
T                          proj_len()                      Months from t = 0 to cover end
n                          prem_months_eff()               保険料払込期間 in months
SA                         sum_assured()                   基本保険金額
P                          prem_due_pp(t)                  Premium due at the start of t
(single premium)           single_premium()                一時払保険料
i0                         guar_floor()                    最低保証積立利率 / 予定利率
ic                         credit_rate()                   Declared 積立利率
j                          credit_rate_mth()               (1 + ic)^(1/12) - 1
(none)                     guar_floor_mth()                (1 + i0)^(1/12) - 1
q(t)                       mort_rate(t)                    Annual decrement, incl. 高度障害
q_m(t)                     mort_rate_mth(t)                Monthly decrement
(charge basis)             coi_rate(t)                     Unadjusted table rate
(charge basis)             coi_rate_mth(t)                 Monthly charge rate
w(t)                       lapse_rate(t)                   Annual surrender rate
w_m(t)                     lapse_rate_mth(t)               Monthly surrender rate
(dynamic module)           lapse_dyn_factor(t)             FX-driven surrender multiplier
(count)                    policy_count()                  Paying policies of the point
l_p(0)                     pols_if_init()                  Paying, in force at t = 0
(new business)             pols_new_biz(t)                 Policies issued in month t
l(t)                       pols_if(t)                      In force at the start of t
l(t)(1-q), l(t+1)          pols_if_at(t, timing)           BEF_NB / BEF_DECR / AFT_DECR
l_p(t)                     pols_payer(t)                   In force and paying premium
l_a(0)                     pols_if_apl_init()              APL cohort at t = 0
l_a(t)                     pols_if_apl(t)                  Carried by the 自動振替貸付
L(0)                       loan_pp_init()                  APL advance per policy, t = 0
(APL balance)              loan_pp(t)                      Average advance per APL policy
D(t)                       pols_death(t)                   Expected death / 高度障害 claims
S(t)                       pols_lapse(t)                   Expected surrenders
(target hit)               pols_target(t)                  Policies reaching the 目標値
sum D + S + target         pols_exit_total()               Every exit of the frame
phi(t)                     prem_charge_rate(t)             契約初期費用 rate on the premium
mu                         maint_rate()                    維持費率 p.a. of the 積立金
C_init(t)                  charge_init(t)                  契約初期費用 taken in month t
C_maint(t)                 charge_maint(t)                 維持費 taken in month t
C_coi(t)                   charge_coi(t)                   保障部分 charge on the 危険保険金額
P - C_init                 prem_to_av_pp(t)                Premium credited to the 積立金
AV(0) before 特別積立金     av_pp_init()                    積立金 entering t = 0
AV(t)                      av_pp(t)                        積立金 at the start of month t
AVg(t) and after           av_pp_at(t, timing)             AFT_PREM / AFT_CHARGE / AFT_INT
AV0(0)                     av0_pp_init()                   予定利率 benchmark at t = 0
AV0(t)                     av0_pp(t)                       The same fund at i0
(prospective AV0)          av0_pro_pp(t)                   The 予定利率 prospective fund
(basis decoded)            is_prospective()                Whether AV0 is prospective
特別積立金                   special_reserve_pp(t)           Ten- and twenty-year top-up
IDB(-1)                    idb_pp_init()                   Uplift of the month before t = 0
IDB(t)                     idb_pp(t)                       増加死亡保険金額
DB(t)                      benefit_pp(t)                   Death benefit per policy
sc(t)                      surr_charge_rate(t)             解約控除率
rem(t)                     mva_rem(t)                      Years left in 積立利率適用期間
Delta(t)                   mva_delta(t)                    Rate move since the rate was set
mva(t)                     mva_rate(t)                     市場価格調整率, can be negative
kl(t)                      low_cv_rate(t)                  低解約返戻金割合
CV(t)                      cv_pp(t)                        解約返戻金
e(t)                       fx_rate(t)                      Reference TTM, yen per US$1
(path decoded)             fx_path_code()                  The path's row of the array
s                          fx_spread()                     為替手数料 spread, each way
P_jpy0                     premium_jpy0_init()             Yen paid at issue, in force
P_jpy0                     premium_jpy0()                  Yen paid at issue
g                          target_g()                      目標値, a multiple of yen paid
(target test)              target_hit(t)                   Yen-converted CV has reached it
(target test)              target_month()                  The month it is first reached
(action decoded)           is_convert(), is_surrender()    What a target hit does
P l_p(t)                   premiums(t)                     Premium income
DB D, CV S                 claims(t, kind)                 DEATH and LAPSE outgo
(conversion)               conversions(t)                  Value leaving on a target hit
ec D(t)                    claim_expenses(t)               Claim expense, its own column
E0, e_m(t)                 expenses(t)                     Acquisition + maintenance
c0, c_r                    commissions(t)                  Commission outgo
CF(t)                      net_cf(t)                       Net cash flow, income positive
CF_JPY(t)                  net_cf_jpy(t)                   The three-rate yen translation
s (premiums + benefits)    fx_spread_jpy(t)                Spread income, published apart
=========================  ==============================  ==========================

.. rubric:: The policy currency is the model currency

Every state variable, every assumption and every cash-flow column above is in **US
dollars**. Yen enters only through :func:`fx_rate` and :func:`fx_spread`, and the
exchange rate is a model point column or a path the model point names, never a literal in
a formula.

The yen ledger is **three translations, not one**. Premiums cross at ``e + s`` under the
円入金特約, benefits at ``e - s`` under the 円支払特約, and expenses and commission at the
plain ``e``, because they are the insurer's own costs and never cross the policyholder
boundary. So ``net_cf_jpy(t) != net_cf(t) x fx_rate(t)`` identically, and the difference
is the insurer's spread income, which :func:`fx_spread_jpy` publishes as its own column;
:func:`check_fx_ledger` asserts the identity
``net_cf_jpy = net_cf x fx_rate + fx_spread_jpy`` in every month.

.. rubric:: The account-value charges are not cash flows

:func:`charge_init`, :func:`charge_maint` and :func:`charge_coi` are internal transfers
from the 積立金 to the insurer. They move :func:`av_pp` and appear **nowhere** in
:func:`net_cf`; :func:`check_net_cf` rebuilds :func:`net_cf` from the published columns
alone and would catch one booked as revenue. The order inside the month is
:mod:`~.FXWholeLife_JP_S`'s: premium in, then :func:`charge_init`, then
:func:`charge_maint`, then :func:`charge_coi` on the net amount at risk measured *after*
the maintenance charge, then interest at ``(1 + ic)^(1/12)``. :func:`av_pp` forms that
month inline from the month before, in those operations and that order, so the same
floats, and the account-value chain runs one cell a month, where
:mod:`~.FXWholeLife_JP_S`'s ran five, as ``MYGA_US_SEC.av_pp`` does.

.. rubric:: The contract's bounds

:mod:`~.FXWholeLife_JP_S` enforces only its codes and elections, where a formula reads
them. :func:`proj_len` holds a point to the rest, through lower-case References: an issue
age from ``issue_age_min_level``, 6, to ``issue_age_max_level``, 80, on the LEVEL shape,
and from ``issue_age_min_single``, 0, to ``issue_age_max_single``, 90, on the SINGLE
shape [S1] [S4]; a terminal age of the point's sex no later than ``omega_age_max``, 113,
the female terminal age of the shipped table, so that no frame runs past it, at most
1,368 months from an issue age of 0, the contract's longest cover; a 積立利率適用期間 from
``rate_period_y_min`` to ``rate_period_y_max``, 15 years, the one period whose 市場価格調整
table is published [S3]; and an APL interest rate up to ``apl_int_rate_max``, the 年8%
the 約款 caps it at. ``issue_age_min_single`` and ``omega_age_max``, with
``Data.future_horizon_mth``, are the contract the compiled model's caches are sized from
(``spec_sec.py``).

Each bound but ``apl_int_rate_max``, a rate, is an int, which the compiled model holds as
a C ``long long``: a float set on one is cut as it is set, 14.5 to 14, and a NaN or an
infinity cannot be set at all, which would change which points are refused, never a
number of a point both engines accept, since no formula but :func:`proj_len`'s refusals
reads a bound. So each is set as a whole number, and modelx refuses one that is not, by
name, printing ``float()`` of it, on every point, as ``Data`` refuses the horizon
(JPLIB-SEC-PLAN.md §4, *Decided at the review of M12*); each other refusal prints a bound
as the int the compiled model holds. The References the projection computes with,
``target_dead_zone_mths``, ``comm_renewal_start`` and ``comm_trail_years``, are floats,
refused when not whole, as a non-whole value would move the dead zone or a commission
window without a word, and held as set in both engines. The model has no switch
Reference: each election is a model point column, which ``Data`` decodes.

.. rubric:: Sign convention

The notes' ``CF(t)`` is already **income positive** — premiums less claims, surrender
benefits, expenses and commission — which is the library-wide sign of :func:`net_cf`, so
there is no outgo-positive ``liability_cf`` companion to publish: one stream, one sign,
one name.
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
    :mod:`~.FXWholeLife_JP_S`'s columns, checked as :mod:`~.FXWholeLife_JP_SEC.Data` reads
    it, for a reader who wants every column at once: a reporting cell (the Space
    docstring), which no projection cell reads.  Each attribute a formula reads has an
    accessor below, which reads its own ``Data`` vector instead.
    """
    return data.model_point_table().iloc[idx]                        # noqa: F821


def point_id():
    """The label of the selected model point, its ``point_id``, from ``Data.point_id``.

    ``Projection`` is indexed by position, ``idx``, as ``basiclife.BasicTerm_SC`` is; the
    label is what a reader finds in the table, so every refusal names it.
    """
    return int(data.point_id()[idx])                                 # noqa: F821


def shape():
    """The contract shape: ``LEVEL`` (平準払 積立利率変動型) or ``SINGLE`` (一時払 積立利率更改型).

    The two shapes share the whole account-value recursion and differ in the premium
    stream, the rate-reset cycle, the presence of the 市場価格調整 and the relation of the
    death benefit to the fund.  ``Data`` refuses any other code, as
    :mod:`~.FXWholeLife_JP_S` refuses it here.  A reporting cell (the Space docstring),
    :mod:`~.FXWholeLife_JP_S`'s, which returns the column as read: no projection cell
    reads it, and each reads ``Data``'s decode of the same column instead,
    :func:`shape_code`.
    """
    v = model_point()["shape"]
    if v not in ("LEVEL", "SINGLE"):
        raise ValueError("invalid shape: " + str(v))
    return v


def shape_code():
    """The row of the lapse table and of the charge vectors the shape selects, from
    ``Data.shape_code``: 0 for LEVEL, 1 for SINGLE.

    ``Data`` decodes the ``shape`` column into the row ``Data.lapse_table_array`` and each
    charge vector number the shapes by, and refuses a shape other than the two.
    """
    return int(data.shape_code()[idx])                               # noqa: F821


def is_single():
    """Whether the point is on the SINGLE shape, :mod:`~.FXWholeLife_JP_S`'s
    ``shape() == "SINGLE"``: :func:`shape_code` 1."""
    return shape_code() == 1


def sex():
    """The sex (M / F) of the insured; the two are rated separately [S2].

    A reporting cell, :mod:`~.FXWholeLife_JP_S`'s, which returns the column as read: each
    projection cell reads ``Data``'s decode instead, :func:`sex_code`.
    """
    v = model_point()["sex"]
    if v not in ("M", "F"):
        raise ValueError("invalid sex: " + str(v))
    return v


def sex_code():
    """The row of the mortality table the sex selects, from ``Data.sex_code``: 0 for M, 1
    for F.

    ``Data`` decodes the ``sex`` column into the row ``Data.mort_table_array`` and
    ``Data.mort_age_omega`` number the sexes by, and refuses a sex other than the two.
    """
    return int(data.sex_code()[idx])                                 # noqa: F821


def issue_age():
    """x: the 契約年齢 at 契約日, 満年齢 with the fractional year discarded.

    The age increments on the 年単位の契約応当日, so the attained age in month ``t`` is
    ``x + floor(duration_mth(t) / 12)`` exactly.  ``Data`` refuses an issue age that is not
    a whole number, which :mod:`~.FXWholeLife_JP_S` truncates.  From ``Data.issue_age``.
    """
    return int(data.issue_age()[idx])                                # noqa: F821


def currency():
    """The operating currency; USD on every point.

    ``Data`` refuses any other, where :mod:`~.FXWholeLife_JP_S`'s refusal here has no
    caller, so that its AUD point projects as a USD one.  A reporting cell, which no cell
    calls here either: the model has no other currency to decode the column into.
    """
    v = model_point()["currency"]
    if v != "USD":
        raise ValueError("only USD is in scope: " + str(v))
    return v


def sum_assured():
    """SA: the 基本保険金額 in US dollars.

    On the SINGLE shape it equals the 一時払保険料 at issue and never binds, because that
    shape's death benefit is ``max(積立金, 解約返戻金)`` with no sum assured above the fund.
    From ``Data.sum_assured``.
    """
    return float(data.sum_assured()[idx])                            # noqa: F821


def premium_mth_pp():
    """P: the level monthly premium in US dollars on the LEVEL shape; zero on SINGLE.
    From ``Data.premium_mth``."""
    return float(data.premium_mth()[idx])                            # noqa: F821


def single_premium():
    """The 一時払保険料 in US dollars on the SINGLE shape; zero on the LEVEL shape.  From
    ``Data.single_premium``."""
    return float(data.single_premium()[idx])                         # noqa: F821


def prem_months():
    """The 保険料払込期間 in months as the model point states it.

    ``0`` denotes 終身払, for which no 払込満了 exists; :func:`prem_months_eff` resolves it
    against the end of cover.  ``240`` on the anchor cell is 60歳払込満了.  From
    ``Data.prem_months``.
    """
    return int(data.prem_months()[idx])                              # noqa: F821


def credit_rate():
    """ic: the declared 積立利率 in force at the valuation date, annual effective.

    Held flat over the projection **[std]**.  ``Data`` refuses one below
    :func:`guar_floor`, which :mod:`~.FXWholeLife_JP_S` neither refuses nor floors.  From
    ``Data.credit_rate``.
    """
    return float(data.credit_rate()[idx])                            # noqa: F821


def guar_floor():
    """i0: the 最低保証積立利率, fixed at issue, which the declared rate can never breach.

    3.00% on the LEVEL shape, where it equals the contract's own 予定利率 and so defines
    the 増加死亡保険金額 benchmark; 0.01% on the SINGLE shape.  From ``Data.guar_floor``.
    """
    return float(data.guar_floor()[idx])                             # noqa: F821


def rate_period_y():
    """The 積立利率適用期間 in whole years; zero on the LEVEL shape, 15 on the SINGLE shape.

    :func:`proj_len` holds a SINGLE point to ``rate_period_y_min`` to
    ``rate_period_y_max``, 15 years, the one period whose 市場価格調整 table is published
    and which the reconstruction in :func:`mva_rate` is fitted to.  From
    ``Data.rate_period_y``.
    """
    return int(data.rate_period_y()[idx])                            # noqa: F821


def mva_delta(t):
    """Delta(t): the move in the applicable 基準利率 since the contract's rate was set.

    A model point input, as at the valuation date, held flat over the projection.  From
    ``Data.mva_delta``.
    """
    return float(data.mva_delta()[idx])                              # noqa: F821


def low_cv():
    """Whether the 低解約返戻金特則 is elected; off on the anchor cell.

    ``Data`` refuses it on a 終身払 point, which has no 払込満了 to release the
    suppression at, as :mod:`~.FXWholeLife_JP_S` refuses it here.  ``bool`` of
    ``Data.low_cv``, the column ``Data`` holds to 0 or 1: ``bool`` of a blank is True, and
    of any text, ``"False"`` among it, True too.  So are the seven flags below.
    """
    v = bool(data.low_cv()[idx])                                     # noqa: F821
    if v and not is_single() and prem_months() == 0:
        raise ValueError("低解約返戻金特則 has no 払込満了 to release at on a 終身払 contract")
    return v


def idb_ratchet():
    """Whether the 増加死亡保険金額 is held at its running maximum; **[unverified]**."""
    return bool(data.idb_ratchet()[idx])                             # noqa: F821


def idb_basis():
    """Which definition of the uplift benchmark ``AV0`` applies: ``"fund"`` or
    ``"prospective"``, :func:`av0_pp` or :func:`av0_pro_pp`.

    A reporting cell, :mod:`~.FXWholeLife_JP_S`'s, which returns the column as read: the
    uplift reads ``Data``'s decode instead, :func:`is_prospective`.
    """
    v = model_point()["idb_basis"]
    if v not in ("fund", "prospective"):
        raise ValueError("invalid idb_basis: " + str(v))
    return v


def is_prospective():
    """Whether the uplift is measured against :func:`av0_pro_pp`, from
    ``Data.is_prospective``: :mod:`~.FXWholeLife_JP_S`'s ``idb_basis() ==
    "prospective"``."""
    return bool(data.is_prospective()[idx])                          # noqa: F821


def target_on():
    """Whether the target-value conversion rider is elected; SINGLE shape only."""
    v = bool(data.target_on()[idx])                                  # noqa: F821
    if v and not is_single():
        raise ValueError("the target-value rider is a SINGLE-shape option")
    return v


def target_g():
    """g: the 目標値, a multiple of the yen the policyholder actually paid at issue.  From
    ``Data.target_g``, NaN where a point without the rider leaves it blank."""
    return float(data.target_g()[idx])                               # noqa: F821


def target_action():
    """What happens on a target hit: ``"convert"``, ``"surrender"`` or ``"none"``.

    There is no default; ``Data`` refuses ``"none"`` where the rider is elected, as
    :mod:`~.FXWholeLife_JP_S` refuses it here.  A reporting cell, which returns the column
    as read: the flows read ``Data``'s decodes instead, :func:`is_convert` and
    :func:`is_surrender`.
    """
    v = model_point()["target_action"]
    if v not in ("convert", "surrender", "none"):
        raise ValueError("invalid target_action: " + str(v))
    if target_on() and v == "none":
        raise ValueError("target_action must be chosen where the rider is elected")
    return v


def is_convert():
    """Whether a target hit converts the policy, from ``Data.is_convert``:
    :mod:`~.FXWholeLife_JP_S`'s ``target_action() == "convert"``."""
    return bool(data.is_convert()[idx])                              # noqa: F821


def is_surrender():
    """Whether a target hit surrenders the policy, from ``Data.is_surrender``:
    :mod:`~.FXWholeLife_JP_S`'s ``target_action() == "surrender"``."""
    return bool(data.is_surrender()[idx])                            # noqa: F821


def dyn_lapse():
    """Whether the FX-driven dynamic surrender module is on; SINGLE shape only."""
    v = bool(data.dyn_lapse()[idx])                                  # noqa: F821
    if v and not is_single():
        raise ValueError("dynamic surrender is specified on the SINGLE shape only")
    return v


def apl_on():
    """Whether the 自動振替貸付 module is on; structurally absent on the SINGLE shape."""
    v = bool(data.apl_on()[idx])                                     # noqa: F821
    if v and is_single():
        raise ValueError("the APL is structurally absent on the SINGLE shape")
    return v


def yen_in():
    """Whether the 円入金特約 is attached, so premiums are paid in yen at ``e + s``."""
    return bool(data.yen_in()[idx])                                  # noqa: F821


def yen_out():
    """Whether the 円支払特約 is attached, so benefits are paid in yen at ``e - s``."""
    return bool(data.yen_out()[idx])                                 # noqa: F821


def fx_ttm():
    """The reference TTM in yen per US$1, held flat unless ``fx_path`` is set."""
    return float(data.fx_ttm()[idx])                                 # noqa: F821


def fx_spread():
    """s: the 為替手数料 spread in yen per US$1, charged on **each** crossing."""
    return float(data.fx_spread()[idx])                              # noqa: F821


def fx_path():
    """Whether :func:`fx_rate` reads the point's path, ``fx_path_id``, instead of holding
    ``fx_ttm`` flat."""
    return bool(data.fx_path()[idx])                                 # noqa: F821


def fx_path_code():
    """The row of ``Data.fx_path_array`` the point's ``fx_path_id`` names, from
    ``Data.fx_path_code``: -1 where it names no path, on a point without :func:`fx_path`,
    which reads none."""
    return int(data.fx_path_code()[idx])                             # noqa: F821


def mort_be_factor():
    """The experience adjustment to the mortality **decrement**, the point's ``mort_adj``.

    It moves :func:`mort_rate` and never :func:`coi_rate`.  From ``Data.mort_adj``.
    """
    return float(data.mort_adj()[idx])                               # noqa: F821


def policy_count():
    """The point's count, its ``policy_count`` column: the **paying** policies.

    For a point in force at the valuation date, the paying policies in force then,
    :mod:`~.FXWholeLife_JP_S`'s ``pols_payer``, the 自動振替貸付 cohort counted beside it by
    :func:`pols_if_apl_init`; for one issued at or after it, the policies to be issued.
    From ``Data.policy_count``.
    """
    return float(data.policy_count()[idx])                           # noqa: F821


def duration_mth_init():
    """dur(0): the completed policy months at the valuation date, the ``duration_mth``
    column.

    Positive for a policy in force, 0 for one issued at the valuation date, ``-k`` for one
    issued ``k`` months later.  From ``Data.duration_mth``.
    """
    return int(data.duration_mth()[idx])                             # noqa: F821


def duration_mth(t):
    """dur(t) = dur(0) + t: the policy months completed at time t, a closed form.

    The policy clock.  Every contractual schedule reads it, never ``t``.
    """
    return duration_mth_init() + t


def t_entry():
    """The first month the policy is on the books: ``max(0, -duration_mth_init())``.

    0 for a point in force at the valuation date or issued at it, ``k`` for one issued
    ``k`` months later.  It is the base of every recursion: each opens there, from the
    opening state, and none reads a month before it.
    """
    return max(0, -duration_mth_init())


def end_mth():
    """12 (omega - x + 1): the policy month cover ends at, :mod:`~.FXWholeLife_JP_S`'s
    frame from issue.

    Its last month, ``end_mth() - 1``, opens the terminal age, where the table's rate is
    1, so :func:`is_active` is false from ``end_mth()`` on with nobody left.
    """
    return 12 * (omega_age() - issue_age() + 1)


def is_active(t):
    """Whether month t is inside cover: issued, and not yet past the terminal age.

    ``0 <= duration_mth(t) < end_mth()``.  False before issue and from ``t = proj_len()``
    on.  Outside cover every flow is zero, and no rate is read: no table is read at a
    policy year or an attained age the policy does not have.
    """
    return 0 <= duration_mth(t) < end_mth()


def pols_if_apl_init():
    """l_a(0): the 自動振替貸付 cohort in force at the valuation date, its
    ``pols_if_apl_init``.

    :mod:`~.FXWholeLife_JP_S`'s ``pols_if_apl`` at the valuation month, before any month-0
    event: the policies whose premiums the APL advances, counted beside the paying strand,
    :func:`policy_count`, and scaled with it.  ``Data`` holds it to 0 on a point without
    the APL and on one not yet in force, whose APL strand opens empty.
    """
    return float(data.pols_if_apl_init()[idx])                       # noqa: F821


def loan_pp_init():
    """L(0): the average 自動振替貸付 advance per policy of the cohort at the valuation date,
    its ``loan_pp_init``.

    :mod:`~.FXWholeLife_JP_S`'s ``loan_pp`` at the valuation month, count-free, so that
    :func:`loan_total` opens at its product with :func:`pols_if_apl_init`.  History: the
    advances were compounded at the APL rates of their months, not at today's
    ``apl_int_rate``, so it is read and never recompounded.  :func:`proj_len` holds it to
    the premiums the cohort can have been advanced (JPLIB-SEC-PLAN.md §6.5).
    """
    return float(data.loan_pp_init()[idx])                           # noqa: F821


def av_pp_init():
    """AV(0) before the 特別積立金: the 積立金 per policy entering month 0, its
    ``av_pp_init``.

    :mod:`~.FXWholeLife_JP_S`'s fund at the valuation instant before the month's premium
    and before any 特別積立金 due then, ``av_pp_bef_sr`` at the valuation month: a point
    valued on its tenth or twentieth anniversary takes the top-up as month 0's first
    event, at today's rate (D6).  0 on a point not yet in force.
    """
    return float(data.av_pp_init()[idx])                             # noqa: F821


def av0_pp_init():
    """AV0(0): the 予定利率 benchmark fund per policy at the valuation date, its
    ``av0_pp_init``.

    :mod:`~.FXWholeLife_JP_S`'s ``av0_pp`` at the valuation month: a recursion's state, and
    history (K14), since :mod:`~.FXWholeLife_JP_S` rebuilds it from today's charge and
    cost-of-insurance tables, which priced no month before the valuation date.
    :func:`proj_len` holds it on the SINGLE shape, where it can only be the single premium
    net of the 契約初期費用 rolled up at ``guar_floor``.  0 on a point not yet in force.
    """
    return float(data.av0_pp_init()[idx])                            # noqa: F821


def idb_pp_init():
    """IDB(-1): the 増加死亡保険金額 of the month before the valuation date, its
    ``idb_pp_init``.

    :mod:`~.FXWholeLife_JP_S`'s ``idb_pp`` of the month before the valuation month: the
    running maximum the ratchet holds before the valuation date's monthly recompute, read
    on a LEVEL point with ``idb_ratchet`` alone, and 0, which ``Data`` holds, on every
    other point.
    """
    return float(data.idb_pp_init()[idx])                            # noqa: F821


def premium_jpy0_init():
    """The yen paid at issue, its ``premium_jpy0_init``: :mod:`~.FXWholeLife_JP_S`'s
    ``premium_jpy0``, ``SP (e(issue) + s)``, on a SINGLE point in force.

    History at the TTM of the issue date, the base of the 目標額 and of the dynamic
    surrender.  0 on the LEVEL shape and on a point not yet in force, which fixes it from
    its issue month's rate, :func:`premium_jpy0`.
    """
    return float(data.premium_jpy0_init()[idx])                      # noqa: F821


def omega_age():
    """The terminal age of the table for this life: the first age at which q = 1.

    109 male and 113 female on the shipped table: ``Data.mort_age_omega`` of the point's
    sex, which checks the table first and finds the first age at which the rate is 1, as
    :mod:`~.FXWholeLife_JP_S` reads it; :func:`proj_len` refuses one past
    ``omega_age_max``, 113, the contract the compiled model's caches are sized from.
    """
    return int(data.mort_age_omega()[sex_code()])                    # noqa: F821


def proj_len():
    """T: the number of months from the valuation date to the end of cover.

    ``end_mth() - duration_mth_init()``: 840 for the anchor cell issued at ``t = 0``, 715
    for it in force 125 months, 1 in the first month of its terminal age, and the frame
    from issue plus ``k`` for a point issued ``k`` months after the valuation date.  The
    frame is ``t = 0, 1, ..., proj_len() - 1``; ``proj_len()`` is its exclusive end and the
    row count of every ``result_*`` table.  There is no maturity date and no 満期保険金, so
    the end of cover is the table's terminal age and nothing else.

    It refuses, raising ``ValueError`` naming the point, each in this order:

    * on every point, first, a Reference outside the domain it has on every point, so that
      a value one point refuses every point refuses, whatever the point
      (JPLIB-SEC-PLAN.md §4, *Decided at the review of M5*).  A bound of the contract that
      is not a whole number, ``issue_age_min_level``, ``issue_age_max_level``,
      ``issue_age_min_single``, ``issue_age_max_single``, ``omega_age_max``,
      ``rate_period_y_min`` or ``rate_period_y_max``, which only refusals read: no
      comparison with NaN holds, so at NaN each would bound nothing, and at an infinity it
      bounds nothing, or its refusal's ``int()`` raises ``OverflowError`` in place of the
      message; and a fraction would print as the whole number below it, which a lower
      bound does not hold.  And each Reference any point reads, every point or some, that
      is not a finite number: ``roll_fwd_tol``, at infinity passing every check whatever
      it compares, and at NaN or minus infinity failing it whatever it compares;
      ``target_dead_zone_mths``, read as no dead zone at NaN; ``dyn_lapse_beta``, absorbed
      by the clamp at an infinity, and ``dyn_lapse_floor`` and ``dyn_lapse_cap``, read as
      no bound at NaN; ``apl_nonpay_share``, which every point reads, times a cohort of 0
      where the APL is off; ``apl_int_rate`` and ``apl_int_rate_max``, the range of the
      first, below, bounding nothing past the second's NaN; the four commission rates,
      ``comm_init_rate`` and ``comm_renewal_rate``, which the LEVEL shape alone reads, and
      ``comm_init_single_rate`` and ``comm_trail_rate``, which the SINGLE shape alone
      reads, so that on an extract of the other shape a rate not finite would be taken
      without a word, the dependence on the extract the rule names; and
      ``comm_renewal_start`` and ``comm_trail_years``, read as a window never open at
      NaN.  Each range is refused on the points that read it, as below;
    * a point the contract does not issue: on the LEVEL shape an issue age below
      ``issue_age_min_level``, 6, or above ``issue_age_max_level``, 80; on the SINGLE
      shape one below ``issue_age_min_single``, 0, or above ``issue_age_max_single``, 90
      [S1] [S4], or a 積立利率適用期間 outside ``rate_period_y_min`` to
      ``rate_period_y_max``, 15 years, the one period whose 市場価格調整 table is published
      [S3], a menu a test variant leaves on a second model;
    * one whose cover reads ``mort_table.csv`` where it cannot: a terminal age of the
      point's sex above ``omega_age_max``, 113, so that no frame runs past that age, at
      most 1,368 months from an issue age of 0, the contract's longest cover; a terminal
      age below the issue age, where :mod:`~.FXWholeLife_JP_S` projects no month; and an
      issue age below the table's first age, 18 as shipped, where
      :mod:`~.FXWholeLife_JP_S`'s rate lookup raises unnamed;
    * a premium term past the end of cover, ``prem_months`` above :func:`end_mth`, where
      :mod:`~.FXWholeLife_JP_S` would hold the 低解約返戻金 ramp below 1 to the end;
    * one whose cover ended at or before the valuation date, which an in-force extract
      should not carry;
    * a Reference outside its range on the points that read it: on a target point,
      ``target_dead_zone_mths`` not a whole number of months, 0 or more; on a dynamic
      surrender point, ``dyn_lapse_floor`` outside 0 to ``dyn_lapse_cap``, a clamp whose
      floor passes its cap or lets the surrender rate go below 0; on an APL point,
      ``apl_nonpay_share`` outside 0 to 1, a share of the month's surrenders, and
      ``apl_int_rate`` outside 0 to ``apl_int_rate_max``, the 年8% ceiling the chassis
      cites; ``comm_renewal_start`` not a whole number of months, 0 or more, on the LEVEL
      shape, and ``comm_trail_years`` not a whole number of years, 0 or more, on the SINGLE
      shape, the only ones to read each: a fraction would move a window without a word;
    * on a SINGLE point with a 市場価格調整, a base of its power,
      ``1 + (mva_delta + mva_spread) / (1 + mva_base_rate)``, at 0 or below, where
      :mod:`~.FXWholeLife_JP_S`'s power turns complex: a fall in rates past 100% is no
      rate move;
    * on a point with ``fx_path``, a path whose first month is after :func:`t_entry`,
      where :func:`fx_rate` would find no level in force; and one whose level moves at a
      month past ``Data.fx_path_last``, the last month the paths are held to,
      ``read_last_mth``, 1,489, at or before ``proj_len()``, the month after the frame,
      ``Data.fx_path_beyond``: :func:`fx_rate` reads every month past the last one held
      at it, and would read the level held there in place of the path's.  As shipped no
      path moves past it and no frame reads past it; a smaller ``read_last_mth``, or a
      longer horizon without it, would make such a frame;
    * a history the contract does not give a point in force, each held to a cent:
      on an APL point, an average advance, ``loan_pp_init``, above every premium due from
      policy month 2 to the month before the valuation date advanced and compounded at
      ``apl_int_rate_max``, the most it can be at any rate the contract allows, since
      entrants bring no advance and dilute the average, and no history advances an
      earlier premium (below).  No bound tied to the surrender value holds:
      :mod:`~.FXWholeLife_JP_S` lets the cohort borrow past it, on point 6 from policy
      month 10; on the SINGLE shape a 予定利率 benchmark, ``av0_pp_init``, other than the
      single premium net of the 契約初期費用 rolled up at ``guar_floor`` to the valuation
      date, which is all that shape's benchmark can be; and on a target point, a yen
      surrender value meeting the 目標額 at the valuation date past the dead zone,
      :func:`target_hit` at ``t = 0``, a policy :mod:`~.FXWholeLife_JP_S` converted in the
      month before.

    No history ``Data`` accepts advances a premium due before policy month 2, by
    :mod:`~.FXWholeLife_JP_S`'s formulas, whose history a point in force carries.  The
    cohort is 0 at issue, policy month 0, ``pols_if_apl_init`` being 0 on a policy not yet
    in force, so that month's premium is advanced for no policy.  And the fund is 0 at
    issue: :func:`av_pp` there is ``av_pp_init``, 0 on a policy not yet in force, no
    特別積立金 falling due, so :func:`cv_pp` is 0, and, with no advance outstanding, below
    the premium due, which ``Data`` holds above 0 on the LEVEL shape, the APL's only one.
    So :func:`apl_intercept` is False at policy month 0, :func:`pols_apl_new` is 0 and the
    cohort 0 at policy month 1, and :func:`loan_total` advances that month's premium for
    no policy either.  The first premium a cohort can owe is policy month 2's, owed by the
    policies policy month 1 intercepts.

    The three expense levels and expense inflation are not refused: a non-finite one
    reaches :func:`net_cf` and fails :func:`check_net_cf` on every point it reaches, every
    point for an expense, and for the inflation every point whose frame reaches the
    valuation date's first anniversary.  Every report and check reads this cell first, so
    no point outside them is projected.  A refusal prints a Reference as the compiled model
    holds it, a rate, a share, a tolerance or a computation parameter as a float and a
    bound as an int.
    """
    if not issue_age_min_level % 1.0 == 0.0:                         # noqa: F821
        raise ValueError(f"point_id {point_id()}: issue_age_min_level must be a whole number of "
                         f"years, not {float(issue_age_min_level)}")  # noqa: F821
    if not issue_age_max_level % 1.0 == 0.0:                         # noqa: F821
        raise ValueError(f"point_id {point_id()}: issue_age_max_level must be a whole number of "
                         f"years, not {float(issue_age_max_level)}")  # noqa: F821
    if not issue_age_min_single % 1.0 == 0.0:                        # noqa: F821
        raise ValueError(f"point_id {point_id()}: issue_age_min_single must be a whole number of "
                         f"years, not {float(issue_age_min_single)}")  # noqa: F821
    if not issue_age_max_single % 1.0 == 0.0:                        # noqa: F821
        raise ValueError(f"point_id {point_id()}: issue_age_max_single must be a whole number of "
                         f"years, not {float(issue_age_max_single)}")  # noqa: F821
    if not omega_age_max % 1.0 == 0.0:                               # noqa: F821
        raise ValueError(f"point_id {point_id()}: omega_age_max must be a whole number of years, "
                         f"not {float(omega_age_max)}")              # noqa: F821
    if not rate_period_y_min % 1.0 == 0.0:                           # noqa: F821
        raise ValueError(f"point_id {point_id()}: rate_period_y_min must be a whole number of "
                         f"years, not {float(rate_period_y_min)}")   # noqa: F821
    if not rate_period_y_max % 1.0 == 0.0:                           # noqa: F821
        raise ValueError(f"point_id {point_id()}: rate_period_y_max must be a whole number of "
                         f"years, not {float(rate_period_y_max)}")   # noqa: F821
    if not roll_fwd_tol - roll_fwd_tol == 0.0:                       # noqa: F821
        raise ValueError(f"point_id {point_id()}: roll_fwd_tol must be a finite number, not "
                         f"{float(roll_fwd_tol)}")                   # noqa: F821
    if not target_dead_zone_mths - target_dead_zone_mths == 0.0:     # noqa: F821
        raise ValueError(f"point_id {point_id()}: target_dead_zone_mths must be a finite number, "
                         f"not {float(target_dead_zone_mths)}")      # noqa: F821
    if not dyn_lapse_beta - dyn_lapse_beta == 0.0:                   # noqa: F821
        raise ValueError(f"point_id {point_id()}: dyn_lapse_beta must be a finite number, not "
                         f"{float(dyn_lapse_beta)}")                 # noqa: F821
    if not dyn_lapse_floor - dyn_lapse_floor == 0.0:                 # noqa: F821
        raise ValueError(f"point_id {point_id()}: dyn_lapse_floor must be a finite number, not "
                         f"{float(dyn_lapse_floor)}")                # noqa: F821
    if not dyn_lapse_cap - dyn_lapse_cap == 0.0:                     # noqa: F821
        raise ValueError(f"point_id {point_id()}: dyn_lapse_cap must be a finite number, not "
                         f"{float(dyn_lapse_cap)}")                  # noqa: F821
    if not apl_nonpay_share - apl_nonpay_share == 0.0:               # noqa: F821
        raise ValueError(f"point_id {point_id()}: apl_nonpay_share must be a finite number, not "
                         f"{float(apl_nonpay_share)}")               # noqa: F821
    if not apl_int_rate - apl_int_rate == 0.0:                       # noqa: F821
        raise ValueError(f"point_id {point_id()}: apl_int_rate must be a finite number, not "
                         f"{float(apl_int_rate)}")                   # noqa: F821
    if not apl_int_rate_max - apl_int_rate_max == 0.0:               # noqa: F821
        raise ValueError(f"point_id {point_id()}: apl_int_rate_max must be a finite number, not "
                         f"{float(apl_int_rate_max)}")               # noqa: F821
    if not comm_init_rate - comm_init_rate == 0.0:                   # noqa: F821
        raise ValueError(f"point_id {point_id()}: comm_init_rate must be a finite number, not "
                         f"{float(comm_init_rate)}")                 # noqa: F821
    if not comm_renewal_rate - comm_renewal_rate == 0.0:             # noqa: F821
        raise ValueError(f"point_id {point_id()}: comm_renewal_rate must be a finite number, "
                         f"not {float(comm_renewal_rate)}")          # noqa: F821
    if not comm_renewal_start - comm_renewal_start == 0.0:           # noqa: F821
        raise ValueError(f"point_id {point_id()}: comm_renewal_start must be a finite number, "
                         f"not {float(comm_renewal_start)}")         # noqa: F821
    if not comm_init_single_rate - comm_init_single_rate == 0.0:     # noqa: F821
        raise ValueError(f"point_id {point_id()}: comm_init_single_rate must be a finite number, "
                         f"not {float(comm_init_single_rate)}")      # noqa: F821
    if not comm_trail_rate - comm_trail_rate == 0.0:                 # noqa: F821
        raise ValueError(f"point_id {point_id()}: comm_trail_rate must be a finite number, not "
                         f"{float(comm_trail_rate)}")                # noqa: F821
    if not comm_trail_years - comm_trail_years == 0.0:               # noqa: F821
        raise ValueError(f"point_id {point_id()}: comm_trail_years must be a finite number, not "
                         f"{float(comm_trail_years)}")               # noqa: F821
    x = issue_age()
    if not is_single():
        if x < issue_age_min_level or x > issue_age_max_level:       # noqa: F821
            raise ValueError(
                f"point_id {point_id()}: the issue age, {x}, is outside issue_age_min_level to "
                f"issue_age_max_level, {int(issue_age_min_level)} to "  # noqa: F821
                f"{int(issue_age_max_level)}, on the LEVEL shape")   # noqa: F821
    else:
        if x < issue_age_min_single or x > issue_age_max_single:     # noqa: F821
            raise ValueError(
                f"point_id {point_id()}: the issue age, {x}, is outside issue_age_min_single to "
                f"issue_age_max_single, {int(issue_age_min_single)} to "  # noqa: F821
                f"{int(issue_age_max_single)}, on the SINGLE shape")  # noqa: F821
        rp = rate_period_y()
        if rp < rate_period_y_min or rp > rate_period_y_max:         # noqa: F821
            raise ValueError(
                f"point_id {point_id()}: the 積立利率適用期間, {rp} years, is outside "
                f"rate_period_y_min to rate_period_y_max, "
                f"{int(rate_period_y_min)} to {int(rate_period_y_max)}")  # noqa: F821
    first = data.mort_age_first()                                    # noqa: F821
    w = omega_age()
    if w > omega_age_max:                                            # noqa: F821
        raise ValueError(
            f"point_id {point_id()}: the terminal age for sex "
            f"{'M' if sex_code() == 0 else 'F'}, {w}, is above omega_age_max, "
            f"{int(omega_age_max)}")                                 # noqa: F821
    if w < x:
        raise ValueError(
            f"point_id {point_id()}: the terminal age for sex "
            f"{'M' if sex_code() == 0 else 'F'}, {w}, is below the issue age, {x}")
    if x < first:
        raise ValueError(
            f"point_id {point_id()}: mort_table.csv gives rates from age {first}, and the cover "
            f"reads ages {x} to {w}")
    if prem_months() > end_mth():
        raise ValueError(
            f"point_id {point_id()}: the premium term, {prem_months()} months, runs past the end "
            f"of cover, policy month {end_mth()}")
    months = end_mth() - duration_mth_init()
    if months <= 0:
        raise ValueError(
            f"point_id {point_id()}: duration_mth {duration_mth_init()} is at or past the end of "
            f"cover, policy month {end_mth()}")
    if target_on():
        if not (target_dead_zone_mths >= 0.0                         # noqa: F821
                and target_dead_zone_mths % 1.0 == 0.0):             # noqa: F821
            raise ValueError(f"point_id {point_id()}: target_dead_zone_mths must be a whole "
                             f"number of months, 0 or more, not "
                             f"{float(target_dead_zone_mths)}")      # noqa: F821
    if dyn_lapse():
        if not (dyn_lapse_floor >= 0.0 and dyn_lapse_floor <= dyn_lapse_cap):  # noqa: F821
            raise ValueError(f"point_id {point_id()}: dyn_lapse_floor must be a number from 0 to "
                             f"dyn_lapse_cap, {float(dyn_lapse_cap)}, not "  # noqa: F821
                             f"{float(dyn_lapse_floor)}")            # noqa: F821
    if apl_on():
        if not (apl_nonpay_share >= 0.0 and apl_nonpay_share <= 1.0):  # noqa: F821
            raise ValueError(f"point_id {point_id()}: apl_nonpay_share must be a number from 0 to "
                             f"1, not {float(apl_nonpay_share)}")    # noqa: F821
        if not (apl_int_rate >= 0.0 and apl_int_rate <= apl_int_rate_max):  # noqa: F821
            raise ValueError(f"point_id {point_id()}: apl_int_rate must be a number from 0 to "
                             f"apl_int_rate_max, {float(apl_int_rate_max)}, not "  # noqa: F821
                             f"{float(apl_int_rate)}")               # noqa: F821
    if not is_single():
        if not (comm_renewal_start >= 0.0 and comm_renewal_start % 1.0 == 0.0):  # noqa: F821
            raise ValueError(f"point_id {point_id()}: comm_renewal_start must be a whole number "
                             f"of months, 0 or more, not "
                             f"{float(comm_renewal_start)}")         # noqa: F821
    else:
        if not (comm_trail_years >= 0.0 and comm_trail_years % 1.0 == 0.0):  # noqa: F821
            raise ValueError(f"point_id {point_id()}: comm_trail_years must be a whole number of "
                             f"years, 0 or more, not {float(comm_trail_years)}")  # noqa: F821
        if rate_period_y() > 1:
            spread = float(data.mva_spread()[shape_code()])          # noqa: F821
            r0 = float(data.mva_base_rate()[shape_code()])           # noqa: F821
            base = 1.0 + (mva_delta(0) + spread) / (1.0 + r0)
            if not base > 0.0:
                raise ValueError(
                    f"point_id {point_id()}: the 市場価格調整's base, 1 + (mva_delta + mva_spread) "
                    f"/ (1 + mva_base_rate), must be above 0, not {base}")
    if fx_path():
        start = data.fx_path_first()[fx_path_code()]                 # noqa: F821
        if start > t_entry():
            raise ValueError(
                f"point_id {point_id()}: fx_path_sec.csv's path "
                f"{data.model_point_table()['fx_path_id'][point_id()]} "  # noqa: F821
                f"starts at month {start}, after the point's first month on the books, "
                f"{t_entry()}")
        moved = data.fx_path_beyond()[fx_path_code()]                # noqa: F821
        if moved >= 0 and moved <= months:
            raise ValueError(
                f"point_id {point_id()}: fx_path_sec.csv's path "
                f"{data.model_point_table()['fx_path_id'][point_id()]} "  # noqa: F821
                f"moves at month {moved}, past read_last_mth, "
                f"{data.fx_path_last()}, the last month the paths are "    # noqa: F821
                f"held to, and the frame reads it to month {months}")
    d = duration_mth_init()
    if d > 0:
        if apl_on() and pols_if_apl_init() > 0.0:
            r = (1.0 + apl_int_rate_max) ** (1.0 / 12.0)             # noqa: F821
            most = 0.0
            for s in range(2, d):
                due = premium_mth_pp() if s < prem_months_eff() else 0.0
                most = (most + due) * r
            loan = loan_pp_init()
            if not loan <= most + 0.01:
                cap = float(apl_int_rate_max)                        # noqa: F821
                raise ValueError(
                    f"point_id {point_id()}: the 自動振替貸付 advance per policy, {loan}, is above "
                    f"the premiums due from policy month 2 to {d - 1}, each advanced and "
                    f"compounded at apl_int_rate_max, {cap}, which come to {most}")
        if is_single():
            if 0 < data.prem_charge_early_months()[shape_code()]:     # noqa: F821
                phi = float(data.prem_charge_early()[shape_code()])  # noqa: F821
            else:
                phi = float(data.prem_charge_late()[shape_code()])   # noqa: F821
            due = single_premium() - phi * single_premium()
            for s in range(d):
                due = due * (1.0 + guar_floor_mth())
            if not abs(av0_pp_init() - due) <= 0.01:
                raise ValueError(
                    f"point_id {point_id()}: the 予定利率 benchmark, {av0_pp_init()}, is not the "
                    f"single premium net of the 契約初期費用 rolled up at guar_floor over "
                    f"{d} months, {due}, to a cent")
        if target_hit(0):
            raise ValueError(
                f"point_id {point_id()}: the yen surrender value meets the 目標額, "
                f"{target_amount_jpy()}, at the valuation date, past the dead zone, where "
                f"FXWholeLife_JP_S converts the policy in the month before")
    return months


def prem_months_eff():
    """n: the 保険料払込期間 in months as the projection uses it, on the policy clock.

    One month on the SINGLE shape; :func:`end_mth`, the end of cover from issue, where
    ``prem_months`` is 0, which denotes 終身払, :mod:`~.FXWholeLife_JP_S`'s
    ``proj_len()``, which here counts months left and would stop a point in force paying
    early; otherwise the model point's own value, which :func:`proj_len` holds within
    cover.
    """
    if is_single():
        return 1
    n = prem_months()
    return end_mth() if n == 0 else n


def policy_year(t):
    """The policy year containing month t, a **1-based contractual label**:
    ``duration_mth(t) // 12 + 1``.

    On the policy clock, so it keys the lapse table as the contract speaks.  Before issue
    it is 0 or below, where no table is read.
    """
    return duration_mth(t) // 12 + 1


def age(t):
    """The attained age in month t: ``x + floor(duration_mth(t) / 12)``, exactly.

    The age increments on the 年単位の契約応当日, on the policy clock.
    """
    return issue_age() + duration_mth(t) // 12


def coi_rate(t):
    """The table mortality rate at the attained age, **unadjusted**; 0 outside cover.

    The cost-of-insurance basis, 生保標準生命表2018（死亡保険用）with no further loading, which
    ``mort_be_factor`` does not touch.  Read in cover alone, :func:`is_active`: before
    issue :mod:`~.FXWholeLife_JP_S` reads an age the policy does not have, and below the
    table's first age raises.  The one cell that reads ``Data.mort_table_array``, at the
    sex's row and the attained age less the table's first, its index: an age below
    ``Data.mort_age_first`` is refused, naming the point, where
    :mod:`~.FXWholeLife_JP_S`'s lookup raised ``KeyError``, so that no negative index is
    read, which reads from the array's end; and cover ends with the sex's terminal age,
    :func:`omega_age`, so no age past it is read, the padding of a sex whose terminal age
    is below the table's last among them.  :func:`proj_len` refuses a point whose cover
    reads below the table before a report reads a rate, so the refusal is met only where
    the cell is asked on its own.
    """
    if not is_active(t):
        return 0.0
    a = age(t)
    first = data.mort_age_first()                                    # noqa: F821
    if a < first:
        raise ValueError(f"point_id {point_id()}: mort_table.csv has no rate at attained "
                         f"age {a}")
    return float(data.mort_table_array()[sex_code(), a - first])     # noqa: F821


def coi_rate_mth(t):
    """The monthly cost-of-insurance rate, ``1 - (1 - q)^(1/12)``."""
    return 1.0 - (1.0 - coi_rate(t)) ** (1.0 / 12.0)


def mort_rate(t):
    """q(t): the annual mortality decrement in month t, including 高度障害.

    The table rate times ``mort_be_factor``, capped at 1 with the bound second, as in
    :mod:`~.FXWholeLife_JP_S`: on point 7, ``mort_adj`` 1.2, the cap binds in the 24
    months from policy month 876.  0 outside cover, where :func:`coi_rate` is.
    """
    return min(coi_rate(t) * mort_be_factor(), 1.0)


def mort_rate_mth(t):
    """q_m(t): the monthly decrement, ``1 - (1 - q)^(1/12)``."""
    return 1.0 - (1.0 - mort_rate(t)) ** (1.0 / 12.0)


def lapse_rate_base(t):
    """The table annual surrender rate for this shape in month t, before any module.

    Read at :func:`policy_year`, on the policy clock, policy years past the table taking
    its last row, ``Data.lapse_last_year``, as :mod:`~.FXWholeLife_JP_S` takes the
    shape's last.  0 outside cover, before any rate is read: before issue the policy year
    is 0 or below, which :mod:`~.FXWholeLife_JP_S`'s lookup raises on.  The one cell that
    reads ``Data.lapse_table_array``, at the shape's row and the policy year, its index,
    1 or more in cover and at most the last.
    """
    if not is_active(t):
        return 0.0
    y = min(policy_year(t), data.lapse_last_year())                  # noqa: F821
    return float(data.lapse_table_array()[shape_code(), y])          # noqa: F821


def lapse_dyn_factor(t):
    """The FX-driven dynamic surrender multiplier **[std]**; 1 unless ``dyn_lapse``.

    ``min(cap, max(floor, 1 + beta (CV(t)(e(t) - s) / P_jpy0 - 1)))``, its operands in
    :mod:`~.FXWholeLife_JP_S`'s order where the value is a number, and the value itself
    where it is NaN, which the clamp would read as its floor (JPLIB-SEC-PLAN.md §4,
    *Decided at the review of M11*).  The floor binds once on the shipped points, at
    ``t = 0`` on point 4; the cap never.  1 outside cover, where no rate is read.

    The divisor, :func:`premium_jpy0`, is above 0 on any point ``Data`` accepts, and 0 only
    where a single premium times the TTM of its issue month underflows, a single premium
    and a TTM of 1e-200 each without a spread: there it raises Python's own words,
    ``float division by zero``, checked after the numerator and before the division, as
    :mod:`~.FXWholeLife_JP_S` meets it, since a compiled division by a C double says
    ``float division``.
    """
    if not dyn_lapse() or not is_active(t):
        return 1.0
    value = cv_pp(t) * (fx_rate(t) - fx_spread())
    paid = premium_jpy0()
    if paid == 0.0:
        raise ZeroDivisionError("float division by zero")
    ratio = value / paid
    v = 1.0 + dyn_lapse_beta * (ratio - 1.0)                         # noqa: F821
    if v != v:
        return v
    return min(dyn_lapse_cap, max(dyn_lapse_floor, v))               # noqa: F821


def lapse_rate(t):
    """w(t): the **annual** surrender rate applied in month t, capped at 1 with the bound
    second, as in :mod:`~.FXWholeLife_JP_S`; 0 outside cover.

    It cannot bind on the shipped tables, 0.28 times the cap of 2.5 being 0.70.
    """
    return min(lapse_rate_base(t) * lapse_dyn_factor(t), 1.0)


def lapse_rate_mth(t):
    """w_m(t): the monthly surrender rate, ``1 - (1 - w)^(1/12)``."""
    return 1.0 - (1.0 - lapse_rate(t)) ** (1.0 / 12.0)


def credit_rate_mth():
    """j: the monthly crediting factor, ``(1 + ic)^(1/12) - 1``, the geometric twelfth root
    **[std]**."""
    return (1.0 + credit_rate()) ** (1.0 / 12.0) - 1.0


def guar_floor_mth():
    """The same monthly factor on the 予定利率 basis, ``(1 + i0)^(1/12) - 1``."""
    return (1.0 + guar_floor()) ** (1.0 / 12.0) - 1.0


def charge_param(item):
    """One row of *charge_table.csv* for this shape, by item name.

    ``Data.charge_item_count`` is asked first, so the table is checked before any value of
    it is read.  An engine cell (the Space docstring): :mod:`~.FXWholeLife_JP_S`'s, of an
    item named by text, kept for a reader and for the comparison with
    :mod:`~.FXWholeLife_JP_S`, which no compiled cell calls.  Each cell that reads an item
    reads its ``Data`` vector instead, at :func:`shape_code`.
    """
    data.charge_item_count()                                         # noqa: F821
    return float(data.charge_table().loc[(shape(), item), "value"])  # noqa: F821


def prem_charge_rate(t):
    """phi(t): the 契約初期費用 rate deducted from the premium received in month t.

    The early rate over policy months ``0 .. prem_charge_early_months - 1``, on the policy
    clock — 38% to month 23 on the LEVEL shape, 4.50% of the single premium at issue on
    the SINGLE shape — and the late rate after.  0 outside cover.
    """
    if not is_active(t):
        return 0.0
    if duration_mth(t) < data.prem_charge_early_months()[shape_code()]:  # noqa: F821
        return float(data.prem_charge_early()[shape_code()])         # noqa: F821
    return float(data.prem_charge_late()[shape_code()])              # noqa: F821


def maint_rate():
    """mu: the 維持費率 per annum of the 積立金, deducted monthly; zero on the SINGLE
    shape."""
    return float(data.maint_rate()[shape_code()])                    # noqa: F821


def coi_charged():
    """Whether a 保障部分 charge is deducted from the fund; true on the LEVEL shape only."""
    return float(data.coi_charged()[shape_code()]) > 0.0             # noqa: F821


def prem_due_pp(t):
    """P(t): the premium due per policy at the **start** of month t, in US dollars.

    Due over policy months ``0 .. n - 1`` on the LEVEL shape and at policy month 0 on the
    SINGLE shape, on the policy clock.  0 outside cover: before issue
    :mod:`~.FXWholeLife_JP_S` finds a premium due at a negative duration.
    """
    if not is_active(t) or duration_mth(t) >= prem_months_eff():
        return 0.0
    return single_premium() if is_single() else premium_mth_pp()


def charge_init(t):
    """C_init(t): the 契約初期費用 taken out of month t's premium, ``phi(t) P(t)``; not a
    cash flow."""
    return prem_charge_rate(t) * prem_due_pp(t)


def prem_to_av_pp(t):
    """The part of month t's premium that reaches the 積立金: ``P(t) - C_init(t)``."""
    return prem_due_pp(t) - charge_init(t)


def charge_maint(t):
    """C_maint(t): the 維持費 taken in month t, ``(mu / 12) x AVg(t)``; not a cash flow."""
    return (maint_rate() / 12.0) * av_pp_at(t, AFT_PREM)            # noqa: F821


def charge_coi(t):
    """C_coi(t): the 保障部分 charge in month t, on the 危険保険金額.

    ``min(q_m(t) x max(0, DB(t) - (AVg(t) - C_maint(t))), max(0, AVg(t) - C_maint(t)))``,
    the charge capped at what the fund holds, as in :mod:`~.FXWholeLife_JP_S`; 0 before
    issue, ``t < t_entry()``, before the rate is read.  Each floor takes
    :mod:`~.FXWholeLife_JP_S`'s operands where the value is a number, and the value itself
    where it is NaN, which ``max(0.0, x)`` would read as 0; the cap is written value first.
    Not a cash flow.
    """
    if not coi_charged() or t < t_entry():
        return 0.0
    fund = av_pp_at(t, AFT_CHARGE_MAINT)                             # noqa: F821
    risk = benefit_pp(t) - fund
    raw = coi_rate_mth(t) * (risk if risk != risk else max(0.0, risk))
    return min(raw, fund if fund != fund else max(0.0, fund))


def av_pp_at(t, timing):
    """The 積立金 per policy at a point inside month t, in US dollars.

    ``BEF_PREM``
        ``AV(t)``, the start of the month before that month's premium; the
        same number as :func:`av_pp`.

    ``AFT_PREM``
        ``AVg(t) = AV(t) + P(t) - C_init(t)``, after the premium and the
        契約初期費用.

    ``AFT_CHARGE_MAINT``
        after the 維持費 as well; this is the fund the net amount at risk is
        measured against.

    ``AFT_CHARGE``
        after all three charges, the fund interest is credited to.

    ``AFT_INT``
        ``AV(t+1)``, the end-of-month state including any 特別積立金.

    :func:`av_pp` forms these in its own month, in the same operations, so that it need
    not call this cell.  These are int References, ``BEF_PREM`` 4 to ``AFT_INT`` 8, named
    as :mod:`~.FXWholeLife_JP_S`'s strings (the Space docstring's *Codes*); any other
    timing raises, ``invalid timing``, the count's four among them, with a constant
    message.
    """
    if timing == BEF_PREM:                                           # noqa: F821
        return av_pp(t)
    if timing == AFT_PREM:                                           # noqa: F821
        return av_pp(t) + prem_to_av_pp(t)
    if timing == AFT_CHARGE_MAINT:                                   # noqa: F821
        return av_pp_at(t, AFT_PREM) - charge_maint(t)               # noqa: F821
    if timing == AFT_CHARGE:                                         # noqa: F821
        return av_pp_at(t, AFT_CHARGE_MAINT) - charge_coi(t)         # noqa: F821
    if timing == AFT_INT:                                            # noqa: F821
        return av_pp(t + 1)
    raise ValueError("invalid timing")


def av_pp_bef_sr(t):
    """AV(t) before any 特別積立金 top-up is added.

    :func:`av_pp_init` at :func:`t_entry`, the fund the point carries in, 0 on new
    business; after it ``av_pp_at(t - 1, AFT_CHARGE) (1 + j)``, as
    :mod:`~.FXWholeLife_JP_S` writes it; 0 before ``t_entry()``.  The base the top-up is
    computed against, and the same number as :func:`av_pp` forms before it adds one.
    """
    if t < t_entry():
        return 0.0
    if t == t_entry():
        return av_pp_init()
    return av_pp_at(t - 1, AFT_CHARGE) * (1.0 + credit_rate_mth())  # noqa: F821


def special_reserve_pp(t):
    """特別積立金: the top-up added to the 積立金 after 10 and after 20 years in force.

    At the time points of policy months 120 and 240, on the policy clock: ``0.24`` and
    ``0.16`` of the fund's excess over its 予定利率 benchmark, :func:`av0_pp`, the
    **[std]** reconstruction :mod:`~.FXWholeLife_JP_S` fits.  A point valued on its tenth
    or twentieth anniversary takes it at :func:`t_entry`, month 0's first event, at
    today's rate on the fund and the benchmark it carries in (D6).  The floor takes
    :mod:`~.FXWholeLife_JP_S`'s operands where the excess is a number, and the excess
    itself where it is NaN.  Identically zero on the guaranteed run.
    """
    dm = duration_mth(t)
    if dm == 120:
        rate = float(data.special_reserve_rate_10()[shape_code()])   # noqa: F821
    elif dm == 240:
        rate = float(data.special_reserve_rate_20()[shape_code()])   # noqa: F821
    else:
        return 0.0
    if rate == 0.0:
        return 0.0
    x = av_pp_bef_sr(t) - av0_pp(t)
    return rate * (x if x != x else max(0.0, x))


def av_pp(t):
    """AV(t): the 積立金 at the **start** of month t, before that month's premium.

    :mod:`~.FXWholeLife_JP_S`'s month, in its order::

        AVg(t)  = AV(t) + P(t) - C_init(t)
        AV(t+1) = (AVg(t) - C_maint(t) - C_coi(t)) x (1 + j)

    plus the 特別積立金 at ten and twenty years.  At :func:`t_entry` the fund is
    :func:`av_pp_init`, which a point in force carries in, 0 on new business, plus any
    top-up due at the valuation instant; 0 before it.  After it, the month before is
    formed here from ``AV(t - 1)``, read **first**, so that the chain of calls back to
    ``t_entry()`` is one cell a month, where :mod:`~.FXWholeLife_JP_S`'s ran five, as
    ``MYGA_US_SEC.av_pp`` writes its own; the charges are read after it, at a month whose
    fund is then known, and so are the same floats as :func:`av_pp_at` and
    :func:`av_pp_bef_sr` form.  A per-policy quantity, carrying no survivorship.
    """
    if t < t_entry():
        return 0.0
    if t == t_entry():
        return av_pp_init() + special_reserve_pp(t)
    s = t - 1
    gross = av_pp(s) + prem_to_av_pp(s)
    fund = gross - charge_maint(s)
    bef = (fund - charge_coi(s)) * (1.0 + credit_rate_mth())
    return bef + special_reserve_pp(t)


def av0_pp(t):
    """AV0(t): the same fund on the 予定利率 basis — the uplift's **[std]** benchmark.

    The recursion :func:`av_pp` runs, with ``ic`` replaced by ``i0`` and the benefit held
    at ``SA``.  At :func:`t_entry` it is :func:`av0_pp_init`, which a point in force carries
    in, history that today's tables did not price, 0 on new business; 0 before it; and
    after it one cell a month, as in :mod:`~.FXWholeLife_JP_S`, each floor taking its
    operands where the value is a number and the value itself where it is NaN.
    """
    if t < t_entry():
        return 0.0
    if t == t_entry():
        return av0_pp_init()
    prev = av0_pp(t - 1)
    gross = prev + prem_to_av_pp(t - 1)
    maint = (maint_rate() / 12.0) * gross
    coi = 0.0
    if coi_charged():
        fund = gross - maint
        risk = sum_assured() - fund
        raw = coi_rate_mth(t - 1) * (risk if risk != risk else max(0.0, risk))
        coi = min(raw, fund if fund != fund else max(0.0, fund))
    return (gross - maint - coi) * (1.0 + guar_floor_mth())


def av0_pro_pp(t):
    """The prospective 予定利率 fund: what is needed at t to carry SA with no premiums.

    :mod:`~.FXWholeLife_JP_S`'s backward recursion, terminating at ``AV0(T) = SA``::

        AV0(t) = (AV0(t+1) / (1 + j0) + q_m(t) SA) / ((1 - mu/12)(1 + q_m(t)))

    written as one loop from the end of cover down to t, in its order, so that no chain
    runs forward of t (R2).  ``SA`` from ``t = proj_len()`` on; 0 before
    :func:`t_entry`.
    """
    if t < t_entry():
        return 0.0
    sa = sum_assured()
    g = 1.0 - maint_rate() / 12.0
    j0 = 1.0 + guar_floor_mth()
    charged = coi_charged()
    v = sa
    for u in range(proj_len() - 1, t - 1, -1):
        qm = coi_rate_mth(u) if charged else 0.0
        v = (v / j0 + qm * sa) / (g * (1.0 + qm))
    return v


def idb_pp(t):
    """IDB(t): the 増加死亡保険金額, the ratcheting death-benefit uplift.

    ``max(0, AV(t) - AV0(t))``, recomputed at each 月単位の契約応当日, and held at its
    running maximum where ``idb_ratchet`` is set: the uplift of the month before is
    ``idb_pp(t - 1)``, or at :func:`t_entry` :func:`idb_pp_init`, which a point in force
    carries in.  0 off the LEVEL shape, before issue and in the issue month.  Each
    ``max`` takes :mod:`~.FXWholeLife_JP_S`'s operands where the uplift is a number, and
    the uplift itself where it is NaN.
    """
    if is_single() or t < t_entry() or duration_mth(t) <= 0:
        return 0.0
    bench = av0_pro_pp(t) if is_prospective() else av0_pp(t)
    x = av_pp(t) - bench
    raw = x if x != x else max(0.0, x)
    if not idb_ratchet():
        return raw
    prev = idb_pp(t - 1) if t > t_entry() else idb_pp_init()
    return raw if raw != raw else max(prev, raw)


def benefit_pp(t):
    """DB(t): the death and 高度障害 benefit per policy in month t, in US dollars.

    ``SA + IDB(t)`` on the LEVEL shape; ``max(AV(t), CV(t))`` on the SINGLE shape, its
    operands in :mod:`~.FXWholeLife_JP_S`'s order where the surrender value is a number,
    and the surrender value itself where it is NaN.
    """
    if is_single():
        av = av_pp(t)
        cv = cv_pp(t)
        return cv if cv != cv else max(av, cv)
    return sum_assured() + idb_pp(t)


def surr_charge_rate(t):
    """sc(t): the 解約控除率 applying to a surrender at month t.

    7.0% in policy year 1 falling 0.7 percentage points per completed policy year to zero
    at policy month 120, on the policy clock, its floor taking
    :mod:`~.FXWholeLife_JP_S`'s operands where the rate is a number and the rate itself
    where it is NaN.  0 before issue.  A time-point value, read at the end of cover as
    :mod:`~.FXWholeLife_JP_S` reads it, where it is 0.
    """
    dm = duration_mth(t)
    if dm < 0 or dm >= data.surr_charge_months()[shape_code()]:      # noqa: F821
        return 0.0
    x = (float(data.surr_charge_start()[shape_code()])               # noqa: F821
         - float(data.surr_charge_step()[shape_code()]) * (dm // 12))  # noqa: F821
    return x if x != x else max(0.0, x)


def mva_rem(t):
    """rem(t): the years remaining in the current 積立利率適用期間; zero on the LEVEL shape
    and before issue.

    Each period restarts at its 積立利率計算基準日 on the policy clock, ``duration_mth(t)``
    a multiple of the period's months.
    """
    if not is_single() or rate_period_y() <= 0 or duration_mth(t) < 0:
        return 0.0
    return rate_period_y() - (duration_mth(t) % (12 * rate_period_y())) / 12.0


def mva_rate(t):
    """mva(t): the 市場価格調整率 at month t; **not** a charge, and it can be negative.

    ``1 - (1 + (Delta(t) + A) / (1 + r0)) ^ (-d rem(t))``, the **[std]** reconstruction
    of the published 15-year rate table.  Zero on the LEVEL shape, before issue, on an
    積立利率計算基準日 and inside a one-year period.  A time-point value, read at the end of
    cover as :mod:`~.FXWholeLife_JP_S` reads it, where it need not be zero.

    Python's float power raises ``OverflowError`` past the largest float, where C's
    ``pow`` gives an infinity, so where the power is infinite from a finite base the cell
    calls Python's own, which raises the platform's message in a compiled model as in
    modelx (USLIB-SEC-PLAN.md, *Record -- M22*).  :func:`proj_len` refuses a base at 0 or
    below, where the power is complex.
    """
    if not is_single() or rate_period_y() <= 1 or duration_mth(t) < 0:
        return 0.0
    if duration_mth(t) % (12 * rate_period_y()) == 0:
        return 0.0
    a = float(data.mva_spread()[shape_code()])                       # noqa: F821
    r0 = float(data.mva_base_rate()[shape_code()])                   # noqa: F821
    d = float(data.mva_damping()[shape_code()])                      # noqa: F821
    base = 1.0 + (mva_delta(t) + a) / (1.0 + r0)
    n = -d * mva_rem(t)
    factor = base ** n
    if factor - factor != 0.0 and base - base == 0.0:
        raise float.__pow__(base, n)
    return 1.0 - factor


def low_cv_rate(t):
    """kl(t): the 低解約返戻金割合 at month t; 1.00 unless the 特則 is in force.

    0.70 while four or more premium-paying years remain, stepping to 0.775, 0.85 and
    0.925 at three, two and one, and to 1.00 from 払込満了, the remaining count rounded
    **up** to whole years, on the policy clock.  1 before issue.  The one cell that reads
    ``Data.low_cv_array``, at the shape's row and ``min(years, 4)``: the column of
    :mod:`~.FXWholeLife_JP_S`'s item ``low_cv_%d`` at one to three years, and of
    ``low_cv_ge4`` from four, ``years`` being 1 or more wherever a premium-paying month
    is left.
    """
    if not low_cv() or duration_mth(t) < 0:
        return 1.0
    left = prem_months_eff() - duration_mth(t)
    if left <= 0:
        return 1.0
    years = -(-left // 12)
    return float(data.low_cv_array()[shape_code(), min(years, 4)])   # noqa: F821


def cv_pp(t):
    """CV(t): the payable 解約返戻金 per policy at month t, ``AV(t) (1 - mva(t) - sc(t))
    kl(t)``; 0 before issue, where the fund is."""
    return av_pp(t) * (1.0 - mva_rate(t) - surr_charge_rate(t)) * low_cv_rate(t)


def fx_rate(t):
    """e(t): the reference TTM in month t, yen per US$1, on the **valuation** clock.

    The model point's own ``fx_ttm``, held flat, unless ``fx_path`` is set, in which case
    the point's path of ``fx_path_sec.csv``, ``fx_path_id``, read as a step function: the
    level at the last month at or before t, its last level carried forward (D7).
    :mod:`~.FXWholeLife_JP_S` reads its path by policy year; the twins read it at month
    ``12 (y - 1)``, and a restated point a copy re-based to its month.  0 before issue,
    where no premium or benefit crosses.  The one cell that reads ``Data.fx_path_array``,
    at the path's row, :func:`fx_path_code`, and the month, read at ``Data.fx_path_last``
    from there on, ``read_last_mth``, 1,489, the last month any frame reads, to which the
    level in force there is carried: a month before the path's first,
    ``Data.fx_path_first``, is refused, naming the point, where
    :mod:`~.FXWholeLife_JP_S`'s step function found no level and raised ``IndexError``.
    :func:`proj_len` refuses a path starting after the point's first month on the books
    before a report reads a rate, so the refusal is met only where the cell is asked on
    its own.  It also refuses a point whose frame reaches a month past ``read_last_mth``
    at which the path's level moves, ``Data.fx_path_beyond``, so that no frame reads a
    level here that :mod:`~.FXWholeLife_JP_S`'s step function would not.  Asked on its own
    past ``read_last_mth``, which no frame reads, it reads the level held there, where
    the step function would read a row the file gives past it, which ``Data`` holds
    nowhere.
    """
    if t < t_entry():
        return 0.0
    if not fx_path():
        return fx_ttm()
    m = min(t, data.fx_path_last())                                  # noqa: F821
    if m < data.fx_path_first()[fx_path_code()]:                     # noqa: F821
        raise ValueError(f"point_id {point_id()}: fx_path_sec.csv's path has no level at "
                         f"month {t}")
    return float(data.fx_path_array()[fx_path_code(), m])            # noqa: F821


def premium_jpy0():
    """P_jpy0: the yen the policyholder actually paid for the contract.

    :func:`premium_jpy0_init` on a point in force, history at the TTM of the issue date,
    which no Reference of today's gives; on new business the single premium converted at
    the 入金用為替レート of its issue month, ``e(t_entry()) + s``.  0 on the LEVEL shape,
    whose single premium is.
    """
    if duration_mth_init() > 0:
        return premium_jpy0_init()
    return single_premium() * (fx_rate(t_entry()) + (fx_spread() if yen_in() else 0.0))


def target_amount_jpy():
    """The 目標額 in yen: ``g`` times the yen premium paid."""
    return target_g() * premium_jpy0()


def target_hit(t):
    """Whether the yen-converted 解約返戻金 has reached the 目標額 at month t.

    The test is on :func:`cv_pp`, after FX and after the 市場価格調整, and it does not
    apply inside the one-year dead zone, ``duration_mth(t)`` below
    ``target_dead_zone_mths``, on the policy clock.
    """
    if not target_on() or duration_mth(t) < target_dead_zone_mths:  # noqa: F821
        return False
    out = fx_rate(t) - (fx_spread() if yen_out() else 0.0)
    return bool(cv_pp(t) * out >= target_amount_jpy())


def target_month():
    """The first month of the frame at which the 目標値 is reached, or ``proj_len() + 1``
    if never.

    A month of the valuation clock, scanned from :func:`t_entry` to ``proj_len()``: the
    months inside the dead zone hold no hit, and a point in force has not converted, which
    :func:`proj_len` holds.  A loop over per-policy values, with no count, read forward
    from every count cell that tests it (R2).
    """
    if not target_on():
        return proj_len() + 1
    for t in range(t_entry(), proj_len() + 1):
        if target_hit(t):
            return t
    return proj_len() + 1


def apl_intercept(t):
    """Whether the 自動振替貸付 can carry the premium falling due in month t.

    True while the module is on, the month is in cover, a premium is due on the policy
    clock, and the net surrender value — the 解約返戻金 less the advance already
    outstanding — covers it.
    """
    if not apl_on() or not is_active(t) or duration_mth(t) >= prem_months_eff():
        return False
    return bool(cv_pp(t) - loan_pp(t) >= prem_due_pp(t))


def pols_apl_new(t):
    """The policies whose premium the 自動振替貸付 advances at the end of month t: the
    non-payment share of the paying cohort's surrenders, **[std]**."""
    if not apl_intercept(t):
        return 0.0
    return (pols_payer(t) * (1.0 - mort_rate_mth(t)) * lapse_rate_mth(t)
            * apl_nonpay_share)                                      # noqa: F821


def pols_if_init():
    """l_p(0): the paying policies in force at the valuation date, before any month-0 event.

    ``policy_count()`` for a point already in force at ``t = 0``
    (``duration_mth_init() > 0``), and 0 for one issued at or after it, whose policies
    enter the paying strand through :func:`pols_new_biz` in the issue month instead, as in
    ``basiclife.BasicTerm_SE``.  The 自動振替貸付 cohort a point in force carries is
    counted beside it, by :func:`pols_if_apl_init`.
    """
    return policy_count() if duration_mth_init() > 0 else 0.0


def pols_new_biz(t):
    """The number of policies issued in month t: ``policy_count()`` in the issue month.

    The issue month is the one with ``duration_mth(t) == 0``: ``t = 0`` for a point issued
    at the valuation date, ``t = k`` for one issued ``k`` months later.  A point already in
    force at the valuation date has none.  New business enters the paying strand.
    """
    return policy_count() if duration_mth(t) == 0 else 0.0


def pols_payer(t):
    """l_p(t): the policies in force at the start of month t that pay their own premium.

    At :func:`t_entry`, :func:`pols_if_init` plus the month's new business, one of which is
    0; after it ``l_p(t) = l_p(t - 1) (1 - q_m) (1 - w_m)``, the intercepted non-payers
    moving out into :func:`pols_if_apl` rather than lapsing.  It reads the month before
    **first** and forms its decrements in :mod:`~.FXWholeLife_JP_S`'s operations, in its
    order, so the same floats, one cell a month.  0 before ``t_entry()``, from
    :func:`end_mth` on, and from :func:`target_month` on, where the contract has left the
    dollar ledger.
    """
    if t < t_entry() or duration_mth(t) >= end_mth():
        return 0.0
    if t == t_entry():
        return pols_if_init() + pols_new_biz(t)
    if t >= target_month():
        return 0.0
    s = t - 1
    return pols_payer(s) * (1.0 - mort_rate_mth(s)) * (1.0 - lapse_rate_mth(s))


def pols_if_apl(t):
    """l_a(t): the policies in force at the start of month t carried by the 自動振替貸付.

    At :func:`t_entry`, :func:`pols_if_apl_init`, 0 on new business; after it the cohort's
    survivors of mortality and of the *voluntary* part of the surrender rate, plus the
    month's intercepted non-payers, :func:`pols_apl_new`, one cell a month.  0 unless
    ``apl_on``, before ``t_entry()``, from :func:`end_mth` on and from
    :func:`target_month` on.
    """
    if not apl_on() or t < t_entry() or duration_mth(t) >= end_mth():
        return 0.0
    if t == t_entry():
        return pols_if_apl_init()
    if t >= target_month():
        return 0.0
    s = t - 1
    surv = (pols_if_apl(s) * (1.0 - mort_rate_mth(s))
            * (1.0 - lapse_rate_mth(s)
               * (1.0 - apl_nonpay_share)))                          # noqa: F821
    return surv + pols_apl_new(s)


def loan_total(t):
    """The aggregate 自動振替貸付 advance outstanding at the start of month t.

    At :func:`t_entry`, ``loan_pp_init() * pols_if_apl_init()``, the cohort's average
    advance times its count; after it the advances of the month before accumulated at
    ``apl_int_rate`` and decremented with the cohort that owes them, entrants bringing no
    balance, one cell a month, as in :mod:`~.FXWholeLife_JP_S`.  0 unless ``apl_on``,
    before ``t_entry()``, from :func:`end_mth` on and from :func:`target_month` on.
    """
    if not apl_on() or t < t_entry() or duration_mth(t) >= end_mth():
        return 0.0
    if t == t_entry():
        return loan_pp_init() * pols_if_apl_init()
    if t >= target_month():
        return 0.0
    s = t - 1
    advanced = loan_total(s) + prem_due_pp(s) * pols_if_apl(s)
    rate = (1.0 + apl_int_rate) ** (1.0 / 12.0)                      # noqa: F821
    return (advanced * rate * (1.0 - mort_rate_mth(s))
            * (1.0 - lapse_rate_mth(s)
               * (1.0 - apl_nonpay_share)))                          # noqa: F821


def loan_pp(t):
    """The average 自動振替貸付 advance per policy in the APL cohort at month t: the total
    over the cohort, 0 where the cohort is."""
    n = pols_if_apl(t)
    return loan_total(t) / n if n > 0.0 else 0.0


def pols_if(t):
    """l(t): the policies in force at the **start** of month t, new business in.

    ``pols_payer(t) + pols_if_apl(t)``, the weight on every cash flow of the same
    ``result_cf()`` row.  0 before issue, and at ``t = proj_len()``, where every policy has
    left by death, by surrender or through the target conversion.
    """
    return pols_payer(t) + pols_if_apl(t)


def pols_if_at(t, timing):
    """The policies in force at a point inside month t.

    ``BEF_NB``
        the count carried in from month t - 1, before month t's new business:
        :func:`pols_if` or, at :func:`t_entry`, ``pols_if_init() +
        pols_if_apl_init()``.  0 before ``t_entry()`` and from :func:`end_mth` on.

    ``BEF_DECR``
        l(t), the start of the month, new business in; the same number as
        :func:`pols_if` and the weight on that month's cash flows.

    ``BEF_LAPSE``
        after deaths, before surrenders — **death before surrender**
        **[std order]** — the population surrenders are taken from; 0 outside
        cover, before any rate is read.

    ``AFT_DECR``
        the end-of-month state, the count carried into month t + 1 before its
        new business, ``pols_if_at(t + 1, BEF_NB)``.

    These are int References, ``BEF_NB`` 0 to ``AFT_DECR`` 3, named as
    :mod:`~.FXWholeLife_JP_S`'s strings (the Space docstring's *Codes*); any other timing
    raises, ``invalid timing``, the fund's five among them, with a constant message.
    """
    if timing == BEF_NB:                                             # noqa: F821
        if t < t_entry() or duration_mth(t) >= end_mth():
            return 0.0
        return pols_if_init() + pols_if_apl_init() if t == t_entry() else pols_if(t)
    if timing == BEF_DECR:                                           # noqa: F821
        return pols_if(t)
    if timing == BEF_LAPSE:                                          # noqa: F821
        if not is_active(t):
            return 0.0
        return pols_if(t) * (1.0 - mort_rate_mth(t))
    if timing == AFT_DECR:                                           # noqa: F821
        return pols_if_at(t + 1, BEF_NB)                             # noqa: F821
    raise ValueError("invalid timing")


def pols_death(t):
    """D(t) = l(t) q_m(t): expected death and 高度障害 claims at the end of month t; 0
    outside cover, before any rate is read."""
    if not is_active(t):
        return 0.0
    return pols_if(t) * mort_rate_mth(t)


def pols_lapse(t):
    """S(t): expected surrenders at the end of month t, on the survivors of mortality.

    The paying cohort surrenders at the full monthly rate, less whatever the 自動振替貸付
    intercepts; the APL cohort surrenders at the voluntary part only.  Does **not**
    include the policies leaving through a target conversion, :func:`pols_target`.  0
    outside cover, before any rate is read.
    """
    if not is_active(t):
        return 0.0
    w = lapse_rate_mth(t)
    keep = apl_nonpay_share if apl_intercept(t) else 0.0             # noqa: F821
    payer = pols_payer(t) * (1.0 - mort_rate_mth(t)) * w * (1.0 - keep)
    apl = (pols_if_apl(t) * (1.0 - mort_rate_mth(t)) * w
           * (1.0 - apl_nonpay_share))                               # noqa: F821
    return payer + apl


def pols_target(t):
    """The policies leaving the dollar ledger at the end of month t on a target hit.

    Non-zero in exactly one month, ``target_month() - 1``, where every survivor of that
    month's decrements converts or surrenders, the election the model point makes.  0
    outside cover.
    """
    if not target_on() or t != target_month() - 1 or not is_active(t):
        return 0.0
    return pols_if(t) - pols_death(t) - pols_lapse(t)


def premiums(t):
    """Premium income at the start of month t, an inflow, on :func:`pols_payer`: a policy
    whose premium the 自動振替貸付 advances pays the insurer nothing.  0 outside cover."""
    if not is_active(t):
        return 0.0
    return prem_due_pp(t) * pols_payer(t)


def claims(t, kind):
    """Benefit outgo at the end of month t, by kind.

    ``DEATH``
        ``DB(t) D(t)``, the death and 高度障害 benefit.  The APL cohort's
        payment is net of the advance outstanding, floored at zero.

    ``LAPSE``
        ``CV(t+1) S(t)``, the surrender benefit, valued after that month's
        interest and net of any APL advance, floored at zero; where the target
        election is ``"surrender"`` the policies leaving on the hit are paid
        here as well.

    ``ALL``
        the two kinds' total, :mod:`~.FXWholeLife_JP_S`'s ``claims(t)``, whose
        ``kind=None`` adds the two left to right, ``DEATH`` first: a sum of
        two, the same float in either order of the additions ``sum`` would
        make, written as :mod:`~.FXWholeLife_JP_S` writes it.

    Each floor takes :mod:`~.FXWholeLife_JP_S`'s operands where the value net of the
    advance is a number, and that value itself where it is NaN.  0 outside cover, before
    any rate is read.  These are int References, ``DEATH`` 0, ``LAPSE`` 1 and ``ALL`` 2,
    named as :mod:`~.FXWholeLife_JP_S`'s strings (the Space docstring's *Codes*).  Any
    other kind raises ``invalid kind``, one constant message, in every month, before the
    guard of cover is read, as ``WholeLife_JP_SEC``'s does since its C step (M4).  That
    departs from :mod:`~.FXWholeLife_JP_S`, which reads ``t >= proj_len()`` first and
    returns 0.0 there for any kind, and in the frame raises ``invalid kind: <kind>``,
    naming the kind.
    """
    if kind == ALL:                                                  # noqa: F821
        return claims(t, DEATH) + claims(t, LAPSE)                   # noqa: F821
    if kind != DEATH and kind != LAPSE:                              # noqa: F821
        raise ValueError("invalid kind")
    if not is_active(t):
        return 0.0
    qm = mort_rate_mth(t)
    if kind == DEATH:                                                # noqa: F821
        gross = benefit_pp(t) * pols_payer(t) * qm
        x = benefit_pp(t) - loan_pp(t)
        net = (x if x != x else max(0.0, x)) * pols_if_apl(t) * qm
        return gross + net
    w = lapse_rate_mth(t)
    keep = apl_nonpay_share if apl_intercept(t) else 0.0             # noqa: F821
    payer = pols_payer(t) * (1.0 - qm) * w * (1.0 - keep)
    apl = (pols_if_apl(t) * (1.0 - qm) * w
           * (1.0 - apl_nonpay_share))                               # noqa: F821
    x = cv_pp(t + 1) - loan_pp(t)
    out = cv_pp(t + 1) * payer + (x if x != x else max(0.0, x)) * apl
    if is_surrender():
        out = out + cv_pp(t + 1) * pols_target(t)
    return out


def conversions(t):
    """The 解約返戻金 leaving the dollar ledger on a 目標値 conversion at the end of month t.

    Zero unless the target election is ``"convert"``; the yen whole life it becomes is out
    of scope, so its value is booked out at the conversion date **[std]**.  0 outside
    cover.
    """
    if not is_convert() or not is_active(t):
        return 0.0
    return cv_pp(t + 1) * pols_target(t)


def inflation_factor(t):
    """The expense inflation factor in month t, ``(1 + pi)^(t // 12)`` **[std]**, pi = 1%.

    On the **valuation** clock: ``t`` counts months from the valuation date, so the
    maintenance expense it inflates is in valuation-date terms, whatever the policy's age,
    and every point of a block inflates alike, stepping on each anniversary of the
    valuation date (D7).  :mod:`~.FXWholeLife_JP_S`'s text, its clock moved; on a point
    issued at ``t = 0`` the two are the same.

    The exponent is a whole number of years, so the power is real whatever the base.
    Python's float power raises ``OverflowError`` past the largest float, where C's ``pow``
    gives an infinity, so where the power is infinite from a finite base the cell calls
    Python's own, which raises the platform's message in a compiled model as in modelx
    (USLIB-SEC-PLAN.md, *Record -- M22*); modelx never reaches the call, its own power
    raising first.  From a base that is not a finite number the power carries the NaN or
    the infinity on.
    """
    base = 1.0 + inflation_rate                                      # noqa: F821
    n = t // 12
    factor = base ** n
    if factor - factor != 0.0 and base - base == 0.0:
        raise float.__pow__(base, n)
    return factor


def claim_expenses(t):
    """ec D(t): the claim handling expense on the month's death claims **[std]**, US$150 a
    claim, uninflated, its own column; 0 outside cover."""
    if not is_active(t):
        return 0.0
    return expense_claim * pols_death(t)                             # noqa: F821


def expenses(t):
    """Acquisition and maintenance expense in month t **[std]**, in US dollars.

    Acquisition expense of US$300 per policy issued, ``expense_acq * pols_new_biz(t)``, in
    the issue month: never for a point already in force, and not inflated, as in
    ``basiclife.BasicTerm_SE``; :mod:`~.FXWholeLife_JP_S` charges it on the count at
    ``t = 0``, which on a point issued then is the count issued.  Then US$60 a year per
    policy in force, inflating on the valuation clock, accrued monthly for life.  The claim
    expense is :func:`claim_expenses`.  0 outside cover.
    """
    if not is_active(t):
        return 0.0
    acq = expense_acq * pols_new_biz(t)                              # noqa: F821
    maint = (expense_maint / 12.0) * inflation_factor(t) * pols_if(t)  # noqa: F821
    return acq + maint


def commissions(t):
    """Commission outgo in month t **[std]**, in US dollars.

    LEVEL: 90% of the annualized premium per policy issued, on :func:`pols_new_biz`, in
    the issue month, then 3% of premium income in policy months from
    ``comm_renewal_start``, 12, to 払込満了.  SINGLE: 5.5% of the single premium per policy
    issued, then a 継続手数料 of 0.75% p.a. of the account value in the first
    ``comm_trail_years``, 7, policy years.  Each window on the policy clock; a point in
    force pays no initial commission, which :mod:`~.FXWholeLife_JP_S` charges on the count
    at ``t = 0``.  0 outside cover.
    """
    if not is_active(t):
        return 0.0
    dm = duration_mth(t)
    if is_single():
        init = (comm_init_single_rate * single_premium()             # noqa: F821
                * pols_new_biz(t))
        trail = 0.0
        if dm < 12 * comm_trail_years:                               # noqa: F821
            trail = (comm_trail_rate / 12.0) * av_pp(t) * pols_if(t)  # noqa: F821
        return init + trail
    init = (comm_init_rate * 12.0 * premium_mth_pp()                 # noqa: F821
            * pols_new_biz(t))
    renew = 0.0
    if comm_renewal_start <= dm < prem_months_eff():                 # noqa: F821
        renew = comm_renewal_rate * premiums(t)                      # noqa: F821
    return init + renew


def net_cf(t):
    """CF(t): the net cash flow of month t, **income positive**, in US dollars.

    Premiums less death and 高度障害 claims, surrender benefits, any target conversion,
    claim expense, acquisition and maintenance expense and commission.  The three
    account-value charges are internal transfers from the 積立金 and are **not** in it.
    """
    return (premiums(t) - claims(t, ALL) - conversions(t)            # noqa: F821
            - claim_expenses(t) - expenses(t) - commissions(t))


def benefits_usd(t):
    """The total policyholder payment in month t: claims plus any target conversion, the
    quantity that crosses the currency boundary outbound, at ``e - s``."""
    return claims(t, ALL) + conversions(t)                           # noqa: F821


def premiums_jpy(t):
    """Premium income in month t translated at the 入金用為替レート, ``e(t) + s``, where the
    円入金特約 is attached, else at the plain TTM."""
    return premiums(t) * (fx_rate(t) + (fx_spread() if yen_in() else 0.0))


def benefits_jpy(t):
    """Benefit outgo in month t translated at the 支払用為替レート, ``e(t) - s``, where the
    円支払特約 is attached, else at the plain TTM."""
    return benefits_usd(t) * (fx_rate(t) - (fx_spread() if yen_out() else 0.0))


def expenses_jpy(t):
    """Expense and commission outgo in month t translated at the plain TTM: the insurer's
    own costs never meet the spread."""
    return (claim_expenses(t) + expenses(t) + commissions(t)) * fx_rate(t)


def net_cf_jpy(t):
    """The yen ledger of month t: **three translations, not one**,
    ``premiums_jpy - benefits_jpy - expenses_jpy``."""
    return premiums_jpy(t) - benefits_jpy(t) - expenses_jpy(t)


def fx_spread_jpy(t):
    """The insurer's 為替手数料 spread income in month t, ``s x (premiums + benefits)``
    over the legs that actually convert, published as its own column."""
    legs = 0.0
    if yen_in():
        legs = legs + premiums(t)
    if yen_out():
        legs = legs + benefits_usd(t)
    return fx_spread() * legs


def check_pols_roll_fwd_resid(t):
    """The in-force roll-forward residual in month t; zero everywhere.

    ``l(t) - l'(t + 1) - D(t) - S(t) - target(t)``, where ``l'(t + 1)`` is the count
    carried into month t + 1 before its new business, ``pols_if_at(t + 1, BEF_NB)``,
    which is no part of month t's movement: a point issued in month t + 1 would otherwise
    appear to gain lives in month t from nowhere.  On a point issued at the valuation date
    it is :mod:`~.FXWholeLife_JP_S`'s residual.
    """
    return (pols_if(t) - pols_if_at(t + 1, BEF_NB) - pols_death(t)    # noqa: F821
            - pols_lapse(t) - pols_target(t))


def check_pols_roll_fwd():
    """True when every policy leaves by a named decrement and none is lost.

    :mod:`~.FXWholeLife_JP_S`'s three conditions: no count is left at ``t = proj_len()``,
    the frame's decrements sum to the count on the books, ``pols_if_init() +
    pols_if_apl_init()`` and the month's new business, and the roll-forward closes in
    every month.  The tolerance is ``roll_fwd_tol`` times ``max(policy_count() +
    pols_if_apl_init(), 1)``, every count the residual's terms carry, since the residual
    rounds on that many policies; at one policy or fewer it is
    :mod:`~.FXWholeLife_JP_S`'s.  Each comparison is written so that a residual that is
    not a number fails it.
    """
    tol = roll_fwd_tol * max(policy_count() + pols_if_apl_init(), 1.0)  # noqa: F821
    if not abs(pols_if(proj_len())) <= tol:
        return False
    books = pols_if_init() + pols_if_apl_init() + pols_new_biz(t_entry())
    if not abs(pols_exit_total() - books) <= tol:
        return False
    return all(abs(check_pols_roll_fwd_resid(t)) <= tol
               for t in range(proj_len()))


def pols_exit_total():
    """Every exit of the frame, ``sum(D(t) + S(t) + target(t) for t in range(T))``: the
    count :func:`check_pols_roll_fwd` holds to the count on the books.

    :mod:`~.FXWholeLife_JP_S` takes the total with Python's ``sum``, which compensates
    from Python 3.12, Neumaier's improvement of Kahan's summation, and a compiled cell
    cannot call it; so the loop is written out, over the months in
    :mod:`~.FXWholeLife_JP_S`'s order, from 0.0, each month's three exits added left to
    right as :mod:`~.FXWholeLife_JP_S`'s generator adds them: the error of each addition
    carried and added back at the end where it is a finite number other than zero,
    ``abs(c) <= 1.7976931348623157e308``, the largest double, so that the total is
    ``sum``'s float, bit for bit, and compiled it is C on doubles, added in the order
    written.
    """
    total = 0.0
    c = 0.0
    for t in range(proj_len()):
        x = pols_death(t) + pols_lapse(t) + pols_target(t)
        z = total + x
        if abs(total) >= abs(x):
            c = c + ((total - z) + x)
        else:
            c = c + ((x - z) + total)
        total = z
    if c != 0.0 and abs(c) <= 1.7976931348623157e308:
        total = total + c
    return total


def check_av_roll_fwd_resid(t):
    """The account-value roll-forward residual in month t; zero everywhere.

    ``AV(t+1) - [(AV(t) + P - C_init - C_maint - C_coi)(1 + j) + 特別積立金(t+1)]``,
    rebuilt from the charge cells, against :func:`av_pp`, which forms the month itself.
    """
    built = (av_pp_at(t, AFT_PREM) - charge_maint(t) - charge_coi(t)) \
        * (1.0 + credit_rate_mth()) + special_reserve_pp(t + 1)      # noqa: F821
    return av_pp(t + 1) - built


def check_av_roll_fwd():
    """True when the 積立金 recursion closes in every month of the frame.

    A per-policy check, carrying no count: :mod:`~.FXWholeLife_JP_S`'s tolerance,
    ``roll_fwd_tol`` times ``max(1, SA)``.
    """
    tol = roll_fwd_tol * max(1.0, sum_assured())                     # noqa: F821
    return all(abs(check_av_roll_fwd_resid(t)) <= tol
               for t in range(proj_len()))


def check_cv_ledger_resid(t):
    """The surrender-benefit ledger residual in month t; zero everywhere.

    :func:`claims` ``(t, LAPSE)`` less an independent rebuild of it from ``CV(t+1)``,
    the decrement split and the APL advance, :mod:`~.FXWholeLife_JP_S`'s: a surrender
    value that is NaN reaches the residual through ``cv * pols_lapse(t)``, whatever the
    advance's ``min`` holds.  0 outside cover.
    """
    if not is_active(t):
        return 0.0
    cv = cv_pp(t + 1)
    apl_exit = (pols_if_apl(t) * (1.0 - mort_rate_mth(t)) * lapse_rate_mth(t)
                * (1.0 - apl_nonpay_share))                          # noqa: F821
    built = cv * pols_lapse(t) - min(loan_pp(t), cv) * apl_exit
    if is_surrender():
        built = built + cv * pols_target(t)
    return claims(t, LAPSE) - built                                  # noqa: F821


def check_cv_ledger():
    """True when the surrender benefit equals ``CV(t+1)`` times the exits in every month.

    The tolerance is :mod:`~.FXWholeLife_JP_S`'s, ``roll_fwd_tol`` times ``max(1, SA)``,
    times ``max(policy_count() + pols_if_apl_init(), 1)``: dollar amounts on that many
    policies, which at 10**10 policies round past the unscaled tolerance.
    """
    tol = (roll_fwd_tol * max(1.0, sum_assured())                    # noqa: F821
           * max(policy_count() + pols_if_apl_init(), 1.0))
    return all(abs(check_cv_ledger_resid(t)) <= tol
               for t in range(proj_len()))


def check_net_cf_resid(t):
    """The cash-flow ledger residual in month t; zero everywhere.

    :func:`net_cf` less the sum of the columns ``result_cf()`` publishes, the premium
    rebuilt from the part reaching the fund and the 契約初期費用, which would catch an
    account-value charge leaking into the cash flow.
    """
    gross = (prem_to_av_pp(t) + charge_init(t)) * pols_payer(t)
    built = (gross - claims(t, DEATH) - claims(t, LAPSE)             # noqa: F821
             - conversions(t) - claim_expenses(t) - expenses(t)
             - commissions(t))
    return net_cf(t) - built


def check_net_cf():
    """True when the published columns add to :func:`net_cf` in every month of the frame.

    The tolerance is ``roll_fwd_tol`` times ``max(1, SA)``, times ``max(policy_count() +
    pols_if_apl_init(), 1)``.
    """
    tol = (roll_fwd_tol * max(1.0, sum_assured())                    # noqa: F821
           * max(policy_count() + pols_if_apl_init(), 1.0))
    return all(abs(check_net_cf_resid(t)) <= tol for t in range(proj_len()))


def check_fx_ledger_resid(t):
    """The yen-ledger residual in month t; zero everywhere:
    ``net_cf_jpy(t) - [net_cf(t) e(t) + fx_spread_jpy(t)]``."""
    return net_cf_jpy(t) - (net_cf(t) * fx_rate(t) + fx_spread_jpy(t))


def check_fx_ledger():
    """True when the three-rate yen translation closes in every month of the frame.

    The tolerance is ``roll_fwd_tol`` times ``max(1, SA e)``, ``e`` the rate of the
    point's first month on the books, times ``max(policy_count() + pols_if_apl_init(),
    1)``: :mod:`~.FXWholeLife_JP_S`'s check fails on point 4 at 10**8 policies.
    """
    tol = (roll_fwd_tol * max(1.0, sum_assured() * fx_rate(t_entry()))  # noqa: F821
           * max(policy_count() + pols_if_apl_init(), 1.0))
    return all(abs(check_fx_ledger_resid(t)) <= tol
               for t in range(proj_len()))


def result_cf():
    """Result table of cash flows, one row per month ``t = 0 .. proj_len() - 1``.

    Row 0 is the valuation month for every model point, so the frames of a block line up
    and sum row by row; a point issued after the valuation date has zeros until its issue
    month.  The columns are :mod:`~.FXWholeLife_JP_S`'s: ``pols_if`` is the start-of-month
    count, the weight on every cash flow on the same row; ``net_cf_jpy`` and
    ``fx_spread_jpy`` are the translation block; ``av_pp`` and ``cv_pp`` are stated at the
    **end** of the month, ``AV(t+1)`` and ``CV(t+1)``, where the surrender benefit on the
    same row is valued.
    """
    ts = list(range(proj_len()))
    return pd.DataFrame(                                             # noqa: F821
        {
            "pols_if": [pols_if(t) for t in ts],
            "premiums": [premiums(t) for t in ts],
            "claims_death": [claims(t, DEATH) for t in ts],          # noqa: F821
            "claims_lapse": [claims(t, LAPSE) for t in ts],          # noqa: F821
            "conversions": [conversions(t) for t in ts],
            "claim_expenses": [claim_expenses(t) for t in ts],
            "expenses": [expenses(t) for t in ts],
            "commissions": [commissions(t) for t in ts],
            "net_cf": [net_cf(t) for t in ts],
            "net_cf_jpy": [net_cf_jpy(t) for t in ts],
            "fx_spread_jpy": [fx_spread_jpy(t) for t in ts],
            "av_pp": [av_pp(t + 1) for t in ts],
            "cv_pp": [cv_pp(t + 1) for t in ts],
        },
        index=pd.Index(ts, name="t"),                                # noqa: F821
    )


def result_pols():
    """Result table of policy counts and decrement rates, one row per month.

    :mod:`~.FXWholeLife_JP_S`'s columns, with ``pols_new_biz``, the part of ``pols_if``
    issued in month t, second, as ``basiclife.BasicTerm_SE``'s ``result_pols`` sets it.
    The rates are 0 outside cover, where the model evaluates no rate.
    """
    ts = list(range(proj_len()))
    return pd.DataFrame(                                             # noqa: F821
        {
            "pols_if": [pols_if(t) for t in ts],
            "pols_new_biz": [pols_new_biz(t) for t in ts],
            "pols_payer": [pols_payer(t) for t in ts],
            "pols_if_apl": [pols_if_apl(t) for t in ts],
            "pols_death": [pols_death(t) for t in ts],
            "pols_lapse": [pols_lapse(t) for t in ts],
            "pols_target": [pols_target(t) for t in ts],
            "loan_pp": [loan_pp(t) for t in ts],
            "mort_rate": [mort_rate(t) if is_active(t) else 0.0 for t in ts],
            "lapse_rate": [lapse_rate(t) if is_active(t) else 0.0 for t in ts],
        },
        index=pd.Index(ts, name="t"),                                # noqa: F821
    )


def result_av():
    """Result table of the account-value and surrender layers, one row per month.

    The per-policy state, carrying no survivorship, at the **start** of each month: the
    fund, its 予定利率 benchmark and the uplift measured against it, the three charges,
    and the three factors that stand between the 積立金 and the 解約返戻金.
    """
    ts = list(range(proj_len()))
    return pd.DataFrame(                                             # noqa: F821
        {
            "av_pp": [av_pp(t) for t in ts],
            "av0_pp": [av0_pp(t) for t in ts],
            "idb_pp": [idb_pp(t) for t in ts],
            "benefit_pp": [benefit_pp(t) for t in ts],
            "charge_init": [charge_init(t) for t in ts],
            "charge_maint": [charge_maint(t) for t in ts],
            "charge_coi": [charge_coi(t) for t in ts],
            "mva_rate": [mva_rate(t) for t in ts],
            "surr_charge_rate": [surr_charge_rate(t) for t in ts],
            "low_cv_rate": [low_cv_rate(t) for t in ts],
            "cv_pp": [cv_pp(t) for t in ts],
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

BEF_PREM = 4

AFT_PREM = 5

AFT_CHARGE_MAINT = 6

AFT_CHARGE = 7

AFT_INT = 8

DEATH = 0

LAPSE = 1

ALL = 2

issue_age_min_level = 6

issue_age_max_level = 80

issue_age_min_single = 0

issue_age_max_single = 90

omega_age_max = 113

rate_period_y_min = 15

rate_period_y_max = 15

roll_fwd_tol = 1e-9

target_dead_zone_mths = 12.0

dyn_lapse_beta = 2.0

dyn_lapse_floor = 0.5

dyn_lapse_cap = 2.5

apl_nonpay_share = 0.30

apl_int_rate = 0.0275

apl_int_rate_max = 0.08

expense_acq = 300.0

expense_maint = 60.0

expense_claim = 150.0

inflation_rate = 0.01

comm_init_rate = 0.90

comm_renewal_rate = 0.03

comm_renewal_start = 12.0

comm_init_single_rate = 0.055

comm_trail_rate = 0.0075

comm_trail_years = 7.0

pd = ("Module", "pandas")
