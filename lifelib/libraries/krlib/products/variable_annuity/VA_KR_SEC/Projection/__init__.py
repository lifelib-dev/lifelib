# modelx: pseudo-python
# This file is part of a modelx model.
# It can be imported as a Python module, but functions defined herein
# are model formulas and may not be executable as standard Python.

"""The by-contract projection of the :mod:`~.VA_KR_SEC` model; holds all formulas.

The Space is parameterized by ``idx``, the position of a model point in the table and in
every :mod:`~.VA_KR_SEC.Data` vector, as ``basiclife.BasicTerm_SC`` is: ``Projection[10]``
is an ItemSpace projecting the table's eleventh row, model point 11, :mod:`~.VA_KR_S`'s
anchor cell restated in force 12 months, and :func:`point_id` is its label::

    >>> Projection[10].result_cf()          # one row per month from the valuation date
    >>> Projection[10].result_av()          # the 계약자적립액 behind it
    >>> Projection[10].point_id()           # 11, the row's point_id
    >>> Projection.idx = 3                  # or switch the default, before it computes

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

This is :mod:`~.VA_KR_S` taught to run in force at a valuation date, as lifelib's
``basiclife.BasicTerm_SE`` extends ``basiclife.BasicTerm_S`` (KRLIB-SEC-PLAN.md §6.9), and
then made to compile, as ``basiclife.BasicTerm_SC`` is made from ``basiclife.BasicTerm_S``.
A formula of :mod:`~.VA_KR_S` is rewritten where it depends on where the projection starts,
where it must answer for a month outside cover, where it read a policy month as ``t``, or
where a floor or a cap would lose a NaN; every other formula is :mod:`~.VA_KR_S`'s own.
``products/variable_annuity/model-sec.md`` lists the rewritten cells with the reason for
each. Making it compile changed how each cell reads its inputs and spells its codes, and no
number: every model point attribute a projection cell uses is read as a number from a
``Data`` vector, every table as an array or a vector indexed by integers, every timing,
instant and kind is an int code (*Codes*, below), every text column is decoded into the
number a formula branches on, every loop over a fund set runs over the set's positions,
and every sum Python's ``sum`` took is written out as the loop ``sum`` runs.

.. rubric:: Two clocks

``t`` counts months from the **valuation date**, 0-based, the clock
``basiclife.BasicTerm_SE`` runs on: ``t = 0`` is the valuation month for every model point,
however old the contract, month ``t`` runs from time ``t`` to time ``t + 1``, and the frame
is ``t = 0 .. proj_len() - 1``, where :func:`proj_len` counts the months from the valuation
date to the end of the frame. Row ``t`` is the same month for every point, so the frames of
a block line up and sum row by row.

``duration_mth(t)`` counts **policy months**, the months since the 계약일 at time ``t``:
``duration_mth(t) = duration_mth_init() + t``, where :func:`duration_mth_init` is read from
the model point — positive for a contract in force at the valuation date, 0 for one issued
at it, ``-k`` for one issued ``k`` months later, at most ten years later. Everything
contractual reads it: the contractual 1-based label ``policy_year(t) = duration_mth(t) // 12
+ 1``, the attained 보험나이 ``age(t) = age_at_entry() + duration_mth(t) // 12``, the
completed years of the 해약공제 scale, the 납입기간 and every charge window, the 추가납입's
room, the 중도인출 and de-risking anniversaries and the ten-year cumulative cap, the
연금개시 at policy month :func:`t_ann`, the annuity's anniversaries and its 보증기간, and the
end of the frame at the table's terminal age. :func:`end_mth` is :mod:`~.VA_KR_S`'s frame
from issue on that clock, the policy month the frame ends at.

No input reads the valuation clock (KRLIB-SEC-PLAN.md §6.9, *Decided* 2; §9 item 4): the
model's two unit expenses are held level with no inflation **[std]**, and
``return_scenario.csv`` holds one constant annual gross return per scenario and fund, with
no month, so that it reads the same on either clock and needs no copy re-based to each row
(*Decided* 1).

On a point issued at ``t = 0`` the two clocks coincide and this model computes what
:mod:`~.VA_KR_S` computes: every cell the two share agrees at every argument
:mod:`~.VA_KR_S` evaluates in its sweep, but ``pols_if_init``, now the count already in
force at the valuation date, ``model_point``, a row of another table, and
:func:`result_pols`, which gains the month's new business beside the count.
``tests/test_model_conventions_kr.py`` asserts it cell by cell.

.. rubric:: Counts

``pols_if(t)`` is the count that weights row ``t``: ``pols_if_at(t, BEF_DECR)``, the
count carried in from ``t - 1`` (``BEF_NB``) plus the month's new business,
:func:`pols_new_biz`, before the month's decrements: contracts before the 연금개시, living
annuitants after it, as :mod:`~.VA_KR_S`'s ``pols_if`` is. A point in force at the valuation
date opens with :func:`pols_if_init`, its ``policy_count``; one issued at or after the
valuation date opens with none, and takes its ``policy_count`` as new business in its issue
month. The count carried in gives up the previous month's deaths, 해지 and, in the frame's
last month, the survivors carried out at the horizon, in :mod:`~.VA_KR_S`'s order, one cell
a month back to :func:`t_entry`, the first month on the books; nothing is counted before
issue, where every count, and so every cash flow, is zero. :mod:`~.VA_KR_S`'s three timings
are kept, ``BEF_DECR``, ``BEF_LAPSE`` and ``AFT_DECR``, and ``BEF_NB`` is the one running in
force adds. Every survivor of the frame's last month leaves through
:func:`pols_maturity`, so the count carried into ``t = proj_len()``, the month after the
frame, is 0.0, as :mod:`~.VA_KR_S`'s ``pols_if(proj_len())`` is.

Beside it, :func:`pols_annuitised` is the count that reached the 연금개시, owed each
instalment of the 보증기간 whether its annuitant lives or not: a count beside
``policy_count``, never a ratio to it (KRLIB-SEC-PLAN.md §9 item 13). On a point valued
after its 연금개시 it is the column ``pols_annuitised_init``; on any other, the count the
projection carries into the 연금개시 month.

.. rubric:: The opening state

A point in force carries, beside its count, what :mod:`~.VA_KR_S` carries into the month a
point is valued at, per contract, measured at the valuation instant, the start of month 0,
before any month-0 event:

* :func:`fund_pp_init`, the value of each 특별계정 fund, a column ``fund_pp_init_<j>`` for
  each fund the fund table holds: the account's split is state, not the allocation's, since
  the funds pay different 운용보수, may earn different returns, and the de-risking leaves an
  80/20 mix where the allocation was 50/50; :func:`av_pp_init` is their sum, the opening
  계약자적립액;
* :func:`prem_paid_pp_init`, the 이미 납입한 보험료, the strike of both guarantees, which each
  중도인출 has re-based by ``(AV - W) / AV``, a factor of the path, so that it is at most
  the premiums paid, and is them where none has been withdrawn, which :func:`proj_len`
  holds;
* :func:`wd_cum_pp_init`, the 중도인출 to date, which the ten-year cumulative cap reads, 0
  until a 계약해당일 bears one, which :func:`proj_len` holds too;
* and on a point valued after its 연금개시, :func:`annuity_ann_pp_init`, the 연금 연액 struck
  then from the account and the GMAB top-up at the 공시이율, 최저보증이율 and 연금사망률 of
  that day, history no table of today rebuilds (UKLIB-SEC-PLAN.md K14), and
  :func:`pols_annuitised_init`, the count beside ``policy_count`` above.

Each is read from the model point, never recomputed from a Reference or a table, which is an
assumption from the valuation date on. An event that falls at the valuation date itself is
month 0's, the projection's first, made at the References and the tables of the valuation
date, as on a point issued then: on a point valued in its 연금개시 month the transfer, the
GMAB top-up and the annuity are struck in month 0, from the opening funds and strike. The
gross premiums paid to date, which the ten-year cap reads beside the withdrawals, need no
column: they are a running sum of a deterministic schedule, summed from issue in
:mod:`~.VA_KR_S`'s order where the projection is based (:func:`prem_paid_gross_pp`,
*Decided* 3).

Four quantities are struck at the 연금개시 and read by no cell after it:
:func:`av_ann_pp`, :func:`gmab_base_pp`, :func:`gmab_claim_pp` and :func:`annuity_fund_pp`.
On a point valued after its 연금개시 there is no account or strike left to strike them from,
and each is NaN, as ``Annuity_JP_SEC``'s ``annuity_fund_pp()`` is, the annuity in payment
being the column: a compiled formula holds no text, so the NaN is read from
``Data.struck_unknown()``, as ``Annuity_JP_SEC`` reads its own from ``Data``.

.. rubric:: Chains, one cell a month

:mod:`~.VA_KR_S`'s fund recursion runs seven cells a month, through the four instants of
:func:`fund_pp_at` and the two of :func:`av_pp_at`, and its count four. Here every chain
runs one cell a month back to its base at :func:`t_entry`: the count's ``BEF_NB`` forms
the previous month's count and takes it through its decrements in one product;
:func:`fund_pp` reads its own previous month first and then takes the month's steps from
:func:`fund_pp_at`, instant by instant, each reading the month before from its cache; and
the strike, the withdrawals to date and the gross premiums each add the month to the month
before. So a compiled model runs each on its C stack one frame a month, and the fund's
frame is a small cell's, its steps running above the chain and not in each of its frames.

.. rubric:: Floors and caps keep a NaN

:mod:`~.VA_KR_S` writes its floors bound first, ``max(0.0, x)``, and ``max`` keeps its first
argument unless a later one compares greater, so that a NaN would read as the bound: a NaN
account as a surrender value of 0, a NaN strike as the account, a NaN floor as the
공시이율. Each floor and cap here keeps a NaN, testing for it first, and is
:mod:`~.VA_KR_S`'s expression, in :mod:`~.VA_KR_S`'s order, wherever its operands are
numbers, a zero's sign among them (JPLIB-SEC-PLAN.md §4, *Decided at the review of M5* and
*of M11*): the surrender value's, the GMDB's and the GMAB's floors, the de-risking's, the
four of the 중도인출 and its caps, the 추가납입's cap and floor, the 월공제액's cap at the
account, the surrender charge's cap, the death benefit's ``max`` of account and strike, the
crediting rate's ``max`` of 공시이율 and 최저보증이율, the retained surrender charge's, and
the two residuals :mod:`~.VA_KR_S` clamps bound first, the bond floor's and the surrender
charge cap's, so that their checks fail a NaN (KRLIB-SEC-PLAN.md §6.9).

.. rubric:: The age basis

Every age in this model is **보험나이** (*boheom nai*, insurance age): 만나이 with fractions
of six months or more rounded up, incrementing on the **policy anniversary** and not on the
birthday, under 표준약관 제21조 [REG-R25]. It is the contractual age, the index of every
Korean rate card, and the basis the 경험생명표 is graduated on, so the model point ages and
both mortality bases are on one basis and no shift is applied. Its step falls on the policy
clock, at ``duration_mth(t) = 12, 24, ...``, wherever the valuation date falls.

.. rubric:: Input data

Inputs are **external files**: plain CSVs living in the model folder's parent directory,
``products/variable_annuity/``, read at run time rather than stored inside the model. Seven
of the tables are :mod:`~.VA_KR_S`'s, read in place; the model point table is this model's
own. Each table has a filename Reference and a reader Cells, both on
:mod:`~.VA_KR_SEC.Data`, reached here through the ``data`` Reference:

======================  ==================================  ==========================
Reference               Cells                               File
======================  ==================================  ==========================
model_point_file        data.model_point_table()            model_point_table_sec.csv
mort_table_file         data.mort_table()                   mort_table.csv
lapse_table_file        data.lapse_table()                  lapse_table.csv
fund_file               data.fund_table()                   fund_table.csv
charge_file             data.charge_table()                 charge_table.csv
risk_prem_file          data.risk_prem_table()              risk_prem_table.csv
return_scenario_file    data.return_scenario()              return_scenario.csv
crediting_file          data.crediting_table()              crediting_table.csv
======================  ==================================  ==========================

No cell here but :func:`model_point`, a reporting cell, reads the readers' DataFrames, and
the label accessors read through it. Every other reads :mod:`~.VA_KR_SEC.Data`'s vectors and
arrays, one element at a time: a model point's attribute at its position,
``data.age_at_entry()[idx]``, decoded already into the number the formula needs, the sex
into its row of the mortality table, the fund set, the return path and the crediting basis
each into its number; the mortality table at the sex's row and the attained age less the
table's first, ``data.mort_rate_array()[sex_code(), x - data.mort_age_first()]``; the fund
set's funds by their position in the set, ``data.set_fund_id()[fund_set_code(), pos]``,
each fund's allocation, 운용보수 and 채권형 flag beside its id; each charge line a number of
its own, ``data.acq_charge()``, and the commission a vector by policy year; and the lapse
scale's, the 위험보험료 scale's, the return table's and the crediting table's lines one by
one, which the cells that read them scan as :mod:`~.VA_KR_S`'s lookups match their rows.
``Data``'s docstring lists them.

.. rubric:: Codes

What :mod:`~.VA_KR_S` spells as text, a timing, an instant or a kind, is here an int
Reference named as the text it replaces, so that every cell takes and returns C numbers. A
call site reads as it did, less the quotes: ``pols_if_at(t, BEF_DECR)``,
``fund_pp_at(t, j, AFT_DEDUCT)``, ``claims(t, DEATH)``.

=============  =====  ==============================================================
Reference      Value  Meaning
=============  =====  ==============================================================
BEF_NB         0      :func:`pols_if_at`: the count carried in from month t - 1
BEF_DECR       1      :func:`pols_if_at`: that count plus month t's new business
BEF_LAPSE      2      :func:`pols_if_at`: after the month's deaths, before 해지
AFT_DECR       3      :func:`pols_if_at`: after the month's decrements
BEF_PREM       4      :func:`fund_pp_at`, :func:`av_pp_at`: the month's opening fund
BEF_DEDUCT     5      the same, after the 특별계정 투입보험료
AFT_DEDUCT     6      the same, after the 월공제액 and any 중도인출
AFT_DERISK     7      the same, after the de-risking
DEATH          0      :func:`claims`: the 사망보험금
LAPSE          1      :func:`claims`: the 해약환급금
ANNUITY        2      :func:`claims`: the 연금 instalment, net of its charge
MATURITY       3      :func:`claims`: nil by construction
ALL            4      :func:`claims`: the four kinds' total, S's ``claims(t)``
=============  =====  ==============================================================

A code a cell takes indexes that cell's cache, a C array of eight codes a month for
:func:`pols_if_at`, :func:`fund_pp_at`, :func:`av_pp_at` and :func:`claims` alike, so codes
are numbered densely from 0, the count's four timings and the account's four instants in
one numbering, the count's first, as ``VA_US_SEC`` numbers its two families: a code of one
family is refused by the other's cells. Timings and instants are numbered in the order of
their instants within the month; kinds in :func:`result_cf`'s order, the order
:mod:`~.VA_KR_S` adds them in ``claims(t)``, and ``ALL`` after them, the total, which
:mod:`~.VA_KR_S` spells ``claims(t)``, its kind ``None``. A code a cell does not take
raises, ``invalid timing`` or :mod:`~.VA_KR_S`'s ``unknown kind``, the codes inside the
caches' width among them. They are References, not cells, so the symbol map below does not
list them.

.. rubric:: Reporting cells

:func:`model_point`, the label accessors :func:`policy_id`, :func:`sex`, :func:`fund_set`,
:func:`scenario_id` and :func:`crediting_basis`, and the four reports return Python values,
a table row, text and DataFrames, for a reader and for the comparison with
:mod:`~.VA_KR_S`, which has every one of them. No cell but these calls a label accessor or a
report: every other reads the number ``Data`` decoded from the same column instead, the
sex's row, the set's, the path's and the basis's numbers. So they stay Python when the
model compiles, and every other cell returns a C ``bint``, ``long long`` or ``double``.
Each label returns its column as read, as :mod:`~.VA_KR_S`'s does, and is declared
``object``. The eight checks are reporting cells too, which no cell calls, and each
compiles to a ``bint``, a verdict over cells that compile. And two of :mod:`~.VA_KR_S`'s
cells return or take what no C type holds: :func:`fund_ids`, the fund set's ids, a tuple in
:mod:`~.VA_KR_S` and a list here, and :func:`charge_rate`, a charge line read by its name.
Kept for a reader and for the twin identity, they are engine cells (USLIB-SEC-PLAN.md
R14), which no compiled cell calls: every loop over the funds runs over the set's
positions, :func:`fund_count` and :func:`fund_id`, and every charge is read from ``Data``'s
number of its line.

.. rubric:: Naming

Cells names follow :mod:`~.VA_KR_S`, which follows lifelib's ``basiclife.BasicTerm_S``. What
running in force adds is named as ``basiclife.BasicTerm_SE`` names it: ``duration_mth`` read
from the model point, ``policy_count``, ``pols_new_biz``, ``pols_if_at``'s ``BEF_NB``
timing, ``is_active`` and ``result_pols``'s new column. ``duration_mth_init`` takes
``UL_US_S``'s name; ``t_entry`` and ``end_mth`` are uslib's and uklib's; each opening-state
cell is the cell it opens with ``_init`` added; and a cell keyed by the policy month rather
than by ``t`` takes ``_pm``. What compiling adds is named as ``basiclife.BasicTerm_SC``
names it: ``idx``, ``point_id`` and the ``Data`` vectors under their columns' names; a
decoded text column is the number it selects, ``sex_code`` the sex's row of the mortality
table, ``fund_set_code``, ``scenario_code`` and ``basis_code`` the numbers of the fund set,
the return path and the crediting basis in their tables; and a fund set's funds are counted
and read by position, ``fund_count`` and ``fund_id``, as ``VA_US_SEC``'s subaccounts are.
The technical notes use compact actuarial symbols instead. The mapping is:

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
(none)                     in_deferral(t)                  Whether t is before T
12 (omega - x)             end_mth()                       Policy month the frame ends
x                          age_at_entry()                  가입나이, 보험나이
x + floor(d/12)            age(t)                          Attained 보험나이 in month t
(none)                     sex()                           M or F
(sex decoded)              sex_code()                      The sex's mortality row
n_p                        pay_term()                      납입기간, in years
12 n_p                     pay_months()                    납입기간, in months
y                          annuity_age()                   연금개시나이, 보험나이
T                          t_ann()                         Policy month of the 연금개시
m                          defer_years()                   연금개시 전 보험기간, in years
N                          proj_len()                      Months from the valuation
omega                      omega_age                       Terminal age of the table, 120
(switch)                   gmab_flag()                     1 보증형, 0 미보증형
(none)                     fund_set()                      Allocation set, on the ladder
(set decoded)              fund_set_code()                 The set's number
(none)                     fund_count()                    The funds the set holds
(none)                     fund_id(pos)                    The fund at a set position
(none)                     fund_ids()                      The set's funds, a list
(none)                     scenario_id()                   Return path identifier
(path decoded)             scenario_code()                 The return path's number
(none)                     crediting_basis()               Payout crediting basis
(basis decoded)            basis_code()                    The basis's number
P                          basic_prem_pp()                 기본보험료, monthly
12 P                       prem_ann_pp()                   Annualized 기본보험료
12 P n_p                   prem_total_pp()                 보험료총액 over 납입기간
P(m)                       premium_mth_pp_pm(m)            기본보험료 in policy month m
P(t)                       premium_mth_pp(t)               기본보험료 payable in month t
A(m)                       addl_prem_pp_pm(m)              추가납입보험료, policy month m
A(t)                       addl_prem_pp(t)                 추가납입보험료 in month t
(sum)                      prem_pp_pm(m)                   Total premium, policy month m
(sum)                      prem_pp(t)                      Total premium in month t
alpha                      acq_charge_pp(t)                계약체결비용
beta_1                     maint_charge_in_pp(t)           계약관리비용, 납입기간 이내
beta_2                     maint_charge_after_pp(t)        계약관리비용, 납입기간 이후
gamma                      other_charge_pp(t)              기타비용
(sum)                      prem_charge_pp(t)               Deducted at premium payment
1 - l                      prem_alloc_ratio(t)             특별계정 투입 ratio, 91.33%
P_sa(t)                    prem_to_av_pp(t)                특별계정 투입보험료
r(x)                       risk_prem_rate(x)               위험보험료 rate by 보험나이
R(t)                       risk_prem_pp(t)                 위험보험료
c_d                        gmdb_charge_pp(t)               최저사망보험금 보증비용
c_a                        gmab_charge_asset_pp(t)         GMAB 보증비용, asset part
c_p                        gmab_charge_prem_pp(t)          GMAB 보증비용, premium part
(sum)                      gmab_charge_pp(t)               최저연금적립금 보증비용
B(t)                       gmab_prem_base_pp(t)            보험료총액, the c_p base
D(t)                       mth_deduct_pp(t)                월공제액
f_j                        fund_mgmt_fee(j)                특별계정 운용보수, fund j
w_j                        fund_alloc(j)                   Allocation to fund j
i_j                        gross_return(j)                 Gross asset return, fund j
F_j at t = 0               fund_pp_init(j)                 Fund j at the valuation
AV at t = 0                av_pp_init()                    The account at the valuation
F_j(t)                     fund_pp(t, j)                   Fund j balance, end of month
(within-month)             fund_pp_at(t, j, timing)        BEF_PREM / BEF_DEDUCT / ...
AV(t)                      av_pp(t)                        계약자적립액, end of month
(within-month)             av_pp_at(t, timing)             The same, inside the month
I(t)                       inv_income_pp(t)                Gross separate-account return
M(t)                       mgmt_fee_pp(t)                  특별계정 운용보수 taken
(none)                     bond_weight(t)                  채권형 share of the account
b_min                      bond_floor()                    Mandatory 채권형 minimum
(none)                     derisk_amount_pp(t)             Pre-annuitisation de-risking
W(t)                       wd_pp(t)                        중도인출금
(cumulative)               wd_cum_pp(t)                    중도인출 to date
(at t = 0)                 wd_cum_pp_init()                The same entering month 0
(cumulative)               prem_paid_gross_pp(t)           Premiums paid, gross
K_d(t)                     prem_paid_pp(t)                 이미 납입한 보험료
K_d at t = 0               prem_paid_pp_init()             The strike entering month 0
DB(t)                      db_pp(t)                        사망보험금, 연금개시 전
(top-up)                   gmdb_claim_pp(t)                GMDB guarantee claim
C                          surr_chg_pp(t)                  해약공제액
C_max                      surr_chg_cap_pp()               표준해약공제액, 별표 14
CV(t)                      cv_pp(t)                        해약환급금
AV(T)                      av_ann_pp()                     계약자적립액 at 연금개시
K(T)                       gmab_base_pp()                  최저연금적립금 strike
(payoff)                   gmab_claim_pp()                 GMAB intrinsic value at T
(fund)                     annuity_fund_pp()               연금재원
i_c                        annuity_int_rate()              공시이율 at annuitisation
(ladder)                   credit_rate(k)                  Max[공시이율, 최저보증이율]
k p_y                      ann_surv(k)                     연금사망률 survivorship
a-due                      annuity_factor()                종신연금 10년 보증기간부
Y                          annuity_ann_pp()                연금 연액, gross
Y struck                   annuity_ann_pp_init()           The 연금 연액 in payment
(charge)                   annuity_charge_pp()             연금수령기간 중 계약관리비용
Y_net                      annuity_net_pp()                연금 연액 actually paid
q(x)                       mort_rate_at_age(x)             보험사망률 at 보험나이 x
q_a(x)                     ann_mort_rate_at_age(x)         연금사망률 at 보험나이 x
q(t)                       mort_rate(t)                    Annual death rate in month t
(monthly)                  mort_rate_mth(t)                Monthly death rate
w(t)                       lapse_rate(t)                   Annual 해지율
(monthly)                  lapse_rate_mth(t)               Monthly 해지율
(none)                     policy_count()                  Contracts the point stands for
l(0)                       pols_if_init()                  Count in force at t = 0
(none)                     pols_new_biz(t)                 Contracts issued in month t
l(t)                       pols_if(t)                      Count weighting month t
(within-month)             pols_if_at(t, timing)           BEF_NB / BEF_DECR / ...
d(t)                       pols_death(t)                   Expected deaths
s(t)                       pols_lapse(t)                   Expected 해지
(horizon)                  pols_maturity(t)                Survivors at omega_age
l(T)                       pols_annuitised()               Count reaching 연금개시
l(T) at t = 0              pols_annuitised_init()          The same, valued after T
(obligation)               pols_annuity_oblig(t)           Payments due in month t
(income)                   premiums(t)                     영업보험료 received
(outgo)                    claims(t, kind)                 Benefit outgo by kind
(released)                 claims_from_av(t, kind)         The 특별계정 part of it
(outgo)                    withdrawals(t)                  중도인출금 paid
(outgo)                    expenses(t)                     Insurer's own expenses
(outgo)                    commissions(t)                  모집수수료
(transfer)                 prem_to_av(t)                   일반계정 to 특별계정
(transfer)                 av_charges(t)                   특별계정 to 일반계정, monthly
(transfer)                 surr_charges(t)                 해약공제액 retained
(transfer)                 av_transfer(t)                  연금재원 moved at 연금개시
(memo)                     gmdb_claims(t)                  GMDB strain on the 일반계정
(memo)                     gmab_claims(t)                  GMAB strain at T
CF(t)                      net_cf(t)                       Net cash flow, income positive
CF_g(t)                    net_cf_gen(t)                   The 일반계정 ledger
CF_s(t)                    net_cf_sep(t)                   The 특별계정 ledger
=========================  ==============================  ============================

.. rubric:: The two deduction points, and why they are not one

As in :mod:`~.VA_KR_S` [S7 제2조]: :func:`prem_charge_pp` is taken **out of the premium in
the 일반계정** and never enters the fund, while :func:`mth_deduct_pp` is taken **out of the
계약자적립액** by cancelling units on the 월계약해당일, and :func:`mgmt_fee_pp` is different
again — it is deducted inside the 기준가격 [S7 제43조제2호], which is why it is written as a
factor on the growth rather than as a unit cancellation. On the anchor cell ₩273,990 of
every ₩300,000 reaches the fund, **91.33%** [S1] [S2] [S6], and :func:`check_prem_alloc`
asserts it.

.. rubric:: The guarantees, and what one path says about them

As in :mod:`~.VA_KR_S`: :func:`gmdb_claim_pp` is ``max(0, 이미 납입한 보험료 −
계약자적립액)``, a real expected cash flow on this path; :func:`gmab_claim_pp` is
``max(0, K(T) − AV(T))`` at the **single** date ``T``, paid only on survival **and**
persistency to it, void on surrender, on lapse, on death before annuitisation and on
조기연금개시 [S1] [S6] [S7 제50조제3항] [R1]. On one path both figures are **intrinsic
values**, lower bounds on the expected cost, and the statutory 보증준비금 — a CTE(70) over a
thousand scenarios, or a standard factor, whichever is greater [REG-R10] [REG-R26] [R1] —
is not computable from this run and is not published by it. In force, the strike is the
one the contract has carried to the valuation date, re-based by every 중도인출 already
taken, and the annuity of a contract already in payment the one struck at its 연금개시.

.. rubric:: Which account, and how the model proves it

As in :mod:`~.VA_KR_S`: every transfer in :func:`net_cf_gen` and :func:`net_cf_sep` is one
of the movements 감독규정 제5-7조 permits between the two accounts [REG-R15], each appearing
in both ledgers with opposite signs, so their sum is the whole-contract external cash flow
:func:`net_cf` and nothing else, which :func:`check_net_cf` asserts.

.. rubric:: The contract's bounds

:mod:`~.VA_KR_S` enforces none of the product's bounds. :func:`proj_len` holds a point to
them, through lower-case References: a 가입나이 from ``issue_age_min``, 15, to
``issue_age_max``, 70; a 연금개시나이 from ``annuity_age_min``, 45, to ``annuity_age_max``,
80; a 기본보험료 of at most ``basic_prem_pp_max``, 1,000,000 won per 구좌; a 추가납입 of at
most ``addl_prem_cap_ratio`` of the 기본보험료, the 200% cap (KRLIB-SEC-PLAN.md §6.9,
*Decided* 6); a fund set meeting the mandatory 채권형 ladder at issue, its funds' ids at
most ``fund_id_max``, 7, the last id a compiled model's caches of a fund hold; and a
연금개시 inside the frame, which runs to ``omega_age``, itself at most ``omega_age_max``,
120, the oldest terminal age the contract is projected to. ``Data`` holds the menus to
their sets, as it holds each code: a 납입기간 of 5, 7, 10, 12, 15 or 20 years and the
minimum 거치기간 after 납입완료 (``product-spec.md``).

Each bound on an age, and ``fund_id_max``, is an int, which the compiled model holds as a C
``long long``: a float set on one is truncated as it is set, 45.5 to 45, and NaN or an
infinity raises as it is set, naming nothing. modelx refuses each by name on every point,
:func:`proj_len` refusing a bound that is not a finite whole number before a message prints
it as an int, so set each as a whole number; the premium's bound is an amount, a float, as
the compiled model holds it. No formula but :func:`proj_len`'s refusals reads a bound, so a
bound truncated changes which points are refused, never a number of a point both engines
accept. ``omega_age``, which the frame is counted to, and the six counts of years the
windows are counted in, ``acq_charge_years``, ``gmab_charge_years``, ``surr_chg_years``,
``guar_period_years``, ``derisk_lead_years`` and ``wd_cum_cap_years``, are parameters the
projection computes with, not bounds, so each ships as a float, 120.0, 10.0, 7.0, 7.0, 10.0,
3.0 and 10.0, a C ``double`` compiled, refused in both engines unless it is a whole number,
so that a value that is not is refused as set, where an int would be truncated when the
model compiles (KRLIB-SEC-PLAN.md §4, after JPLIB-SEC-PLAN.md §4, *Settled by Term's C
step*). The frame counts its years with ``int`` of ``omega_age``, the one call into Python a
compiled formula keeps: a Python int, converted back to a C ``long long``, exact at every
whole value, in :func:`end_mth` alone, once a point, the cell being cached;
:func:`annuity_factor` counts the payout's years from it.

.. rubric:: Sign convention and the timing of the monthly step

:func:`net_cf` is **income positive** — premiums less claims, withdrawals, the third-party
fund costs, expenses and commission — the library-wide sign. Premiums are monthly in
advance; within a month the premium is paid and its charges taken, the 월공제액 and any
중도인출 cancelled, the de-risking applied on its anniversaries, the funds grown, and the
decrements close the month, **death first, then lapse** **[std]**, as in :mod:`~.VA_KR_S`.

.. rubric:: What is not modelled, and why

As in :mod:`~.VA_KR_S`: the 고도재해장해급여금 is charged for and never paid; the roll-up,
step-up and ratchet GMAB bases, the GLWB, the daily 기준가격 and 좌수 ledger, 펀드자동재배분,
펀드자동전환옵션, 조기연금개시, 일반계정 전환, 보험계약대출, 감액, 납입 일시중지 and the 보너스
are specified in ``product-spec.md`` and not modelled; and the annuity is held **level**
after it starts, though the contract moves it with the 공시이율 [S5].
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
    :mod:`~.VA_KR_S`'s columns, checked as :mod:`~.VA_KR_SEC.Data` reads it, for a reader
    who wants every column at once: a reporting cell (the Space docstring), which no
    projection cell reads.  Each attribute a formula reads has an accessor below, which
    reads its own ``Data`` vector instead.  Model point 1 is the twin of the technical
    notes' anchor cell: 남자 보험나이 40, 기본보험료 ₩300,000 월납, 10년납, 연금개시나이 60,
    보증형, 채권형 50% / 주식형 50%, issued at the valuation date.
    """
    return data.model_point_table().iloc[idx]                        # noqa: F821


def point_id():
    """The label of the selected model point, its ``point_id``, from ``Data.point_id``.

    ``Projection`` is indexed by position, ``idx``, as ``basiclife.BasicTerm_SC`` is; the
    label is what a reader finds in the table, so every refusal names it.
    """
    return int(data.point_id()[idx])                                 # noqa: F821


def policy_id():
    """The contract's identifier, carried through to the printed output.

    A reporting cell (the Space docstring), :mod:`~.VA_KR_S`'s, which returns the column as
    read: no projection cell reads it.
    """
    return model_point()["policy_id"]


def sex():
    """The insured's sex, ``M`` or ``F``: the rating factor of both mortality bases.

    A reporting cell (the Space docstring), :mod:`~.VA_KR_S`'s, which returns the column as
    read, ``Data`` holding it to the two: no projection cell reads it here, and both
    mortality bases are read at ``Data``'s decode of the same column instead,
    :func:`sex_code`.
    """
    return model_point()["sex"]


def sex_code():
    """The row of the mortality table the sex selects, from ``Data.sex_code``: 0 for M, 1
    for F.

    ``Data`` decodes the ``sex`` column into the row ``Data.mort_rate_array`` and
    ``Data.ann_mort_rate_array`` number the sexes by, and refuses a sex other than the two.
    """
    return int(data.sex_code()[idx])                                 # noqa: F821


def age_at_entry():
    """가입나이 (*gaibnai*, issue age) in **보험나이**, at the 계약일.

    The age at issue, not at the valuation date: ``age(0)`` is the attained age then.  The
    retrieved envelope is 만15세–70세 [S1] [S2], which :func:`proj_len` holds through
    ``issue_age_min`` and ``issue_age_max``.  From ``Data.age_at_entry``, ``int`` of the
    column as :mod:`~.VA_KR_S` reads it, which ``Data`` holds to a whole number.
    """
    return int(data.age_at_entry()[idx])                             # noqa: F821


def basic_prem_pp():
    """기본보험료 (*gibon boheomnyo*), the level monthly basic premium per contract.

    Every front-end charge on this product is a rate on **this** amount rather than on the
    premium actually paid, which is why 추가납입보험료 attracts no loading [S1].  The
    observed minimum runs ₩50,000 to ₩500,000 by carrier and the maximum is ₩1,000,000 per
    구좌 [S1] [S2] [S9], which :func:`proj_len` holds through ``basic_prem_pp_max``.  From
    ``Data.basic_prem_pp``.
    """
    return float(data.basic_prem_pp()[idx])                          # noqa: F821


def pay_term():
    """납입기간 (*nabip gigan*), the premium-paying term in whole years.

    Retrieved terms are 5 / 7 / 10 / 12 / 15 / 20년납 [S1] [S2], the menu ``Data`` holds.
    From ``Data.pay_term``, ``int`` of the column as :mod:`~.VA_KR_S` reads it.
    """
    return int(data.pay_term()[idx])                                 # noqa: F821


def annuity_age():
    """연금개시나이 (*yeongeum gaesi nai*) in **보험나이**, the annuitisation age.

    The retrieved envelope is 45–80 [S1] [S5] [S6] [S9], which :func:`proj_len` holds
    through ``annuity_age_min`` and ``annuity_age_max``.  The 연금개시 전 보험기간 runs from
    the 계약일 to the day before the 연금개시나이 계약해당일 [S4] [S5] [S7].  From
    ``Data.annuity_age``, ``int`` of the column as :mod:`~.VA_KR_S` reads it.
    """
    return int(data.annuity_age()[idx])                              # noqa: F821


def gmab_flag():
    """1 on the 보증형 (GMAB elected), 0 on the 미보증형.

    The 최저연금적립금보증 has been elective since April 2016 [R2], so the same chassis has
    to support both forms; the charge and the guarantee are switched together, because a
    미보증형 pays neither [S4] [S5].  ``Data`` holds the column to 0 or 1, and this reads
    ``Data.gmab``, ``int`` of the column as :mod:`~.VA_KR_S` reads it.
    """
    return int(data.gmab()[idx])                                     # noqa: F821


def fund_set():
    """The 특별계정 allocation set, a key of ``data.fund_table()``.

    The three sets shipped sit on the three rungs of the mandatory 채권형 ladder —
    ``bond80_eq20`` for a 연금개시 전 보험기간 under twelve years, ``bond70_eq30`` at exactly
    twelve and ``bond50_eq50`` above it [S1] [R1].  Fixed at issue: a contract in force
    keeps the set it was written on, its funds' values at the valuation date being state of
    their own (:func:`fund_pp_init`).  A reporting cell (the Space docstring),
    :mod:`~.VA_KR_S`'s, which returns the column as read: no projection cell reads it here,
    and each reads ``Data``'s decode of the same column instead, :func:`fund_set_code`.
    """
    return model_point()["fund_set"]


def fund_set_code():
    """The number of the point's fund set in *fund_table.csv*, from ``Data.fund_set_code``.

    ``Data`` numbers the sets in the order the fund table first names each, and decodes the
    ``fund_set`` column into that number as :mod:`~.VA_KR_S`'s ``.loc`` matches it, refusing
    a set the table does not hold.  Each of ``Data``'s arrays of the sets, their funds' ids,
    allocations, 운용보수 and 채권형 flags by position in the set, is read at it.
    """
    return int(data.fund_set_code()[idx])                            # noqa: F821


def scenario_id():
    """The deterministic return path, a key of ``data.return_scenario()``.

    ``base`` is the 2026 평균공시이율 of 2.50% net of the blended 운용보수 [REG-R48]; ``low``
    and ``high`` are the other two returns a Korean variable illustration must show,
    −1.00% and 3.75% [R2].  An assumption from the valuation date on: each return is a
    constant with no month, the same on either clock.  A reporting cell (the Space
    docstring), :mod:`~.VA_KR_S`'s, which returns the column as read: no projection cell
    reads it here, and :func:`gross_return` reads ``Data``'s decode of the same column
    instead, :func:`scenario_code`.
    """
    return model_point()["scenario_id"]


def scenario_code():
    """The number of the point's return path in *return_scenario.csv*, from
    ``Data.scenario_code``.

    ``Data`` numbers the paths in the order the return table first names each, and decodes
    the ``scenario_id`` column into that number as :mod:`~.VA_KR_S`'s ``.at`` matches it,
    refusing a point whose path sets no return for a fund of its set.
    """
    return int(data.scenario_code()[idx])                            # noqa: F821


def crediting_basis():
    """The payout-phase crediting basis, a key of ``data.crediting_table()``.

    A reporting cell (the Space docstring), :mod:`~.VA_KR_S`'s, which returns the column as
    read: no projection cell reads it here, and :func:`decl_rate` and :func:`min_guar_rate`
    read ``Data``'s decode of the same column instead, :func:`basis_code`.
    """
    return model_point()["crediting_basis"]


def basis_code():
    """The number of the point's crediting basis in *crediting_table.csv*, from
    ``Data.basis_code``.

    ``Data`` numbers the bases in their sorted order, as ``Data.crediting_rates`` checks
    them, and decodes the ``crediting_basis`` column as :mod:`~.VA_KR_S`'s
    ``tbl["basis"] == crediting_basis()`` matches it, refusing a basis the table lacks; the
    crediting table's lines carry the same numbers, ``Data.credit_band_basis``.
    """
    return int(data.basis_code()[idx])                               # noqa: F821


def addl_prem_ratio():
    """추가납입보험료 as a multiple of the 기본보험료, paid monthly; 0 switches it off.

    Capped cumulatively at 200% of the basic premium paid and payable, universally across
    the retrieved contracts [S1] [S2] [S4] [S5] [S6] [S7] [S10], and attracting **no
    loading** [S1].  :func:`proj_len` refuses a ratio above ``addl_prem_cap_ratio``, the
    cap, at and below which the month's 추가납입 is the ratio's in every paying month
    (KRLIB-SEC-PLAN.md §6.9, *Decided* 6).  From ``Data.addl_prem_ratio``.
    """
    return float(data.addl_prem_ratio()[idx])                        # noqa: F821


def wd_ratio():
    """중도인출 as a fraction of the 해약환급금, once a policy year; 0 switches it off.

    From ``Data.wd_ratio``.
    """
    return float(data.wd_ratio()[idx])                               # noqa: F821


def wd_start_year():
    """The number of completed policy years after which the first 중도인출 is taken.

    An **elapsed count**, not a 1-based policy-year label: the first withdrawal falls on the
    ``wd_start_year``-th 계약해당일, policy month ``12 * wd_start_year()`` on the policy
    clock.  With 11 on model point 9 that is policy month 132, the start of the twelfth
    policy year.  0 with the module off.  From ``Data.wd_start_year``, ``int`` of the
    column as :mod:`~.VA_KR_S` reads it.

    The contract permits twelve withdrawals a policy year from one month after the 계약일
    [S1]; the model takes at most one a year, on the 계약해당일 **[std]**.
    """
    return int(data.wd_start_year()[idx])                            # noqa: F821


def pols_if_init():
    """Contracts in force at the valuation date, before any month-0 event.

    ``policy_count()`` for a point already in force at ``t = 0`` (``duration_mth_init() >
    0``), and 0 for one issued at or after it, whose contracts enter through
    :func:`pols_new_biz` in the issue month instead, as in ``basiclife.BasicTerm_SE``.  So
    on a point issued at ``t = 0`` this is 0, where :mod:`~.VA_KR_S`'s is the count issued;
    on either model the count that weights row 0 is the same, here ``pols_if(0)``.
    """
    return policy_count() if duration_mth_init() > 0 else 0.0


def pay_months():
    """납입기간 in months, ``12 * pay_term()``: the policy month the deduction steps up."""
    return 12 * pay_term()


def t_ann():
    """``T``, the policy month of the 연금개시나이 계약해당일, on the policy clock.

    ``(annuity_age() - age_at_entry()) * 12``.  The 특별계정 exists while ``duration_mth(t)
    < t_ann()`` (:func:`in_deferral`); in the month ``duration_mth(t) = t_ann()`` the whole
    계약자적립액, floored at the GMAB where one was bought, is transferred to the 일반계정 and
    run at the 공시이율 [S6].  On the valuation clock that is month ``t_ann() -
    duration_mth_init()``: before the valuation date on a point valued after its 연금개시,
    ``t = 0`` on one valued at it.
    """
    return (annuity_age() - age_at_entry()) * 12


def defer_years():
    """연금개시 전 보험기간 in whole years — the band of the mandatory 채권형 ladder."""
    return annuity_age() - age_at_entry()


def end_mth():
    """The policy month the frame ends at: :mod:`~.VA_KR_S`'s frame from issue,
    ``12 (omega_age - x)``.

    The contract is a 종신연금형 and has no maturity, so the frame runs while ``age(t) <
    omega_age``, the terminal age of the shipped mortality table **[std]**.  The last
    projected month is ``duration_mth(t) = end_mth() - 1``, and :func:`is_active` is false
    from ``end_mth()`` on.  ``omega_age`` is a float Reference, 120.0, which
    :func:`proj_len` refuses unless it is a whole number of years, read here as an int,
    ``int`` of it the one call into Python a compiled formula keeps: a Python int, converted
    back to a C ``long long``, exact at every whole value, once a point, the cell being
    cached.
    """
    return (int(omega_age) - age_at_entry()) * 12                    # noqa: F821


def proj_len():
    """The number of months from the valuation date to the end of the frame.

    ``end_mth() - duration_mth_init()``: 960 for the anchor cell issued at ``t = 0``, 948
    for it in force 12 months, 1 in its last month, and the frame from issue plus ``k`` for
    a point issued ``k`` months after the valuation date.  The frame is ``t = 0, 1, ...,
    proj_len() - 1``; ``proj_len()`` is its exclusive end and the row count of
    :func:`result_cf`.

    It refuses, raising ``ValueError`` naming the point, each in this order:

    * on every point alike, first, a Reference set to a value some point would read as
      another, by which a check would pass whatever its residual, or whose refusal could
      not be formed (KRLIB-SEC-PLAN.md §4, after JPLIB-SEC-PLAN.md §4, *Decided at the
      reviews of M10, M4 and Term's pool*, *of M5* and *of M7*): a contract bound,
      ``issue_age_min``, ``issue_age_max``, ``annuity_age_min``, ``annuity_age_max``,
      ``omega_age_max`` or ``fund_id_max``, which only refusals read, not a finite number,
      at NaN bounding nothing and at an infinity bounding nothing or its refusal's
      ``int()`` raising ``OverflowError`` in place of the message; ``basic_prem_pp_max``
      not a finite number; any of the module's References not a finite number, each read
      by every point or by a whole kind of point: ``omega_age``, ``acq_charge_years``,
      ``gmab_charge_years``, ``surr_chg_years``, ``guar_period_years``,
      ``derisk_lead_years``, ``derisk_bond_target``, ``bond_floor_short``,
      ``bond_floor_mid``, ``bond_floor_long``, ``addl_prem_cap_ratio``,
      ``wd_max_cv_ratio``, ``wd_min_residual_pp``, ``wd_cum_cap_years``, and
      ``roll_fwd_tol`` or ``val_tol``, at which the checks would pass every residual or fail
      them all;
    * on every point alike, a Reference of whole years that is not a whole number: the six
      bounds, ``omega_age``, and the six counts of years, ``acq_charge_years``,
      ``gmab_charge_years``, ``surr_chg_years``, ``guar_period_years``,
      ``derisk_lead_years`` and ``wd_cum_cap_years``, each a window of whole years
      (JPLIB-SEC-PLAN.md §4, *Decided at the review of M12*);
    * on every point alike, a Reference outside its domain where every point reads it: a
      count of years below 0; ``omega_age`` above ``omega_age_max``, 120; and a share of
      the account, ``derisk_bond_target``, ``bond_floor_short``, ``bond_floor_mid`` or
      ``bond_floor_long``, outside 0 to 1;
    * a point the contract does not issue: an issue age below ``issue_age_min``, 15, or
      above ``issue_age_max``, 70; a 연금개시나이 below ``annuity_age_min``, 45, or above
      ``annuity_age_max``, 80, or at or past ``omega_age``, where the frame would end before
      the 연금개시; a 기본보험료 above ``basic_prem_pp_max``, 1,000,000 won; a 추가납입
      ratio above ``addl_prem_cap_ratio``, the 200% cap, past which :mod:`~.VA_KR_S`'s
      premium base outruns the premiums paid (KRLIB-SEC-PLAN.md §6.9, *Decided* 6); a fund
      set holding a fund whose id is above ``fund_id_max``, 7, the last id a compiled
      model's caches of a fund hold, read before any of the set's funds is, as
      ``VA_US_SEC`` refuses a subaccount past its ``subaccount_id_max``; and a fund set
      whose 채권형 allocation is below the ladder's floor for the point's 연금개시 전
      보험기간, :func:`bond_floor`.  ``Data`` refuses a 납입기간 the contract does not write
      and a deferral after 납입완료 shorter than its minimum, as it refuses a code outside
      its set;
    * one whose frame ended at or before the valuation date, which an in-force extract
      should not carry;
    * on a 중도인출 point, ``wd_ratio`` above 0, a ``wd_max_cv_ratio`` outside 0 to 1, a
      share of the surrender value, or a ``wd_min_residual_pp`` below 0, an amount;
    * on a point in force, an opening state :mod:`~.VA_KR_S` never reaches, which ``Data``
      holds only to a number, 0 or more (JPLIB-SEC-PLAN.md §4, *Decided at the review of
      M13*: ``Data`` holds what S holds in every state it reaches).  The strike,
      :func:`prem_paid_pp_init`, is the premiums paid until a 중도인출, the same additions
      in the same order, and each withdrawal scales it by ``(AV − W) / AV``, a factor of 1
      or less, so that it is refused above the premiums paid before the valuation month,
      the schedule :func:`prem_pp_pm` summed from issue as :func:`prem_paid_gross_pp` sums
      it, and, where no withdrawal has been taken, :func:`wd_cum_pp_init` 0, below them;
      each by more than ``1e-12`` of them, which admits the ulp by which pandas' default
      parser may read a 17-digit text back.  And the withdrawals to date, 0 until a
      계약해당일 bearing one, are refused above 0 on a point valued at or before the first,
      ``12 max(wd_start_year, 1)`` on the policy clock, or whose first falls at or after
      the 연금개시, where none falls.

    Each Reference is checked by a statement of its own, none read through a tuple of
    values and names, which a compiled formula cannot hold (USLIB-SEC-PLAN.md R10, R12).
    Every report and check reads this cell first, so no point outside them is projected.
    They are the contract the compiled model's caches are sized from (``spec_sec.py``): a
    frame of at most 105 years from issue, from ``issue_age_min``, 15, to
    ``omega_age_max``, 120, and ``Data.future_horizon_mth``, 120 months; attained ages to
    119; payout years to 75, from ``annuity_age_min``; and fund ids to ``fund_id_max``.  A
    refusal prints a Reference as the compiled model holds it, a rate, an amount or a
    count of years as a float or the whole number it is, and a bound as an int, so that
    the message is the same in both.
    """
    # The References are held alike on every point, before any point's own rule: a value
    # one point would refuse, every point refuses (KRLIB-SEC-PLAN.md §4).
    if not issue_age_min - issue_age_min == 0.0:                     # noqa: F821
        raise ValueError(f"point_id {point_id()}: issue_age_min must be a finite number, "
                         f"not {float(issue_age_min)}")              # noqa: F821
    if not issue_age_max - issue_age_max == 0.0:                     # noqa: F821
        raise ValueError(f"point_id {point_id()}: issue_age_max must be a finite number, "
                         f"not {float(issue_age_max)}")              # noqa: F821
    if not annuity_age_min - annuity_age_min == 0.0:                 # noqa: F821
        raise ValueError(f"point_id {point_id()}: annuity_age_min must be a finite "
                         f"number, not {float(annuity_age_min)}")    # noqa: F821
    if not annuity_age_max - annuity_age_max == 0.0:                 # noqa: F821
        raise ValueError(f"point_id {point_id()}: annuity_age_max must be a finite "
                         f"number, not {float(annuity_age_max)}")    # noqa: F821
    if not omega_age_max - omega_age_max == 0.0:                     # noqa: F821
        raise ValueError(f"point_id {point_id()}: omega_age_max must be a finite number, "
                         f"not {float(omega_age_max)}")              # noqa: F821
    if not fund_id_max - fund_id_max == 0.0:                         # noqa: F821
        raise ValueError(f"point_id {point_id()}: fund_id_max must be a finite number, "
                         f"not {float(fund_id_max)}")                # noqa: F821
    if not basic_prem_pp_max - basic_prem_pp_max == 0.0:             # noqa: F821
        raise ValueError(f"point_id {point_id()}: basic_prem_pp_max must be a finite "
                         f"number, not {float(basic_prem_pp_max)}")  # noqa: F821
    if not omega_age - omega_age == 0.0:                             # noqa: F821
        raise ValueError(f"point_id {point_id()}: omega_age must be a finite number, not "
                         f"{float(omega_age)}")                      # noqa: F821
    if not acq_charge_years - acq_charge_years == 0.0:               # noqa: F821
        raise ValueError(f"point_id {point_id()}: acq_charge_years must be a finite "
                         f"number, not {float(acq_charge_years)}")   # noqa: F821
    if not gmab_charge_years - gmab_charge_years == 0.0:             # noqa: F821
        raise ValueError(f"point_id {point_id()}: gmab_charge_years must be a finite "
                         f"number, not {float(gmab_charge_years)}")  # noqa: F821
    if not surr_chg_years - surr_chg_years == 0.0:                   # noqa: F821
        raise ValueError(f"point_id {point_id()}: surr_chg_years must be a finite "
                         f"number, not {float(surr_chg_years)}")     # noqa: F821
    if not guar_period_years - guar_period_years == 0.0:             # noqa: F821
        raise ValueError(f"point_id {point_id()}: guar_period_years must be a finite "
                         f"number, not {float(guar_period_years)}")  # noqa: F821
    if not derisk_lead_years - derisk_lead_years == 0.0:             # noqa: F821
        raise ValueError(f"point_id {point_id()}: derisk_lead_years must be a finite "
                         f"number, not {float(derisk_lead_years)}")  # noqa: F821
    if not derisk_bond_target - derisk_bond_target == 0.0:           # noqa: F821
        raise ValueError(f"point_id {point_id()}: derisk_bond_target must be a finite "
                         f"number, not {float(derisk_bond_target)}")  # noqa: F821
    if not bond_floor_short - bond_floor_short == 0.0:               # noqa: F821
        raise ValueError(f"point_id {point_id()}: bond_floor_short must be a finite "
                         f"number, not {float(bond_floor_short)}")   # noqa: F821
    if not bond_floor_mid - bond_floor_mid == 0.0:                   # noqa: F821
        raise ValueError(f"point_id {point_id()}: bond_floor_mid must be a finite "
                         f"number, not {float(bond_floor_mid)}")     # noqa: F821
    if not bond_floor_long - bond_floor_long == 0.0:                 # noqa: F821
        raise ValueError(f"point_id {point_id()}: bond_floor_long must be a finite "
                         f"number, not {float(bond_floor_long)}")    # noqa: F821
    if not addl_prem_cap_ratio - addl_prem_cap_ratio == 0.0:         # noqa: F821
        raise ValueError(f"point_id {point_id()}: addl_prem_cap_ratio must be a finite "
                         f"number, not {float(addl_prem_cap_ratio)}")  # noqa: F821
    if not wd_max_cv_ratio - wd_max_cv_ratio == 0.0:                 # noqa: F821
        raise ValueError(f"point_id {point_id()}: wd_max_cv_ratio must be a finite "
                         f"number, not {float(wd_max_cv_ratio)}")    # noqa: F821
    if not wd_min_residual_pp - wd_min_residual_pp == 0.0:           # noqa: F821
        raise ValueError(f"point_id {point_id()}: wd_min_residual_pp must be a finite "
                         f"number, not {float(wd_min_residual_pp)}")  # noqa: F821
    if not wd_cum_cap_years - wd_cum_cap_years == 0.0:               # noqa: F821
        raise ValueError(f"point_id {point_id()}: wd_cum_cap_years must be a finite "
                         f"number, not {float(wd_cum_cap_years)}")   # noqa: F821
    if not roll_fwd_tol - roll_fwd_tol == 0.0:                       # noqa: F821
        raise ValueError(f"point_id {point_id()}: roll_fwd_tol must be a finite number, "
                         f"not {float(roll_fwd_tol)}")               # noqa: F821
    if not val_tol - val_tol == 0.0:                                 # noqa: F821
        raise ValueError(f"point_id {point_id()}: val_tol must be a finite number, not "
                         f"{float(val_tol)}")                        # noqa: F821
    if not issue_age_min % 1 == 0:                                   # noqa: F821
        raise ValueError(f"point_id {point_id()}: issue_age_min must be a whole number, "
                         f"not {float(issue_age_min)}")              # noqa: F821
    if not issue_age_max % 1 == 0:                                   # noqa: F821
        raise ValueError(f"point_id {point_id()}: issue_age_max must be a whole number, "
                         f"not {float(issue_age_max)}")              # noqa: F821
    if not annuity_age_min % 1 == 0:                                 # noqa: F821
        raise ValueError(f"point_id {point_id()}: annuity_age_min must be a whole "
                         f"number, not {float(annuity_age_min)}")    # noqa: F821
    if not annuity_age_max % 1 == 0:                                 # noqa: F821
        raise ValueError(f"point_id {point_id()}: annuity_age_max must be a whole "
                         f"number, not {float(annuity_age_max)}")    # noqa: F821
    if not omega_age_max % 1 == 0:                                   # noqa: F821
        raise ValueError(f"point_id {point_id()}: omega_age_max must be a whole number, "
                         f"not {float(omega_age_max)}")              # noqa: F821
    if not fund_id_max % 1 == 0:                                     # noqa: F821
        raise ValueError(f"point_id {point_id()}: fund_id_max must be a whole number, "
                         f"not {float(fund_id_max)}")                # noqa: F821
    if not omega_age % 1 == 0:                                       # noqa: F821
        raise ValueError(f"point_id {point_id()}: omega_age must be a whole number, not "
                         f"{float(omega_age)}")                      # noqa: F821
    if not acq_charge_years % 1 == 0:                                # noqa: F821
        raise ValueError(f"point_id {point_id()}: acq_charge_years must be a whole "
                         f"number, not {float(acq_charge_years)}")   # noqa: F821
    if not gmab_charge_years % 1 == 0:                               # noqa: F821
        raise ValueError(f"point_id {point_id()}: gmab_charge_years must be a whole "
                         f"number, not {float(gmab_charge_years)}")  # noqa: F821
    if not surr_chg_years % 1 == 0:                                  # noqa: F821
        raise ValueError(f"point_id {point_id()}: surr_chg_years must be a whole number, "
                         f"not {float(surr_chg_years)}")             # noqa: F821
    if not guar_period_years % 1 == 0:                               # noqa: F821
        raise ValueError(f"point_id {point_id()}: guar_period_years must be a whole "
                         f"number, not {float(guar_period_years)}")  # noqa: F821
    if not derisk_lead_years % 1 == 0:                               # noqa: F821
        raise ValueError(f"point_id {point_id()}: derisk_lead_years must be a whole "
                         f"number, not {float(derisk_lead_years)}")  # noqa: F821
    if not wd_cum_cap_years % 1 == 0:                                # noqa: F821
        raise ValueError(f"point_id {point_id()}: wd_cum_cap_years must be a whole "
                         f"number, not {float(wd_cum_cap_years)}")   # noqa: F821
    if acq_charge_years < 0:                                         # noqa: F821
        raise ValueError(f"point_id {point_id()}: acq_charge_years must be 0 years or "
                         f"more, not {int(acq_charge_years)}")       # noqa: F821
    if gmab_charge_years < 0:                                        # noqa: F821
        raise ValueError(f"point_id {point_id()}: gmab_charge_years must be 0 years or "
                         f"more, not {int(gmab_charge_years)}")      # noqa: F821
    if surr_chg_years < 0:                                           # noqa: F821
        raise ValueError(f"point_id {point_id()}: surr_chg_years must be 0 years or "
                         f"more, not {int(surr_chg_years)}")         # noqa: F821
    if guar_period_years < 0:                                        # noqa: F821
        raise ValueError(f"point_id {point_id()}: guar_period_years must be 0 years or "
                         f"more, not {int(guar_period_years)}")      # noqa: F821
    if derisk_lead_years < 0:                                        # noqa: F821
        raise ValueError(f"point_id {point_id()}: derisk_lead_years must be 0 years or "
                         f"more, not {int(derisk_lead_years)}")      # noqa: F821
    if wd_cum_cap_years < 0:                                         # noqa: F821
        raise ValueError(f"point_id {point_id()}: wd_cum_cap_years must be 0 years or "
                         f"more, not {int(wd_cum_cap_years)}")       # noqa: F821
    if omega_age > omega_age_max:                                    # noqa: F821
        raise ValueError(f"point_id {point_id()}: omega_age, {int(omega_age)}, is above "
                         f"omega_age_max, {int(omega_age_max)}")     # noqa: F821
    if not (derisk_bond_target >= 0.0 and derisk_bond_target <= 1.0):  # noqa: F821
        raise ValueError(f"point_id {point_id()}: derisk_bond_target must be a number "
                         f"from 0 to 1, not {float(derisk_bond_target)}")  # noqa: F821
    if not (bond_floor_short >= 0.0 and bond_floor_short <= 1.0):    # noqa: F821
        raise ValueError(f"point_id {point_id()}: bond_floor_short must be a number from "
                         f"0 to 1, not {float(bond_floor_short)}")   # noqa: F821
    if not (bond_floor_mid >= 0.0 and bond_floor_mid <= 1.0):        # noqa: F821
        raise ValueError(f"point_id {point_id()}: bond_floor_mid must be a number from 0 "
                         f"to 1, not {float(bond_floor_mid)}")       # noqa: F821
    if not (bond_floor_long >= 0.0 and bond_floor_long <= 1.0):      # noqa: F821
        raise ValueError(f"point_id {point_id()}: bond_floor_long must be a number from 0 "
                         f"to 1, not {float(bond_floor_long)}")      # noqa: F821
    x = age_at_entry()
    if x < issue_age_min or x > issue_age_max:                       # noqa: F821
        raise ValueError(
            f"point_id {point_id()}: the issue age, {x}, is outside issue_age_min to "
            f"issue_age_max, {int(issue_age_min)} to {int(issue_age_max)}")  # noqa: F821
    y = annuity_age()
    if y < annuity_age_min or y > annuity_age_max:                   # noqa: F821
        raise ValueError(
            f"point_id {point_id()}: the yeongeum gaesi nai, {y}, is outside "
            f"annuity_age_min to annuity_age_max, {int(annuity_age_min)} to "
            f"{int(annuity_age_max)}")                               # noqa: F821
    if y >= omega_age:                                               # noqa: F821
        raise ValueError(
            f"point_id {point_id()}: the yeongeum gaesi nai, {y}, is at or past "
            f"omega_age, {int(omega_age)}, where the frame ends before the "  # noqa: F821
            f"yeongeum gaesi")
    if basic_prem_pp() > basic_prem_pp_max:                          # noqa: F821
        raise ValueError(
            f"point_id {point_id()}: the gibon boheomnyo, {basic_prem_pp()}, is above "
            f"basic_prem_pp_max, {float(basic_prem_pp_max)}")        # noqa: F821
    if addl_prem_ratio() > addl_prem_cap_ratio:                      # noqa: F821
        raise ValueError(
            f"point_id {point_id()}: addl_prem_ratio, {addl_prem_ratio()}, is above "
            f"addl_prem_cap_ratio, {float(addl_prem_cap_ratio)}, "           # noqa: F821
            f"the chuga napip cap")
    s = fund_set_code()
    for pos in range(fund_count()):
        if data.set_fund_id()[s, pos] > fund_id_max:                 # noqa: F821
            raise ValueError(
                f"point_id {point_id()}: the fund set holds fund "
                f"{data.set_fund_id()[s, pos]}, past fund_id_max, "  # noqa: F821
                f"{int(fund_id_max)}, the last fund id a compiled model's caches hold; "
                f"raise fund_id_max, and rebuild a compiled model, to project it")  # noqa
    held = 0.0
    for pos in range(fund_count()):
        j = fund_id(pos)
        if fund_is_bond(j):
            held = held + fund_alloc(j)
    if held < bond_floor():
        raise ValueError(
            f"point_id {point_id()}: its fund set puts {held} of the premium in the "
            f"chaegwonhyeong, below the ladder's floor of {float(bond_floor())} for a "
            f"{defer_years()}-year deferral")
    n = end_mth() - duration_mth_init()
    if n <= 0:
        raise ValueError(
            f"point_id {point_id()}: duration_mth {duration_mth_init()} is at or past the "
            f"end of the frame, policy month {end_mth()}")
    if wd_ratio() > 0.0:
        if not (wd_max_cv_ratio >= 0.0 and wd_max_cv_ratio <= 1.0):  # noqa: F821
            raise ValueError(f"point_id {point_id()}: wd_max_cv_ratio must be a number "
                             f"from 0 to 1, not {float(wd_max_cv_ratio)}")  # noqa: F821
        if not wd_min_residual_pp >= 0.0:                            # noqa: F821
            raise ValueError(f"point_id {point_id()}: wd_min_residual_pp must be a "
                             f"number, 0 or more, not "
                             f"{float(wd_min_residual_pp)}")         # noqa: F821
    d = duration_mth_init()
    if d > 0:
        paid = 0.0
        for m in range(d):
            paid = paid + prem_pp_pm(m)
        strike = prem_paid_pp_init()
        taken = wd_cum_pp_init()
        if not strike - paid <= 1e-12 * paid:
            raise ValueError(
                f"point_id {point_id()}: prem_paid_pp_init, {strike}, is above the "
                f"premiums paid before the valuation month, {paid}, which a jungdo inchul "
                f"only lowers")
        if taken == 0.0 and not paid - strike <= 1e-12 * paid:
            raise ValueError(
                f"point_id {point_id()}: prem_paid_pp_init, {strike}, is below the "
                f"premiums paid before the valuation month, {paid}, with no jungdo inchul "
                f"taken")
        first = 12 * max(wd_start_year(), 1)
        if taken > 0.0 and not first < min(d, t_ann()):
            raise ValueError(
                f"point_id {point_id()}: wd_cum_pp_init, {taken}, is above 0 at "
                f"duration_mth {d}, though no jungdo inchul can have fallen before it: "
                f"the first falls at policy month {first}, and none from the yeongeum "
                f"gaesi, at {t_ann()}")
    return n


def policy_count():
    """The number of contracts the model point stands for, its ``policy_count`` column.

    A point in force at the valuation date counts the contracts in force then, before any
    month-0 event: contracts before its 연금개시, living annuitants after it.  Any other
    point counts the contracts it issues.  Either way the count enters the projection once:
    as :func:`pols_if_init` for the first, as :func:`pols_new_biz` in the issue month for
    the second.  Every other opening-state column is per contract, but for the annuitised
    count, :func:`pols_annuitised_init`, a count beside it.  From ``Data.policy_count``.
    """
    return float(data.policy_count()[idx])                           # noqa: F821


def duration_mth_init():
    """Completed policy months at the valuation date, the ``duration_mth`` column.

    The contract's age in months at ``t = 0``: 12 for the anchor cell in force in its
    second policy year, 0 for a point issued at the valuation date, and -13 for one to be
    issued 13 months after it, which ``Data`` admits up to ``future_horizon_mth`` months
    ahead.  It is read as ``basiclife.BasicTerm_SE`` reads it, and is the one fact the
    policy clock takes from the model point.  From ``Data.duration_mth``, which holds it to
    a whole number.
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
    """The first month the contract is on the books: ``max(0, -duration_mth_init())``.

    0 for a point in force at the valuation date or issued at it, ``k`` for one issued
    ``k`` months later.  It is the base of every recursion: the count, the funds, the
    strike, the withdrawals to date and the gross premiums open there, from the opening
    state, and none reads a month before it.
    """
    return max(0, -duration_mth_init())


def is_active(t):
    """Whether month t is inside the frame: issued, and not yet at the frame's end.

    ``0 <= duration_mth(t) < end_mth()``.  False before issue and from the month the frame
    has ended, ``t = proj_len()``.  Outside it every flow is zero, and no cell reads a rate
    there: no table is read at a policy year or an attained age the contract does not have.
    """
    return 0 <= duration_mth(t) < end_mth()


def in_deferral(t):
    """Whether month t is in the 연금개시 전 보험기간: issued, and before the 연금개시.

    ``0 <= duration_mth(t) < t_ann()``, on the policy clock.  The 특별계정 exists in these
    months alone: every fund, every charge on the account, the surrender charge and value,
    the death benefit and its guarantee, the de-risking and the 중도인출 are 0 outside them,
    as :mod:`~.VA_KR_S` writes them 0 from ``t_ann()``, and before issue, which
    :mod:`~.VA_KR_S` never reaches.  :func:`proj_len` refuses a 연금개시 past the frame, so
    these months are all in it.
    """
    return 0 <= duration_mth(t) < t_ann()


def pols_new_biz(t):
    """The number of contracts issued in month t: ``policy_count()`` in the issue month.

    The issue month is the one with ``duration_mth(t) == 0``: ``t = 0`` for a point issued
    at the valuation date, ``t = k`` for one issued ``k`` months later.  A point already in
    force at the valuation date has none.  Its acquisition expense falls in that month, on
    these contracts.
    """
    return policy_count() if duration_mth(t) == 0 else 0.0


def age(t):
    """Attained **보험나이** at the start of month ``t``: ``x + floor(d / 12)``, ``d =
    duration_mth(t)``.

    보험나이 increments on the **policy anniversary**, not on the birthday [REG-R25
    제21조], so it steps on the policy clock, twelve policy months apart, wherever the
    valuation date falls: ``age(0)`` is the attained age at the valuation date.
    """
    return age_at_entry() + duration_mth(t) // 12


def policy_year(t):
    """The policy year containing month ``t``, 1-based: ``duration_mth(t) // 12 + 1``.

    The contractual label on the policy clock, which the lapse scale and the commission
    scale are written in.  It is 0 or less before issue, where nothing reads a table by it.
    """
    return duration_mth(t) // 12 + 1


def yrs_completed(t):
    """Completed whole policy years at the **end** of month ``t``: ``(d + 1) // 12``, ``d =
    duration_mth(t)``.

    This is the ``t`` of the 해약공제 scale, whose published rows are labelled 경과 완성 연수
    [S2], on the policy clock.
    """
    return (duration_mth(t) + 1) // 12


def fund_ids():
    """The 특별계정 fund identifiers of this contract's allocation set, in order, as a list.

    :mod:`~.VA_KR_S`'s cell, kept for a reader and for the comparison with
    :mod:`~.VA_KR_S`, whose tuple it equals element by element: a list, which no C type
    holds, so it is an engine cell (the Space docstring's *Reporting cells*), built by an
    explicit loop over :func:`fund_id`, and no other cell calls it.  Every loop over the
    funds runs over the set's positions itself, :func:`fund_count` and :func:`fund_id`, in
    the order this list holds them, the fund table's.
    """
    ids = []
    for pos in range(fund_count()):
        ids.append(fund_id(pos))
    return ids


def fund_count():
    """The number of funds the point's allocation set holds, from ``Data.set_size``.

    The length of :mod:`~.VA_KR_S`'s ``fund_ids()``, at most ``fund_id_max``, since a set
    holds each id once and :func:`proj_len` refuses an id past it.
    """
    return int(data.set_size()[fund_set_code()])                     # noqa: F821


def fund_id(pos):
    """The id of the fund at position ``pos`` of the point's allocation set, in the fund
    table's order, from ``Data.set_fund_id``.

    ``pos`` runs from 0 to ``fund_count() - 1``, in the order :mod:`~.VA_KR_S`'s
    ``fund_ids()`` holds the ids and its sums run in, so that a loop over the positions,
    taking each id from here, sums the funds as :mod:`~.VA_KR_S` does.  A position outside
    the set raises ``ValueError``, naming the point.
    """
    if pos < 0 or pos >= fund_count():
        raise ValueError(f"point_id {point_id()}: its fund set holds no fund at position "
                         f"{pos}")
    return int(data.set_fund_id()[fund_set_code(), pos])             # noqa: F821


def fund_alloc(j):
    """The share of the 특별계정 투입보험료 allocated to fund ``j``, fixed at issue.

    Selection at issue is up to three funds including a 채권형, in 5% steps [S1] [S5].  There
    is no rebalancing, so the realised mix drifts away from this allocation and the drift
    is itself a modelled quantity — which is why a contract in force carries the value of
    each fund, :func:`fund_pp_init`, and not the account alone split by the allocation.
    ``Data.set_alloc`` at the point's set and the position of ``j`` in it, found by a scan
    of the set's ids; an id the set does not hold raises ``ValueError``, naming the point,
    where :mod:`~.VA_KR_S`'s lookup raised ``KeyError``.
    """
    s = fund_set_code()
    for pos in range(fund_count()):
        if data.set_fund_id()[s, pos] == j:                          # noqa: F821
            return float(data.set_alloc()[s, pos])                   # noqa: F821
    raise ValueError(f"point_id {point_id()}: its fund set holds no fund {j}")


def fund_mgmt_fee(j):
    """특별계정 운용보수 of fund ``j``, per annum: 채권형 0.40%, 주식형 0.60% [S2].

    Deducted **daily**, at rate/365, out of net assets before the 기준가격 is struck
    [S7 제43조제2호] — so it lives inside the unit price and not in the 월공제액.  The model
    takes it monthly at rate/12 **[std]**, the monthly grid having no daily step.
    ``Data.set_mgmt_fee`` at the point's set and the position of ``j``, refused as
    :func:`fund_alloc` refuses.
    """
    s = fund_set_code()
    for pos in range(fund_count()):
        if data.set_fund_id()[s, pos] == j:                          # noqa: F821
            return float(data.set_mgmt_fee()[s, pos])                # noqa: F821
    raise ValueError(f"point_id {point_id()}: its fund set holds no fund {j}")


def fund_is_bond(j):
    """True when fund ``j`` is the 채권형, the fund the mandatory floor is measured on.

    ``Data.set_is_bond`` at the point's set and the position of ``j``, 1 where its
    ``asset_class`` is exactly ``bond``, as :mod:`~.VA_KR_S` compares it, refused as
    :func:`fund_alloc` refuses.
    """
    s = fund_set_code()
    for pos in range(fund_count()):
        if data.set_fund_id()[s, pos] == j:                          # noqa: F821
            return bool(data.set_is_bond()[s, pos])                  # noqa: F821
    raise ValueError(f"point_id {point_id()}: its fund set holds no fund {j}")


def bond_floor():
    """The mandatory minimum 채권형 weight for this contract's 연금개시 전 보험기간.

    The same ladder appears at two carriers eight years apart — 12년 미만 ≥80%, 12년 ≥70%,
    12년 초과 ≥50% — and it binds both the premium allocation and the account mix,
    surviving every later 펀드변경 [S1] [R1].  :func:`proj_len` holds the fund set's
    allocation to it at issue.
    """
    if defer_years() < 12:
        return bond_floor_short                                      # noqa: F821
    elif defer_years() == 12:
        return bond_floor_mid                                        # noqa: F821
    return bond_floor_long                                           # noqa: F821


def gross_return(j):
    """The annual **gross** separate-account asset return of fund ``j``, constant.

    Gross of the 운용보수, which :func:`fund_mgmt_fee` then takes inside the 기준가격, so the
    management fee is a modelled cash flow rather than an assumption.  **Every return
    assumption on this product is [std]** [R10] [S11].  One rate with no month, so that it
    reads the same on either clock (KRLIB-SEC-PLAN.md §6.9, *Decided* 1).  The return
    table's lines are ``Data``'s vectors, line by line, each line's path, fund and return,
    and the scan finds the line of the point's path, :func:`scenario_code`, and fund ``j``,
    as :mod:`~.VA_KR_S`'s ``.at`` finds it: ``Data.return_rates`` holds each pair to one
    line, and ``Data.model_point_table`` refuses a point whose path sets no return for a
    fund of its set.  A fund the path sets none for raises ``ValueError``, naming the
    point, where :mod:`~.VA_KR_S` raised ``KeyError``.
    """
    c = scenario_code()
    for i in range(data.return_line_count()):                        # noqa: F821
        if (data.return_line_scenario()[i] == c                      # noqa: F821
                and data.return_line_fund()[i] == j):                # noqa: F821
            return float(data.return_line_rate()[i])                 # noqa: F821
    raise ValueError(f"point_id {point_id()}: return_scenario.csv sets no return for fund "
                     f"{j} on its scenario_id")


def fund_growth(j):
    """One month's growth factor on fund ``j``: gross return, then the 운용보수.

    ``(1 + i_j) ** (1/12) * (1 - f_j / 12)``.  The two are written as separate factors
    because they happen at different places — the return accrues on the assets, the fee is
    taken out of net assets before the 기준가격 is struck [S7 제43조제2호].
    """
    return (1.0 + gross_return(j)) ** (1.0 / 12.0) * (
        1.0 - fund_mgmt_fee(j) / 12.0)


def charge_rate(line):
    """One row of the 수수료 안내표: ``data.charge_table()``'s ``value`` for ``line``.

    The lines are the ones a savings-type variable contract must publish — 계약체결비용,
    계약관리비용, 위험보험료, 보증비용, 특별계정운용비용, 해약공제비용 and the 연금수령기간 중
    비용 — plus the commission scale and the insurer's own unit expenses [R2].  Read from
    ``Data.charge_rates``, which checks the table first.  :mod:`~.VA_KR_S`'s cell, kept for
    a reader and for the comparison with :mod:`~.VA_KR_S`: it takes a line by its name,
    text, which no C type holds, so it is an engine cell (the Space docstring's *Reporting
    cells*), and no other cell calls it.  Every charge a formula reads is ``Data``'s number
    of its line instead, ``data.acq_charge()`` and the rest, the same float.
    """
    return float(data.charge_rates().at[line, "value"])              # noqa: F821


def loading_rate():
    """부가보험료 as a fraction of the 기본보험료: 5.17% + 3.50% + 0.00% = **8.67%**.

    The complement, 91.33%, is the 특별계정 투입 ratio, and it is also the 부가보험료 that
    별표 14 excludes in computing the 연납순보험료 for the 표준해약공제액 cap [REG-R20].
    """
    return (data.acq_charge() + data.maint_charge_in()               # noqa: F821
            + data.other_charge())                                   # noqa: F821


def prem_ann_pp():
    """The annualized 기본보험료, ``12 * basic_prem_pp()``."""
    return 12.0 * basic_prem_pp()


def prem_total_pp():
    """보험료총액 as contracted: the whole 기본보험료 payable over the 납입기간.

    ``12 * pay_term() * basic_prem_pp()`` — ₩36,000,000 (3,600만원) on the anchor cell.
    """
    return prem_ann_pp() * pay_term()


def premium_mth_pp_pm(m):
    """기본보험료 payable in policy month ``m``, level and in advance.

    The basic premium while ``m`` is inside the 납입기간 and before the 연금개시,
    ``m < min(pay_months(), t_ann())``, and 0 after: :mod:`~.VA_KR_S`'s test, keyed by the
    policy month, so that the premiums paid before the valuation date read their schedule
    with no month of the projection (:func:`prem_paid_gross_pp`).  Read at policy months 0
    or more alone.
    """
    if m < min(pay_months(), t_ann()):
        return basic_prem_pp()
    return 0.0


def premium_mth_pp(t):
    """기본보험료 payable in month ``t``, level and in advance.

    :func:`premium_mth_pp_pm` of the policy month month ``t`` falls in, so the premium stops
    at 납입완료 on the policy clock, wherever the valuation date falls.  0 outside the
    frame, before any policy month is read.
    """
    if not is_active(t):
        return 0.0
    return premium_mth_pp_pm(duration_mth(t))


def addl_prem_pp_pm(m):
    """추가납입보험료 paid in policy month ``m``, subject to the cumulative 200% cap.

    Permitted to 200% of the basic premium paid and payable, cumulative, with **no loading**
    [S1]: ``min(r P, room)``, ``room`` the cap less the ``r P m`` paid in the ``m`` months
    before, floored at 0 — :mod:`~.VA_KR_S`'s formula on the policy month, the cap and the
    floor each keeping a NaN and otherwise :mod:`~.VA_KR_S`'s ``max(0.0, min(r P, room))``.
    With ``addl_prem_ratio`` at most ``addl_prem_cap_ratio``, which :func:`proj_len` holds,
    the room is at least ``r P`` in every paying month, equal to it in the last at the cap.
    Off unless the model point sets :func:`addl_prem_ratio`.  Read at policy months 0 or
    more alone.
    """
    if addl_prem_ratio() <= 0.0 or m >= min(pay_months(), t_ann()):
        return 0.0
    paid = addl_prem_ratio() * basic_prem_pp() * m
    room = addl_prem_cap_ratio * prem_total_pp() - paid              # noqa: F821
    full = addl_prem_ratio() * basic_prem_pp()
    v = full if full != full else room if room != room else min(full, room)
    return v if v != v else max(0.0, v)


def addl_prem_pp(t):
    """추가납입보험료 paid in month ``t``: :func:`addl_prem_pp_pm` of its policy month.

    The single largest lever a policyholder has over this product's cost, and the reason
    the front-loaded 계약체결비용 is levied on the 기본보험료 alone.  0 outside the frame.
    """
    if not is_active(t):
        return 0.0
    return addl_prem_pp_pm(duration_mth(t))


def prem_pp_pm(m):
    """Total premium per contract in policy month ``m``: 기본보험료 plus 추가납입보험료."""
    return premium_mth_pp_pm(m) + addl_prem_pp_pm(m)


def prem_pp(t):
    """Total premium per contract in month ``t``: 기본보험료 plus 추가납입보험료."""
    return premium_mth_pp(t) + addl_prem_pp(t)


def acq_charge_pp(t):
    """계약체결비용 (*gyeyak chegyeol biyong*), 5.17% of the 기본보험료 [S2].

    Deducted from the premium **in the 일반계정** before it reaches the fund, for ten years
    from the 계약일 and nil thereafter [S2], for the shorter of ten years and the 납입기간
    **[std]**: in policy months ``d < min(pay_months(), 12 * acq_charge_years, t_ann())`` on
    the policy clock.  ₩15,510 a month on the anchor cell.  0 outside the frame.
    """
    if not is_active(t):
        return 0.0
    if duration_mth(t) < min(pay_months(), 12 * acq_charge_years, t_ann()):  # noqa: F821
        return data.acq_charge() * basic_prem_pp()                   # noqa: F821
    return 0.0


def maint_charge_in_pp(t):
    """계약관리비용 inside the 납입기간, 3.50% of the 기본보험료 [S2].

    Deducted from the premium, in the 일반계정, in policy months before
    ``min(pay_months(), t_ann())``.  ₩10,500 a month on the anchor cell.  0 outside the
    frame.
    """
    if not is_active(t):
        return 0.0
    if duration_mth(t) < min(pay_months(), t_ann()):
        return data.maint_charge_in() * basic_prem_pp()              # noqa: F821
    return 0.0


def other_charge_pp(t):
    """기타비용, nil in the base run **[std]**.

    [R2]'s cash-flow identity names it and [S7 제2조] confirms it is deducted at premium
    payment, but no retrieved 상품요약서 quantifies it.  Held at zero so the premium
    allocation reproduces the observed 91.33% exactly; the line is kept because the identity
    needs it.  In policy months before ``min(pay_months(), t_ann())``; 0 outside the frame.
    """
    if not is_active(t):
        return 0.0
    if duration_mth(t) < min(pay_months(), t_ann()):
        return data.other_charge() * basic_prem_pp()                 # noqa: F821
    return 0.0


def prem_charge_pp(t):
    """The whole deduction taken **at premium payment**, in the 일반계정 [S7 제2조].

    계약체결비용 + 납입 중 계약관리비용 + 기타비용.  It never enters the 특별계정, which is the
    first of the product's two deduction points.
    """
    return acq_charge_pp(t) + maint_charge_in_pp(t) + other_charge_pp(t)


def prem_alloc_ratio(t):
    """특별계정 투입보험료 as a fraction of the 기본보험료 in month ``t``.

    **91.33%** while both front-end charges run, rising to 100% once the 계약체결비용 stops
    [R2]; 0 in a month with no basic premium, outside the frame among them.
    """
    if premium_mth_pp(t) <= 0.0:
        return 0.0
    return (premium_mth_pp(t) - prem_charge_pp(t)) / basic_prem_pp()


def prem_to_av_pp(t):
    """특별계정 투입보험료: what actually reaches the fund and buys 좌 in month ``t``.

    ``납입보험료 − (계약체결비용 + 납입 중 계약유지비용 + 기타비용) = 순보험료 + 납입 후
    계약유지비용`` [R2]; 추가납입보험료 attracts no loading and enters in full [S1].  0 outside
    the 연금개시 전 보험기간 (:func:`in_deferral`).
    """
    if not in_deferral(t):
        return 0.0
    return premium_mth_pp(t) - prem_charge_pp(t) + addl_prem_pp(t)


def risk_prem_rate(x):
    """위험보험료 rate at attained 보험나이 ``x``, a fraction of the 기본보험료.

    A banded lookup: the applicable row is the last at or below ``x``.  The published band
    is 0.004%–0.011% — ₩12 to ₩32 a month on the anchor cell [S2] [S4]; the **scale across
    the band is [std]**.  The bands are ``Data``'s vectors, line by line in the file's
    order, each band's ``age_from`` and rate, and the scan takes the last line at or below
    ``x``, as :mod:`~.VA_KR_S`'s ``rows.iloc[-1]`` does; ``Data.risk_band_count``, which
    the scan reads first, checks the table, its ``age_from`` rising down the file.  An age
    below the table's first band is refused, naming the point, where :mod:`~.VA_KR_S`
    raised ``IndexError``.  Cached by the age, so a point scans the bands once an age.
    """
    found = -1
    for i in range(data.risk_band_count()):                          # noqa: F821
        if data.risk_band_from()[i] <= x:                            # noqa: F821
            found = i
    if found < 0:
        raise ValueError(f"point_id {point_id()}: risk_prem_table.csv has no band at "
                         f"attained age {x}")
    return float(data.risk_band_rate()[found])                       # noqa: F821


def risk_prem_pp(t):
    """위험보험료 (*wiheom boheomnyo*) in month ``t``, part of the 월공제액.

    ₩24 a month on the anchor cell at issue.  It buys the 고도재해장해급여금 of ₩10,000,000
    per 구좌 [S1] [S2], which this model **charges for and never pays** [REG-R34]
    [REG-R61].  0 outside the 연금개시 전 보험기간, before the attained age is read.
    """
    if not in_deferral(t):
        return 0.0
    return risk_prem_rate(age(t)) * basic_prem_pp()


def maint_charge_after_pp(t):
    """계약관리비용 after 납입완료, 1.33% of the 기본보험료 [S2].

    Taken from the 계약자적립액 on the 월계약해당일 [S7 제2조], in policy months from
    ``pay_months()`` to the 연금개시 — ₩3,990 a month on the anchor cell.  At 납입완료 the
    monthly deduction **rises**, with no premium arriving to offset it.
    """
    if not in_deferral(t):
        return 0.0
    if pay_months() <= duration_mth(t):
        return data.maint_charge_after() * basic_prem_pp()           # noqa: F821
    return 0.0


def gmdb_charge_pp(t):
    """최저사망보험금 보증비용, 연 0.07% of the 계약자적립액, monthly [S1].

    Deducted from the 특별계정 in the 월공제액 and held in the 일반계정 as 최저사망보험금
    보증준비금 [R2]; compulsory under 감독규정 제7-60조제7호 [REG-R16].  0 outside the
    연금개시 전 보험기간.
    """
    if not in_deferral(t):
        return 0.0
    return data.gmdb_charge() / 12.0 * av_pp_at(t, BEF_DEDUCT)     # noqa: F821


def gmab_prem_base_pp(t):
    """보험료총액, the base of the premium component of the GMAB charge.

    「이미 납입한 보험료(특약보험료 제외) 및 추후 납입할 기본보험료 합계」 [S1]: with no
    추가납입 the constant :func:`prem_total_pp`, ₩36,000,000 on the anchor cell; with
    추가납입 it grows by ``r P`` a paying month, ``min(d, min(pay_months(), t_ann()))`` of
    them at policy month ``d`` on the policy clock.  0 outside the frame.
    """
    if not is_active(t):
        return 0.0
    return prem_total_pp() + addl_prem_ratio() * basic_prem_pp() * min(
        duration_mth(t), min(pay_months(), t_ann()))


def gmab_charge_asset_pp(t):
    """최저연금적립금 보증비용, asset component: 연 0.25% of the 계약자적립액 [S1].

    0 on the 미보증형 and outside the 연금개시 전 보험기간.
    """
    if not in_deferral(t) or gmab_flag() == 0:
        return 0.0
    return data.gmab_charge_asset() / 12.0 * av_pp_at(t, BEF_DEDUCT)  # noqa: F821


def gmab_charge_prem_pp(t):
    """최저연금적립금 보증비용, premium component: 연 0.30% of 보험료총액 [S1].

    Levied 「납입기간(최대 7년) 동안」 — in policy months before ``min(pay_months(), 12 *
    gmab_charge_years, t_ann())`` — and **not** on the fund.  ₩9,000 a month on the anchor
    cell.  0 on the 미보증형 and outside the frame.
    """
    if gmab_flag() == 0 or not is_active(t):
        return 0.0
    if duration_mth(t) >= min(pay_months(), 12 * gmab_charge_years,  # noqa: F821
                              t_ann()):
        return 0.0
    return data.gmab_charge_prem() / 12.0 * gmab_prem_base_pp(t)     # noqa: F821


def gmab_charge_pp(t):
    """최저연금적립금 보증비용 in month ``t``: the asset and premium components together."""
    return gmab_charge_asset_pp(t) + gmab_charge_prem_pp(t)


def mth_deduct_pp(t):
    """월공제액 (*wolgongjeaek*) — the second deduction point, taken from the fund.

    위험보험료 + 납입 후 계약관리비용 + 최저사망보험금 보증비용 + 최저연금적립금 보증비용,
    cancelled out of the 계약자적립액 on the 월계약해당일 [S7 제2조], capped at the available
    account value **[std]**: :mod:`~.VA_KR_S`'s ``min(raw, max(0.0, AV))``, the cap and its
    floor each keeping a NaN.  0 outside the 연금개시 전 보험기간.
    """
    if not in_deferral(t):
        return 0.0
    raw = (risk_prem_pp(t) + maint_charge_after_pp(t)
           + gmdb_charge_pp(t) + gmab_charge_pp(t))
    av = av_pp_at(t, BEF_DEDUCT)                                     # noqa: F821
    return raw if raw != raw else av if av != av else min(raw, max(0.0, av))


def wd_pp(t):
    """중도인출금 (*jungdo inchul*) taken in month ``t``, per contract.

    Off unless the model point sets :func:`wd_ratio`.  Taken once a policy year on the
    계약해당일 **[std]**, from the ``wd_start_year``-th, on the policy clock, and bounded by
    every published limit: at most 50% of the 해약환급금, a residual 계약자적립액 of at least
    ₩5,000,000 per 구좌 — the anchor carrier's figure [S1], matched by [S5]; [S2] publishes
    ₩3,000,000 — and cumulative withdrawals inside the first ten years no greater than the
    premiums actually paid [S1] [S2] [S5] [REG-R58]: the gross premiums paid to date less
    the withdrawals to date entering the month, which on a point valued in the withdrawal's
    month is :func:`wd_cum_pp_init`.  No fee is charged [S1] [S2] [S9].

    :mod:`~.VA_KR_S`'s ``max(0.0, min(caps))`` over the four limits, each floored at 0, in
    its order: written as successive ``min`` s, the earlier operand kept on a tie as
    ``min`` of a list keeps it, each floor and each ``min`` keeping a NaN.  0 outside the
    연금개시 전 보험기간.
    """
    if not in_deferral(t) or wd_ratio() <= 0.0:
        return 0.0
    d = duration_mth(t)
    if d < 12 * wd_start_year() or d % 12 != 0 or d == 0:
        return 0.0
    base = av_pp_at(t, BEF_DEDUCT) - mth_deduct_pp(t)                # noqa: F821
    if base <= 0.0:
        return 0.0
    v = base - surr_chg_pp(t)
    cv = v if v != v else max(0.0, v)
    r = base - wd_min_residual_pp                                    # noqa: F821
    residual = r if r != r else max(0.0, r)
    least = min(min(wd_ratio() * cv, wd_max_cv_ratio * cv), residual)  # noqa: F821
    if d < 12 * wd_cum_cap_years:                                    # noqa: F821
        prior = wd_cum_pp(t - 1) if t > t_entry() else wd_cum_pp_init()
        u = prem_paid_gross_pp(t) - prior
        room = u if u != u else max(0.0, u)
        least = room if room != room else min(least, room)
    return least if least != least else max(0.0, least)


def wd_cum_pp_init():
    """The 중도인출 to date entering the valuation month, per contract.

    The ``wd_cum_pp_init`` column on a point in force, :mod:`~.VA_KR_S`'s ``wd_cum_pp(d -
    1)`` on a point restated from it at its month ``d``, which the ten-year cumulative cap
    reads; 0 on a point not yet in force, whose withdrawals open at nil at issue.  ``Data``
    holds it to 0 or more, and to 0 where the 중도인출 is off; :func:`proj_len` to 0 where
    no 계약해당일 before the valuation month and the 연금개시 can have borne one.  From
    ``Data.wd_cum_pp_init``, 0.0 where the column is blank, which this reads only where the
    point is in force, where ``Data`` holds the column present (USLIB-SEC-PLAN.md R8).
    """
    if duration_mth_init() > 0:
        return float(data.wd_cum_pp_init()[idx])                     # noqa: F821
    return 0.0


def wd_cum_pp(t):
    """Cumulative 중도인출금 taken to the end of month ``t``, per contract.

    The withdrawals to date entering the month, :func:`wd_cum_pp_init` at :func:`t_entry`
    and ``wd_cum_pp(t - 1)`` after it, plus the month's.  0 before the point is on the
    books.
    """
    if t < t_entry():
        return 0.0
    prior = wd_cum_pp(t - 1) if t > t_entry() else wd_cum_pp_init()
    return prior + wd_pp(t)


def prem_paid_gross_pp(t):
    """Premiums actually paid to the end of month ``t``, **before** any withdrawal
    reduction.

    The base of the ten-year cumulative withdrawal limit [S1] [S2] [S5], stated on
    「실제 납입한 보험료 총액」, and so not the reduced guarantee base :func:`prem_paid_pp`.
    A running sum of a deterministic schedule, so it needs no opening state: at
    :func:`t_entry` one loop sums the premiums of the policy months before it from issue,
    :func:`prem_pp_pm`, and adds the month's, and each later month adds its own to the
    month before — the same additions in the same order as :mod:`~.VA_KR_S`'s running sum,
    to the last bit, as ``SPIA_US_SEC``'s instalments to date are (KRLIB-SEC-PLAN.md §6.9,
    *Decided* 3).  0 before the point is on the books.
    """
    if t < t_entry():
        return 0.0
    if t == t_entry():
        total = 0.0
        for m in range(max(duration_mth_init(), 0)):
            total = total + prem_pp_pm(m)
        return total + prem_pp(t)
    return prem_paid_gross_pp(t - 1) + prem_pp(t)


def fund_pp_init(j):
    """F_j at the valuation instant: the value of fund ``j`` entering month 0.

    On a point in force, the ``fund_pp_init_<j>`` column: :mod:`~.VA_KR_S`'s ``fund_pp(d -
    1, j)`` on a point restated from it at its month ``d``, the fund's value entering the
    month before its premium, 0 on a point valued after its 연금개시, the account having
    moved to the 일반계정.  On a point not yet in force, 0: the account opens at nil at
    issue, before the first premium.  The split is state, not the allocation's: the funds
    pay different 운용보수, may earn different returns, and the de-risking leaves an 80/20
    mix where the allocation was 50/50 (KRLIB-SEC-PLAN.md §6.9).  From
    ``Data.fund_pp_init``, the point's fund values by their position in its set, at the
    position of ``j``, found
    by a scan of the set's ids; 0.0 where the column is blank, which this reads only where
    the point is in force, where ``Data`` holds each fund of the set present.  An id the
    set does not hold raises ``ValueError``, naming the point, on a point in force.
    """
    if duration_mth_init() > 0:
        s = fund_set_code()
        for pos in range(fund_count()):
            if data.set_fund_id()[s, pos] == j:                      # noqa: F821
                return float(data.fund_pp_init()[idx, pos])          # noqa: F821
        raise ValueError(f"point_id {point_id()}: its fund set holds no fund {j}")
    return 0.0


def av_pp_init():
    """AV at the valuation instant: the 계약자적립액 entering month 0, the funds summed.

    ``sum(fund_pp_init(j) for j in fund_ids())``, :mod:`~.VA_KR_S`'s sum over the funds in
    its order, so that on a point restated from :mod:`~.VA_KR_S` at its month ``d`` it is
    :mod:`~.VA_KR_S`'s ``av_pp(d - 1)`` to the last bit.  0 on a point not yet in force and
    on one valued after its 연금개시.  The opening balance of the account's roll-forward,
    the transfer of a point valued in its 연금개시 month and the account the annuity is
    struck from there.

    :mod:`~.VA_KR_S` sums the funds with Python's ``sum``, which a compiled cell cannot
    call, so the sum here is the loop ``sum`` runs on floats from Python 3.12, written out
    over the same terms in the same order, the set's funds by position: Neumaier's
    improvement of Kahan's summation, the rounding error of each addition carried and added
    back once at the end, unless it is not a finite number.  So it is :mod:`~.VA_KR_S`'s
    float to the last bit; on a set of two funds, as every shipped set is, it is the plain
    total too, a compensated sum of two terms rounding as their one addition does, and on
    three it parts from a plain loop (KRLIB-SEC-PLAN.md §6.9, *C*, *Sums*).
    """
    total = 0.0
    c = 0.0
    for pos in range(fund_count()):
        x = fund_pp_init(fund_id(pos))
        u = total + x
        if abs(total) >= abs(x):
            c = c + ((total - u) + x)
        else:
            c = c + ((x - u) + total)
        total = u
    if c != 0.0 and abs(c) <= 1.7976931348623157e308:
        total = total + c
    return total


def fund_pp_at(t, j, timing):
    """The balance of fund ``j`` inside month ``t``, per contract, at ``timing``.

    ``BEF_PREM`` opens the month: :func:`fund_pp_init` at :func:`t_entry`, the value the
    point carries into the valuation month, and ``fund_pp(t - 1, j)`` after it.
    ``BEF_DEDUCT`` has taken the 특별계정 투입보험료 in at the fixed allocation;
    ``AFT_DEDUCT`` has cancelled the 월공제액 and any 중도인출 pro rata across the funds;
    ``AFT_DERISK`` has applied the mandatory pre-annuitisation reallocation.
    :func:`fund_pp` then grows this last one over the month, having read its own previous
    month first, so that its chain runs one cell a month.  0 outside the
    연금개시 전 보험기간.  These are int References, 4 to 7, named as :mod:`~.VA_KR_S`'s
    strings name them (the Space docstring's *Codes*); any other timing raises, the
    count's four, inside the caches' width, among them.

    The 채권형 funds' total at ``AFT_DEDUCT`` is :mod:`~.VA_KR_S`'s ``sum`` written out as
    the loop ``sum`` runs from Python 3.12, as :func:`av_pp_at`'s is, over the set's 채권형
    funds in their order; and where it is nil, the 채권형 funds' count, which
    :mod:`~.VA_KR_S` took as ``len`` of a list, is ``Data.set_bond_count``'s.
    """
    if not in_deferral(t):
        return 0.0
    if timing == BEF_PREM:                                           # noqa: F821
        return fund_pp(t - 1, j) if t > t_entry() else fund_pp_init(j)
    if timing == BEF_DEDUCT:                                         # noqa: F821
        return (fund_pp_at(t, j, BEF_PREM)                           # noqa: F821
                + prem_to_av_pp(t) * fund_alloc(j))
    if timing == AFT_DEDUCT:                                         # noqa: F821
        total = av_pp_at(t, BEF_DEDUCT)                              # noqa: F821
        out = mth_deduct_pp(t) + wd_pp(t)
        if total <= 0.0:
            return fund_pp_at(t, j, BEF_DEDUCT)                      # noqa: F821
        share = fund_pp_at(t, j, BEF_DEDUCT) / total                 # noqa: F821
        return fund_pp_at(t, j, BEF_DEDUCT) - out * share            # noqa: F821
    if timing == AFT_DERISK:                                         # noqa: F821
        total = av_pp_at(t, AFT_DEDUCT)                              # noqa: F821
        bond = 0.0
        c = 0.0
        for pos in range(fund_count()):
            k = fund_id(pos)
            if fund_is_bond(k):
                x = fund_pp_at(t, k, AFT_DEDUCT)                     # noqa: F821
                u = bond + x
                if abs(bond) >= abs(x):
                    c = c + ((bond - u) + x)
                else:
                    c = c + ((x - u) + bond)
                bond = u
        if c != 0.0 and abs(c) <= 1.7976931348623157e308:
            bond = bond + c
        if derisk_amount_pp(t) <= 0.0:
            return fund_pp_at(t, j, AFT_DEDUCT)                      # noqa: F821
        if fund_is_bond(j):
            return fund_pp_at(t, j, AFT_DEDUCT) + derisk_amount_pp(t) * (  # noqa: F821
                fund_pp_at(t, j, AFT_DEDUCT) / bond if bond > 0.0    # noqa: F821
                else 1.0 / float(data.set_bond_count()[fund_set_code()]))  # noqa: F821
        risky = total - bond
        if risky <= 0.0:
            return fund_pp_at(t, j, AFT_DEDUCT)                      # noqa: F821
        return fund_pp_at(t, j, AFT_DEDUCT) * (                      # noqa: F821
            1.0 - derisk_amount_pp(t) / risky)
    raise ValueError("invalid timing")


def derisk_amount_pp(t):
    """The amount moved into the 채권형 by the mandatory pre-annuitisation de-risking.

    「「연금지급개시일 − 3년」시점부터 매년 연계약해당일에 … 채권형 … 계약자적립액의 합계가
    펀드 전체 계약자적립액의 80% 미만인 경우 … 자동 조정됩니다」 [S1].  Applied at the three
    annual 계약해당일 inside the window, policy months ``T - 36``, ``T - 24`` and ``T - 12``
    on the policy clock, after the 월공제액 and before the month's growth **[std]**:
    ``max(0, 80% of the account − the 채권형)``, the floor keeping a NaN.  On, and not
    optional.  0 in every other month and outside the 연금개시 전 보험기간.  The 채권형
    total is :mod:`~.VA_KR_S`'s ``sum`` written out as the loop ``sum`` runs from Python
    3.12, as :func:`fund_pp_at`'s is.
    """
    if not in_deferral(t):
        return 0.0
    d = duration_mth(t)
    if d % 12 != 0 or d == 0:        # a 계약해당일, not the 계약일 itself
        return 0.0
    if not (0 < t_ann() - d <= 12 * derisk_lead_years):              # noqa: F821
        return 0.0
    total = av_pp_at(t, AFT_DEDUCT)                                  # noqa: F821
    bond = 0.0
    c = 0.0
    for pos in range(fund_count()):
        k = fund_id(pos)
        if fund_is_bond(k):
            x = fund_pp_at(t, k, AFT_DEDUCT)                         # noqa: F821
            u = bond + x
            if abs(bond) >= abs(x):
                c = c + ((bond - u) + x)
            else:
                c = c + ((x - u) + bond)
            bond = u
    if c != 0.0 and abs(c) <= 1.7976931348623157e308:
        bond = bond + c
    v = derisk_bond_target * total - bond                            # noqa: F821
    return v if v != v else max(0.0, v)


def fund_pp(t, j):
    """The balance of fund ``j`` at the **end** of month ``t``, per contract.

    ``AFT_DERISK`` grown by :func:`fund_growth`, which carries the gross asset return and
    the 운용보수 together, the fee being deducted inside the 기준가격 [S7 제43조제2호]:
    :mod:`~.VA_KR_S`'s formula, ``fund_pp_at(t, j, AFT_DERISK) * fund_growth(j)``.  The
    chain of the fund, one cell a month: the month before, ``fund_pp(t - 1, j)``, is read
    first, back to :func:`t_entry`, where the fund opens on :func:`fund_pp_init`; then the
    month's steps are :func:`fund_pp_at`'s, the premium bought at the allocation, the
    월공제액 and any 중도인출 cancelled pro rata on the fund's share at ``BEF_DEDUCT``, the
    de-risking, each reading the month before from its cache.  :mod:`~.VA_KR_S` reads its
    previous month through the four instants of :func:`fund_pp_at` and the two of
    :func:`av_pp_at`, seven cells a month; read first here, the chain runs one cell a
    month, this one, and the instants run above it alone, so a compiled model holds one
    frame of this small cell a month on its C stack, where a cell making the month's
    steps itself holds all their locals in each (KRLIB-SEC-PLAN.md §6.9, *C*, *The stack*;
    measured at the C step, M18).  0 from the 연금개시, the 특별계정 having been emptied into
    the 일반계정 [S6], and before issue.
    """
    if not in_deferral(t):
        return 0.0
    if t > t_entry():
        fund_pp(t - 1, j)
    return fund_pp_at(t, j, AFT_DERISK) * fund_growth(j)             # noqa: F821


def av_pp_at(t, timing):
    """계약자적립액 inside month ``t``, per contract: the funds summed at ``timing``.

    :mod:`~.VA_KR_S` sums the funds with Python's ``sum``, which a compiled cell cannot
    call, so the sum here is the loop ``sum`` runs on floats from Python 3.12, written out
    over the same terms in the same order, the set's funds by position: Neumaier's
    improvement of Kahan's summation, the rounding error of each addition carried and added
    back once at the end, unless it is not a finite number.  So it is :mod:`~.VA_KR_S`'s
    float to the last bit; on a set of two funds, as every shipped set is, it is the plain
    total too, a compensated sum of two terms rounding as their one addition does, and on
    three it parts from a plain loop (KRLIB-SEC-PLAN.md §6.9, *C*, *Sums*).
    """
    total = 0.0
    c = 0.0
    for pos in range(fund_count()):
        x = fund_pp_at(t, fund_id(pos), timing)
        u = total + x
        if abs(total) >= abs(x):
            c = c + ((total - u) + x)
        else:
            c = c + ((x - u) + total)
        total = u
    if c != 0.0 and abs(c) <= 1.7976931348623157e308:
        total = total + c
    return total


def av_pp(t):
    """계약자적립액 (*gyeyakja jeongnibaek*) at the **end** of month ``t``, per contract.

    「납입보험료에서 월공제액 및 인출금액 등을 공제한 금액을 특별계정의 운용실적을 반영하여
    계산한 금액」 [S7 제2조] [S4] [S5].  On the monthly grid::

        AV(t) = [ AV(t-1) + P_sa(t) - D(t) - W(t) ] x (1+i)^(1/12) x (1 - f/12)

    fund by fund, opening on the funds the point carries at the valuation date.  The exact
    form sits in the **산출방법서**, a filed 기초서류 that is not public [REG-R18
    제7-64조], so this recursion is a **[std]** construction consistent with, and not
    derived from, the retrieved documents.  0 outside the 연금개시 전 보험기간.  The funds'
    total is :mod:`~.VA_KR_S`'s ``sum`` written out as the loop ``sum`` runs from Python
    3.12, as :func:`av_pp_at`'s is.
    """
    if not in_deferral(t):
        return 0.0
    total = 0.0
    c = 0.0
    for pos in range(fund_count()):
        x = fund_pp(t, fund_id(pos))
        u = total + x
        if abs(total) >= abs(x):
            c = c + ((total - u) + x)
        else:
            c = c + ((x - u) + total)
        total = u
    if c != 0.0 and abs(c) <= 1.7976931348623157e308:
        total = total + c
    return total


def bond_weight(t):
    """The 채권형 share of the 계약자적립액 at the end of month ``t``.

    Compared against :func:`bond_floor` by :func:`check_bond_floor`.  With no rebalancing
    it drifts, and on the shipped scenarios it drifts **upwards**, the 채권형 carrying the
    lower 운용보수 on the same gross asset return.  1.0 outside the 연금개시 전 보험기간 and
    where the account is nil, as :mod:`~.VA_KR_S` gives it from ``t_ann()``.  The 채권형
    total is :mod:`~.VA_KR_S`'s ``sum`` written out as the loop ``sum`` runs from Python
    3.12, as :func:`av_pp`'s is.
    """
    if not in_deferral(t) or av_pp(t) <= 0.0:
        return 1.0
    total = 0.0
    c = 0.0
    for pos in range(fund_count()):
        j = fund_id(pos)
        if fund_is_bond(j):
            x = fund_pp(t, j)
            u = total + x
            if abs(total) >= abs(x):
                c = c + ((total - u) + x)
            else:
                c = c + ((x - u) + total)
            total = u
    if c != 0.0 and abs(c) <= 1.7976931348623157e308:
        total = total + c
    return total / av_pp(t)


def inv_income_pp(t):
    """Gross separate-account investment return credited over month ``t``, per contract.

    Before the 운용보수.  Not a liability cash flow and not a column of :func:`result_cf`:
    it is the asset-side quantity the account roll-forward needs.  0 outside the 연금개시 전
    보험기간.  The funds' total is :mod:`~.VA_KR_S`'s ``sum`` written out as the loop
    ``sum`` runs from Python 3.12, each fund's term in :mod:`~.VA_KR_S`'s order of
    operations, as :func:`av_pp_at`'s is.
    """
    if not in_deferral(t):
        return 0.0
    total = 0.0
    c = 0.0
    for pos in range(fund_count()):
        j = fund_id(pos)
        x = (fund_pp_at(t, j, AFT_DERISK)                            # noqa: F821
             * ((1.0 + gross_return(j)) ** (1.0 / 12.0) - 1.0))
        u = total + x
        if abs(total) >= abs(x):
            c = c + ((total - u) + x)
        else:
            c = c + ((x - u) + total)
        total = u
    if c != 0.0 and abs(c) <= 1.7976931348623157e308:
        total = total + c
    return total


def mgmt_fee_pp(t):
    """특별계정 운용보수 taken over month ``t``, per contract — 0.50% a year blended.

    Taken out of net assets before the 기준가격 is struck [S7 제43조제2호] and transferred to
    the 일반계정 [REG-R15 제5-7조], so it is insurer income even though the policyholder
    never sees a deduction.  0 outside the 연금개시 전 보험기간.  The funds' total is
    :mod:`~.VA_KR_S`'s ``sum`` written out as the loop ``sum`` runs from Python 3.12, each
    fund's term in :mod:`~.VA_KR_S`'s order of operations, as :func:`av_pp_at`'s is.
    """
    if not in_deferral(t):
        return 0.0
    total = 0.0
    c = 0.0
    for pos in range(fund_count()):
        j = fund_id(pos)
        x = (fund_pp_at(t, j, AFT_DERISK)                            # noqa: F821
             * (1.0 + gross_return(j)) ** (1.0 / 12.0)
             * fund_mgmt_fee(j) / 12.0)
        u = total + x
        if abs(total) >= abs(x):
            c = c + ((total - u) + x)
        else:
            c = c + ((x - u) + total)
        total = u
    if c != 0.0 and abs(c) <= 1.7976931348623157e308:
        total = total + c
    return total


def fund_expense_pp(t):
    """증권거래비용 and 기초펀드 보수·비용, **nil in the base run** [std].

    Borne directly by separate-account assets under 자본시장법 제188조 [S7 제44조] and paid
    to third parties rather than to the insurer; ex-post estimates of actual spend and not
    contractual rates [S2], so set to zero in the base run.  0 outside the 연금개시 전
    보험기간.
    """
    if not in_deferral(t):
        return 0.0
    return data.fund_expense() / 12.0 * av_pp_at(t, AFT_DERISK)      # noqa: F821


def prem_paid_pp_init():
    """K_d at the valuation instant: the 이미 납입한 보험료 entering month 0, per contract.

    The ``prem_paid_pp_init`` column on a point in force, :mod:`~.VA_KR_S`'s
    ``prem_paid_pp(d - 1)`` on a point restated from it at its month ``d``: the strike of
    both guarantees, which every 중도인출 already taken has re-based by ``(AV - W) / AV``, a
    factor of the path no schedule rebuilds; on a point that never withdrew it equals the
    gross premiums paid.  0 on a point not yet in force, whose strike opens at nil at issue.
    ``Data`` holds it to 0 or more, and :func:`proj_len` to the premiums paid before the
    valuation month or less, and to them where nothing has been withdrawn.  From
    ``Data.prem_paid_pp_init``, 0.0 where the column is blank, which this reads only where
    the point is in force, where ``Data`` holds the column present (USLIB-SEC-PLAN.md R8).
    """
    if duration_mth_init() > 0:
        return float(data.prem_paid_pp_init()[idx])                  # noqa: F821
    return 0.0


def prem_paid_pp(t):
    """이미 납입한 보험료 at the end of month ``t`` — the strike of **both** guarantees.

    기본보험료 plus 추가납입보험료 actually paid, excluding 특약보험료 [S1] [S4] [S7 제2조],
    reduced **proportionally** by any 중도인출 [S2] [S7 제51조제8항]::

        이미 납입한 보험료 (after) = (before)
            x (중도인출 전 계약자적립액 − 중도인출금액) ÷ (중도인출 전 계약자적립액)

    The strike entering the month is :func:`prem_paid_pp_init` at :func:`t_entry` and
    ``prem_paid_pp(t - 1)`` after it; 0 before the point is on the books.
    """
    if t < t_entry():
        return 0.0
    prior = prem_paid_pp(t - 1) if t > t_entry() else prem_paid_pp_init()
    base = prior + prem_pp(t)
    if wd_pp(t) <= 0.0:
        return base
    av_bef = av_pp_at(t, BEF_DEDUCT) - mth_deduct_pp(t)              # noqa: F821
    if av_bef <= 0.0:
        return base
    return base * (av_bef - wd_pp(t)) / av_bef


def db_pp(t):
    """사망보험금 payable on a death in month ``t``, per contract, 연금개시 전.

    ``Max(계약자적립액, 이미 납입한 보험료)`` — the account value with premiums paid as a floor
    and **no 기본사망보험금 at all** on the representative design [S1] [S4] [S10] [R2], the
    ``max`` keeping a NaN of either.  The GMDB ceases at 연금개시 [R2], so this is zero
    outside the 연금개시 전 보험기간.
    """
    if not in_deferral(t):
        return 0.0
    a = av_pp(t)
    k = prem_paid_pp(t)
    return a if a != a else k if k != k else max(a, k)


def gmdb_claim_pp(t):
    """The GMDB guarantee claim per death: ``max(0, 이미 납입한 보험료 − 계약자적립액)``.

    The insurer's own cost, met **out of the 일반계정** 보증준비금 rather than out of the fund
    [R2], the floor keeping a NaN.  0 outside the 연금개시 전 보험기간.
    """
    if not in_deferral(t):
        return 0.0
    v = prem_paid_pp(t) - av_pp(t)
    return v if v != v else max(0.0, v)


def surr_chg_cap_pp():
    """표준해약공제액 — the statutory ceiling on the surrender charge, 별표 14 [REG-R20].

    ``5% x 연납순보험료 x 해약공제계수``, the coefficient being the 납입기간 capped at 12 and
    the 연납순보험료 excluding the level-spread 부가보험료 [REG-R19 제7-66조제1항제3호]
    [REG-R20].  **₩1,643,940 on the anchor cell**; the exact residual cap of note 6 is
    **[unverified]** [REG-R21], so the model applies the gross cap.
    """
    return (data.surr_charge_cap() * prem_ann_pp()                   # noqa: F821
            * (1.0 - loading_rate()) * min(pay_term(), 12))


def surr_chg_pp(t):
    """해약공제액 (*haeyak gongjeaek*) applying to a surrender at the end of month ``t``.

    ``C x (n − k) ÷ n`` in completed whole years ``k``, :func:`yrs_completed` on the policy
    clock, nil from ``n``, the 납입기간 capped at **seven years** [REG-R19
    제7-66조제1항제2호].  ``C`` is [S2]'s ₩830,000 on the anchor cell, capped at
    :func:`surr_chg_cap_pp`, the cap keeping a NaN of either.  The charge **is** the
    unamortised 계약체결비용 [R2].  0 outside the 연금개시 전 보험기간.
    """
    if not in_deferral(t):
        return 0.0
    n = min(pay_term(), surr_chg_years)                              # noqa: F821
    k = yrs_completed(t)
    if k >= n:
        return 0.0
    c = data.surr_charge() * prem_ann_pp()                           # noqa: F821
    cap = surr_chg_cap_pp()
    level = c if c != c else cap if cap != cap else min(c, cap)
    return level * (n - k) / n


def cv_pp(t):
    """해약환급금 (*haeyak hwanreupgeum*) on a surrender at the end of month ``t``.

    ``max(0, 계약자적립액 − 해약공제액)``, the zero floor being statutory [REG-R19
    제7-66조제1항제1호] and here keeping a NaN.  **There is no guarantee on it at any
    duration** [S1] [S6] [S7 제50조제3항] [S8] [S10].  0 outside the 연금개시 전 보험기간.
    """
    if not in_deferral(t):
        return 0.0
    v = av_pp(t) - surr_chg_pp(t)
    return v if v != v else max(0.0, v)


def av_ann_pp():
    """계약자적립액 at the 연금개시나이 계약해당일, per contract: the account at the end of
    policy month ``T - 1``.

    On the valuation clock the 연금개시 falls at month ``t_ann() - duration_mth_init()``:
    on a point valued before it, ``av_pp`` of the month before; on a point valued in it, the
    account the point carries into the valuation month, :func:`av_pp_init`, the 연금개시
    being month 0's first event.  NaN on a point valued after its 연금개시, which carries no
    account: it is struck at the 연금개시 and read by no cell after it, the annuity in
    payment being :func:`annuity_ann_pp_init`.  A compiled formula holds no text, so the
    NaN is ``Data.struck_unknown()``'s, a float.
    """
    t = t_ann() - duration_mth_init()
    if t < 0:
        return data.struck_unknown()                                 # noqa: F821
    if t == t_entry():
        return av_pp_init()
    return av_pp(t - 1)


def gmab_base_pp():
    """``K(T)``, the 최저연금적립금 strike: 이미 납입한 보험료 at annuitisation.

    Premium refund at **100%** [R2] [S1]: the strike at the end of policy month ``T - 1``,
    which on a point valued in its 연금개시 month is :func:`prem_paid_pp_init`, and on one
    valued before it ``prem_paid_pp`` of the month before.  NaN on a point valued after its
    연금개시, as :func:`av_ann_pp` is, ``Data.struck_unknown()``'s.
    """
    t = t_ann() - duration_mth_init()
    if t < 0:
        return data.struck_unknown()                                 # noqa: F821
    if t == t_entry():
        return prem_paid_pp_init()
    return prem_paid_pp(t - 1)


def gmab_claim_pp():
    """``max(0, K(T) − AV(T))`` — the GMAB payoff per contract reaching annuitisation.

    A **European option struck on one date**, not payable on surrender, on death before
    annuitisation or on 조기연금개시 [S1] [S6] [S7 제50조제3항] [S8] [S10] [R1], weighted by
    :func:`pols_annuitised`.  On one path this is the option's intrinsic value at maturity
    and **not its value**.  0 on the 미보증형; the floor keeps a NaN, so that on a 보증형
    point valued after its 연금개시 it is NaN, as its two operands are.
    """
    if gmab_flag() == 0:
        return 0.0
    v = gmab_base_pp() - av_ann_pp()
    return v if v != v else max(0.0, v)


def annuity_fund_pp():
    """연금재원 per contract: the 계약자적립액 at ``T``, floored at the GMAB.

    Transferred **from the 특별계정 to the 일반계정** [S6], with the guarantee top-up added
    from the 일반계정 보증준비금.  NaN on a point valued after its 연금개시.
    """
    return av_ann_pp() + gmab_claim_pp()


def decl_rate(k):
    """공시이율 declared in the ``k``-th completed year of the 연금수령기간.

    Re-declared monthly off a published 공시기준이율 [REG-R18] [REG-R24]; the base run holds
    it at the 2026 평균공시이율 of 2.50% [REG-R48] **[std]**.  The crediting table's bands
    are ``Data``'s vectors, line by line in the file's order, each band's basis,
    ``dur_from``, declared rate and floor, and the scan takes the last line of the point's
    basis, :func:`basis_code`, at or below ``k``, as :mod:`~.VA_KR_S`'s ``rows.iloc[-1]``
    does; ``Data.credit_band_count``, which the scan reads first, checks the table, each
    basis's bands rising from 0, and ``Data`` refuses a point whose basis the table lacks,
    so the scan finds a band at every year from 0.  A year without one, below 0, is
    refused, naming the point and the year: a compiled cell holds no text, so the message
    names the point, whose row names its basis, where :mod:`~.VA_KR_S` raised
    ``IndexError``.  Cached by the year, so a point scans the bands once a year.
    """
    b = basis_code()
    found = -1
    for i in range(data.credit_band_count()):                        # noqa: F821
        if (data.credit_band_basis()[i] == b                         # noqa: F821
                and data.credit_band_from()[i] <= k):                # noqa: F821
            found = i
    if found < 0:
        raise ValueError(f"point_id {point_id()}: crediting_table.csv has no band for its "
                         f"crediting_basis at year {k}")
    return float(data.credit_band_decl()[found])                     # noqa: F821


def min_guar_rate(k):
    """최저보증이율 in the ``k``-th completed year: 1.00% / 0.75% / 0.50% [S1].

    Scanned from ``Data``'s bands as :func:`decl_rate` scans them, and refused as it
    refuses.
    """
    b = basis_code()
    found = -1
    for i in range(data.credit_band_count()):                        # noqa: F821
        if (data.credit_band_basis()[i] == b                         # noqa: F821
                and data.credit_band_from()[i] <= k):                # noqa: F821
            found = i
    if found < 0:
        raise ValueError(f"point_id {point_id()}: crediting_table.csv has no band for its "
                         f"crediting_basis at year {k}")
    return float(data.credit_band_floor()[found])                    # noqa: F821


def credit_rate(k):
    """``Max[공시이율, 최저보증이율]`` in the ``k``-th completed year of the payout phase.

    :mod:`~.VA_KR_S`'s ``max`` with the declared rate first, keeping a NaN of either: a NaN
    floor would read as the 공시이율 (KRLIB-SEC-PLAN.md §6.9, *S's own defects met*).
    """
    d = decl_rate(k)
    g = min_guar_rate(k)
    return d if d != d else g if g != g else max(d, g)


def annuity_int_rate():
    """The interest rate the annuity is struck at: :func:`credit_rate` at duration 0.

    「연금사망률 및 공시이율을 적용하여 산출방법서에 따라」 [S1] [S2] [S5], the rates in force
    **at annuitisation**: on a point struck in the projection, the rates of the valuation
    date's table.  The contract then moves the annuity with the 공시이율 as it is
    re-declared [S5]; this model holds it **level** **[std]**.
    """
    return credit_rate(0)


def ann_mort_rate_at_age(x):
    """연금사망률 at 보험나이 ``x`` — the annuitant basis, from ``data.mort_table()``.

    A **[std]** Makeham curve fitted to the 제10회 경험생명표 65세 기대여명 [REG-R33]; the
    실제 table is not published [REG-R34].  ``Data.mort_age_first`` and
    ``Data.mort_age_last`` check the table first, and an age outside them is refused, naming
    the point and the age, where :mod:`~.VA_KR_S`'s lookup raised ``KeyError`` naming
    neither.  The array, ``Data.ann_mort_rate_array``, is read at the sex's row,
    :func:`sex_code`, and the age less the table's first, so an age below the first would
    read it at a negative index, which numpy and a compiled memoryview both read from the
    other end: the age is checked at both ends before the read.  The array's one reader.
    """
    first = data.mort_age_first()                                    # noqa: F821
    if x < first or x > data.mort_age_last():                        # noqa: F821
        raise ValueError(f"point_id {point_id()}: mort_table.csv has no rate at attained "
                         f"age {x}")
    return float(data.ann_mort_rate_array()[sex_code(), x - first])  # noqa: F821


def mort_rate_at_age(x):
    """보험사망률 at 보험나이 ``x`` — the insurance basis, from ``data.mort_table()``.

    The :func:`ann_mort_rate_at_age` curve at ``mu / 0.80`` **[std]**, the basis of the
    death decrement and therefore of the GMDB cost.  Checked and refused beyond the table as
    :func:`ann_mort_rate_at_age` is, and read from ``Data.mort_rate_array`` as it reads its
    own, the array's one reader.
    """
    first = data.mort_age_first()                                    # noqa: F821
    if x < first or x > data.mort_age_last():                        # noqa: F821
        raise ValueError(f"point_id {point_id()}: mort_table.csv has no rate at attained "
                         f"age {x}")
    return float(data.mort_rate_array()[sex_code(), x - first])      # noqa: F821


def mort_rate(t):
    """The annual death rate applying in month ``t``, on the basis then in force.

    보험사망률 through the 연금개시 전 보험기간, 연금사망률 from the 연금개시, on the policy
    clock: the two periods are priced on different tables in Korea.  0 outside the frame,
    before the attained age is read.
    """
    if not is_active(t):
        return 0.0
    if duration_mth(t) < t_ann():
        return mort_rate_at_age(age(t))
    return ann_mort_rate_at_age(age(t))


def mort_rate_mth(t):
    """The monthly death rate in month ``t``: ``1 - (1 - mort_rate(t)) ** (1/12)``.

    A uniform-force split of the annual rate **[std]**.  0 outside the frame.
    """
    if not is_active(t):
        return 0.0
    return 1.0 - (1.0 - mort_rate(t)) ** (1.0 / 12.0)


def lapse_rate(t):
    """The **annual** 해지율 in the policy year containing month ``t``.

    The last band of the lapse table at or below :func:`policy_year`, on the policy
    clock.  Zero from the 연금개시: the representative payout form is a 종신연금형 and no
    retrieved document allows a surrender of it **[std]**; and outside the frame, before a
    policy year is read.  The scale is calibrated so the seven-year persistency is 28.9%
    [R1].  **Lapse here is static and exogenous**: no dynamic form is published [R1].

    The bands are ``Data``'s vectors, line by line in the file's order, each band's
    ``dur_from`` and rate, and the scan takes the last line at or below the policy year, as
    :mod:`~.VA_KR_S`'s ``rows.iloc[-1]`` does; ``Data.lapse_band_count``, which the scan
    reads first, checks the table, its ``dur_from`` rising down the file from 1 or less, so
    the scan finds a band in every policy year of the deferral.  A policy year without one,
    which no frame reaches, is refused, naming the point, where :mod:`~.VA_KR_S` raised
    ``IndexError``.  The bands are held as lines and not as a vector by policy year, which
    the file's last ``dur_from`` would size (KRLIB-SEC-PLAN.md §4, after JPLIB-SEC-PLAN.md
    §4, *Decided at the review of M8*).
    """
    if not in_deferral(t):
        return 0.0
    y = policy_year(t)
    found = -1
    for i in range(data.lapse_band_count()):                         # noqa: F821
        if data.lapse_band_from()[i] <= y:                           # noqa: F821
            found = i
    if found < 0:
        raise ValueError(f"point_id {point_id()}: lapse_table.csv has no band at policy "
                         f"year {y}")
    return float(data.lapse_band_rate()[found])                      # noqa: F821


def lapse_rate_mth(t):
    """The monthly 해지율 in month ``t``: ``1 - (1 - lapse_rate(t)) ** (1/12)``.  0 outside
    the frame."""
    if not is_active(t):
        return 0.0
    return 1.0 - (1.0 - lapse_rate(t)) ** (1.0 / 12.0)


def pols_if(t):
    """l(t): contracts in force at the **start** of month ``t``, the count weighting row t.

    ``pols_if_at(t, BEF_DECR)``: the count carried in from month ``t - 1``, plus month
    ``t``'s new business, before month ``t``'s decrements — contracts before the 연금개시,
    living annuitants after it.  On a point issued at ``t = 0`` that is exactly
    :mod:`~.VA_KR_S`'s ``pols_if``.  At ``t = proj_len()`` it is 0.0, every survivor having
    left through :func:`pols_maturity` in the frame's last month; 0 before issue and after
    that.
    """
    return pols_if_at(t, BEF_DECR)                                   # noqa: F821


def pols_death(t):
    """Expected deaths during month ``t``, taken **first** among the decrements [std].

    Zero outside the frame, before any rate is read.
    """
    if not is_active(t):
        return 0.0
    return pols_if(t) * mort_rate_mth(t)


def pols_lapse(t):
    """Expected 해지 during month ``t``, taken on the survivors of the month's deaths.

    Zero outside the frame, and from the 연금개시, whose lapse rate is nil.
    """
    if not is_active(t):
        return 0.0
    return (pols_if(t) - pols_death(t)) * lapse_rate_mth(t)


def pols_maturity(t):
    """Survivors carried out at the horizon, so the roll-forward closes.

    A 종신연금형 has no maturity and pays nothing here: the frame stops at attained age
    ``omega_age``, and this cell makes the truncation visible.  Non-zero only in the frame's
    last month, policy month ``end_mth() - 1`` on the policy clock; 0 in every other month
    and outside the frame.
    """
    if not is_active(t) or duration_mth(t) != end_mth() - 1:
        return 0.0
    return pols_if(t) - pols_death(t) - pols_lapse(t)


def pols_if_at(t, timing):
    """The in-force count at an instant of month ``t``.

    ``BEF_NB``
        The count carried in from month t - 1, before month t's new business: month
        t - 1's ``BEF_DECR`` count, less its deaths, its 해지 and, in the frame's last
        month, the survivors carried out at the horizon, as :mod:`~.VA_KR_S`'s ``pols_if``
        takes them.  At :func:`t_entry`, the first month on the books, it is
        :func:`pols_if_init` (0 for a point issued at or after the valuation date), and the
        recursion reads no earlier month.  It runs to ``t = proj_len()``, where it is 0.0,
        and is 0 before ``t_entry()`` and after ``proj_len()``.

    ``BEF_DECR``
        ``BEF_NB`` plus :func:`pols_new_biz`: l(t), the count that weights month t,
        which :func:`pols_if` returns.

    ``BEF_LAPSE``
        after deaths, before 해지.

    ``AFT_DECR``
        after the month's decrements and the horizon's survivors: the end-of-month state.

    The last two are 0 outside the frame, before any rate is read.  ``BEF_NB`` forms
    month t - 1's ``BEF_DECR`` count itself and takes it through the decrements in one
    product, with :mod:`~.VA_KR_S`'s operands in :mod:`~.VA_KR_S`'s order, rather than
    calling for them: the same numbers, and the chain of calls from month t back to
    :func:`t_entry` is one cell a month, where :mod:`~.VA_KR_S`'s ``pols_if`` chain runs
    four.  Any other timing raises.
    """
    if timing == BEF_NB:                                             # noqa: F821
        if t < t_entry() or duration_mth(t) > end_mth():
            return 0.0
        if t == t_entry():
            return pols_if_init()
        c = pols_if_at(t - 1, BEF_NB) + pols_new_biz(t - 1)          # noqa: F821
        dead = c * mort_rate_mth(t - 1)
        lapsed = (c - dead) * lapse_rate_mth(t - 1)
        out = c - dead - lapsed if duration_mth(t - 1) == end_mth() - 1 else 0.0
        return c - dead - lapsed - out
    if timing == BEF_DECR:                                           # noqa: F821
        return pols_if_at(t, BEF_NB) + pols_new_biz(t)               # noqa: F821
    if timing == BEF_LAPSE:                                          # noqa: F821
        if not is_active(t):
            return 0.0
        return pols_if(t) - pols_death(t)
    if timing == AFT_DECR:                                           # noqa: F821
        if not is_active(t):
            return 0.0
        return pols_if(t) - pols_death(t) - pols_lapse(t) - pols_maturity(t)
    raise ValueError("invalid timing")


def pols_annuitised_init():
    """The count that annuitised, on a point valued after its 연금개시.

    The ``pols_annuitised_init`` column, :mod:`~.VA_KR_S`'s ``pols_if(T)`` on a point
    restated from it after ``T``: the contracts that reached the 연금개시, each owed every
    instalment of the 보증기간 whether its annuitant lives or not, of whom ``policy_count``
    are alive.  A count beside ``policy_count``, at least it, scaled with it, and never a
    ratio to it (KRLIB-SEC-PLAN.md §9 item 13): a guarantee whose annuitant has died is a
    ``policy_count`` of 0 beside a count of 1.  Blank on every other point, and read by no
    formula there.  From ``Data.pols_annuitised_init``, 0.0 where the column is blank,
    which :func:`pols_annuitised` reads only on a point valued after its 연금개시, where
    ``Data`` holds the column present (USLIB-SEC-PLAN.md R8).
    """
    return float(data.pols_annuitised_init()[idx])                   # noqa: F821


def pols_annuitised():
    """The count reaching the 연금개시나이 계약해당일.

    On a point valued after its 연금개시, :func:`pols_annuitised_init`; on any other,
    ``pols_if`` at the valuation-clock month of the 연금개시, ``t_ann() -
    duration_mth_init()``, which carries **every** decrement before it — mortality *and*
    lapse — and on a point valued at the 연금개시 is its ``policy_count``.  The GMAB payoff
    and the instalments of the 보증기간 are weighted by it.
    """
    if duration_mth_init() > t_ann():
        return pols_annuitised_init()
    return pols_if(t_ann() - duration_mth_init())


def is_annuity_month(t):
    """True in a month an annuity instalment falls due: policy months ``T``, ``T+12``, ...

    The annuity is paid **annually in advance** on the 연금개시 계약해당일 **[std]**, on the
    policy clock.  False outside the frame.
    """
    return bool(is_active(t) and duration_mth(t) >= t_ann()
                and (duration_mth(t) - t_ann()) % 12 == 0)


def pols_annuity_oblig(t):
    """The count an instalment is owed to in month ``t``.

    Inside the 보증기간, policy months before ``T + 12 guar_period_years``, every contract
    that annuitised, whether the annuitant is alive or not [S2] [S5]:
    :func:`pols_annuitised`.  After it, the survivors only [S1] [S5]: :func:`pols_if`.
    """
    if not is_annuity_month(t):
        return 0.0
    if duration_mth(t) - t_ann() < 12 * guar_period_years:           # noqa: F821
        return pols_annuitised()
    return pols_if(t)


def ann_surv(k):
    """``k p_y`` — survival from 연금개시나이 to ``k`` years later, on the 연금사망률.

    Keyed by the years from the 연금개시, not by ``t``: the annuity factor is a statement
    about the contract at its 연금개시.
    """
    if k <= 0:
        return 1.0
    return ann_surv(k - 1) * (1.0 - ann_mort_rate_at_age(annuity_age() + k - 1))


def annuity_factor():
    """The 종신연금형 10년 보증기간부 annuity-due factor at :func:`annuity_int_rate`.

    ``sum(v**k for k in 0..9) + sum(v**k * k_p_y for k in 10..omega)``: the first ten
    instalments certain and the rest life-contingent, truncated at ``omega_age`` [S1] [S2]
    [S5] [REG-R58], :mod:`~.VA_KR_S`'s loop.  At the valuation date's tables: a point valued
    after its 연금개시 carries its annuity instead, and reads no factor.

    :mod:`~.VA_KR_S`'s plain loop, each power computed once a year and added, or multiplied
    by the year's survival and added, as :mod:`~.VA_KR_S` adds it.  The discount factor's
    power is written in uslib's M22 form: where it is infinite from a finite base, which
    Python's float power refuses with ``OverflowError`` and C's ``pow`` gives as an
    infinity, the cell calls Python's own power, so that the compiled model raises as
    :mod:`~.VA_KR_S` does; a 공시이율 and a 최저보증이율 a little above -1, which the
    crediting table accepts, take ``v`` past 1e7, and ``v`` to the power of a payout of up
    to 74 years past the largest float.  The payout's last year,
    :mod:`~.VA_KR_S`'s ``omega_age - annuity_age() - 1``, is counted from the frame's
    months, ``(end_mth() - t_ann()) // 12 - 1``, the same int, since both are whole years
    from issue: :func:`end_mth` reads ``omega_age``, a float Reference, as an int, and a
    compiled loop counted from ``int`` of it would count in Python objects.
    """
    v = 1.0 / (1.0 + annuity_int_rate())
    last = (end_mth() - t_ann()) // 12 - 1
    total = 0.0
    for k in range(0, last + 1):
        power = v ** k
        if power - power != 0.0 and v - v == 0.0:
            raise float.__pow__(v, k)
        if k < guar_period_years:                                    # noqa: F821
            total = total + power
        else:
            total = total + power * ann_surv(k)
    return total


def annuity_ann_pp_init():
    """The 연금 연액 struck at the 연금개시, on a point valued after it.

    The ``annuity_ann_pp_init`` column, :mod:`~.VA_KR_S`'s ``annuity_ann_pp()`` on a point
    restated from it after ``T``: struck from the account and the GMAB top-up at the
    공시이율, 최저보증이율 and 연금사망률 of that day, history which today's
    ``crediting_table.csv`` and ``mort_table.csv`` need not rebuild (UKLIB-SEC-PLAN.md K14;
    KRLIB-SEC-PLAN.md §6.9).  Blank on every other point, and read by no formula there.
    From ``Data.annuity_ann_pp_init``, 0.0 where the column is blank, which
    :func:`annuity_ann_pp` reads only on a point valued after its 연금개시, where ``Data``
    holds the column present (USLIB-SEC-PLAN.md R8).
    """
    return float(data.annuity_ann_pp_init()[idx])                    # noqa: F821


def annuity_ann_pp():
    """연금 연액 (*yeongeum yeonaek*), gross.

    On a point valued after its 연금개시, the annuity in payment,
    :func:`annuity_ann_pp_init`; on any other, ``annuity_fund_pp() / annuity_factor()``,
    struck at the 연금개시 — in month 0 on a point valued in its 연금개시 month — at the
    valuation date's tables, as :mod:`~.VA_KR_S` strikes it.
    """
    if duration_mth_init() > t_ann():
        return annuity_ann_pp_init()
    return annuity_fund_pp() / annuity_factor()


def annuity_charge_pp():
    """연금수령기간 중 계약관리비용: **연금 연액의 0.5%**, netted off each payment [S4].

    Two forms are published — this proportional one [S4] and 구좌당 매월 min(영업보험료의
    3.5%, ₩4,000) [S2]; the composite takes the proportional form **[std]**.
    """
    return data.annuity_charge() * annuity_ann_pp()                  # noqa: F821


def annuity_net_pp():
    """The annuity instalment actually paid, 연금 연액 net of the payout-phase charge."""
    return annuity_ann_pp() - annuity_charge_pp()


def premiums(t):
    """영업보험료 received in month ``t``: 기본보험료 plus 추가납입보험료, in force weighted.

    Received into the **일반계정**, out of which the front-end charges are retained and the
    remainder transferred to the 특별계정 [S7 제2조] [R2].
    """
    return prem_pp(t) * pols_if(t)


def claim_pp(t, kind):
    """Benefit per contract for one ``kind``: ``DEATH``, ``LAPSE``, ``ANNUITY`` or
    ``MATURITY``.

    These are int References, 0 to 3 (the Space docstring's *Codes*); any other raises
    :mod:`~.VA_KR_S`'s ``unknown kind``, naming the code, ``ALL`` among them, the total
    being :func:`claims`'s alone.
    """
    if kind == DEATH:                                                # noqa: F821
        return db_pp(t)
    if kind == LAPSE:                                                # noqa: F821
        return cv_pp(t)
    if kind == ANNUITY:                                              # noqa: F821
        return annuity_net_pp() if is_annuity_month(t) else 0.0
    if kind == MATURITY:                                             # noqa: F821
        return 0.0
    raise ValueError("unknown kind %r" % kind)


def pols_decr(t, kind):
    """The count a benefit of ``kind`` is paid on in month ``t``.

    The kinds as :func:`claim_pp` takes them, any other raising as it raises.
    """
    if kind == DEATH:                                                # noqa: F821
        return pols_death(t)
    if kind == LAPSE:                                                # noqa: F821
        return pols_lapse(t)
    if kind == ANNUITY:                                              # noqa: F821
        return pols_annuity_oblig(t)
    if kind == MATURITY:                                             # noqa: F821
        return pols_maturity(t)
    raise ValueError("unknown kind %r" % kind)


def claims(t, kind):
    """Benefit outgo in month ``t``, for one ``kind`` or, with ``ALL``, all four.

    ``DEATH`` is the 사망보험금 including its GMDB top-up; ``LAPSE`` the 해약환급금;
    ``ANNUITY`` the instalment net of the payout-phase charge; ``MATURITY`` is structurally
    nil.  ``ALL`` is their total, which :mod:`~.VA_KR_S` spells ``claims(t)``, its kind
    ``None``, a default no compiled cell can take (USLIB-SEC-PLAN.md R12): the total is
    :mod:`~.VA_KR_S`'s chain of ``+`` over the four kinds in its order, left to right, not a
    ``sum``, so it is :mod:`~.VA_KR_S`'s float, and at most two kinds are non-zero in a
    month, the death and the 해약환급금 before the 연금개시 and the instalment from it, so
    that no order of the four could part from it (KRLIB-SEC-PLAN.md §6.9, *C*, *Codes*).
    These are int References, ``DEATH`` 0 to ``MATURITY`` 3 and ``ALL`` 4, in
    :func:`result_cf`'s order (the Space docstring's *Codes*); any other raises, as
    :func:`claim_pp` raises.  Each is zero outside the frame, through its count.
    """
    if kind == ALL:                                                  # noqa: F821
        return (claims(t, DEATH) + claims(t, LAPSE)                  # noqa: F821
                + claims(t, ANNUITY) + claims(t, MATURITY))          # noqa: F821
    return claim_pp(t, kind) * pols_decr(t, kind)


def claims_from_av(t, kind):
    """The part of a benefit of ``kind`` released **out of the 특별계정** in month ``t``.

    On death the 계약자적립액 alone, the guarantee top-up coming from the 일반계정 보증준비금
    [R2]; on a 해지 the whole account value, of which the policyholder receives the
    해약환급금 and the insurer retains the 해약공제액.  Every other kind, ``ALL`` and any
    code past the four among them, releases nothing, as in :mod:`~.VA_KR_S`, whose test of
    the kind against its two is written here as two comparisons, a tuple being no C value.
    """
    if kind == DEATH or kind == LAPSE:                               # noqa: F821
        return av_pp(t) * pols_decr(t, kind)
    return 0.0


def withdrawals(t):
    """중도인출금 paid to the policyholder in month ``t``, out of the 특별계정."""
    return wd_pp(t) * pols_if(t)


def fund_expenses(t):
    """증권거래비용 and 기초펀드 보수 borne by separate-account assets — nil [std]."""
    return fund_expense_pp(t) * pols_if(t)


def expenses(t):
    """The insurer's **own** expenses in month ``t`` — not the charges it collects.

    ₩300,000 per contract issued, ``data.expense_acq() * pols_new_biz(t)``: in the
    issue month, never for a point already in force at the valuation date, as in
    ``basiclife.BasicTerm_SE``; :mod:`~.VA_KR_S` charges it on the count at ``t = 0``, which
    on a point issued then is the count issued.  Then ₩3,000 per contract per month in force
    through the deferral and the payout, both **[std]** and held level with no inflation
    [std] [R2] [S12].
    """
    return (data.expense_maint() * pols_if(t)                        # noqa: F821
            + data.expense_acq() * pols_new_biz(t))                  # noqa: F821


def comm_rate(y):
    """모집수수료율 in policy year ``y``, a fraction of 보험료총액; nil after year five.

    1.34% / 0.41% / 0.28% / 0.25% / 0.11%, the 2017 census **mean** for a 월납 변액연금 [R1
    <표 Ⅴ-3>].  The composite is a 전속설계사 contract **[std]**.  ``Data.comm_rates``, the
    five years' lines of the charge table by year, element ``y - 1`` the year ``y``, where
    :mod:`~.VA_KR_S` read the line ``"comm_yr%d" % y`` by its name.
    """
    if 1 <= y <= 5:
        return float(data.comm_rates()[y - 1])                       # noqa: F821
    return 0.0


def commissions(t):
    """모집수수료 paid in month ``t``, one twelfth of the policy year's rate [std].

    By :func:`policy_year` on the policy clock, on the contracts in force, with no lump at
    issue and no clawback, so nothing moves onto the new business.  0 outside the frame,
    before a policy year is read.
    """
    if not is_active(t):
        return 0.0
    return comm_rate(policy_year(t)) / 12.0 * prem_total_pp() * pols_if(t)


def prem_to_av(t):
    """특별계정 투입보험료 transferred 일반계정 → 특별계정 in month ``t``, in force weighted.

    One of the transfers 감독규정 제5-7조 permits between the two accounts [REG-R15]; internal,
    appearing in both ledgers with opposite signs.
    """
    return prem_to_av_pp(t) * pols_if(t)


def av_charges(t):
    """월공제액 and 특별계정 운용보수 transferred 특별계정 → 일반계정 in month ``t``.

    Both 「위험보장에 필요한 금액」 and 「사업비」 transfers under 감독규정 제5-7조 [REG-R15].
    Internal.
    """
    return (mth_deduct_pp(t) + mgmt_fee_pp(t)) * pols_if(t)


def surr_charges(t):
    """해약공제액 retained by the insurer on the month's 해지, 특별계정 → 일반계정.

    ``min(해약공제액, 계약자적립액)``, the statutory zero floor on the 해약환급금 meaning the
    insurer never recovers more than the account holds [REG-R19], each of the cap and its
    floor keeping a NaN.  Internal.
    """
    c = surr_chg_pp(t)
    av = av_pp(t)
    kept = c if c != c else av if av != av else min(c, max(0.0, av))
    return kept * pols_lapse(t)


def av_transfer(t):
    """연금재원 moved 특별계정 → 일반계정 in the 연금개시 month, in force weighted.

    「연금개시시점부터 계약자적립액 모두에 대하여 특별계정에서 일반계정으로 자동전환하여
    공시이율로 운용합니다」 [S6].  The account entering the month, ``av_pp(t - 1)``, or on a
    point valued in its 연금개시 month the account it carries, :func:`av_pp_init`.  The GMAB
    top-up is a movement **within** the 일반계정.  Internal.  0 in every other month.
    """
    if duration_mth(t) != t_ann():
        return 0.0
    opening = av_pp(t - 1) if t > t_entry() else av_pp_init()
    return opening * pols_if(t)


def prem_charges(t):
    """계약체결비용, 납입 중 계약관리비용 and 기타비용 retained in the 일반계정 — a memo."""
    return prem_charge_pp(t) * pols_if(t)


def annuity_charges(t):
    """연금수령기간 중 계약관리비용 retained in month ``t`` — a memo [S4]."""
    if not is_annuity_month(t):
        return 0.0
    return annuity_charge_pp() * pols_annuity_oblig(t)


def gmdb_charges(t):
    """최저사망보험금 보증비용 collected in month ``t`` — a memo on the guarantee."""
    return gmdb_charge_pp(t) * pols_if(t)


def gmab_charges(t):
    """최저연금적립금 보증비용 collected in month ``t`` — a memo on the guarantee.

    Compare it with :func:`gmab_claims`, and read the difference as what it is: **a
    single-path residual, not a profit**.
    """
    return gmab_charge_pp(t) * pols_if(t)


def gmdb_claims(t):
    """The GMDB strain on the 일반계정 in month ``t``: top-up times deaths."""
    return gmdb_claim_pp(t) * pols_death(t)


def gmab_claims(t):
    """The GMAB strain in the 연금개시 month: intrinsic payoff times the count annuitising.

    A movement inside the 일반계정 — 보증준비금 to 연금재원 — so it does not appear in
    :func:`net_cf`.  0 in every other month, a point valued after its 연금개시 among them.
    """
    if duration_mth(t) != t_ann():
        return 0.0
    return gmab_claim_pp() * pols_annuitised()


def charge_income(t):
    """Every charge line collected in month ``t``, summed — a memo, never a ledger line."""
    return (prem_charges(t) + av_charges(t) + surr_charges(t)
            + annuity_charges(t))


def net_cf(t):
    """Net cash flow in month ``t``, **income positive**: income less outgo.

    The **whole-contract external** cash flow::

        premiums − 사망보험금 − 해약환급금 − 연금 − 중도인출금
                 − 특별계정 third-party costs − expenses − commissions

    :func:`net_cf_gen` and :func:`net_cf_sep` decompose it by account and
    :func:`check_net_cf` asserts that they add back to it.  The claims are their total,
    ``claims(t, ALL)``, :mod:`~.VA_KR_S`'s ``claims(t)``.
    """
    return (premiums(t) - claims(t, ALL) - withdrawals(t)            # noqa: F821
            - fund_expenses(t) - expenses(t) - commissions(t))


def net_cf_sep(t):
    """The **특별계정** ledger in month ``t``, income positive."""
    return (prem_to_av(t) - av_charges(t) - surr_charges(t)
            - claims_from_av(t, DEATH) - claims(t, LAPSE)            # noqa: F821
            - withdrawals(t) - av_transfer(t) - fund_expenses(t))


def net_cf_gen(t):
    """The **일반계정** ledger in month ``t``, income positive."""
    return (premiums(t) + av_charges(t) + surr_charges(t) + av_transfer(t)
            - prem_to_av(t) - gmdb_claims(t) - claims(t, ANNUITY)    # noqa: F821
            - claims(t, MATURITY) - expenses(t) - commissions(t))    # noqa: F821


def check_net_cf_resid(t):
    """Residual of the account-boundary identity in month ``t``; zero to floating point.

    ``net_cf(t) − net_cf_gen(t) − net_cf_sep(t)``.
    """
    return net_cf(t) - net_cf_gen(t) - net_cf_sep(t)


def check_net_cf():
    """True when the cash flow statement reconciles at **every** projected month.

    The tolerance is relative to the size of the month's gross flows, which carry the count,
    so that it scales with it.  It reads :func:`proj_len` first, as every check does.
    """
    proj_len()
    tol = val_tol                                                    # noqa: F821
    return bool(all(abs(check_net_cf_resid(t))
                    <= tol * max(1.0, abs(net_cf_gen(t)) + abs(net_cf_sep(t)))
                    for t in range(0, proj_len())))


def check_pols_roll_fwd_resid(t):
    """In-force roll-forward residual in month ``t``; zero to floating point.

    ``l(t) − l'(t+1) = deaths + 해지 + horizon survivors``, where ``l'(t+1)`` is the count
    carried into month t + 1 before its new business, ``pols_if_at(t + 1, BEF_NB)``,
    which is no part of month t's movement: a point issued in month t + 1 would otherwise
    appear to gain contracts in month t from nowhere.  On a point issued at the valuation
    date it is :mod:`~.VA_KR_S`'s residual.
    """
    return (pols_if(t) - pols_if_at(t + 1, BEF_NB) - pols_death(t)   # noqa: F821
            - pols_lapse(t) - pols_maturity(t))


def check_pols_roll_fwd():
    """True when the in-force roll-forward closes at **every** projected month.

    To ``roll_fwd_tol`` times ``max(policy_count(), 1)``, since the residual accumulates
    rounding on that many contracts; at one contract or fewer it is :mod:`~.VA_KR_S`'s.  It
    reads :func:`proj_len` first, as every check does.
    """
    proj_len()
    tol = roll_fwd_tol * max(policy_count(), 1.0)                     # noqa: F821
    return bool(all(abs(check_pols_roll_fwd_resid(t)) < tol
                    for t in range(0, proj_len())))


def check_av_roll_fwd_resid(t):
    """계약자적립액 roll-forward residual in month ``t``, per contract.

    ``AV(t) − AV(t−1) = 특별계정 투입보험료 − 월공제액 − 중도인출금 + gross investment return −
    특별계정 운용보수 − the 연금재원 transferred at 연금개시``.  The opening balance is
    ``av_pp(t - 1)``, or at :func:`t_entry` the account the point carries,
    :func:`av_pp_init`, nil at issue; the transfer falls in the 연금개시 month on the policy
    clock.  0 before the point is on the books.
    """
    if t < t_entry():
        return 0.0
    opening = av_pp(t - 1) if t > t_entry() else av_pp_init()
    transfer = opening if duration_mth(t) == t_ann() else 0.0
    expected = (opening + prem_to_av_pp(t) - mth_deduct_pp(t) - wd_pp(t)
                + inv_income_pp(t) - mgmt_fee_pp(t) - transfer)
    return av_pp(t) - expected


def check_av_roll_fwd():
    """True when the account recursion closes at **every** projected month.

    Per contract, relative to the balance.  It reads :func:`proj_len` first, as every check
    does.
    """
    proj_len()
    return bool(all(abs(check_av_roll_fwd_resid(t))
                    <= val_tol * max(1.0, abs(av_pp(t)))              # noqa: F821
                    for t in range(0, proj_len())))


def check_charge_split_resid(t):
    """Residual of the separate-account investment identity in month ``t``, per contract.

    ``gross asset return = 특별계정 운용보수 + the change in the 계약자적립액 from
    investment``.  0 outside the 연금개시 전 보험기간.
    """
    if not in_deferral(t):
        return 0.0
    return (inv_income_pp(t) - mgmt_fee_pp(t)
            - (av_pp(t) - av_pp_at(t, AFT_DERISK)))                  # noqa: F821


def check_charge_split():
    """True when the separate-account investment identity closes at every month."""
    proj_len()
    return bool(all(abs(check_charge_split_resid(t))
                    <= val_tol * max(1.0, abs(av_pp(t)))              # noqa: F821
                    for t in range(0, proj_len())))


def check_gmdb_floor_resid(t):
    """Residual of the GMDB decomposition in month ``t``, per contract.

    ``사망보험금 = 계약자적립액 + max(0, 이미 납입한 보험료 − 계약자적립액)`` [R2].  0 outside
    the 연금개시 전 보험기간.
    """
    if not in_deferral(t):
        return 0.0
    return db_pp(t) - av_pp(t) - gmdb_claim_pp(t)


def check_gmdb_floor():
    """True when the death benefit splits cleanly into fund and guarantee at every month."""
    proj_len()
    return bool(all(abs(check_gmdb_floor_resid(t))
                    <= val_tol * max(1.0, abs(db_pp(t)))              # noqa: F821
                    for t in range(0, proj_len())))


def check_bond_floor_resid(t):
    """Shortfall of the 채권형 weight below the mandatory floor in month ``t``; zero when met.

    Negative if the ladder is breached [S1] [R1] [REG-R26]: :mod:`~.VA_KR_S`'s ``min(0.0, w
    − b)``, written to keep a NaN, so that the check fails one.  With no rebalancing a set
    on its floor drifts below it wherever equity out-earns bonds by more than the fee gap,
    and the check, :mod:`~.VA_KR_S`'s, fails there (KRLIB-SEC-PLAN.md §6.9, *Decided* 8).
    0 outside the 연금개시 전 보험기간.
    """
    if not in_deferral(t):
        return 0.0
    v = bond_weight(t) - bond_floor()
    return v if v != v else min(0.0, v)


def check_bond_floor():
    """True when the 채권형 weight meets the mandatory ladder at every projected month."""
    proj_len()
    return bool(all(abs(check_bond_floor_resid(t)) < roll_fwd_tol    # noqa: F821
                    for t in range(0, proj_len())))


def check_surr_chg_cap_resid(t):
    """Excess of the 해약공제액 over the 표준해약공제액 in month ``t``; zero when compliant.

    :mod:`~.VA_KR_S`'s ``max(0.0, C − C_max)`` [REG-R19] [REG-R20], written to keep a NaN,
    so that the check fails one.  0 outside the 연금개시 전 보험기간.
    """
    if not in_deferral(t):
        return 0.0
    v = surr_chg_pp(t) - surr_chg_cap_pp()
    return v if v != v else max(0.0, v)


def check_surr_chg_cap():
    """True when the surrender charge is inside the statutory cap at every month."""
    proj_len()
    return bool(all(abs(check_surr_chg_cap_resid(t)) < val_tol       # noqa: F821
                    for t in range(0, proj_len())))


def check_prem_alloc_resid(t):
    """Residual of the premium-allocation identity in month ``t``, per contract.

    While both front-end charges run, the 기본보험료 reaching the 특별계정 is exactly ``1 −
    부가보험료율`` of it — **91.33%** on the composite [S1] [S2] [S6] [R1]; from the policy
    month the 계약체결비용 stops, ``12 * acq_charge_years`` on the policy clock, the charge
    comes back.  추가납입보험료 is subtracted first, carrying no loading [S1].  0 in a month
    with no basic premium, outside the frame among them.
    """
    if premium_mth_pp(t) <= 0.0:
        return 0.0
    reached = prem_to_av_pp(t) - addl_prem_pp(t)
    expected = basic_prem_pp() * (1.0 - loading_rate())
    if duration_mth(t) >= 12 * acq_charge_years:                    # noqa: F821
        expected = basic_prem_pp() * (
            1.0 - loading_rate() + data.acq_charge())                # noqa: F821
    return reached - expected


def check_prem_alloc():
    """True when the premium allocation matches the published fee stack at every month."""
    proj_len()
    return bool(all(abs(check_prem_alloc_resid(t)) < val_tol         # noqa: F821
                    for t in range(0, proj_len())))


def result_cf():
    """The cash flow statement: one row per month from the valuation date, indexed by ``t``.

    Row 0 is the valuation month for every model point, so the frames of a block line up and
    sum row by row; a point issued after the valuation date has zeros until its issue month.
    ``pols_if`` opens each row and is the count in force at the **start** of the month; the
    remaining columns are the whole-contract external cash flows and they **sum to**
    ``net_cf``, income positive.  :mod:`~.VA_KR_S`'s columns.
    """
    ts = list(range(0, proj_len()))
    return pd.DataFrame(                                             # noqa: F821
        {
            "pols_if": [pols_if(t) for t in ts],
            "premiums": [premiums(t) for t in ts],
            "claims_death": [claims(t, DEATH) for t in ts],          # noqa: F821
            "claims_lapse": [claims(t, LAPSE) for t in ts],          # noqa: F821
            "claims_annuity": [claims(t, ANNUITY) for t in ts],      # noqa: F821
            "claims_maturity": [claims(t, MATURITY) for t in ts],    # noqa: F821
            "withdrawals": [withdrawals(t) for t in ts],
            "fund_expenses": [fund_expenses(t) for t in ts],
            "expenses": [expenses(t) for t in ts],
            "commissions": [commissions(t) for t in ts],
            "net_cf": [net_cf(t) for t in ts],
        },
        index=pd.Index(ts, name="t"),                                # noqa: F821
    )


def result_pols():
    """In-force movements, indexed by ``t``.

    :mod:`~.VA_KR_S`'s columns, with ``pols_new_biz``, the contracts issued in month t,
    second, as ``basiclife.BasicTerm_SE``'s ``result_pols`` sets it.  Rows read across:
    ``pols_if − pols_death − pols_lapse − pols_maturity`` is the next row's ``pols_if``,
    less its new business, which is what :func:`check_pols_roll_fwd` asserts.
    """
    ts = list(range(0, proj_len()))
    return pd.DataFrame(                                             # noqa: F821
        {
            "pols_if": [pols_if(t) for t in ts],
            "pols_new_biz": [pols_new_biz(t) for t in ts],
            "pols_death": [pols_death(t) for t in ts],
            "pols_lapse": [pols_lapse(t) for t in ts],
            "pols_maturity": [pols_maturity(t) for t in ts],
            "pols_if_aft_decr": [pols_if_at(t, AFT_DECR) for t in ts],  # noqa: F821
            "pols_annuity_oblig": [pols_annuity_oblig(t) for t in ts],
        },
        index=pd.Index(ts, name="t"),                                # noqa: F821
    )


def result_av():
    """The 계약자적립액 recursion, per contract, indexed by ``t``.

    :mod:`~.VA_KR_S`'s columns: the account roll-forward in the order the month applies it,
    then the quantities the guarantees are struck on.
    """
    ts = list(range(0, proj_len()))
    return pd.DataFrame(                                             # noqa: F821
        {
            "av_pp_bef_deduct": [av_pp_at(t, BEF_DEDUCT) for t in ts],  # noqa: F821
            "prem_to_av_pp": [prem_to_av_pp(t) for t in ts],
            "mth_deduct_pp": [mth_deduct_pp(t) for t in ts],
            "wd_pp": [wd_pp(t) for t in ts],
            "inv_income_pp": [inv_income_pp(t) for t in ts],
            "mgmt_fee_pp": [mgmt_fee_pp(t) for t in ts],
            "av_pp": [av_pp(t) for t in ts],
            "bond_weight": [bond_weight(t) for t in ts],
            "surr_chg_pp": [surr_chg_pp(t) for t in ts],
            "cv_pp": [cv_pp(t) for t in ts],
            "prem_paid_pp": [prem_paid_pp(t) for t in ts],
            "db_pp": [db_pp(t) for t in ts],
            "gmdb_claim_pp": [gmdb_claim_pp(t) for t in ts],
        },
        index=pd.Index(ts, name="t"),                                # noqa: F821
    )


def result_charges():
    """The 상품요약서 fee stack as separate lines, per contract, indexed by ``t``.

    :mod:`~.VA_KR_S`'s columns: deducted from different bases at different times and landing
    in different accounts, so that collapsing them into one charge is the error the columns
    exist to prevent.
    """
    ts = list(range(0, proj_len()))
    return pd.DataFrame(                                             # noqa: F821
        {
            "acq_charge_pp": [acq_charge_pp(t) for t in ts],
            "maint_charge_in_pp": [maint_charge_in_pp(t) for t in ts],
            "other_charge_pp": [other_charge_pp(t) for t in ts],
            "risk_prem_pp": [risk_prem_pp(t) for t in ts],
            "maint_charge_after_pp": [maint_charge_after_pp(t) for t in ts],
            "gmdb_charge_pp": [gmdb_charge_pp(t) for t in ts],
            "gmab_charge_asset_pp": [gmab_charge_asset_pp(t) for t in ts],
            "gmab_charge_prem_pp": [gmab_charge_prem_pp(t) for t in ts],
            "mgmt_fee_pp": [mgmt_fee_pp(t) for t in ts],
            "fund_expense_pp": [fund_expense_pp(t) for t in ts],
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

BEF_DEDUCT = 5

AFT_DEDUCT = 6

AFT_DERISK = 7

DEATH = 0

LAPSE = 1

ANNUITY = 2

MATURITY = 3

ALL = 4

omega_age = 120.0

acq_charge_years = 10.0

gmab_charge_years = 7.0

surr_chg_years = 7.0

guar_period_years = 10.0

derisk_lead_years = 3.0

derisk_bond_target = 0.80

bond_floor_short = 0.80

bond_floor_mid = 0.70

bond_floor_long = 0.50

addl_prem_cap_ratio = 2.0

wd_max_cv_ratio = 0.5

wd_min_residual_pp = 5000000.0

wd_cum_cap_years = 10.0

roll_fwd_tol = 1e-10

val_tol = 1e-8

issue_age_min = 15

issue_age_max = 70

annuity_age_min = 45

annuity_age_max = 80

omega_age_max = 120

fund_id_max = 7

basic_prem_pp_max = 1000000.0

pd = ("Module", "pandas")
