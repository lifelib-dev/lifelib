# modelx: pseudo-python
# This file is part of a modelx model.
# It can be imported as a Python module, but functions defined herein
# are model formulas and may not be executable as standard Python.

"""The by-policy projection of the :mod:`~.Cancer_KR_SEC` model; holds all formulas.

The Space is parameterized by ``idx``, the position of a model point in the table and in
every :mod:`~.Cancer_KR_SEC.Data` vector, as ``basiclife.BasicTerm_SC`` is:
``Projection[15]`` is an ItemSpace projecting the table's sixteenth row, model point 16,
:mod:`~.Cancer_KR_S`'s anchor cell restated in force 240 months, and :func:`point_id` is its
label::

    >>> Projection[15].result_cf()          # one row per month from the valuation date
    >>> Projection[15].result_pols()        # the counts behind it
    >>> Projection[15].point_id()           # 16, the row's point_id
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

This is :mod:`~.Cancer_KR_S` taught to run in force at a valuation date, as lifelib's
``basiclife.BasicTerm_SE`` extends ``basiclife.BasicTerm_S`` (KRLIB-SEC-PLAN.md §6.5), and
then made to compile, as ``basiclife.BasicTerm_SC`` is made from ``basiclife.BasicTerm_S``.
A formula of :mod:`~.Cancer_KR_S` is rewritten where it depends on where the projection
starts, where it must answer for a month outside cover, where it read a policy month as
``t``, or where it rebuilt history from today's References and tables; every other formula
is :mod:`~.Cancer_KR_S`'s own, the mortality cap with its bound second among them.
``products/cancer/model-sec.md`` lists the rewritten cells with the reason for each.
Making it compile changed how each cell reads its inputs and spells its codes, and no
number: every model point attribute a projection cell uses is read as a number from a
``Data`` vector, every table as an array indexed by integers, every timing, kind, tier and
tier share is an int code (*Codes*, below), every text column is decoded into the number a
formula branches on, every value :mod:`~.Cancer_KR_S` formed with ``math`` is formed in
``Data`` and read here, and every sum Python's ``sum`` took is written out as the loop
``sum`` runs.

.. rubric:: Two clocks

``t`` counts months from the **valuation date**, 0-based, the clock
``basiclife.BasicTerm_SE`` runs on: ``t = 0`` is the valuation month for every model
point, however old the policy, month ``t`` runs from time ``t`` to time ``t + 1``, and the
frame is ``t = 0 .. proj_len() - 1``, where :func:`proj_len` counts the months from the
valuation date to the end of the frame. Row ``t`` is the same month for every point, so the
frames of a block line up and sum row by row.

``duration_mth(t)`` counts **policy months**, the months the policy has been in force at
time ``t``: ``duration_mth(t) = duration_mth_init() + t``, where
:func:`duration_mth_init` is read from the model point — positive for a policy in force at
the valuation date, 0 for one issued at it, ``-k`` for one issued ``k`` months later, at
most ten years later. Everything contractual reads it: the contractual 1-based label
``policy_year(t) = duration_mth(t) // 12 + 1``, the attained 만나이 ``age(t) =
issue_age() + duration_mth(t) // 12``, the 면책기간 (*myeonchaekgigan*, the 90-day waiting
period) and the 감액기간 (*gamaekgigan*, the reduced-benefit period), the lapse curve, the
납입기간 (*napipgigan*, the payment period) and the 미지급형 cliff at its end, the
해약공제액's run-off, the ten-year 갱신 repricing, renewal commission from the second policy
year and the 100세 계약해당일 (the contract anniversary at 100) that ends the frame.
:func:`end_mth` is :mod:`~.Cancer_KR_S`'s frame from issue on that clock.

One input reads the valuation clock instead: expense inflation,
``inflation_factor(t) = (1 + inflation_rate) ** (t // 12)``, its text unchanged, now
stepping on each anniversary of the valuation date, so that the maintenance charge is in
valuation-date won for every point alike. Acquisition and the initial commission are
charged per policy issued, in the issue month, and not inflated, as in
``basiclife.BasicTerm_SE``. The months since a diagnosis, on which the excess hazard, the
care intensities and the cohorts' graduation run, are a third clock of their own, each
cohort's, which no valuation date moves.

On a point issued at ``t = 0`` the two clocks coincide and this model computes what
:mod:`~.Cancer_KR_S` computes: every cell the two share agrees at every argument
:mod:`~.Cancer_KR_S` evaluates in its sweep, but ``pols_if_init``, now the count already
in force at the valuation date, ``model_point``, a row of another table, and
:func:`result_pols`, which gains the month's new business beside the count.
``tests/test_model_conventions_kr.py`` asserts it cell by cell.

.. rubric:: Counts, and the shares behind them

Every count of lives is ``policy_count()`` times a share **per policy counted**, a
recursion that holds no count, as in ``Cancer_JP_SEC``: the never-diagnosed lives,
:func:`pols_healthy_frac`; the two diagnosed states' twelve select-duration buckets,
:func:`pols_waived_dur_frac` and :func:`pols_minor_dur_frac`; the month's diagnoses and
graduations (the ``*_frac`` cells); and the 위험보험료 (risk premium) the account is
charged, :func:`claims_frac`. :mod:`~.Cancer_KR_S`'s counts are each ``policy_count()``
times its share, so that the count enters the projection once and no value per policy, the
account, the surrender value, the 유사암 ledger, moves with it: a point counting two
policies is two of a point counting one.

``pols_if(t)`` is the count that weights row ``t``, healthy plus diagnosed:
``pols_if_at(t, BEF_DECR)``. A point in force at the valuation date opens with its
``policy_count``, split by its opening shares; one issued at or after the valuation date
opens with none, and takes its ``policy_count`` as new business in its issue month,
:func:`pols_new_biz`, entering the never-diagnosed state less the validity adjustment
where ``void_adjust`` is on. ``BEF_NB`` is the count carried in, ``pols_if`` less the
month's new business as it enters. The recursions' base is :func:`t_entry`, the first
month on the books, and nothing is counted before issue: there every count, and so every
cash flow, is zero. :mod:`~.Cancer_KR_S`'s three timings are kept, ``BEF_DECR``,
``BEF_LAPSE`` and ``AFT_DECR``, and ``BEF_NB`` is the one running in force adds. At
the frame's last row, the 100세 계약해당일, :func:`pols_maturity` takes the lives left and
no cash flow moves, so the count carried into ``t = proj_len()`` is 0.0, as
:mod:`~.Cancer_KR_S`'s ``pols_if(proj_len())`` is.

.. rubric:: The opening state

A point in force carries, beside its count, what :mod:`~.Cancer_KR_S` carries into the
month a point is valued at, measured at the valuation instant, the start of month 0,
before any month-0 event, each a share or a value per policy in force:

* :func:`pols_healthy_init`, the share never diagnosed with an invasive cancer;
* the **diagnosed cohorts**, in the companion ``diag_cohorts_sec.csv``: for each lag 1 to
  60, the months since a cohort's diagnosis, its 일반암 / 고액암 (*ilbanam* / *gohaegam*,
  premium waived) lives, :func:`pols_waived_init`, and its 특정소액암 (*teukjeong soaegam*,
  still paying) lives, :func:`pols_minor_init`, each carried to the instant on its own
  buckets' survival. The cohort at lag ``l`` is in select bucket ``ceil(l / 12)`` and
  graduates to the next at ``t = 12 ceil(l / 12) + 1 - l``, each bucket's twelve vintages
  leaving on twelve different months, which no bucket total can say. A point holds lags 1
  to ``min(60, duration_mth - W)``, ``W`` the 면책기간, since nothing is diagnosed inside
  it; the length, five select years of twelve months, is fixed by
  :mod:`~.Cancer_KR_S`'s formulas, and no Reference or column moves it;
* :func:`pols_waived_ult_init` and :func:`pols_minor_ult_init`, each state's ultimate
  bucket, the lives more than 60 months from their diagnosis;
* :func:`similar_avail_init`, the probability the once-only 유사암 (*yusaam*, the
  cancer-like reduced tier) benefit is unused;
* :func:`av_pp_init`, the 계약자적립액 (*gyeyakja jeongnipaek*, the policyholder's account)
  per policy in force;
* :func:`premium_factor_init`, on the 10년 갱신형 (*gaengsinhyeong*, ten-year renewable)
  flag, the repricing the renewals before the valuation instant have given.

The healthy share, the cohorts and the two ultimates are every policy in force, and sum to
1. Each is history: :mod:`~.Cancer_KR_S` rebuilds every one from issue on today's
incidence, tier, survival, care and lapse tables, ``prem_int_rate`` and the repricing rate,
which no splice can see (UKLIB-SEC-PLAN.md K14). An event that falls at the valuation date
itself is month 0's, the projection's first, made at the valuation date's References and
tables, as on a point issued then: a 갱신 at the valuation instant reprices at today's
rate. A graduation at the valuation instant is in the opening state already, its cohort
held at the bucket it enters, so the graduation flows read 0 at ``t = 0`` on a point in
force (KRLIB-SEC-PLAN.md §6.5, *Decided* 2). The void adjustment was made at issue, so a
point in force carries it in its count, and the acquisition expense and the initial
commission were charged then.

.. rubric:: Input data

Inputs are **external files**: plain CSVs living in the model folder's parent directory,
``products/cancer/``, read at run time rather than stored inside the model. The model
folder therefore holds nothing but formulas — no ``_data/``, no IOSpec, no embedded
values — so a diff of the model shows logic changes only, and an input can be edited or
swapped without rewriting the model. This follows ``annuallife.TradLife_A``; contrast
``basiclife.BasicTerm_S``, which keeps its inputs *inside* the model.

The consequence worth knowing: **the model is not portable on its own.** Copying the
``Cancer_KR_SEC`` folder without its parent's CSVs produces a model that reads and then
fails on first evaluation.

The seven assumption tables are the files :mod:`~.Cancer_KR_S` reads, read in place; the
model point table and the diagnosed cohorts are this model's own. Each table has a filename
Reference and a reader Cells, both on :mod:`~.Cancer_KR_SEC.Data`, reached here through
the ``data`` Reference:

=======================  ====================================  ==========================
Reference                Cells                                 File
=======================  ====================================  ==========================
model_point_file         data.model_point_table()              model_point_table_sec.csv
diag_cohorts_file        data.diag_cohorts()                   diag_cohorts_sec.csv
mort_table_file          data.mort_table()                     mort_table.csv
incidence_table_file     data.incidence_table()                incidence_table.csv
tier_share_file          data.tier_share_table()               tier_share_table.csv
tier_table_file          data.tier_table()                     tier_table.csv
survival_table_file      data.survival_table()                 survival_table.csv
care_table_file          data.care_table()                     care_table.csv
lapse_table_file         data.lapse_table()                    lapse_table.csv
=======================  ====================================  ==========================

No cell here but :func:`model_point`, a reporting cell, reads the readers' DataFrames, and
the label accessors read through it. Every other reads :mod:`~.Cancer_KR_SEC.Data`'s vectors
and arrays, one element at a time: a model point's attribute at its position,
``data.issue_age()[idx]``, decoded already into the number the formula needs, the sex into
the row it selects and the chassis, the waiver trigger and the surrender-value form into a
flag each; the diagnosed cohorts at the point and the lag,
``data.pols_waived_init()[idx, lag]``; the mortality table at the sex's row and the
attained age less the table's first, ``data.mort_table_array()[sex_code(), x -
data.mort_age_first()]``; the incidence and the three tier shares at the sex's row and the
attained age, held to its own table's ages, less that table's first, each formed in
``Data`` as :mod:`~.Cancer_KR_S` forms it at that age; the survival table at the sex, the
tier code and the select year, as the hazard and as its month's survival, ``exp(-mu /
12)``, formed in ``Data``; the care table and the treatment benefit still unused at the
select year; the tier table at the tier code; and the lapse curve's three rates, floats.
``Data``'s docstring lists them.

.. rubric:: Codes

What :mod:`~.Cancer_KR_S` spells as text, a timing, a kind, a tier or a tier share, is here
an int Reference named as the text it replaces, so that every cell takes and returns C
numbers. A call site reads as it did, less the quotes: ``pols_if_at(t, BEF_DECR)``,
``claims(t, DIAG_GEN)``; a tier or a share, which :mod:`~.Cancer_KR_S` names in lower case,
takes its name in capitals, ``excess_hazard(GENERAL, k)``, ``tier_share(MINOR_SHARE, t)``.

=============  =====  ===========================================================
Reference      Value  Meaning
=============  =====  ===========================================================
BEF_NB         0      :func:`pols_if_at`: the count carried in from month t - 1
BEF_DECR       1      :func:`pols_if_at`: that count plus month t's new business
BEF_LAPSE      2      :func:`pols_if_at`: after the month's deaths, before its lapses
AFT_DECR       3      :func:`pols_if_at`: the end of the month, after its decrements
DIAG_GEN       0      :func:`claims`, :func:`claims_frac`: the 암진단자금, 일반암
DIAG_HIGH      1      :func:`claims`, :func:`claims_frac`: the 고액암 top-up
DIAG_MINOR     2      :func:`claims`, :func:`claims_frac`: the 특정소액암 진단자금
DIAG_SIMILAR   3      :func:`claims`, :func:`claims_frac`: the 유사암 진단자금
HOSP           4      :func:`claims`, :func:`claims_frac`: the 암 직접치료 입원급여금
SURGERY        5      :func:`claims`, :func:`claims_frac`: the 암 수술급여금
TREAT          6      :func:`claims`, :func:`claims_frac`: the 치료급여금, once only
DEATH          7      :func:`claims`: the 계약자적립액 paid on death
LAPSE          8      :func:`claims`: the 해약환급금
MATURITY       9      :func:`claims`: nothing paid at the 100세 계약해당일
ALL            10     :func:`claims`: the ten kinds' total
HIGH           0      :func:`benefit_ratio`, :func:`tier_wait_months`: 고액암
GENERAL        1      :func:`benefit_ratio`, :func:`tier_wait_months`, the survival: 일반암
MINOR          2      :func:`benefit_ratio`, :func:`tier_wait_months`, the survival: 특정소액암
SIMILAR        3      :func:`benefit_ratio`, :func:`tier_wait_months`: 유사암
MINOR_SHARE    0      :func:`tier_share`: the 특정소액암 share of the base rate
HIGH_SHARE     1      :func:`tier_share`: the 고액암 sub-share
SIMILAR_SHARE  2      :func:`tier_share`: the 유사암 ratio to the base rate
=============  =====  ===========================================================

A code a cell takes indexes that cell's cache, a C array of eleven codes a month for
:func:`pols_if_at`, :func:`claims` and :func:`claims_frac` alike, whose eleven kinds set
the width, of four tiers and of three shares, so codes are numbered densely from 0.
Timings are numbered in the order of their instants within the month, ``BEF_NB`` before
``BEF_DECR``, as in every SEC model, then :mod:`~.Cancer_KR_S`'s two others in its
processing order; kinds in :func:`result_cf`'s order, the order :mod:`~.Cancer_KR_S` adds
them in its total, and then ``ALL``, which is :mod:`~.Cancer_KR_S`'s ``kind=None``; tiers
in the tier table's order and shares in the tier share table's. A code a cell does not take
raises, ``invalid timing``, ``invalid kind``, ``invalid tier`` or ``invalid share``: the
timings 4 to 10, inside the width, and the kinds ``DEATH`` to ``ALL`` in
:func:`claims_frac`, among them; :func:`excess_hazard` and :func:`excess_surv_mth` take the
two diagnosed states' tiers alone, ``GENERAL`` and ``MINOR``. The select buckets ``k`` stay
the ints :mod:`~.Cancer_KR_S` numbers them by, 1 to 6, and a cell of a bucket refuses one
outside them, ``invalid bucket``. They are References, not cells, so the symbol map below
does not list them.

.. rubric:: Reporting cells

:func:`model_point`, the label accessors :func:`policy_id`, :func:`sex`, :func:`chassis`,
:func:`waiver_trigger` and :func:`cv_form`, and the reports :func:`result_cf` and
:func:`result_pols` return Python values, a table row, text and DataFrames, for a reader
and for the comparison with :mod:`~.Cancer_KR_S`, which has every one of them but
:func:`result_pols`. No cell but these calls a label accessor or a report: every other reads
the number ``Data`` decoded from the same column instead, the sex's row, :func:`sex_code`,
and the three flags, :func:`is_gaengsin`, :func:`is_diag_waiver` and :func:`is_pyojun`. So
they stay Python when the model compiles, and every other cell returns a C ``bint``,
``long long`` or ``double``. The four labels of a code validate their column, as
:mod:`~.Cancer_KR_S`'s do, so each returns text or raises; :func:`policy_id` returns
``str()`` of its column, as :mod:`~.Cancer_KR_S`'s does, which ``Data`` holds to text. The
ten checks, :func:`check_pols_roll_fwd`, :func:`check_cancer_roll_fwd`,
:func:`check_canc_dur_ledger`, :func:`check_similar_ledger`, :func:`check_treat_ledger`,
:func:`check_tier_shares`, :func:`check_waiting_period`, :func:`check_cv_floor`,
:func:`check_net_cf` and :func:`check_hosp_cap`, are reporting cells too, which no cell
calls, and each compiles to a ``bint``, a verdict over cells that compile.

.. rubric:: The age basis

The contract ages on **보험나이** (*boheom nai*, insurance age): 「계약일 현재 피보험자의
실제 만 나이를 기준으로 6개월 미만의 끝수는 버리고 6개월 이상의 끝수는 1년으로 하여
계산」, incrementing at each 계약해당일 [S3] [REG-R25 제21조]. **This model projects on
만나이** (*man nai*, age last birthday), as :mod:`~.Cancer_KR_S` does, because every
decrement it uses is published on 만나이 -- the 국가암등록통계 age bands [R1], the
보험개발원 참조순보험요율 age grid [R5] and the 국가데이터처 생명표 [REG-R38] -- and
converting a public 만나이 rate to a 보험나이 basis would need a distribution of issue dates
within the policy year that no source supplies. ``age(t)`` is 만나이, incremented at each
policy anniversary on the policy clock wherever the valuation date falls, and the model
point's ``issue_age`` column is 만나이.

.. rubric:: Naming

Cells names follow lifelib's ``basiclife.BasicTerm_S`` wherever that model has an analogue
-- ``pols_*`` for policy counts, plural nouns for cash flows, ``*_rate`` for annual rates
and ``*_rate_mth`` for their monthly counterparts, ``claims(t, kind)`` with an uppercase
``kind`` code. What running in force adds is named as ``basiclife.BasicTerm_SE`` names
it: ``duration_mth`` read from the model point, ``policy_count``, ``pols_new_biz``,
``pols_if_at``'s ``BEF_NB`` timing, ``is_active`` and ``result_pols``'s new column.
``duration_mth_init``, the policy months completed at the valuation date, takes
``UL_US_S``'s name; ``t_entry`` and ``end_mth`` are uslib's and uklib's; each
opening-state cell is the cell it opens with ``_init`` added, and each share the count it
is the share of with ``_frac`` added. What compiling adds is named as
``basiclife.BasicTerm_SC`` names it: ``idx``, ``point_id`` and the ``Data`` vectors under
their columns' names; ``sex_code`` is the decoded sex, the row of the tables it selects, and
``is_gaengsin``, ``is_diag_waiver`` and ``is_pyojun`` the decoded chassis, waiver trigger
and surrender-value form; ``excess_surv_mth`` is the month's excess survival
:mod:`~.Cancer_KR_S` formed with ``math``; and each column of the care table read by a
select year is a cell of the year named for its column, :func:`hosp_adm_yr` to
:func:`treat_hazard_yr`. The technical notes use compact symbols instead. The mapping is:

=========================  ====================================  ========================
Notes symbol               Cells                                 Meaning
=========================  ====================================  ========================
(model point row)          model_point()                         The selected model point
(none)                     point_id()                            The model point's label
t                          (the index of result_cf)              Month from valuation
(none)                     duration_mth_init()                   Policy months at t = 0
(none)                     duration_mth(t)                       Policy months at month t
(none)                     t_entry()                             First month on the books
(none)                     is_active(t)                          Whether month t is framed
(frame)                    end_mth()                             The frame from issue
(horizon)                  proj_len()                            Months to the frame's end
x                          issue_age()                           만나이 at issue
(sex decoded)              sex_code()                            The sex's row of tables
(chassis decoded)          is_gaengsin()                         On the 10년 갱신형 chassis
(trigger decoded)          is_diag_waiver()                      Waived on a 일반암
(form decoded)             is_pyojun()                           On the 표준형 form
age(t)                     age(t)                                Attained 만나이
y(t)                       policy_year(t)                        Policy year, 1-based
S                          sum_assured()                         보험가입금액
P                          premium_mth_pp()                      Level monthly premium
W                          wait_months()                         면책기간 in months
W_j                        tier_wait_months(tier)                Tier j's own 면책기간
cover(t)                   cover(t)                              1 from W, else 0
cover_z(t)                 cover_similar(t)                      유사암 cover, from issue
G                          reduction_months()                    감액기간 in months
g(t)                       reduction_factor(t)                   0.50 inside it, else 1.00
r_j                        benefit_ratio(tier)                   Tier j's share of S
(payment term)             pay_months()                          납입기간 in months
(base rate)                inc_rate(t)                           암 발생률 ex C44, C73
m(a)                       minor_share(t)                        특정소액암 share of it
h(a)                       high_share(t)                         고액암 share of it
z(a)                       similar_share(t)                      유사암 ratio to it
i_g(t)                     inc_rate_gen_mth(t)                   Monthly 일반암 incidence
i_m(t)                     inc_rate_minor_mth(t)                 Monthly 특정소액암
i_h(t)                     inc_rate_high_mth(t)                  Monthly 고액암
i_z(t)                     inc_rate_similar_mth(t)               Monthly 유사암
q(x)                       mort_rate(t)                          Annual base mortality
q_mth(t)                   mort_rate_mth(t)                      Monthly base mortality
mu_k                       excess_hazard(tier, k)                Select excess hazard
exp(-mu_k / 12)            excess_surv_mth(tier, k)              Its month's survival
q_w(t,k)                   mort_rate_waived_mth(t, k)            Monthly q, 일반암 state
q_n(t,k)                   mort_rate_minor_mth(t, k)             Monthly q, 특정소액암
w(t)                       lapse_rate(t)                         Annual lapse rate
w_mth(t)                   lapse_rate_mth(t)                     Monthly lapse rate
w_c(t)                     lapse_rate_canc_mth(t)                Monthly lapse, waived
s_0(t)                     surv_healthy(t)                       Healthy survival factor
s_w(t,k)                   surv_waived(t, k)                     일반암 survival factor
s_n(t,k)                   surv_minor(t, k)                      특정소액암 survival
(none)                     policy_count()                        Policies the point counts
l(0)                       pols_if_init()                        Count in force at t = 0
(none)                     pols_new_biz(t)                       Policies issued in month t
(l_0 at t = 0)             pols_healthy_init()                   Healthy share at t = 0
(cohort at t = 0)          pols_waived_init(lag)                 일반암 cohort at a lag
(cohort at t = 0)          pols_minor_init(lag)                  특정소액암 cohort at a lag
(D_w(t,6) at t = 0)        pols_waived_ult_init()                일반암 ultimate share
(D_n(t,6) at t = 0)        pols_minor_ult_init()                 특정소액암 ultimate share
(Z at t = 0)               similar_avail_init()                  유사암 unused at t = 0
(V at t = 0)               av_pp_init()                          계약자적립액 at t = 0
(repricing at t = 0)       premium_factor_init()                 Repricing so far
l_0(t)                     pols_healthy(t)                       Never invasively diagnosed
(share)                    pols_healthy_frac(t)                  The same, per policy
D_n(t,k)                   pols_minor_dur(t, k)                  특정소액암, bucket k
(share)                    pols_minor_dur_frac(t, k)             The same, per policy
D_w(t,k)                   pols_waived_dur(t, k)                 일반암, bucket k
(share)                    pols_waived_dur_frac(t, k)            The same, per policy
(exposure)                 pols_minor_exp(t, k)                  D_n plus the entry
(exposure)                 pols_waived_exp(t, k)                 D_w plus the entry
G_n(t,k), G_w(t,k)         minor_grad(t, k), waived_grad(t, k)   Graduation flows
(share)                    minor_grad_frac(t, k)                 G_n per policy
(share)                    waived_grad_frac(t, k)                G_w per policy
l_n(t)                     pols_minor(t)                         특정소액암 state, total
(share)                    pols_minor_frac(t)                    The same, per policy
l_w(t)                     pols_waived(t)                        일반암 state, total
(share)                    pols_waived_frac(t)                   The same, per policy
l_c(t)                     pols_cancer(t)                        Diagnosed, both states
l(t)                       pols_if(t)                            Total in force
(share)                    pols_if_frac(t)                       The same, per policy
(intra-month timing)       pols_if_at(t, timing)                 BEF_NB, BEF_DECR, ...
d(t)                       pols_death(t)                         Deaths in month t
lap(t)                     pols_lapse(t)                         Lapses in month t
(expiry)                   pols_maturity(t)                      Cover ending at 100
(entry)                    diag_gen_h(t), diag_gen_m(t)          일반암 from each state
(share)                    diag_gen_h_frac(t)                    The first, per policy
(share)                    diag_gen_m_frac(t)                    The second, per policy
n_g(t)                     diag_gen(t)                           일반암 diagnoses
(share)                    diag_gen_frac(t)                      The same, per policy
n_h(t)                     diag_high(t)                          고액암 diagnoses
(share)                    diag_high_frac(t)                     The same, per policy
n_m(t)                     diag_minor(t)                         특정소액암 diagnoses
(share)                    diag_minor_frac(t)                    The same, per policy
(exit)                     diag_first(t)                         All first diagnoses
(share)                    diag_first_frac(t)                    The same, per policy
n_z(t)                     diag_similar(t)                       유사암 diagnoses
(share)                    diag_similar_frac(t)                  The same, per policy
Z(t)                       similar_avail(t)                      유사암 tier unused
(consumed)                 similar_used(t)                       유사암 tier consumed
A(k)                       treat_avail(k)                        Treatment benefit unused
(care table)               hosp_adm_yr(k)                        Admissions a year
(care table)               hosp_days_adm(k)                      Mean days an admission
(care table)               surg_open_yr(k)                       관혈 operations a year
(care table)               surg_closed_yr(k)                     비관혈 operations a year
(care table)               treat_hazard_yr(k)                    First-treatment hazard
(ledger)                   treat_cum_pp(t)                       Treatment paid, one life
P x pols_payer             premiums(t)                           Premium income
(claim lines)              claims(t, kind)                       Benefit outgo by kind
(claim lines)              claims_frac(t, kind)                  The same, per policy
V(t)                       av_pp(t)                              계약자적립액 per policy
CV_std(t)                  cv_std_pp(t)                          표준형 해약환급금
CV(t)                      cv_pp(t)                              해약환급금 as written
alpha(t)                   surr_chg_pp(t)                        해약공제액
alpha_cap                  surr_chg_cap_pp()                     표준해약공제액
e(t)                       expenses(t)                           Acquisition + maintenance
ec(t)                      claim_expenses(t)                     Claim handling expense
(commission)               commissions(t)                        Commission outgo
net_cf(t)                  net_cf(t)                             Net cash flow, income +
=========================  ====================================  ========================

.. rubric:: Three states, and why two will not do

As in :mod:`~.Cancer_KR_S`. The premium waiver, the inpatient, surgery and treatment limbs
and the 계약자적립액 payable on a later death all depend on **how long the insured lives
after diagnosis**, and the 특정소액암 tier does not stop the premium while the 일반암 tier
does. So the model carries :func:`pols_healthy`, in force and never diagnosed with an
invasive cancer; :func:`pols_minor`, in force with a 특정소액암 only, **still paying**
[S3 제14조제1항]; and :func:`pols_waived`, in force with a 일반암 or 고액암, paying nothing on
the composite. A 특정소액암 life can go on to a 일반암, folded into :func:`surv_minor` as a
``(1 - i_g cover)`` factor. The 유사암 tier is **not** a fourth state: it is a second
benefit on its own once-only ledger, :func:`similar_avail`, and carries no excess
mortality [R1].

.. rubric:: Six select-duration cohorts, as a delay on the entry flow

Each diagnosed state is resolved into **six buckets by elapsed duration** -- select years
1 to 5 and an ultimate -- and the excess hazard is read per bucket, as in
:mod:`~.Cancer_KR_S`. A cohort diagnosed in month ``s`` is exposed to bucket 1 in its
entry month, sits in bucket ``k``'s stock from ``s + 12(k - 1) + 1`` to ``s + 12k``, and
graduates at ``s + 12k + 1``, the ultimate taking it at ``s + 61``: :func:`waived_grad`
and :func:`minor_grad` carry each cohort forward on its bucket's own decrements, a delay
keyed to the diagnosis month, not a transfer rate. On a point in force the cohorts
diagnosed before the valuation date graduate from the companion, each at its own month,
and those diagnosed after from the projection's own diagnoses. Each bucket is one cell a
month, its base at :func:`t_entry`, where :mod:`~.Cancer_KR_S`'s ran two, through the
exposure.

.. rubric:: The waiting period is a hard zero, and there are two of them

:func:`cover` multiplies every invasive-tier benefit and both invasive transitions, from
policy month ``W`` on; :func:`cover_similar` is the 유사암 tier's own start date, policy
month 0 [S1]. Both read the policy clock, so a point in force inside its 면책기간 attaches
its cover at the policy month the contract does, whatever the valuation date.

.. rubric:: Modules that are off in the base run

As in :mod:`~.Cancer_KR_S`: the **validity adjustment**, ``void_adjust``, 0.0 as shipped,
made on new business alone, at the incidence of its issue month, since a point in force
carries it in its count; the **best-estimate adjustment to the incidence basis**,
``inc_be_factor = 1.0``; **repricing at renewal**, ``renew_reprice_rate = 0.0``, on the
10년 갱신형 flag, every renewal since the valuation date stepping the premium from the
factor the point carries; and the **diagnosed lapse loading**, ``lapse_canc_factor =
1.0``, which reaches a cash flow only on the no-waiver design. Each is a Reference, and a
point in force carries the state it has whether a module is on or off.

.. rubric:: The contract's bounds

:mod:`~.Cancer_KR_S` enforces the issue age, 15 to 65, and its four text codes, and nothing
else. :func:`proj_len` holds a point to the contract through lower-case References: an
issue age from ``issue_age_min``, 15, to ``issue_age_max``, 65, cover to the 100세
계약해당일, ``expiry_age_max``, and the mortality table holding every age from the first to
the last of them. ``Data`` holds the menus to their sets, as it holds each code: the 100세
계약해당일, 전기납, 10년납, 20년납 or 30년납, a 면책기간 of 0 or 3 months, a 감액기간 of 0, 12
or 24 months, each module 0 or 1 (``product-spec.md``).

Each bound is an int, which the compiled model holds as a C ``long long``: a float set on
one is truncated as it is set, 15.5 to 15, and NaN or an infinity raises as it is set,
naming nothing. modelx refuses each by name on every point, :func:`proj_len` refusing a
bound that is not a finite whole number before a message prints it as an int, so set each
as a whole number. No formula but :func:`proj_len`'s refusals reads a bound, so a bound
truncated changes which points are refused, never a number of a point both engines
accept. ``renewal_months``, ``comm_renewal_start``, ``surr_chg_period_y`` and
``hosp_day_cap_days``, ints in :mod:`~.Cancer_KR_S` that the projection computes with, ship
as floats instead, 120.0, 12.0, 7.0 and 180.0, C ``double`` s compiled, refused in both
engines unless each is a whole number, so that a value that is not is refused as set, where
an int would be truncated when the model compiles; ``void_adjust`` ships as 0.0, a
``double`` compiled, which holds NaN, 2 and 0.5 as set, and is refused unless 0 or 1 in
both engines, where a switch shipped as a bool would compile to a ``bint``, reading each as
on (JPLIB-SEC-PLAN.md §4, *Decided at the review of M12*).

.. rubric:: What S's checks reject, and what S lets leave its range

:mod:`~.Cancer_KR_S`'s checks reject a stay cap below the care table's longest stay, a
non-zero ``cv_floor_ratio``, a ``cv_post_pay_ratio`` past 1, a non-zero ultimate treatment
hazard and tier shares that break the subset or additive rule; this model refuses each by
name before it projects (KRLIB-SEC-PLAN.md §6.5, *Decided* 4), so the stay cap's ``min``
binds on no accepted input. And what :mod:`~.Cancer_KR_S` lets leave its range without a
word -- an incidence loading taking a month's invasive or 유사암 incidence past 1, a
diagnosed lapse loading taking a month's lapse past 1, a negative excess hazard, a lapse
rate past 1, an allocation loading past 1, an interest rate at which the account has no
real value -- is refused too, by a bound stated on the References and the tables, each in
its cell's own order (JPLIB-SEC-PLAN.md §4, *Decided at the review of M11*). No product
rate is capped: the mortality cap is :mod:`~.Cancer_KR_S`'s, bound second.

.. rubric:: Sign convention

:func:`net_cf` is **income positive** -- premiums less every benefit line, less expenses,
less the claim handling expense, less commission -- the library-wide sign, so there is no
outgo-positive ``liability_cf`` companion. Premium and maintenance expense fall at the
start of month ``t``; diagnoses and every benefit at the end; decrements at the end, the
transition out of the healthy state first, then mortality, then lapse.
"""

from modelx.serialize.jsonvalues import *

_formula = lambda idx: None

_bases = []

_allow_none = None

_spaces = []

# ---------------------------------------------------------------------------
# Cells

# ===== Cells: the model point =====


def model_point():
    """The selected model point, its row of ``model_point_table_sec.csv``, as a Series.

    Row ``idx`` of this model's own table, which carries the in-force interface beside
    :mod:`~.Cancer_KR_S`'s columns, checked as :mod:`~.Cancer_KR_SEC.Data` reads it, for a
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


def policy_id():
    """The policy identifier of the selected model point, ``str()`` of its column.

    A label alone: no formula reads it.  ``Data`` holds it to text, so that ``str()``
    returns the column's own value, as :mod:`~.Cancer_KR_S`'s does.  A reporting cell (the
    Space docstring), which refuses nothing itself, so that ``spec_sec.py`` declares what
    it returns ``object``, as a compiled label that refuses nothing returns.
    """
    return str(model_point()["policy_id"])


def sex():
    """The sex (M / F) of the insured.

    A unisex cancer basis is materially wrong at every age and wrong in **opposite
    directions** either side of about 55: at 만나이 40 the published female invasive rate is
    2.52 times the male, and at 80 the male rate is 2.44 times the female [R5].  ``Data``
    refuses any other code before a projection reads it.  A reporting cell (the Space
    docstring), :mod:`~.Cancer_KR_S`'s, which returns the column as read, refusing any
    other value: no projection cell reads it here, and each reads ``Data``'s decode of the
    same column instead, :func:`sex_code`.
    """
    v = model_point()["sex"]
    if v not in ("M", "F"):
        raise ValueError("invalid sex")
    return v


def sex_code():
    """The row of the mortality, incidence, tier share and survival arrays the sex selects,
    from ``Data.sex_code``: 0 for M, 1 for F.

    ``Data`` decodes the ``sex`` column into the row its arrays number the two sexes by,
    and refuses a sex other than the two.
    """
    return int(data.sex_code()[idx])                                 # noqa: F821


def issue_age():
    """x: the age at issue on a **만나이** basis.

    The age at issue, not at the valuation date: ``age(0)`` is the attained age then.
    ``Data`` holds it to a whole number, which :mod:`~.Cancer_KR_S`'s ``int`` would
    truncate, and :func:`proj_len` to the contract's 15-65, ``issue_age_min`` to
    ``issue_age_max``, where :mod:`~.Cancer_KR_S` refused it here.  The lower bound is the
    age 상법 제732조 uses for death cover [REG-R50]; the upper is 65 rather than the 75 that
    간편심사 products reach, because [R4] names the 61-75 band as the one carrying
    수준리스크 from an absence of experience.  From ``Data.issue_age``, ``int`` of the column
    as :mod:`~.Cancer_KR_S` reads it.
    """
    return int(data.issue_age()[idx])                                # noqa: F821


def expiry_age():
    """The 만나이 at which cover ends: 100, the 100세 계약해당일.

    Two retrieved contracts run to a 100세 계약해당일 [S4] [S7] and the supervisor's account
    of where the market moved reads 보험기간 「통상 80세 이하」 to 「100세 혹은 사망
    시(종신)까지」 [R3].  ``Data`` holds the column at 100, the contract's one 보험기간, and
    :func:`proj_len` at ``expiry_age_max``.  From ``Data.expiry_age``.
    """
    return int(data.expiry_age()[idx])                               # noqa: F821


def sum_assured():
    """S: the 보험가입금액, the unit every diagnosis tier is a ratio of.

    3,000만원 on the anchor cell **[std]**; the one clean ladder retrieved states every tier
    at 보험가입금액 1,000만원 [S3 별표 1].  ``Data`` holds it to a number above 0.  The event
    modules' own amounts scale with it off the 3,000만원 reference; see :func:`hosp_daily`.
    From ``Data.sum_assured``.
    """
    return float(data.sum_assured()[idx])                            # noqa: F821


def premium_mth_pp():
    """P: the level **monthly** office premium per policy **[std]**, at issue.

    An input, not a computed quantity: the 산출방법서 is a 기초서류 filed with the FSC and not
    a public document, and the 참조순보험요율 reaches the public only as the 보험가격지수
    ratio [REG-R22] [REG-R4].  ``Data`` holds it to a number above 0.  On the 갱신형 flag
    :func:`premium_factor` steps it at each renewal.  From ``Data.premium``.
    """
    return float(data.premium()[idx])                                # noqa: F821


def chassis():
    """The cover chassis: ``bi_gaengsin`` (비갱신형) or ``gaengsin`` (10년 갱신형).

    비갱신형 is the composite, because **the 면책기간 and the 감액기간 are disapplied on every
    갱신계약** [S2] [S4] [S6] [S7]; the flag carries the repricing at each ten-year renewal,
    :func:`premium_factor`.  ``Data`` refuses any other code.  A reporting cell (the Space
    docstring), :mod:`~.Cancer_KR_S`'s: no projection cell reads it here, and each reads
    ``Data``'s decode of the same column instead, :func:`is_gaengsin`.
    """
    v = model_point()["chassis"]
    if v not in ("bi_gaengsin", "gaengsin"):
        raise ValueError("invalid chassis")
    return v


def is_gaengsin():
    """Whether the point is on the 10년 갱신형 chassis, ``bool`` of ``Data.is_gaengsin``:
    :mod:`~.Cancer_KR_S`'s ``chassis() == "gaengsin"``, the repricing's switch."""
    return bool(data.is_gaengsin()[idx])                             # noqa: F821


def pay_term():
    """The 납입기간 in **years**; 0 means 전기납 (payment for the whole 보험기간).

    20년납 is the composite [REG-R20]; ``Data`` holds the column to the contract's menu, 0,
    10, 20 or 30, a whole number, which :mod:`~.Cancer_KR_S` read with ``int`` and took at
    -5, 1 or 90 without a word.  From ``Data.pay_term_y``.
    """
    return int(data.pay_term_y()[idx])                               # noqa: F821


def wait_months():
    """W: the 면책기간 the model point carries, in months; 3 on the composite.

    The 암보장개시일 is the 91st day counting the 보험계약일 as day 1, which on a monthly grid
    is policy month 3 [S1] [S2] [S3] [S4] [S7]; zero on a 갱신계약 [S2] [S4].  ``Data`` holds
    it to 0 or 3.  This value is the model point's; each tier's own waiting period is
    :func:`tier_wait_months`, and the two are combined by taking the shorter.  From
    ``Data.wait_months``.
    """
    return int(data.wait_months()[idx])                              # noqa: F821


def reduction_months():
    """G: the 감액기간 in months; 12 on the composite, with 0 and 24 as switches.

    Observed: none at all on 일반암 in the newest retrieved contract [S2]; 1 year at 50% [S1]
    [S6]; 2 years at 50% [S3 제14조제9항] [S4] [S5] [S7].  ``Data`` holds it to 0, 12 or 24.
    From ``Data.reduction_months``.
    """
    return int(data.reduction_months()[idx])                         # noqa: F821


def similar_ratio():
    """The 유사암 benefit as a fraction of the 보험가입금액; 0.20 on the composite.

    10% [S6] [S7], 20% [S3] [S4] and 70% on a pre-2022 design [S8] are observed; model point
    10 carries the 70% design.  ``Data`` holds it from 0 to 1.  From ``Data.similar_ratio``.
    """
    return float(data.similar_ratio()[idx])                          # noqa: F821


def diag_module():
    """Whether the graded diagnosis benefit is written at all; 1 on the composite.

    Switched off on model point 8, the treatment-cost-only shape of [S5]; the state
    transitions and the premium waiver still run.  ``Data`` holds it to 0 or 1, where
    :mod:`~.Cancer_KR_S`'s ``int`` took 2 as doubling every diagnosis claim.  From
    ``Data.diag_module``, an int, as :mod:`~.Cancer_KR_S` reads it.
    """
    return int(data.diag_module()[idx])                              # noqa: F821


def hosp_module():
    """Whether the 암 직접치료 입원급여금 module is attached; 1 on the composite.  ``Data``
    holds it to 0 or 1.  From ``Data.hosp_module``."""
    return int(data.hosp_module()[idx])                              # noqa: F821


def surg_module():
    """Whether the 암 수술급여금 module is attached; 1 on the composite.  ``Data`` holds it
    to 0 or 1.  From ``Data.surg_module``."""
    return int(data.surg_module()[idx])                              # noqa: F821


def treat_module():
    """Whether the 항암약물.방사선 치료급여금 module is attached; 1 on the composite.
    ``Data`` holds it to 0 or 1.  From ``Data.treat_module``."""
    return int(data.treat_module()[idx])                             # noqa: F821


def waiver_trigger():
    """The 보험료 납입면제 trigger: ``cancer_diag`` or ``none``.

    ``cancer_diag`` is the composite: the waiver fires on the **first diagnosis of a 일반암 or
    고액암** on or after the 암보장개시일, and 특정소액암 and every 유사암 member are excluded
    by name [S3 제14조제1항] [S1 제9조제1항].  On ``none`` the diagnosed keep paying and can
    lapse.  ``Data`` refuses any other code.  A reporting cell (the Space docstring),
    :mod:`~.Cancer_KR_S`'s: no projection cell reads it here, and each reads ``Data``'s
    decode of the same column instead, :func:`is_diag_waiver`.
    """
    v = model_point()["waiver_trigger"]
    if v not in ("cancer_diag", "none"):
        raise ValueError("invalid waiver_trigger")
    return v


def is_diag_waiver():
    """Whether the premium is waived on a first 일반암 or 고액암, ``bool`` of
    ``Data.is_diag_waiver``: :mod:`~.Cancer_KR_S`'s ``waiver_trigger() ==
    "cancer_diag"``."""
    return bool(data.is_diag_waiver()[idx])                          # noqa: F821


def cv_form():
    """The surrender-value form: ``mijigeup`` (해약환급금 미지급형) or ``pyojun`` (표준형).

    미지급형 is the base, permitted only where the premium was calculated using a
    **최적해지율** [REG-R19]; the 표준형 is a comparator that cannot be bought [S3 제41조].
    ``Data`` refuses any other code.  A reporting cell (the Space docstring),
    :mod:`~.Cancer_KR_S`'s: no projection cell reads it here, and each reads ``Data``'s
    decode of the same column instead, :func:`is_pyojun`.
    """
    v = model_point()["cv_form"]
    if v not in ("mijigeup", "pyojun"):
        raise ValueError("invalid cv_form")
    return v


def is_pyojun():
    """Whether the point is on the 표준형 surrender basis, ``bool`` of ``Data.is_pyojun``:
    :mod:`~.Cancer_KR_S`'s ``cv_form() == "pyojun"``, and, ``Data`` holding the column to
    the two forms, its complement ``cv_form() == "mijigeup"``."""
    return bool(data.is_pyojun()[idx])                               # noqa: F821


# ===== Cells: the in-force interface =====


def policy_count():
    """The number of policies the model point stands for, its ``policy_count`` column.

    A point in force at the valuation date counts the policies in force then, before any
    month-0 event; any other point counts the policies it issues.  Either way the count
    enters the projection once: every count of lives is ``policy_count()`` times a share
    per policy counted (:func:`pols_healthy_frac`, :func:`pols_waived_dur_frac`,
    :func:`pols_minor_dur_frac`), and every opening-state column is a share or a value per
    policy in force, which no count moves.  From ``Data.policy_count``.
    """
    return float(data.policy_count()[idx])                           # noqa: F821


def duration_mth_init():
    """Completed policy months at the valuation date, the ``duration_mth`` column.

    The policy's age in months at ``t = 0``: 240 for the anchor cell in force twenty
    years, 0 for a point issued at the valuation date, and -13 for one to be issued 13
    months after it, which ``Data`` admits up to ``future_horizon_mth`` months ahead.  It
    is read as ``basiclife.BasicTerm_SE`` reads it, and is the one fact the policy clock
    takes from the model point.  From ``Data.duration_mth``.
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
    ``k`` months later.  It is the base of every recursion: the never-diagnosed share, the
    twelve buckets, the 유사암 ledger and its use and the account open there, from the
    opening state, and none reads a month before it.
    """
    return max(0, -duration_mth_init())


def end_mth():
    """The policy month the frame ends at: :mod:`~.Cancer_KR_S`'s frame from issue.

    ``12 (expiry_age - x) + 1``, the frame's exclusive end on the policy clock: 721 on the
    anchor cell.  Its last row, policy month ``end_mth() - 1``, is the 100세 계약해당일,
    where cover has ended, :func:`pols_maturity` takes the lives left and no cash flow
    moves; the months of cover are policy months 0 to ``end_mth() - 2``.  Nothing shortens
    it: paying a diagnosis benefit neither terminates nor exhausts the contract [S1] [S3]
    [S4], and the 갱신형 flag renews automatically to the same 계약해당일.
    """
    return 12 * (expiry_age() - issue_age()) + 1


def is_active(t):
    """Whether month t is inside the frame from issue: issued, and not yet past the 100세
    계약해당일.

    ``0 <= duration_mth(t) < end_mth()``.  False before issue and from ``t = proj_len()``
    on.  Outside it every flow and every count is zero, and no cell evaluates a rate
    there: no table is read at a policy year or an attained age the policy does not have.
    The frame's last row, the 100세 계약해당일, is inside it, its rates read for the report
    as :mod:`~.Cancer_KR_S` reads them, and outside cover: :func:`in_force` is 0 there.
    """
    return 0 <= duration_mth(t) < end_mth()


def in_force(t):
    """1.0 while the contract is running, 0.0 at the 100세 계약해당일 itself and outside it.

    ``0 <= duration_mth(t) < end_mth() - 1`` on the policy clock.  The last row of
    :func:`result_cf`, the 100세 계약해당일, carries the expiring exposure and no cash flow
    at all, because nothing is paid at expiry [S4] [S7] [S8]; before issue nothing is in
    force either.
    """
    return 1.0 if 0 <= duration_mth(t) < end_mth() - 1 else 0.0


def pols_if_init():
    """Policies in force at the valuation date, before any month-0 event.

    ``policy_count()`` for a point already in force at ``t = 0``
    (``duration_mth_init() > 0``), and 0 for one issued at or after it, whose policies
    enter through :func:`pols_new_biz` in the issue month instead, as in
    ``basiclife.BasicTerm_SE``.  So on a point issued at ``t = 0`` this is 0, and
    ``pols_if(0)`` is the issued count, less the validity adjustment where it is on.
    """
    return policy_count() if duration_mth_init() > 0 else 0.0


def pols_new_biz(t):
    """The number of policies issued in month t: ``policy_count()`` in the issue month.

    The issue month is the one with ``duration_mth(t) == 0``: ``t = 0`` for a point issued
    at the valuation date, ``t = k`` for one issued ``k`` months later.  A point already in
    force at the valuation date has none.  The count issued, before the validity
    adjustment: acquisition and the initial commission are charged on it, the adjustment
    scaling neither, as in :mod:`~.Cancer_KR_S`.
    """
    return policy_count() if duration_mth(t) == 0 else 0.0


# ===== Cells: the opening state =====


def pols_healthy_init():
    """The share of the policies in force at the valuation date never diagnosed with an
    invasive cancer.

    :mod:`~.Cancer_KR_S`'s ``pols_healthy`` entering the month a point is valued at, over
    its ``pols_if`` there: the lives that pay the premium on the composite and the only
    ones a first diagnosis is made from.  1 while the point is inside its 면책기간, since
    nothing is diagnosed there, and on a point not yet in force, which ``Data`` requires.
    History, read from the model point; with the cohorts and the two ultimates it sums to
    1, which ``Data`` holds.
    """
    return float(data.pols_healthy_init()[idx])                      # noqa: F821


def pols_waived_init(lag):
    """The 일반암 / 고액암 cohort diagnosed ``lag`` months before the valuation instant, as a
    share of the policies in force there.

    One cohort of the **diagnosed lives**, read from ``diag_cohorts_sec.csv``,
    ``Data.diag_cohorts``, at the point and the lag: :mod:`~.Cancer_KR_S`'s ``diag_gen`` of
    policy month ``d - lag``, or, once past its first select year, its ``waived_grad`` into
    the bucket it is in, carried to the valuation instant on that bucket's own
    ``surv_waived``, over the count in force.  The cohort at ``lag`` is in bucket
    ``ceil(lag / 12)`` and graduates to the next at ``t = 12 ceil(lag / 12) + 1 - lag``
    (:func:`waived_grad_frac`).  ``lag`` runs from 1 to 60, the five select years; a
    cohort older than that is in the ultimate, :func:`pols_waived_ult_init`.  A cohort is
    held only where a diagnosis could have fallen, after the 면책기간, so the companion is
    sparse until ``duration_mth = W + 60``: lags 1 to ``min(60, duration_mth - W)``, which
    :func:`proj_len` checks the companion holds exactly, before this reads it.  0 at any
    other lag and on a point not yet in force, without a read.  The parameter is ``lag``,
    not the bucket ``k``, so that a compiled model sizes its cache by the lags.  The array
    ``Data.pols_waived_init``, the cohorts by point and lag, holds NaN at lag 0 and past the
    point's last lag, and this is its one reader, reading it inside the lags the point
    holds alone.
    """
    if lag < 1 or lag > min(60, duration_mth_init() - tier_wait_months(GENERAL)):  # noqa: F821
        return 0.0
    proj_len()
    return float(data.pols_waived_init()[idx, lag])                  # noqa: F821


def pols_minor_init(lag):
    """The 특정소액암 cohort diagnosed ``lag`` months before the valuation instant, as a
    share of the policies in force there.

    :func:`pols_waived_init`'s twin on the still-paying state: :mod:`~.Cancer_KR_S`'s
    ``diag_minor`` of policy month ``d - lag``, or its ``minor_grad`` into the bucket it is
    in, carried to the valuation instant on that bucket's own ``surv_minor``, which takes
    the lives that progress to a 일반암 out of it, over the count in force.  The same lags,
    the same sparse start, the same read after :func:`proj_len`, of ``Data.pols_minor_init``,
    whose one reader this is.
    """
    if lag < 1 or lag > min(60, duration_mth_init() - tier_wait_months(GENERAL)):  # noqa: F821
        return 0.0
    proj_len()
    return float(data.pols_minor_init()[idx, lag])                   # noqa: F821


def pols_waived_ult_init():
    """The 일반암 / 고액암 lives more than 60 months from their diagnosis at the valuation
    instant, the ultimate bucket, as a share of the policies in force there.

    :mod:`~.Cancer_KR_S`'s ``pols_waived_dur(d, 6)`` over its ``pols_if(d)``.  0 before
    ``duration_mth = W + 61``, the first month a cohort can have left its fifth select
    year, and on a point not yet in force, both of which ``Data`` requires.
    """
    return float(data.pols_waived_ult_init()[idx])                   # noqa: F821


def pols_minor_ult_init():
    """The 특정소액암 lives in the ultimate bucket at the valuation instant, as a share of the
    policies in force there: :mod:`~.Cancer_KR_S`'s ``pols_minor_dur(d, 6)`` over its
    ``pols_if(d)``.  0 before ``duration_mth = W + 61`` and on a point not yet in force."""
    return float(data.pols_minor_ult_init()[idx])                    # noqa: F821


def similar_avail_init():
    """Z at the valuation instant: the probability the once-only 유사암 benefit is unused.

    :mod:`~.Cancer_KR_S`'s ``similar_avail`` entering the month a point is valued at, per
    policy, a probability ``Data`` holds from 0 to 1; 1 on a point not yet in force.
    :func:`similar_avail` carries it on, and :func:`similar_used` opens at its complement,
    so that :func:`check_similar_ledger` reads the identity from the valuation date on.
    History no Reference gives: :mod:`~.Cancer_KR_S` rebuilds it from issue on today's
    incidence and 유사암 ratio.
    """
    return float(data.similar_avail_init()[idx])                     # noqa: F821


def av_pp_init():
    """V at the valuation instant: the 계약자적립액 per policy in force, KRW.

    :mod:`~.Cancer_KR_S`'s ``av_pp`` entering the month a point is valued at: the allocated
    premiums less the risk premiums since issue, accumulated at the 예정이율, floored at 0.
    ``Data`` holds it to a number, zero or more, and to 0 on a point not yet in force.
    History: :mod:`~.Cancer_KR_S` rebuilds it from issue on today's ``prem_int_rate``,
    loadings and claim basis, so that an account accumulated at another rate, or charged
    another risk premium, is lost; :func:`av_pp` carries the column on.
    """
    return float(data.av_pp_init()[idx])                             # noqa: F821


def premium_factor_init():
    """The repricing factor in force before the valuation instant, on the 10년 갱신형 flag.

    :mod:`~.Cancer_KR_S`'s ``premium_factor`` of the policy month before the valuation
    date: the product of the repricings the ten-year renewals so far have given.  A renewal
    falling at the valuation instant is month 0's, made at the valuation date's
    ``renew_reprice_rate`` (:func:`premium_factor`).  History no Reference gives, since
    :mod:`~.Cancer_KR_S` recomputes it from a flat rate, and returns 1 whenever the rate is
    0, at which a factor copied from it would drop the history; ``Data`` holds it above 0,
    and to 1 on the 비갱신형 chassis and on a point not yet in force.
    """
    return float(data.premium_factor_init()[idx])                    # noqa: F821


# ===== Cells: the projection frame =====


def proj_len():
    """The number of months from the valuation date to the end of the frame.

    ``end_mth() - duration_mth_init()``: 721 for the anchor cell issued at ``t = 0``, 481
    for it in force 240 months, and the frame from issue plus ``k`` for a point issued
    ``k`` months after the valuation date.  The frame is ``t = 0, 1, ..., proj_len() - 1``;
    ``proj_len()`` is its exclusive end and the row count of :func:`result_cf`, whose last
    row is the 100세 계약해당일.

    It refuses, raising ``ValueError`` naming the point, each in this order:

    * on every point, first, a Reference outside the domain it has on every point, so that
      a value one point refuses every point refuses, whatever the point
      (KRLIB-SEC-PLAN.md §4, after JPLIB-SEC-PLAN.md §4, *Decided at the reviews of M10,
      M4 and Term's pool*, *of M5* and *of M7*).  A bound of the contract that is not a
      whole number, ``issue_age_min``, ``issue_age_max`` or ``expiry_age_max``, which only
      refusals read: no comparison with NaN holds, so at NaN each would bound nothing, and
      at an infinity it bounds nothing, or its refusal's ``int()`` raises
      ``OverflowError`` in place of the message.  ``roll_fwd_tol`` not a finite number: at
      infinity every check would pass whatever it compares, and at NaN or minus infinity
      each would fail.  ``mort_be_factor`` infinite, which the mortality cap would read as
      certain death or carry on as no number, or below 0, a domain chosen, where a NaN
      fails a check on every point and stays the route of the cap and NaN tests.  Each
      other Reference the projection reads but the four expenses, the two commission rates
      and the inflation, not a finite number, on every point, whatever kind of point reads
      it; and on every point: ``inc_be_factor`` below 0; ``void_adjust`` not 0 or 1, which
      :mod:`~.Cancer_KR_S`'s ``if not void_adjust`` reads as on at NaN and at a text;
      ``sa_ref`` not above 0, the module amounts' divisor; ``hosp_daily_base``,
      ``surg_open_base``, ``surg_closed_base`` and ``treat_base`` below 0, amounts;
      ``hosp_day_cap_days`` not a whole number of days, or below the care table's longest
      mean stay, ``Data.care_longest_stay``, where :func:`check_hosp_cap` would fail, so
      that the stay cap's ``min`` binds on no accepted input; ``prem_int_rate`` at or below
      -1, a domain chosen, at which the account's ``(1 + i)^(1/12)`` vanishes or has no
      real value; ``prem_load_acq`` or ``prem_load_maint`` below 0, or the two past 1
      together, where the premium allocated to the account would be negative;
      ``surr_chg_period_y`` not a whole number of years, 1 or more, the 해약공제기간's
      divisor; ``surr_chg_coef``, ``surr_chg_cap_months`` or ``notional_sa_ratio`` below
      0; ``cv_floor_ratio`` not 0 and ``cv_post_pay_ratio`` outside 0 to 1, where
      :func:`check_cv_floor` would fail; and ``comm_renewal_start`` not a whole number of
      months, 0 or more;
    * a point the contract does not issue: an issue age below ``issue_age_min``, 15, or
      above ``issue_age_max``, 65; an expiry above ``expiry_age_max``, 100, where a frame
      would outrun the contract's longest cover, or at or below the issue age, which leaves
      no cover; and a mortality table that does not hold every age of the contract,
      ``issue_age_min`` to ``expiry_age_max``, where :mod:`~.Cancer_KR_S` held the last
      age's rate past the table without a word (KRLIB-SEC-PLAN.md §6.5, *Decided* 8).  So
      no frame runs past the 100세 계약해당일: at most 1,021 months from an issue age of
      ``issue_age_min``, the contract's longest cover;
    * one whose frame ended at or before the valuation date, which an in-force extract
      should not carry;
    * diagnosed cohorts that do not hold exactly the lags the point reads: lags 1 to
      ``min(60, duration_mth - W)`` on a point in force, one each, and none on any other
      point.  ``Data`` refuses a lag that is not whole, a lag twice and a lag outside 1 to
      its point's ``min(60, duration_mth - W)``, so the count of its lags,
      ``Data.diag_cohorts_count``, is the one thing left to hold;
    * a Reference outside its range on the points that read it: on a point whose waiver
      does not fire on diagnosis, the only one to read it, ``lapse_canc_factor`` below 0,
      or one under which a month's diagnosed lapse could pass 1, where the diagnosed lives
      would go below 0: ``lapse_rate_mth`` at the lapse table's largest annual rate,
      ``Data.lapse_rate_max``, times the factor, as :func:`lapse_rate_canc_mth` takes it,
      must be 1 or less; and on a 갱신형 point, ``renew_reprice_rate`` at or below -1, a
      domain chosen, where a renewal would leave a premium of 0 or of the wrong sign, and
      ``renewal_months`` not a whole number of months, 1 or more;
    * on every point, an incidence loading under which a month's incidence could pass 1,
      each path bounded in its cell's own order, so that the bound is the largest value the
      cell can take, float for float, over every attained age a frame of the contract reads,
      ``issue_age_min`` to ``expiry_age_max``, on either sex: ``inc_rate / 12``, the whole
      exit from the never-diagnosed state, ``Data.inc_rate_by_age``'s rate times
      ``inc_be_factor`` and a twelfth of that, must be 1 or less, a month's incidence past
      1 refused, past which the never-diagnosed lives would go below 0 by the month's own
      exit; and ``inc_rate x similar_share / 12``, as :func:`inc_rate_similar_mth` takes
      it, must be 1 or less, past which the 유사암 ledger would.  At the edge itself the
      lives can round below 0 by a few hundred orders of magnitude, -3.7e-270 on the
      anchor, which no check reads the sign of.

    On the 갱신형 flag, too, a repricing factor other than 1 on a point not past its first
    갱신, ``max(duration_mth - 1, 0) // renewal_months`` 0, is refused: no renewal has
    repriced its premium, and :mod:`~.Cancer_KR_S` never brings such a point to it.
    Expense and commission levels and expense inflation are not refused: a non-finite one
    reaches :func:`net_cf` and fails :func:`check_net_cf`.  Every report and check reads
    this cell first, so no point outside them is projected.  They are the contract the
    compiled model's caches will be sized from: a frame of at most 1,021 months from
    ``issue_age_min``, 15, to ``expiry_age_max``, 100, and ``Data.future_horizon_mth``, 120
    months.  A refusal prints a Reference as the compiled model will hold it, a rate, a
    share, a tolerance, a switch or a computation parameter as a float and an age bound as
    an int, so that the message is the same in both.
    """
    if not issue_age_min % 1.0 == 0.0:                               # noqa: F821
        raise ValueError(f"point_id {point_id()}: issue_age_min must be a whole number of "
                         f"years, not {float(issue_age_min)}")       # noqa: F821
    if not issue_age_max % 1.0 == 0.0:                               # noqa: F821
        raise ValueError(f"point_id {point_id()}: issue_age_max must be a whole number of "
                         f"years, not {float(issue_age_max)}")       # noqa: F821
    if not expiry_age_max % 1.0 == 0.0:                              # noqa: F821
        raise ValueError(f"point_id {point_id()}: expiry_age_max must be a whole number of "
                         f"years, not {float(expiry_age_max)}")      # noqa: F821
    if not roll_fwd_tol - roll_fwd_tol == 0.0:                       # noqa: F821
        raise ValueError(f"point_id {point_id()}: roll_fwd_tol must be a finite number, not "
                         f"{float(roll_fwd_tol)}")                   # noqa: F821
    if (mort_be_factor < 0.0                                         # noqa: F821
            or (mort_be_factor - mort_be_factor != 0.0               # noqa: F821
                and mort_be_factor == mort_be_factor)):              # noqa: F821
        raise ValueError(f"point_id {point_id()}: mort_be_factor must be NaN or a finite "
                         f"number, 0 or more, not {float(mort_be_factor)}")  # noqa: F821
    if not (inc_be_factor >= 0.0 and inc_be_factor - inc_be_factor == 0.0):  # noqa: F821
        raise ValueError(f"point_id {point_id()}: inc_be_factor must be a finite number, 0 or "
                         f"more, not {float(inc_be_factor)}")        # noqa: F821
    if not (void_adjust == 0 or void_adjust == 1):                   # noqa: F821
        raise ValueError(f"point_id {point_id()}: void_adjust must be 0 or 1, not "
                         f"{float(void_adjust)}")                    # noqa: F821
    if not lapse_canc_factor - lapse_canc_factor == 0.0:             # noqa: F821
        raise ValueError(f"point_id {point_id()}: lapse_canc_factor must be a finite number, "
                         f"not {float(lapse_canc_factor)}")          # noqa: F821
    if not renew_reprice_rate - renew_reprice_rate == 0.0:           # noqa: F821
        raise ValueError(f"point_id {point_id()}: renew_reprice_rate must be a finite "
                         f"number, not {float(renew_reprice_rate)}")  # noqa: F821
    if not renewal_months - renewal_months == 0.0:                   # noqa: F821
        raise ValueError(f"point_id {point_id()}: renewal_months must be a finite number, "
                         f"not {float(renewal_months)}")             # noqa: F821
    if not (sa_ref > 0.0 and sa_ref - sa_ref == 0.0):                # noqa: F821
        raise ValueError(f"point_id {point_id()}: sa_ref must be a finite number above 0, "
                         f"not {float(sa_ref)}")                     # noqa: F821
    if not (hosp_daily_base >= 0.0                                   # noqa: F821
            and hosp_daily_base - hosp_daily_base == 0.0):           # noqa: F821
        raise ValueError(f"point_id {point_id()}: hosp_daily_base must be a finite number, 0 "
                         f"or more, not {float(hosp_daily_base)}")   # noqa: F821
    if not (surg_open_base >= 0.0 and surg_open_base - surg_open_base == 0.0):  # noqa: F821
        raise ValueError(f"point_id {point_id()}: surg_open_base must be a finite number, 0 "
                         f"or more, not {float(surg_open_base)}")    # noqa: F821
    if not (surg_closed_base >= 0.0                                  # noqa: F821
            and surg_closed_base - surg_closed_base == 0.0):         # noqa: F821
        raise ValueError(f"point_id {point_id()}: surg_closed_base must be a finite number, "
                         f"0 or more, not {float(surg_closed_base)}")  # noqa: F821
    if not (treat_base >= 0.0 and treat_base - treat_base == 0.0):   # noqa: F821
        raise ValueError(f"point_id {point_id()}: treat_base must be a finite number, 0 or "
                         f"more, not {float(treat_base)}")           # noqa: F821
    if not hosp_day_cap_days % 1.0 == 0.0:                           # noqa: F821
        raise ValueError(f"point_id {point_id()}: hosp_day_cap_days must be a whole number "
                         f"of days, not {float(hosp_day_cap_days)}")  # noqa: F821
    longest = data.care_longest_stay()                               # noqa: F821
    if hosp_day_cap_days < longest:                                  # noqa: F821
        raise ValueError(
            f"point_id {point_id()}: hosp_day_cap_days, {float(hosp_day_cap_days)}, is below "
            f"care_table.csv's longest mean stay, {longest!r} days, where check_hosp_cap "
            f"would fail")                                           # noqa: F821
    if not (prem_int_rate > -1.0 and prem_int_rate - prem_int_rate == 0.0):  # noqa: F821
        raise ValueError(f"point_id {point_id()}: prem_int_rate must be a finite number above "
                         f"-1, not {float(prem_int_rate)}")          # noqa: F821
    if not (prem_load_acq >= 0.0 and prem_load_acq - prem_load_acq == 0.0):  # noqa: F821
        raise ValueError(f"point_id {point_id()}: prem_load_acq must be a finite number, 0 or "
                         f"more, not {float(prem_load_acq)}")        # noqa: F821
    if not (prem_load_maint >= 0.0                                   # noqa: F821
            and prem_load_maint - prem_load_maint == 0.0):           # noqa: F821
        raise ValueError(f"point_id {point_id()}: prem_load_maint must be a finite number, 0 "
                         f"or more, not {float(prem_load_maint)}")   # noqa: F821
    if prem_load_acq + prem_load_maint > 1.0:                        # noqa: F821
        raise ValueError(
            f"point_id {point_id()}: prem_load_acq, {float(prem_load_acq)}, and "
            f"prem_load_maint, {float(prem_load_maint)}, together pass 1, where the "
            f"premium allocated to the account would be negative")   # noqa: F821
    if not (surr_chg_period_y >= 1.0 and surr_chg_period_y % 1.0 == 0.0):  # noqa: F821
        raise ValueError(f"point_id {point_id()}: surr_chg_period_y must be a whole number of "
                         f"years, 1 or more, not {float(surr_chg_period_y)}")  # noqa: F821
    if not (surr_chg_coef >= 0.0 and surr_chg_coef - surr_chg_coef == 0.0):  # noqa: F821
        raise ValueError(f"point_id {point_id()}: surr_chg_coef must be a finite number, 0 or "
                         f"more, not {float(surr_chg_coef)}")        # noqa: F821
    if not (surr_chg_cap_months >= 0.0                               # noqa: F821
            and surr_chg_cap_months - surr_chg_cap_months == 0.0):   # noqa: F821
        raise ValueError(f"point_id {point_id()}: surr_chg_cap_months must be a finite "
                         f"number, 0 or more, not {float(surr_chg_cap_months)}")  # noqa: F821
    if not (notional_sa_ratio >= 0.0                                 # noqa: F821
            and notional_sa_ratio - notional_sa_ratio == 0.0):       # noqa: F821
        raise ValueError(f"point_id {point_id()}: notional_sa_ratio must be a finite number, "
                         f"0 or more, not {float(notional_sa_ratio)}")  # noqa: F821
    if not cv_floor_ratio == 0.0:                                    # noqa: F821
        raise ValueError(f"point_id {point_id()}: cv_floor_ratio must be 0, the 미지급형's nil "
                         f"value during the 납입기간, where check_cv_floor would fail, not "
                         f"{float(cv_floor_ratio)}")                 # noqa: F821
    if not (cv_post_pay_ratio >= 0.0 and cv_post_pay_ratio <= 1.0):  # noqa: F821
        raise ValueError(f"point_id {point_id()}: cv_post_pay_ratio must be a number from 0 "
                         f"to 1, where check_cv_floor would fail outside it, not "
                         f"{float(cv_post_pay_ratio)}")              # noqa: F821
    if not (comm_renewal_start >= 0.0 and comm_renewal_start % 1.0 == 0.0):  # noqa: F821
        raise ValueError(f"point_id {point_id()}: comm_renewal_start must be a whole number "
                         f"of months, 0 or more, not {float(comm_renewal_start)}")  # noqa: F821
    x = issue_age()
    if x < issue_age_min or x > issue_age_max:                       # noqa: F821
        raise ValueError(
            f"point_id {point_id()}: the issue age, {x}, is outside issue_age_min to "
            f"issue_age_max, {int(issue_age_min)} to {int(issue_age_max)}")  # noqa: F821
    e = expiry_age()
    if e > expiry_age_max:                                           # noqa: F821
        raise ValueError(
            f"point_id {point_id()}: the expiry age, {e}, is above expiry_age_max, "
            f"{int(expiry_age_max)}: a frame would outrun the contract's longest "
            f"cover")                                                # noqa: F821
    if e <= x:
        raise ValueError(
            f"point_id {point_id()}: the expiry age, {e}, is at or below the issue age, {x}, "
            f"which leaves no cover")
    first = data.mort_age_first()                                    # noqa: F821
    last = data.mort_age_last()                                      # noqa: F821
    if first > issue_age_min or last < expiry_age_max:               # noqa: F821
        raise ValueError(
            f"point_id {point_id()}: mort_table.csv holds ages {first} to {last}, where a "
            f"frame of the contract reads every age from issue_age_min, "
            f"{int(issue_age_min)}, to expiry_age_max, {int(expiry_age_max)}")  # noqa: F821
    n = end_mth() - duration_mth_init()
    if n <= 0:
        raise ValueError(
            f"point_id {point_id()}: duration_mth {duration_mth_init()} is at or past the "
            f"end of the frame, policy month {end_mth()}")
    w = tier_wait_months(GENERAL)                                    # noqa: F821
    lags = min(60, max(duration_mth_init() - w, 0))
    held = data.diag_cohorts_count()[idx]                            # noqa: F821
    if held != lags:
        raise ValueError(
            f"point_id {point_id()}: diag_cohorts_sec.csv holds {held} lags, where a point "
            f"in force {max(duration_mth_init(), 0)} months holds one for each of its lags "
            f"1 to {lags}, min(60, duration_mth - W), W = {w}")
    if not is_diag_waiver():
        if not lapse_canc_factor >= 0.0:                             # noqa: F821
            raise ValueError(f"point_id {point_id()}: lapse_canc_factor must be a finite "
                             f"number, 0 or more, not {float(lapse_canc_factor)}")  # noqa: F821
        worst = ((1.0 - (1.0 - data.lapse_rate_max()) ** (1.0 / 12.0))  # noqa: F821
                 * lapse_canc_factor)                                 # noqa: F821
        if worst > 1.0:
            raise ValueError(
                f"point_id {point_id()}: lapse_canc_factor, {float(lapse_canc_factor)}, takes "
                f"the lapse table's largest monthly rate to {worst!r}, past 1, where the "
                f"diagnosed lives would go below 0")                 # noqa: F821
    if is_gaengsin():
        if not renew_reprice_rate > -1.0:                            # noqa: F821
            raise ValueError(f"point_id {point_id()}: renew_reprice_rate must be a finite "
                             f"number above -1, not {float(renew_reprice_rate)}")  # noqa: F821
        if not (renewal_months >= 1.0 and renewal_months % 1.0 == 0.0):  # noqa: F821
            raise ValueError(f"point_id {point_id()}: renewal_months must be a whole number "
                             f"of months, 1 or more, not {float(renewal_months)}")  # noqa: F821
        if (max(duration_mth_init() - 1, 0) // renewal_months == 0       # noqa: F821
                and premium_factor_init() != 1.0):
            raise ValueError(
                f"point_id {point_id()}: premium_factor_init, {premium_factor_init()!r}, "
                f"must be 1 before the first 갱신, at policy month "
                f"{int(renewal_months)}: no renewal has repriced the premium")  # noqa: F821
    inc_first = data.inc_age_first()                                 # noqa: F821
    inc_last = data.inc_age_last()                                   # noqa: F821
    share_first = data.share_age_first()                             # noqa: F821
    share_last = data.share_age_last()                               # noqa: F821
    grid_first = min(inc_first, share_first)
    grid_last = max(inc_last, share_last)
    low = min(max(issue_age_min, grid_first), grid_last)             # noqa: F821
    high = min(max(expiry_age_max, grid_first), grid_last)           # noqa: F821
    worst_inc = 0.0
    worst_similar = 0.0
    inc_sex = 0
    inc_age = 0
    similar_sex = 0
    similar_age = 0
    for s in range(2):
        for a in range(low, high + 1):
            ra = min(max(a, inc_first), inc_last)
            rate = float(data.inc_rate_by_age()[s, ra - inc_first]) * inc_be_factor  # noqa: F821
            if rate / 12.0 > worst_inc:
                worst_inc = rate / 12.0
                inc_sex = s
                inc_age = a
            za = min(max(a, share_first), share_last)
            z = float(data.tier_share_by_age()[SIMILAR_SHARE, s, za - share_first])  # noqa: F821
            if rate * z / 12.0 > worst_similar:
                worst_similar = rate * z / 12.0
                similar_sex = s
                similar_age = a
    if worst_inc > 1.0:
        raise ValueError(
            f"point_id {point_id()}: inc_be_factor, {float(inc_be_factor)}, takes a month's "
            f"invasive incidence to {worst_inc!r} at sex {'M' if inc_sex == 0 else 'F'}, "
            f"age {inc_age}, past 1, where the never-diagnosed lives would go below 0")
    if worst_similar > 1.0:
        raise ValueError(
            f"point_id {point_id()}: inc_be_factor, {float(inc_be_factor)}, takes a month's "
            f"유사암 incidence to {worst_similar!r} at sex "
            f"{'M' if similar_sex == 0 else 'F'}, age {similar_age}, past 1, where the "
            f"유사암 ledger would go below 0")  # noqa: F821
    return n


def age(t):
    """age(t): the attained **만나이** in month t, ``x + duration_mth(t) // 12``.

    On the policy clock: ``age(0)`` is the attained age at the valuation date, and the age
    steps at each policy anniversary, wherever the valuation date falls.
    """
    return issue_age() + duration_mth(t) // 12


def policy_year(t):
    """y(t): the policy year containing month t, ``duration_mth(t) // 12 + 1``.

    The **contractual** policy year, a **1-based** label on the policy clock; only
    :func:`lapse_rate` reads it, the lapse scale being written in policy years.  0 or less
    before issue, where nothing reads it.
    """
    return duration_mth(t) // 12 + 1


def pay_months():
    """The 납입기간 in months; the whole 보험기간 on a 전기납 model point.

    240 on the anchor cell, so 납입완료 falls at policy month 240 and the surrender-value
    cliff of the 미지급형 form with it [S3].  On a 전기납 model point it is the whole
    보험기간, ``end_mth() - 1`` months -- 720 on model point 3 -- the cover from issue on
    the policy clock, never the frame from the valuation date, so that a 전기납 point in
    force pays to the end of its cover.
    """
    return end_mth() - 1 if pay_term() == 0 else 12 * pay_term()


def tier_wait_months(tier):
    """W_j: the 면책기간 tier ``tier`` carries, in months, after the model point's own.

    The shorter of the tier's contractual wait and the model point's ``wait_months``, so
    that a 갱신계약 or a life under 보험나이 15 removes both.  The tier's own value comes from
    *tier_table.csv*, ``Data.tier_wait``, by the tier's code, which ``Data.tier_ladder``
    checks first: **3 for the invasive tiers and 0 for 유사암**, the product's two start
    dates [S1] [S2].  A tier is an int code, ``HIGH`` 0 to ``SIMILAR`` 3, where
    :mod:`~.Cancer_KR_S` read its text (the Space docstring's *Codes*); a code past them
    raises, ``invalid tier``, before the vector is read.
    """
    if tier < HIGH or tier > SIMILAR:                                # noqa: F821
        raise ValueError("invalid tier")
    return min(wait_months(), int(data.tier_wait()[tier]))           # noqa: F821


def cover(t):
    """cover(t): 1 from the 암보장개시일, 0 inside the 90-day 면책기간.

    ``tier_wait_months(GENERAL) <= duration_mth(t) < end_mth() - 1``, on the policy
    clock.  A **hard zero**, not a reduced rate, multiplying every invasive-tier benefit and
    both invasive transitions; it closes at the 100세 계약해당일, and is 0 before issue.
    """
    return (1.0 if tier_wait_months(GENERAL) <= duration_mth(t) < end_mth() - 1  # noqa: F821
            else 0.0)


def cover_similar(t):
    """cover_z(t): the 유사암 tier's cover, in force from policy month 0.

    ``tier_wait_months(SIMILAR) <= duration_mth(t) < end_mth() - 1``, on the policy
    clock: 「유사암의 보장개시일은 계약일임」 [S1], the second of the product's two start
    dates.  0 before issue and at the 100세 계약해당일.
    """
    return (1.0 if tier_wait_months(SIMILAR) <= duration_mth(t) < end_mth() - 1  # noqa: F821
            else 0.0)


def reduction_factor(t):
    """g(t): 0.50 inside the 감액기간 and 1.00 after it, on **every** diagnosis tier.

    ``duration_mth(t) < reduction_months()``, on the policy clock: the clock runs
    「보험계약일부터 진단 확정일까지」 [S3 별표 1 주2], so a point in force past its 감액기간
    draws the full benefit from the valuation date, and one inside it the half until the
    policy month the contract says.  It multiplies diagnoses, which are 0 outside cover.
    """
    return 0.5 if duration_mth(t) < reduction_months() else 1.0


# ===== Cells: decrement, incidence and survival bases =====


def mort_rate(t):
    """The annual all-cause mortality of the insured at :func:`age` ``(t)``.

    ``mort_be_factor`` times the shipped **[std]** table, a Makeham reproducing the
    국가데이터처 생명표's published 2024 기대여명 at 40 and 65 exactly [REG-R38], capped at
    1 with the bound second, so that a NaN factor or rate stays NaN and fails a check.
    ``Data.mort_age_first`` and ``Data.mort_age_last`` check the table first, and
    :func:`proj_len` holds it to every age of the contract, so the age read is always one
    the table holds; an age below its first is refused, naming the point, where
    :mod:`~.Cancer_KR_S`'s lookup raised ``KeyError``: the array,
    ``Data.mort_table_array``, is read at the sex's row and the age less the table's first,
    so an age below the first would read it at a negative index, which numpy and a compiled
    memoryview both read from the other end.  The array's one reader.  0 outside the frame,
    where ``age(t)`` is not an age the policy reaches in force.
    """
    if not is_active(t):
        return 0.0
    a = min(age(t), data.mort_age_last())                            # noqa: F821
    first = data.mort_age_first()                                    # noqa: F821
    if a < first:
        raise ValueError(f"point_id {point_id()}: mort_table.csv has no rate at attained "
                         f"age {a}")
    return min(mort_be_factor                                        # noqa: F821
               * float(data.mort_table_array()[sex_code(), a - first]), 1.0)  # noqa: F821


def mort_rate_mth(t):
    """q_mth(t): the monthly base mortality, ``1 - (1 - q)^(1/12)``; 0 outside the
    frame."""
    return 1.0 - (1.0 - mort_rate(t)) ** (1.0 / 12.0)


def excess_hazard(tier, k):
    """mu_k: the annual excess hazard of a diagnosed life in select duration bucket k.

    Read from *survival_table.csv* by sex, tier and ``dur_year``, with ``k = 6`` standing
    for the ultimate, through ``Data.excess_hazard_array``, by the sex's row, the tier's
    code and the bucket, which ``Data.excess_hazards`` checks first, refusing a hazard
    below 0, which would grow the diagnosed lives.  **Relative survival is a ratio, not a
    transition rate** [R1], so it converts into an excess hazard **added to** the base
    table; the five select years reproduce the published 2019-2023 five-year relative
    survival excluding thyroid, 남 65.9% / 여 74.0% [R1].  Keyed by the months since a
    diagnosis, which no valuation date moves.  No formula reads it: the monthly mortality
    of a diagnosed life reads :func:`excess_surv_mth`, its month's survival, which
    :mod:`~.Cancer_KR_S` formed from it with ``math``.  The table holds the two diagnosed
    states alone, ``GENERAL`` and ``MINOR``, and buckets 1 to 6: any other tier raises,
    ``invalid tier``, and any other bucket, ``invalid bucket``, before the array, NaN there,
    is read.  The array's one reader.
    """
    if tier != GENERAL and tier != MINOR:                            # noqa: F821
        raise ValueError("invalid tier")
    if k < 1 or k > 6:
        raise ValueError("invalid bucket")
    return float(data.excess_hazard_array()[sex_code(), tier, k])    # noqa: F821


def excess_surv_mth(tier, k):
    """exp(-mu_k / 12): a diagnosed life's month of excess survival in bucket k.

    :mod:`~.Cancer_KR_S`'s factor in :func:`mort_rate_waived_mth` and
    :func:`mort_rate_minor_mth`, ``math.exp(-excess_hazard(tier, k) / 12.0)``, formed once
    in ``Data``, ``Data.excess_surv_array``, which no compiled projection cell could do,
    ``math`` being a call into Python; the same float.  Refuses what
    :func:`excess_hazard` refuses, before the array is read.  The array's one reader.
    """
    if tier != GENERAL and tier != MINOR:                            # noqa: F821
        raise ValueError("invalid tier")
    if k < 1 or k > 6:
        raise ValueError("invalid bucket")
    return float(data.excess_surv_array()[sex_code(), tier, k])      # noqa: F821


def mort_rate_waived_mth(t, k):
    """q_w(t,k): the monthly mortality of a 일반암 / 고액암 life in duration bucket k.

    ``1 - (1 - q_mth) exp(-mu_k / 12)`` -- the baseline **plus** an excess hazard, the
    month's excess survival :func:`excess_surv_mth`.  0 outside the frame, before the
    excess hazard is read: there is no life to die.
    """
    if not is_active(t):
        return 0.0
    return 1.0 - (1.0 - mort_rate_mth(t)) * excess_surv_mth(GENERAL, k)  # noqa: F821


def mort_rate_minor_mth(t, k):
    """q_n(t,k): the monthly mortality of a 특정소액암 life in duration bucket k.

    Much lighter than :func:`mort_rate_waived_mth`: the three sites in the tier publish
    five-year relative survivals of 대장 75.6, 유방 94.7 and 전립선 96.9 per cent [R1].  0
    outside the frame.
    """
    if not is_active(t):
        return 0.0
    return 1.0 - (1.0 - mort_rate_mth(t)) * excess_surv_mth(MINOR, k)  # noqa: F821


def lapse_rate(t):
    """The **annual** lapse rate applying in policy year ``y(t)`` **[std]**.

    A 로그-선형 curve from the first year's rate to **0.1% at 납입완료**, stepping to a
    **0.8%** ultimate thereafter [REG-R27], read on the policy clock at the policy year,
    the 납입기간 being :func:`pay_months`'s, from issue::

        w(t) = first * (completion / first) ** ((y - 1) / (n - 1))   for y <= n
        w(t) = post                                                  for y >  n

    ``n = max(pay_months() // 12, 2)``.  The three rates are ``Data.lapse_rate_first``,
    ``Data.lapse_rate_completion`` and ``Data.lapse_rate_post``, which check the table
    first, where :mod:`~.Cancer_KR_S` read the table by ``.loc`` in every call.  0 outside
    the frame, where :mod:`~.Cancer_KR_S`'s curve would extrapolate past its first rate
    without a word.
    """
    if not is_active(t):
        return 0.0
    r0 = data.lapse_rate_first()                                     # noqa: F821
    r1 = data.lapse_rate_completion()                                # noqa: F821
    r2 = data.lapse_rate_post()                                      # noqa: F821
    n = max(pay_months() // 12, 2)
    y = policy_year(t)
    if y > n:
        return r2
    return r0 * (r1 / r0) ** ((y - 1) / (n - 1))


def lapse_rate_mth(t):
    """w_mth(t): the monthly lapse rate of a premium-paying life, ``1 - (1 - w)^(1/12)``;
    0 outside the frame."""
    return 1.0 - (1.0 - lapse_rate(t)) ** (1.0 / 12.0)


def lapse_rate_canc_mth(t):
    """w_c(t): the monthly lapse rate of a **waived** life; zero in the base run.

    A product fact, not a refinement: the waiver fires on the first 일반암 or 고액암, so a
    waived life has no premium to miss and, on the 미지급형 form, no surrender value to
    cash in [S3 제41조] [REG-R28].  On the ``waiver_trigger = "none"`` design the premium
    does not stop and the rate becomes the healthy one scaled by ``lapse_canc_factor``,
    which :func:`proj_len` refuses where a month's rate could pass 1.
    """
    if is_diag_waiver():
        return 0.0
    return lapse_rate_mth(t) * lapse_canc_factor                     # noqa: F821


def inc_rate(t):
    """The annual incidence of an invasive cancer **excluding C44 and C73**, per policy.

    Read off 보험개발원's published 「기타피부암 및 갑상선암 이외의 암 발생률」 grid for the
    참조순보험요율 in force from 2024-04-01 [R5] [REG-R61] and interpolated **log-linearly**
    between its ten-year age points, as :mod:`~.Cancer_KR_S` does, at the attained 만나이 on
    the policy clock.  ``Data.inc_rate_by_age`` holds the interpolated rate of each sex at
    every age of the grid, formed as :mod:`~.Cancer_KR_S` forms it, with ``math``, which no
    compiled projection cell may call, on ``Data.incidence_grid``, which checks the table
    first and holds it in the order of its ages; this reads it at the sex's row and the
    attained age held to the grid's span, ``Data.inc_age_first`` to ``Data.inc_age_last``,
    which reads the grid's end where :mod:`~.Cancer_KR_S`'s clamp to the grid's first and
    last age would, and multiplies the loading in, in :mod:`~.Cancer_KR_S`'s order.
    ``inc_be_factor`` is the **[std]** adjustment from a 참조순보험요율 to a best estimate,
    left at 1.0 [REG-R4].  0 outside the frame, where :mod:`~.Cancer_KR_S` clamped an age
    the policy does not have.
    """
    if not is_active(t):
        return 0.0
    first = data.inc_age_first()                                     # noqa: F821
    a = min(max(age(t), first), data.inc_age_last())                 # noqa: F821
    return float(data.inc_rate_by_age()[sex_code(), a - first]) * inc_be_factor  # noqa: F821


def tier_share(col, t):
    """The **[std]** tier share ``col`` at :func:`age` ``(t)``, linear in age.

    Reads *tier_share_table.csv* through ``Data.tier_share_by_age``, the three shares of
    each sex at every age of the table, formed as :mod:`~.Cancer_KR_S` forms them on
    ``Data.tier_share_grid``, which checks the table first, refusing a share outside its
    range and a 고액암 share past the 일반암 tier it is a subset of, and holds it in the
    order of its ages: anchors at 만나이 20, 40, 60 and 80, clamped outside them, as
    :mod:`~.Cancer_KR_S` reads them; this reads it at the share's code, the sex's row and
    the attained age held to the table's span, ``Data.share_age_first`` to
    ``Data.share_age_last``.  A share is an int code, ``MINOR_SHARE`` 0 to
    ``SIMILAR_SHARE`` 2, where :mod:`~.Cancer_KR_S` read its column's name; a code past them
    raises, ``invalid share``, in cover, before the array is read.  0 outside the frame.
    """
    if not is_active(t):
        return 0.0
    if col < MINOR_SHARE or col > SIMILAR_SHARE:                     # noqa: F821
        raise ValueError("invalid share")
    first = data.share_age_first()                                   # noqa: F821
    a = min(max(age(t), first), data.share_age_last())               # noqa: F821
    return float(data.tier_share_by_age()[col, sex_code(), a - first])  # noqa: F821


def minor_share(t):
    """m(a): the share of :func:`inc_rate` falling in the 특정소액암 tier **[std]**:
    직.결장암, 유방암 (C50), 여성생식기암 and 전립선암 (C61) [S3].  Its complement is the
    일반암 tier."""
    return tier_share(MINOR_SHARE, t)                                # noqa: F821


def high_share(t):
    """h(a): the 고액암 sub-share of :func:`inc_rate` **[std]**, a **subset** of the 일반암
    tier, whose benefit adds to the 일반암 amount rather than replacing it [S3]."""
    return tier_share(HIGH_SHARE, t)                                 # noqa: F821


def similar_share(t):
    """z(a): 유사암 incidence as a **ratio to** :func:`inc_rate` **[std]**, additive rather
    than a partition, because the 유사암 members are outside the base rate's own definition
    [R1]; past 1 at young female ages."""
    return tier_share(SIMILAR_SHARE, t)                              # noqa: F821


def inc_rate_gen_mth(t):
    """i_g(t): monthly 일반암 incidence, ``inc_rate (1 - m) / 12``, uniform within the
    year **[std]**."""
    return inc_rate(t) * (1.0 - minor_share(t)) / 12.0


def inc_rate_minor_mth(t):
    """i_m(t): monthly 특정소액암 incidence, ``inc_rate x m / 12``."""
    return inc_rate(t) * minor_share(t) / 12.0


def inc_rate_high_mth(t):
    """i_h(t): monthly 고액암 incidence, ``inc_rate x h / 12``, a subset of i_g."""
    return inc_rate(t) * high_share(t) / 12.0


def inc_rate_similar_mth(t):
    """i_z(t): monthly 유사암 incidence, ``inc_rate x z / 12``, additive to i_g and i_m."""
    return inc_rate(t) * similar_share(t) / 12.0


def surv_healthy(t):
    """s_0(t): the survival factor of a never-diagnosed life over month t.

    ``(1 - q_mth)(1 - w_mth)``, applied to the survivors of the month's diagnoses: a life
    diagnosed in month t leaves this state **before** the decrement **[std]**.  1 outside
    the frame, where neither rate is read.
    """
    return (1.0 - mort_rate_mth(t)) * (1.0 - lapse_rate_mth(t))


def surv_waived(t, k):
    """s_w(t,k): the survival factor of a waived life in duration bucket k over month t,
    ``(1 - q_w)(1 - w_c)``; 1 outside the frame."""
    return (1.0 - mort_rate_waived_mth(t, k)) * (1.0 - lapse_rate_canc_mth(t))


def surv_minor(t, k):
    """s_n(t,k): the survival factor of a 특정소액암 life in bucket k over month t.

    Three factors: ``(1 - i_g cover)`` for the transition **out** of the tier into the
    일반암 state, applied first, then ``(1 - q_n)`` and ``(1 - w_mth)``.  1 outside the
    frame.
    """
    return ((1.0 - inc_rate_gen_mth(t) * cover(t))
            * (1.0 - mort_rate_minor_mth(t, k))
            * (1.0 - lapse_rate_mth(t)))


# ===== Cells: the three states =====


def void_prob():
    """The probability of an invasive diagnosis inside the 면책기간, made at issue; zero in
    the base run.

    ``1 - (1 - i_g(0) - i_m(0))^W`` at the issue month's incidence, :func:`t_entry` on a
    point issued at or after the valuation date.  A diagnosis inside the window makes the
    affected cover **무효** and its premiums are returned [S1 제28조제2항.제3항] [S2] [S3]: a
    de-recognition at issue, so with ``void_adjust`` on new business enters at
    ``1 - void_prob()`` of its count.  A point in force at the valuation date has had it
    made already, in its count: 0 there.
    """
    if not void_adjust or duration_mth_init() > 0:                   # noqa: F821
        return 0.0
    return 1.0 - (1.0 - inc_rate(t_entry()) / 12.0) ** wait_months()


def pols_healthy_frac(t):
    """The never-diagnosed lives at the start of month t, per policy counted.

    At :func:`t_entry`, :func:`pols_healthy_init` times ``1 - void_prob()``: the share in
    force at the valuation date, or every policy issued, less the validity adjustment.
    Then :mod:`~.Cancer_KR_S`'s recursion, ``(l_0(t) - diag_first(t)) s_0(t)``, on the
    shares, its products in its order, one cell a month.  A 유사암 diagnosis does **not**
    move a life out.  0 before :func:`t_entry` and from the frame's end.
    """
    if t < t_entry() or duration_mth(t) >= end_mth():
        return 0.0
    if t == t_entry():
        return pols_healthy_init() * (1.0 - void_prob())
    return (pols_healthy_frac(t - 1) - diag_first_frac(t - 1)) * surv_healthy(t - 1)


def pols_healthy(t):
    """l_0(t): in force at the start of month t and **never diagnosed with an invasive
    cancer**: ``policy_count()`` times :func:`pols_healthy_frac`.

    On a point issued at ``t = 0`` it is :mod:`~.Cancer_KR_S`'s ``pols_healthy``.
    """
    return policy_count() * pols_healthy_frac(t)


def diag_gen_h_frac(t):
    """First 일반암 (including 고액암) diagnoses from the healthy state in month t, per policy
    counted: ``l_0(t) i_g(t) cover(t)``, :mod:`~.Cancer_KR_S`'s ``diag_gen_h`` on the
    shares.  0 before issue, where no rate is read.
    """
    if t < t_entry():
        return 0.0
    return pols_healthy_frac(t) * inc_rate_gen_mth(t) * cover(t)


def diag_gen_h(t):
    """First 일반암 (including 고액암) diagnoses arising from the healthy state in month t:
    ``policy_count()`` times :func:`diag_gen_h_frac`."""
    return policy_count() * diag_gen_h_frac(t)


def diag_minor_frac(t):
    """First 특정소액암 diagnoses in month t, per policy counted: ``l_0(t) i_m(t)
    cover(t)``, :mod:`~.Cancer_KR_S`'s ``diag_minor`` on the shares.  0 before issue, where
    no rate is read.
    """
    if t < t_entry():
        return 0.0
    return pols_healthy_frac(t) * inc_rate_minor_mth(t) * cover(t)


def diag_minor(t):
    """n_m(t): first 특정소액암 diagnoses in month t, from the healthy state alone:
    ``policy_count()`` times :func:`diag_minor_frac`.

    A general-tier life's later 특정소액암 is a **[std]** omission; it understates.
    """
    return policy_count() * diag_minor_frac(t)


def diag_first_frac(t):
    """All first invasive diagnoses in month t, per policy counted: the whole exit from
    the never-diagnosed share, ``diag_gen_h_frac(t) + diag_minor_frac(t)``."""
    return diag_gen_h_frac(t) + diag_minor_frac(t)


def diag_first(t):
    """All first invasive diagnoses in month t: ``policy_count()`` times
    :func:`diag_first_frac`, the whole exit from :func:`pols_healthy`."""
    return policy_count() * diag_first_frac(t)


def diag_gen_m_frac(t):
    """일반암 diagnoses on lives already in the 특정소액암 state in month t, per policy
    counted: ``(l_n(t) + n_m(t)) i_g(t) cover(t)``, :mod:`~.Cancer_KR_S`'s ``diag_gen_m``
    on the shares.  0 before issue, where no rate is read.
    """
    if t < t_entry():
        return 0.0
    return (pols_minor_frac(t) + diag_minor_frac(t)) * inc_rate_gen_mth(t) * cover(t)


def diag_gen_m(t):
    """일반암 diagnoses arising on lives already in the 특정소액암 state in month t:
    ``policy_count()`` times :func:`diag_gen_m_frac`, the transition the ``(1 - i_g
    cover)`` factor of :func:`surv_minor` removes from that state."""
    return policy_count() * diag_gen_m_frac(t)


def diag_gen_frac(t):
    """All 일반암 / 고액암 diagnoses in month t, per policy counted, from both source states:
    the entry into the waived state's first bucket."""
    return diag_gen_h_frac(t) + diag_gen_m_frac(t)


def diag_gen(t):
    """n_g(t): all 일반암 / 고액암 diagnoses in month t: ``policy_count()`` times
    :func:`diag_gen_frac`.

    The event that pays 100% of the 보험가입금액, stops the premium and starts the six-bucket
    duration clock.
    """
    return policy_count() * diag_gen_frac(t)


def diag_high_frac(t):
    """고액암 diagnoses in month t, per policy counted: ``(l_0 + l_n + n_m) i_h cover``,
    :mod:`~.Cancer_KR_S`'s ``diag_high`` on the shares.  0 before issue, where no rate is
    read.
    """
    if t < t_entry():
        return 0.0
    return ((pols_healthy_frac(t) + pols_minor_frac(t) + diag_minor_frac(t))
            * inc_rate_high_mth(t) * cover(t))


def diag_high(t):
    """n_h(t): 고액암 diagnoses in month t, a **subset** of :func:`diag_gen`:
    ``policy_count()`` times :func:`diag_high_frac`, paid **in addition to** the general
    tier [S3]."""
    return policy_count() * diag_high_frac(t)


def diag_similar_frac(t):
    """유사암 diagnoses drawing the reduced benefit in month t, per policy counted:
    ``l(t) Z(t) i_z(t) cover_z(t)``, gated by the once-only ledger and the diagnosis
    module, :mod:`~.Cancer_KR_S`'s ``diag_similar`` on the shares.  0 before issue, where
    no rate is read.
    """
    if t < t_entry():
        return 0.0
    return (pols_if_frac(t) * similar_avail(t) * inc_rate_similar_mth(t)
            * cover_similar(t) * diag_module())


def diag_similar(t):
    """n_z(t): 유사암 diagnoses drawing the reduced benefit in month t: ``policy_count()``
    times :func:`diag_similar_frac`.

    Attaches to the **whole in-force**, because the tier is independent of the invasive
    ones; a single aggregate ledger **understates** a tier whose five members each pay once
    in their own right [S3] [S4] (**[std]**).
    """
    return policy_count() * diag_similar_frac(t)


def waived_grad_frac(t, k):
    """The waived-state cohort graduating out of duration bucket k at month t, per policy
    counted.

    :mod:`~.Cancer_KR_S`'s delay keyed to the diagnosis month: the lives diagnosed in month
    ``t - 13`` leave bucket 1 at ``t``, carried forward on bucket 1's ``surv_waived`` over
    the thirteen months from their entry, and each later bucket takes the previous bucket's
    graduates twelve months on, carried forward on its own.  Where the cohort entered the
    bucket on the books, month ``s = t - 13`` (``k = 1``) or ``s = t - 12`` from
    :func:`t_entry` on, :mod:`~.Cancer_KR_S`'s look-back, its products in its order.  On a
    point in force, a cohort that entered the bucket before the valuation date, or at the
    valuation instant, ``t <= 12``, is the companion's at ``lag = 12k + 1 - t``,
    :func:`pols_waived_init`, already carried to the instant, carried on from month 0: the
    cohort at ``lag`` graduates out of bucket ``ceil(lag / 12)`` at ``t = 12 ceil(lag / 12)
    + 1 - lag``.  At ``t = 0`` that is the cohort at lag ``12k + 1``, which graduated at
    the valuation instant and is in the next bucket's opening share, so 0
    (KRLIB-SEC-PLAN.md §6.5, *Decided* 2).  0 where the cohort predates issue, and outside
    the frame.
    """
    if not is_active(t):
        return 0.0
    if duration_mth_init() > 0 and t <= 12:
        if t < 1:
            return 0.0
        cohort = pols_waived_init(12 * k + 1 - t)
        s = 0
    elif k == 1:
        s = t - 13
        if s < t_entry():
            return 0.0
        cohort = diag_gen_frac(s)
    else:
        s = t - 12
        if s < t_entry():
            return 0.0
        cohort = waived_grad_frac(s, k - 1)
    if cohort == 0.0:
        return 0.0
    factor = 1.0
    for u in range(s, t):
        factor = factor * surv_waived(u, k)
    return cohort * factor


def waived_grad(t, k):
    """G_w(t,k): the waived-state cohort graduating out of duration bucket k at month t:
    ``policy_count()`` times :func:`waived_grad_frac`.

    The duration clock is a **delay keyed to the diagnosis month**, not a transfer rate, so
    a cohort keeps its selection: a rate-based transfer would smear it across every bucket
    at once.  0 at ``t = 0`` on a point in force, its graduation being in the opening state.
    """
    return policy_count() * waived_grad_frac(t, k)


def minor_grad_frac(t, k):
    """The 특정소액암 cohort graduating out of duration bucket k at month t, per policy
    counted.

    :func:`waived_grad_frac`'s twin on the still-paying state, carried forward on
    :func:`surv_minor`, which takes the cohort's progressions to a 일반암 out of it; on a
    point in force the cohorts diagnosed before the valuation date graduate from
    :func:`pols_minor_init`, each at its own month, and 0 at ``t = 0``.
    """
    if not is_active(t):
        return 0.0
    if duration_mth_init() > 0 and t <= 12:
        if t < 1:
            return 0.0
        cohort = pols_minor_init(12 * k + 1 - t)
        s = 0
    elif k == 1:
        s = t - 13
        if s < t_entry():
            return 0.0
        cohort = diag_minor_frac(s)
    else:
        s = t - 12
        if s < t_entry():
            return 0.0
        cohort = minor_grad_frac(s, k - 1)
    if cohort == 0.0:
        return 0.0
    factor = 1.0
    for u in range(s, t):
        factor = factor * surv_minor(u, k)
    return cohort * factor


def minor_grad(t, k):
    """G_n(t,k): the 특정소액암 cohort graduating out of duration bucket k at month t:
    ``policy_count()`` times :func:`minor_grad_frac`."""
    return policy_count() * minor_grad_frac(t, k)


def pols_waived_dur_frac(t, k):
    """The waived state's bucket k at the start of month t, per policy counted.

    At :func:`t_entry`, the opening state: for ``k`` 1 to 5 the companion's cohorts at lags
    ``12(k - 1) + 1`` to ``12k``, :func:`pols_waived_init`, and for the ultimate
    :func:`pols_waived_ult_init`; 0 on a point not yet in force.  Then
    :mod:`~.Cancer_KR_S`'s recursion on the shares, one cell a month, the exposure written
    out where :mod:`~.Cancer_KR_S` read it through ``pols_waived_exp``, a second cell a
    month: ``(D_w(t-1,k) + n_g(t-1) [k = 1]) s_w(t-1,k)``, plus the previous bucket's
    graduates and less its own, its products in its order.  0 before :func:`t_entry` and
    from the frame's end.
    """
    if t < t_entry() or duration_mth(t) >= end_mth():
        return 0.0
    if t == t_entry():
        if k >= 6:
            return pols_waived_ult_init()
        held = 0.0
        for lag in range(12 * k - 11, 12 * k + 1):
            held = held + pols_waived_init(lag)
        return held
    total = ((pols_waived_dur_frac(t - 1, k) + (diag_gen_frac(t - 1) if k == 1 else 0.0))
             * surv_waived(t - 1, k))
    if k >= 2:
        total = total + waived_grad_frac(t, k - 1)
    if k <= 5:
        total = total - waived_grad_frac(t, k)
    return total


def pols_waived_dur(t, k):
    """D_w(t,k): in force, premium waived, elapsed duration in select year k:
    ``policy_count()`` times :func:`pols_waived_dur_frac`.

    ``k = 1`` holds elapsed months 1 to 12, ``k = 5`` months 49 to 60 and ``k = 6``
    everything beyond.  The graduation terms telescope out of the sum, which is the identity
    :func:`check_cancer_roll_fwd` asserts.
    """
    return policy_count() * pols_waived_dur_frac(t, k)


def pols_minor_dur_frac(t, k):
    """The 특정소액암 state's bucket k at the start of month t, per policy counted.

    :func:`pols_waived_dur_frac`'s twin on :func:`surv_minor`, opening on
    :func:`pols_minor_init` and :func:`pols_minor_ult_init`, one cell a month.
    """
    if t < t_entry() or duration_mth(t) >= end_mth():
        return 0.0
    if t == t_entry():
        if k >= 6:
            return pols_minor_ult_init()
        held = 0.0
        for lag in range(12 * k - 11, 12 * k + 1):
            held = held + pols_minor_init(lag)
        return held
    total = ((pols_minor_dur_frac(t - 1, k) + (diag_minor_frac(t - 1) if k == 1 else 0.0))
             * surv_minor(t - 1, k))
    if k >= 2:
        total = total + minor_grad_frac(t, k - 1)
    if k <= 5:
        total = total - minor_grad_frac(t, k)
    return total


def pols_minor_dur(t, k):
    """D_n(t,k): in force, 특정소액암 only, elapsed duration in select year k:
    ``policy_count()`` times :func:`pols_minor_dur_frac`.  The state that still pays
    premium."""
    return policy_count() * pols_minor_dur_frac(t, k)


def pols_waived_exp(t, k):
    """The waived-state exposure in bucket k **during** month t, entrants included.

    ``D_w(t,k)`` plus, for ``k = 1``, the month's own :func:`diag_gen`: a life diagnosed in
    month t is exposed to the waived state's decrements for the rest of that month
    **[std]**.  A reader of the buckets, not a link in their chain.
    """
    return pols_waived_dur(t, k) + (diag_gen(t) if k == 1 else 0.0)


def pols_minor_exp(t, k):
    """The 특정소액암 exposure in bucket k during month t, entrants included."""
    return pols_minor_dur(t, k) + (diag_minor(t) if k == 1 else 0.0)


def pols_waived_frac(t):
    """The waived state at the start of month t, per policy counted, summed over the six
    buckets in :mod:`~.Cancer_KR_S`'s order.

    :mod:`~.Cancer_KR_S` sums the buckets with Python's ``sum``, which compensates from
    Python 3.12, and more than two buckets are non-zero in most months, where a sum left to
    right parts from ``sum``'s in its last bit (KRLIB-SEC-PLAN.md §6.5, *C*, *Sums*), so the
    sum is the loop ``sum`` runs on floats, written out: Neumaier's, each addition's
    rounding error carried and added back once at the end, unless it is not a finite
    number, :mod:`~.Cancer_KR_S`'s float in every month.
    """
    total = 0.0
    c = 0.0
    for k in range(1, 7):
        x = pols_waived_dur_frac(t, k)
        u = total + x
        if abs(total) >= abs(x):
            c = c + ((total - u) + x)
        else:
            c = c + ((x - u) + total)
        total = u
    if c != 0.0 and abs(c) <= 1.7976931348623157e308:
        total = total + c
    return total


def pols_waived(t):
    """l_w(t): in force with a 일반암 or 고액암, premium waived on the composite:
    ``policy_count()`` times :func:`pols_waived_frac`."""
    return policy_count() * pols_waived_frac(t)


def pols_minor_frac(t):
    """The 특정소액암 state at the start of month t, per policy counted, summed over the six
    buckets in :mod:`~.Cancer_KR_S`'s order, as :func:`pols_waived_frac` sums its own:
    ``sum``'s loop written out."""
    total = 0.0
    c = 0.0
    for k in range(1, 7):
        x = pols_minor_dur_frac(t, k)
        u = total + x
        if abs(total) >= abs(x):
            c = c + ((total - u) + x)
        else:
            c = c + ((x - u) + total)
        total = u
    if c != 0.0 and abs(c) <= 1.7976931348623157e308:
        total = total + c
    return total


def pols_minor(t):
    """l_n(t): in force with a 특정소액암 only, still paying: ``policy_count()`` times
    :func:`pols_minor_frac`."""
    return policy_count() * pols_minor_frac(t)


def pols_cancer(t):
    """l_c(t): the diagnosed in-force population, waived plus 특정소액암.

    The weight on all three event benefits, as in :mod:`~.Cancer_KR_S`.
    """
    return pols_waived(t) + pols_minor(t)


def pols_if_frac(t):
    """The total in force at the start of month t, per policy counted: healthy plus
    diagnosed, ``l_0 + (l_w + l_n)``, in :mod:`~.Cancer_KR_S`'s order.  The divisor of every
    value per policy in force, :func:`risk_prem_pp` and :func:`similar_used`, so that no
    count enters one."""
    return pols_healthy_frac(t) + (pols_waived_frac(t) + pols_minor_frac(t))


def pols_if(t):
    """The total in force at the **start** of month t: healthy plus diagnosed.

    ``pols_if_at(t, BEF_DECR)``, the count that weights row t, and the weight on the
    maintenance expense -- a waived policy is still serviced -- but **not** on the premium,
    which rides on :func:`pols_payer`.  0 before issue.
    """
    return pols_healthy(t) + pols_cancer(t)


def pols_if_at(t, timing):
    """The in-force count at a named point inside month t.

    ``BEF_NB``
        the count carried in from month t - 1, before month t's new business:
        :func:`pols_if` less the policies issued in month t as they enter it, the count
        issued less the validity adjustment, so 0 in a point's issue month and
        :func:`pols_if` in every other.

    ``BEF_DECR``
        the start-of-month count, :func:`pols_if`, and the weight on the ``result_cf()``
        row of the same ``t``.

    ``BEF_LAPSE``
        after mortality and before lapse, **summed over the three states**, each
        decremented on its own basis and the diagnosed ones bucket by bucket.

    ``AFT_DECR``
        after both decrements, the count carried into month t + 1, ``BEF_NB`` there, so
        that next month's new business is not counted in this month's survivors.

    The timings are decrement timings, and a diagnosis is not a decrement: it moves a life
    between states and leaves every timing untouched.  The last two are 0 outside the frame,
    before any rate is read.  Each is an int Reference, ``BEF_NB`` 0 to ``AFT_DECR`` 3,
    named as :mod:`~.Cancer_KR_S`'s strings (the Space docstring's *Codes*); any other
    timing raises, ``invalid timing``, the codes 4 to 10, inside the cache's width, among
    them.
    """
    if timing == BEF_NB:                                             # noqa: F821
        return pols_if(t) - pols_new_biz(t) * (1.0 - void_prob())
    if timing == BEF_DECR:                                           # noqa: F821
        return pols_if(t)
    if timing == BEF_LAPSE:                                          # noqa: F821
        if not is_active(t):
            return 0.0
        total = (pols_healthy(t) - diag_first(t)) * (1.0 - mort_rate_mth(t))
        for k in range(1, 7):
            total = total + pols_waived_exp(t, k) * (
                1.0 - mort_rate_waived_mth(t, k))
            total = total + pols_minor_exp(t, k) * (
                1.0 - inc_rate_gen_mth(t) * cover(t)) * (
                1.0 - mort_rate_minor_mth(t, k))
        return total
    if timing == AFT_DECR:                                           # noqa: F821
        if not is_active(t):
            return 0.0
        return pols_if_at(t + 1, BEF_NB)                             # noqa: F821
    raise ValueError("invalid timing")


def pols_death(t):
    """d(t): deaths at the end of month t, from all three states.

    There is **no death benefit** -- the composite pays the 계약자적립액 and terminates
    [REG-R17] [REG-R25 제22조] -- so mortality carries only ``claims(t, DEATH)``.  Lives
    diagnosed in month t are already in their new state for this purpose.  0 outside cover,
    the 100세 계약해당일 included, before any rate is read.
    """
    if not is_active(t) or duration_mth(t) >= end_mth() - 1:
        return 0.0
    total = (pols_healthy(t) - diag_first(t)) * mort_rate_mth(t)
    trans = 1.0 - inc_rate_gen_mth(t) * cover(t)
    for k in range(1, 7):
        total = total + pols_waived_exp(t, k) * mort_rate_waived_mth(t, k)
        total = total + pols_minor_exp(t, k) * trans * mort_rate_minor_mth(t, k)
    return total


def pols_lapse(t):
    """lap(t): lapses at the end of month t, taken from the survivors of mortality.

    Zero out of the waived state in the base run, because a waived life has no premium to
    miss.  What a lapse pays is :func:`cv_pp`.  0 outside cover, before any rate is read.
    """
    if not is_active(t) or duration_mth(t) >= end_mth() - 1:
        return 0.0
    total = ((pols_healthy(t) - diag_first(t)) * (1.0 - mort_rate_mth(t))
             * lapse_rate_mth(t))
    trans = 1.0 - inc_rate_gen_mth(t) * cover(t)
    for k in range(1, 7):
        total = total + (pols_waived_exp(t, k)
                         * (1.0 - mort_rate_waived_mth(t, k))
                         * lapse_rate_canc_mth(t))
        total = total + (pols_minor_exp(t, k) * trans
                         * (1.0 - mort_rate_minor_mth(t, k))
                         * lapse_rate_mth(t))
    return total


def pols_maturity(t):
    """The exposure whose cover ends at the 100세 계약해당일; zero everywhere else.

    It falls on the frame's last row, policy month ``end_mth() - 1``.  Nothing is paid --
    there is no 만기환급금 on the 순수보장형 form [S8] -- so ``claims(t, MATURITY)`` is
    identically zero.
    """
    return pols_if(t) if duration_mth(t) == end_mth() - 1 else 0.0


# ===== Cells: the once-only ledgers =====


def similar_avail(t):
    """Z(t): the probability the once-only 유사암 benefit is still unused.

    ``Z(t+1) = Z(t) (1 - i_z(t) cover_z(t) diag_module)``, from :func:`similar_avail_init`
    at :func:`t_entry`, 1 on a point issued at or after the valuation date.  A ledger of its
    own rather than a flag on the diagnosis benefit, because the tier has its own cap, its
    own start date and no effect on the premium waiver or on mortality.  0 before
    :func:`t_entry`.
    """
    if t < t_entry():
        return 0.0
    if t == t_entry():
        return similar_avail_init()
    return similar_avail(t - 1) * (
        1.0 - inc_rate_similar_mth(t - 1) * cover_similar(t - 1) * diag_module())


def similar_used(t):
    """The once-only 유사암 tier consumed per in-force policy before month t.

    Accumulated straight off the claim line, ``diag_similar / pols_if`` a month, here on
    the shares, :func:`diag_similar_frac` over :func:`pols_if_frac`, so that no count enters
    it, with no reference to the :func:`similar_avail` recursion.  At :func:`t_entry` it
    opens at ``1 - similar_avail_init()``, the tier consumed before the valuation date, so
    that :func:`check_similar_ledger` reads the identity from the valuation date on.  0
    before :func:`t_entry`.
    """
    if t < t_entry():
        return 0.0
    if t == t_entry():
        return 1.0 - similar_avail_init()
    lives = pols_if_frac(t - 1)
    used = diag_similar_frac(t - 1) / lives if lives > 0.0 else 0.0
    return similar_used(t - 1) + used


def treat_avail(k):
    """A(k): the probability a diagnosed life's 치료급여금 is still unused, in bucket k.

    ``A(k) = exp(-H(m_k))``, ``H`` the cumulative first-treatment hazard of
    *care_table.csv* and ``m_k`` the bucket's midpoint in months, a function of elapsed
    duration alone, as in :mod:`~.Cancer_KR_S`, formed in ``Data``, ``Data.treat_avail``,
    with ``math``, which no compiled projection cell may call, the same float.
    ``Data.care_rows`` checks the table first, refusing a non-zero ultimate hazard, which
    would let the 「최초 1회한」 benefit [S1] [S4] [S5] pass its cap on a long frame.  The
    buckets are 1 to 6, which every reader asks: any other raises, ``invalid bucket``,
    before the vector, NaN at 0, is read.  The vector's one reader.
    """
    if k < 1 or k > 6:
        raise ValueError("invalid bucket")
    return float(data.treat_avail()[k])                              # noqa: F821


def hosp_adm_yr(k):
    """Cancer admissions a year per diagnosed life in bucket k, *care_table.csv*'s
    ``hosp_adm_yr`` at the select year ``k``, 1 to 6, the sixth the ultimate **[std]**
    [R5].

    ``Data.hosp_adm_yr``, the column by the year, which ``Data.care_rows`` checks first,
    each value a finite number, zero or more, where :mod:`~.Cancer_KR_S` read the table by
    ``.loc`` in every call; any other bucket raises, ``invalid bucket``, before the vector,
    NaN at 0, is read.  The vector's one reader, as each of the care table's four other
    columns has its own.
    """
    if k < 1 or k > 6:
        raise ValueError("invalid bucket")
    return float(data.hosp_adm_yr()[k])                              # noqa: F821


def hosp_days_adm(k):
    """Mean days per cancer admission in bucket k, *care_table.csv*'s ``hosp_days_adm``,
    read as :func:`hosp_adm_yr` reads its column."""
    if k < 1 or k > 6:
        raise ValueError("invalid bucket")
    return float(data.hosp_days_adm()[k])                            # noqa: F821


def surg_open_yr(k):
    """관혈 operations a year per diagnosed life in bucket k, *care_table.csv*'s
    ``surg_open_yr``, read as :func:`hosp_adm_yr` reads its column."""
    if k < 1 or k > 6:
        raise ValueError("invalid bucket")
    return float(data.surg_open_yr()[k])                             # noqa: F821


def surg_closed_yr(k):
    """비관혈 operations a year per diagnosed life in bucket k, *care_table.csv*'s
    ``surg_closed_yr``, read as :func:`hosp_adm_yr` reads its column."""
    if k < 1 or k > 6:
        raise ValueError("invalid bucket")
    return float(data.surg_closed_yr()[k])                           # noqa: F821


def treat_hazard_yr(k):
    """The annual hazard of the first qualifying 항암약물.방사선 treatment in bucket k,
    *care_table.csv*'s ``treat_hazard_yr``, 0 in the ultimate, read as :func:`hosp_adm_yr`
    reads its column."""
    if k < 1 or k > 6:
        raise ValueError("invalid bucket")
    return float(data.treat_hazard_yr()[k])                          # noqa: F821


def treat_cum_pp(t):
    """The cumulative 치료급여금 payment probability of a life diagnosed ``t`` months before.

    A pure function of the months since a diagnosis at month 0, a cohort's own clock, which
    no valuation date moves, independent of the block, accumulated month by month off
    exactly the rate and availability :func:`claims` uses: what makes the once-only cap
    checkable, :func:`check_treat_ledger` asserting it never passes 1.  Its ``t`` is that
    clock's, the one cell of ``t`` that does not count months from the valuation date
    (KRLIB-SEC-PLAN.md §6.5, *Decided* 3).
    """
    if t <= 0:
        return 0.0
    k = min(6, (t - 1) // 12 + 1)
    rate = treat_hazard_yr(k) / 12.0
    return treat_cum_pp(t - 1) + rate * treat_avail(k)


# ===== Cells: benefit amounts =====


def benefit_ratio(tier):
    """r_j: tier ``tier``'s benefit as a fraction of the 보험가입금액.

    200 / 100 / 60 / 20 per cent for 고액암 / 일반암 / 특정소액암 / 유사암, the 고액암 figure
    carried as a **100% top-up**, read off the one retrieved contract stating every tier as
    an amount at 보험가입금액 1,000만원 [S3 별표 1], through ``Data.tier_benefit_ratio``, by
    the tier's code, which ``Data.tier_ladder`` checks first.  The 유사암 ratio is taken from
    the model point, the one ratio the market moved [S3] [S4] [S6] [S7] [S8].  A tier is an
    int code, ``HIGH`` 0 to ``SIMILAR`` 3; a code past them raises, ``invalid tier``, before
    the vector is read.
    """
    if tier < HIGH or tier > SIMILAR:                                # noqa: F821
        raise ValueError("invalid tier")
    if tier == SIMILAR:                                              # noqa: F821
        return similar_ratio()
    return float(data.tier_benefit_ratio()[tier])                    # noqa: F821


def hosp_daily():
    """The 암 직접치료 입원급여금 daily amount, 50,000 won at the 3,000만원 reference **[std]**.

    Paid from day 1 of a stay whose direct purpose is cancer treatment, to 180 days per
    stay [S1] [S4] [R3], scaled linearly with the 보험가입금액 off ``sa_ref``, which
    :func:`proj_len` holds above 0.
    """
    return hosp_daily_base * sum_assured() / sa_ref                  # noqa: F821


def hosp_day_cap():
    """The 180-day per-stay cap on the inpatient benefit [R3].

    ``hosp_day_cap_days``, a float, 180.0, which :func:`proj_len` holds to a whole number
    of days at or above the care table's longest mean stay, where :mod:`~.Cancer_KR_S`'s
    :func:`check_hosp_cap` would fail: so the cap does **not bind** on any accepted input,
    as on the deterministic mean stay this model carries.
    """
    return float(hosp_day_cap_days)                                  # noqa: F821


def surg_open_amt():
    """The 관혈 (open) 암 수술급여금, 5,000,000 won at the 3,000만원 reference **[std]**; the
    5 : 1 관혈 / 비관혈 split is read off a module schedule [S4]."""
    return surg_open_base * sum_assured() / sa_ref                   # noqa: F821


def surg_closed_amt():
    """The 비관혈 암 수술급여금, 1,000,000 won at the 3,000만원 reference **[std]** [S4]."""
    return surg_closed_base * sum_assured() / sa_ref                 # noqa: F821


def treat_benefit():
    """The 항암약물.방사선 치료급여금, 10,000,000 won at the 3,000만원 reference **[std]**,
    「최초 1회한」 in every retrieved contract [S1] [S4] [S5]."""
    return treat_base * sum_assured() / sa_ref                       # noqa: F821


# ===== Cells: cash flows =====


def premium_factor(t):
    """The repricing factor on the 10년 갱신형 chassis flag **[std]**; 1 in the base run.

    :func:`premium_factor_init`, the repricing the renewals before the valuation date have
    given, times ``(1 + renew_reprice_rate)`` for each renewal since: each policy month
    ``duration_mth`` a multiple of ``renewal_months``, 120, from the valuation instant on,
    so a renewal at the valuation instant is month 0's, made at today's rate.  On a point
    issued at or after the valuation date the factor is :mod:`~.Cancer_KR_S`'s,
    ``(1 + rate) ** (duration_mth(t) // renewal_months)``, on the policy clock.  Unlike
    :mod:`~.Cancer_KR_S`, which returns 1 whenever the rate is 0, it reads the history the
    point carries at any rate, so that a rate of 0 today keeps the renewals already made.
    1 on the 비갱신형 chassis and outside the frame.

    Written in uslib's M22 form: where the power is infinite from a finite base, as a
    repricing rate past about 1e38 a 갱신 makes it in the eighth, which Python's float power
    refuses with ``OverflowError`` and C's ``pow`` gives as an infinity, the cell calls
    Python's own power, so that the compiled model raises as modelx does; the frame holds
    the rate finite and above -1, so the base is never infinite, NaN or 0 or below.
    """
    if not is_active(t) or not is_gaengsin():
        return 1.0
    base = 1.0 + renew_reprice_rate                                  # noqa: F821
    n = (duration_mth(t) // renewal_months                           # noqa: F821
         - max(duration_mth_init() - 1, 0) // renewal_months)        # noqa: F821
    factor = base ** n
    if factor - factor != 0.0 and base - base == 0.0:
        raise float.__pow__(base, n)
    return premium_factor_init() * factor


def prem_payable(t):
    """Whether a premium falls due in month t: 1 during the 납입기간, else 0.

    ``duration_mth(t) < pay_months()``, on the policy clock: payable **monthly in advance
    from the 보험계약일, through the 90-day 면책기간** [S1] [S2] [S3], ceasing at 납입완료.  0
    outside the frame.
    """
    if not is_active(t):
        return 0.0
    return 1.0 if duration_mth(t) < pay_months() else 0.0


def pols_payer(t):
    """The in-force policies actually paying premium at the start of month t.

    ``pols_healthy + pols_minor`` on the composite: the waiver fires on the first 일반암 or
    고액암 and 특정소액암 is excluded from it by name [S3 제14조제1항].  ``pols_if`` on the
    ``waiver_trigger = "none"`` design.
    """
    if is_diag_waiver():
        return pols_healthy(t) + pols_minor(t)
    return pols_if(t)


def premiums(t):
    """Premium income at the start of month t, an inflow.

    ``P x premium_factor x pols_payer(t)`` while a premium is due, level for the whole
    납입기간 on the 비갱신형 chassis [S1] [S3] [S8] [REG-R12].
    """
    return (premium_mth_pp() * premium_factor(t) * pols_payer(t)
            * prem_payable(t) * in_force(t))


def claims_frac(t, kind):
    """The benefit outgo of month t of a kind the account's 위험보험료 reads, per policy
    counted.

    :mod:`~.Cancer_KR_S`'s formula of each kind on the shares:

    ``DIAG_GEN``, ``DIAG_HIGH``, ``DIAG_MINOR``, ``DIAG_SIMILAR``
        the four diagnosis benefits, ``g(t) x r_j x S`` times the tier's diagnoses, the
        first three times the diagnosis module, 0 inside the 면책기간.

    ``HOSP``, ``SURGERY``, ``TREAT``
        the three event modules, summed over the six duration buckets of both diagnosed
        states, so that each benefit is weighted by how long the diagnosed have been
        diagnosed; 0 where the module is off.  The inpatient days are capped at
        :func:`hosp_day_cap`, which binds on no accepted input.  The care table's rates are
        read by the select year, :func:`hosp_adm_yr` to :func:`treat_hazard_yr`.

    :func:`claims` is ``policy_count()`` times it, and :func:`risk_prem_pp` sums it over the
    seven kinds and divides by :func:`pols_if_frac`, so that no count enters the account.
    Each kind is an int Reference, ``DIAG_GEN`` 0 to ``TREAT`` 6 (the Space docstring's
    *Codes*); any other raises, ``invalid kind``, ``DEATH`` to ``ALL``, inside the cache's
    width, among them.
    """
    if kind == DIAG_GEN:                                             # noqa: F821
        return (benefit_ratio(GENERAL) * sum_assured() * reduction_factor(t)  # noqa: F821
                * diag_gen_frac(t) * diag_module())
    if kind == DIAG_HIGH:                                            # noqa: F821
        return (benefit_ratio(HIGH) * sum_assured() * reduction_factor(t)  # noqa: F821
                * diag_high_frac(t) * diag_module())
    if kind == DIAG_MINOR:                                           # noqa: F821
        return (benefit_ratio(MINOR) * sum_assured() * reduction_factor(t)  # noqa: F821
                * diag_minor_frac(t) * diag_module())
    if kind == DIAG_SIMILAR:                                         # noqa: F821
        return (benefit_ratio(SIMILAR) * sum_assured() * reduction_factor(t)  # noqa: F821
                * diag_similar_frac(t))
    if kind == HOSP:                                                 # noqa: F821
        if not hosp_module():
            return 0.0
        total = 0.0
        for k in range(1, 7):
            days = min(hosp_days_adm(k), hosp_day_cap())
            total = total + (hosp_adm_yr(k) / 12.0 * days
                             * (pols_waived_dur_frac(t, k) + pols_minor_dur_frac(t, k)))
        return hosp_daily() * total * in_force(t)
    if kind == SURGERY:                                              # noqa: F821
        if not surg_module():
            return 0.0
        total = 0.0
        for k in range(1, 7):
            total = total + (
                surg_open_amt() * surg_open_yr(k) / 12.0
                + surg_closed_amt() * surg_closed_yr(k) / 12.0
            ) * (pols_waived_dur_frac(t, k) + pols_minor_dur_frac(t, k))
        return total * in_force(t)
    if kind == TREAT:                                                # noqa: F821
        if not treat_module():
            return 0.0
        total = 0.0
        for k in range(1, 7):
            total = total + (treat_hazard_yr(k) / 12.0
                             * treat_avail(k)
                             * (pols_waived_dur_frac(t, k) + pols_minor_dur_frac(t, k)))
        return treat_benefit() * total * in_force(t)
    raise ValueError("invalid kind")


def claims(t, kind):
    """Benefit outgo in month t, by kind, and the ten kinds' total.

    ``DIAG_GEN``, ``DIAG_HIGH``, ``DIAG_MINOR``, ``DIAG_SIMILAR``
        the 암진단자금, the 고액암 top-up, the 특정 소액암 진단자금 and the 소액질병
        진단자금, each 최초 1회한 [S3].

    ``HOSP``, ``SURGERY``, ``TREAT``
        the 암 직접치료 입원급여금, the 암 수술급여금 and the 항암약물.방사선 치료급여금,
        weighted by the six duration buckets.

    Each of the seven is ``policy_count()`` times :func:`claims_frac`.

    ``DEATH``
        the **계약자적립액 at the date of death**, ``av_pp(t) x pols_death(t)``: not a death
        benefit -- the composite has none -- but the payment 감독규정 제7-63조제1항제1호
        requires of a 제3보험 product [REG-R17] [REG-R25 제22조] [REG-R50 제736조].

    ``LAPSE``
        the 해약환급금, ``cv_pp(t) x pols_lapse(t)``, identically zero for the whole
        납입기간 on the 미지급형 base [S3 제41조제2항].

    ``MATURITY``
        zero, always: nothing is paid at the 100세 계약해당일 [S8].

    ``ALL`` is the ten kinds' total, :mod:`~.Cancer_KR_S`'s ``claims(t)``, whose
    ``kind=None`` sums the ten in its order with Python's ``sum``, which compiles to no C.
    Up to nine are non-zero in a month, and a total added left to right parts from
    ``sum``'s in its last bit in 2,506 of the 7,030 months of S's points
    (KRLIB-SEC-PLAN.md §6.5, *C*, *Sums*), so the total is the loop ``sum`` runs on floats,
    written out over the ten kinds in :mod:`~.Cancer_KR_S`'s order, ``DIAG_GEN`` to
    ``MATURITY``, Neumaier's, each addition's rounding error carried and added back once at
    the end, unless it is not a finite number: :mod:`~.Cancer_KR_S`'s float in every month.

    These are int References, ``DIAG_GEN`` 0 to ``MATURITY`` 9 and ``ALL`` 10, named as
    :mod:`~.Cancer_KR_S`'s strings (the Space docstring's *Codes*); a code past them raises
    where :func:`claims_frac` refuses it, ``invalid kind``.
    """
    if kind == ALL:                                                  # noqa: F821
        total = 0.0
        c = 0.0
        for k in range(DIAG_GEN, MATURITY + 1):                      # noqa: F821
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
        return av_pp(t) * pols_death(t)
    if kind == LAPSE:                                                # noqa: F821
        return cv_pp(t) * pols_lapse(t)
    if kind == MATURITY:                                             # noqa: F821
        return 0.0
    return policy_count() * claims_frac(t, kind)


def pols_diag_dur(t, k):
    """The diagnosed population in duration bucket k, both states: the weight on the
    claim handling of the event benefits."""
    return pols_waived_dur(t, k) + pols_minor_dur(t, k)


def inflation_factor(t):
    """The expense inflation factor in month t, ``(1 + pi)^(t // 12)`` **[std]**.

    On the **valuation** clock: ``t`` counts months from the valuation date, so the
    maintenance charge it inflates is in valuation-date won, whatever the policy's age, and
    every point of a block inflates alike, stepping on each anniversary of the valuation
    date (D7).  :mod:`~.Cancer_KR_S`'s text, which inflated from issue on its own clock; on
    a point issued at ``t = 0`` the two are the same.  ``inflation_rate = 0.02``.

    Written in uslib's M22 form: where the power is infinite from a finite base, which
    Python's float power refuses with ``OverflowError`` and C's ``pow`` gives as an
    infinity, the cell calls Python's own power, so that the compiled model raises as
    :mod:`~.Cancer_KR_S` does; from a base that is not finite, an inflation of NaN or
    infinity, which the frame holds and :func:`check_net_cf` fails, it returns the NaN or
    the infinity Python's power gives, in both engines.
    """
    base = 1.0 + inflation_rate                                      # noqa: F821
    n = t // 12
    factor = base ** n
    if factor - factor != 0.0 and base - base == 0.0:
        raise float.__pow__(base, n)
    return factor


def maint_expenses(t):
    """e_m(t): the 계약관리비용 at the start of month t **[std]**.

    2,500 won per policy per month inflating at 2% a year on the valuation clock, on
    :func:`pols_if` -- a waived policy is still serviced.
    """
    return expense_maint * inflation_factor(t) * pols_if(t) * in_force(t)  # noqa: F821


def expenses(t):
    """Acquisition and maintenance expense in month t **[std]**; **not** claim handling.

    300,000 won of 계약체결비용 per policy issued, ``expense_acq * pols_new_biz(t)``: in the
    issue month, never for a point already in force at the valuation date, and not
    inflated, as in ``basiclife.BasicTerm_SE``; :mod:`~.Cancer_KR_S` charges it at
    ``t = 0``, which on a point issued then is the count issued, unscaled by the validity
    adjustment.  Then the inflating maintenance expense.
    """
    acq = expense_acq * pols_new_biz(t)                              # noqa: F821
    return maint_expenses(t) + acq


def claim_expenses(t):
    """The claim handling expense at the end of month t **[std]**.

    150,000 won per diagnosis of any tier and 30,000 won per cancer admission, kept out of
    :func:`expenses` and published as its own column, the library-wide split.
    """
    adm = 0.0
    for k in range(1, 7):
        adm = adm + hosp_adm_yr(k) / 12.0 * pols_diag_dur(t, k)
    diags = diag_gen(t) + diag_minor(t) + diag_similar(t)
    return (expense_claim_diag * diags                               # noqa: F821
            + expense_claim_hosp * adm) * in_force(t)                # noqa: F821


def commissions(t):
    """Commission outgo in month t **[std]**.

    0.6 times the annualized premium per policy issued, in the issue month -- 324,000 won
    on the anchor cell -- with no clawback, never for a point already in force at the
    valuation date; then 3% of premium income from ``comm_renewal_start``, policy month
    12, on the policy clock [REG-R22 제4-32조제5항.제8항] [REG-R29].
    """
    init = comm_init_rate * 12.0 * premium_mth_pp() * pols_new_biz(t)  # noqa: F821
    renew = (comm_renewal_rate * premiums(t)                         # noqa: F821
             if duration_mth(t) >= comm_renewal_start else 0.0)      # noqa: F821
    return init + renew


def net_cf(t):
    """The net cash flow of month t, **income positive**.

    Premiums less every benefit line, less :func:`expenses` (acquisition and maintenance),
    less :func:`claim_expenses` deducted explicitly, less commission: premiums are weighted
    by :func:`pols_payer` and the care benefits by the diagnosed buckets, disjoint on the
    composite.
    """
    return (premiums(t) - claims(t, ALL) - expenses(t) - claim_expenses(t)  # noqa: F821
            - commissions(t))


# ===== Cells: the 계약자적립액 and the 해약환급금 =====


def prem_alloc_pp(t):
    """The premium allocated to the 계약자적립액 in month t, per policy **[std]**.

    The **순보험료**: gross premium less a level 부가보험료 loading for the whole 납입기간,
    ``prem_load_acq + prem_load_maint``, which :func:`proj_len` holds from 0 to 1, so that
    the allocation is never negative [REG-R20].
    """
    load = prem_load_acq + prem_load_maint                           # noqa: F821
    return (premium_mth_pp() * premium_factor(t) * (1.0 - load)
            * prem_payable(t) * in_force(t))


def risk_prem_pp(t):
    """The month's benefit outgo per policy in force, the 위험보험료 of the account.

    Every benefit line **except** the two that are the account itself -- ``DEATH`` and
    ``LAPSE`` -- over the policies in force, on the shares: :func:`claims_frac` summed
    over the seven kinds, divided by :func:`pols_if_frac`, so that the account a policy
    carries is the same at any count.  0 where no policy is in force.  :mod:`~.Cancer_KR_S`
    sums the seven with Python's ``sum``, which compensates from Python 3.12, and a sum
    left to right parts from it in its last bit in 2,442 of the 7,030 months of S's points
    (KRLIB-SEC-PLAN.md §6.5, *C*, *Sums*), so the sum is the loop ``sum`` runs on floats,
    written out, in :mod:`~.Cancer_KR_S`'s order, ``DIAG_GEN`` to ``TREAT``, as
    :func:`claims` writes its total.
    """
    lives = pols_if_frac(t)
    if lives <= 0.0:
        return 0.0
    total = 0.0
    c = 0.0
    for k in range(DIAG_GEN, TREAT + 1):                             # noqa: F821
        x = claims_frac(t, k)
        u = total + x
        if abs(total) >= abs(x):
            c = c + ((total - u) + x)
        else:
            c = c + ((x - u) + total)
        total = u
    if c != 0.0 and abs(c) <= 1.7976931348623157e308:
        total = total + c
    return total / lives


def av_pp(t):
    """V(t): the 계약자적립액 per policy at the start of month t.

    A retrospective recursion -- allocated premium less risk premium, accumulated at the
    **예정이율** -- floored at zero **[std]**, from :func:`av_pp_init` at :func:`t_entry`,
    the account the point carries, 0 on a point issued at or after the valuation date,
    one cell a month [REG-R18] [REG-R19].  The floor is written value first,
    ``max(V, 0.0)``, so that a NaN account stays NaN and fails a check, where
    :mod:`~.Cancer_KR_S`'s ``max(0.0, V)`` read it as 0; on every number the two agree bit
    for bit.  This is the quantity paid on death [REG-R17] [REG-R25 제22조].  0 before
    :func:`t_entry`.
    """
    if t < t_entry():
        return 0.0
    if t == t_entry():
        return av_pp_init()
    return max((av_pp(t - 1) + prem_alloc_pp(t - 1) - risk_prem_pp(t - 1))
               * (1.0 + prem_int_rate) ** (1.0 / 12.0), 0.0)         # noqa: F821


def prem_int_rate_used():
    """The 예정이율 credited to the 계약자적립액, 2.50% a year, 금리확정형 **[std]**.

    The **평균공시이율** for 2026 [REG-R48]; the observed bracket is wide, 「연복리 1.5%」 at one
    carrier [S8] and the 공시이율 with a 최저보증이율 of 「연단위 복리 0.5%」 at another [S1].
    :func:`proj_len` holds it to a finite number above -1.
    """
    return prem_int_rate                                             # noqa: F821


def surr_chg_months():
    """The 해약공제기간 in months: the 납입기간 or 7 years, whichever is shorter.

    감독규정 제7-66조제1항제2호 caps it at the shorter of the 납입기간, the 신계약비 부가기간
    and **seven years** [REG-R19].  84 months on the anchor cell.  ``surr_chg_period_y`` is
    a float, 7.0, which :func:`proj_len` holds to a whole number of years, 1 or more.
    """
    return 12 * min(max(pay_months() // 12, 1), surr_chg_period_y)   # noqa: F821


def surr_chg_cap_pp():
    """alpha_cap: the **표준해약공제액**, the statutory ceiling on the surrender charge.

    ``연납순보험료 x 5% x 해약공제계수 + 보험가입금액 x 10/1000`` [REG-R20], the 보험가입금액 the
    **[std]** 60% ``notional_sa_ratio`` stands in for [REG-R21] [REG-R9], capped at **13
    months' premium** [REG-R29], which binds at the anchor cell, giving 585,000 won.
    ``surr_chg_cap_months``, the cap's bound, written second, is held to a finite number by
    :func:`proj_len`.
    """
    ann_net = 12.0 * premium_mth_pp() * (1.0 - prem_load_acq         # noqa: F821
                                         - prem_load_maint)          # noqa: F821
    formula = (ann_net * 0.05 * surr_chg_coef                        # noqa: F821
               + sum_assured() * notional_sa_ratio * 0.01)           # noqa: F821
    return min(formula, surr_chg_cap_months * premium_mth_pp())      # noqa: F821


def surr_chg_pp(t):
    """alpha(t): the 해약공제액 actually deducted in month t, running off straight-line.

    Full at issue and nil at the end of the 해약공제기간 **[std]** [REG-R20], on the policy
    clock, ``max(1 - duration_mth(t) / n, 0.0)``, the floor written value first, as the
    account's is.  0 outside the frame.
    """
    if not is_active(t):
        return 0.0
    n = surr_chg_months()
    return surr_chg_cap_pp() * max(1.0 - duration_mth(t) / n, 0.0)


def cv_std_pp(t):
    """CV_std(t): the **표준형** 해약환급금, ``max(av_pp - surr_chg_pp, 0)``.

    감독규정 제7-66조제1항제1호 [REG-R19]; on this product a comparator that **cannot be
    bought** [S3 제41조].
    """
    return max(av_pp(t) - surr_chg_pp(t), 0.0)


def cv_pp(t):
    """CV(t): the 해약환급금 actually payable in month t, per policy.

    On the **미지급형** base: nil during the 납입기간 and 50% of the 표준형 value afterwards,
    and nothing at all on a 전기납 contract [S3 제41조제2항] -- a **cliff at a known date**,
    the end of the 납입기간 on the policy clock.  On the 표준형 switch it is
    :func:`cv_std_pp` itself.
    """
    if is_pyojun():
        return cv_std_pp(t)
    if pay_term() == 0:
        return 0.0
    if duration_mth(t) < pay_months():
        return cv_floor_ratio * cv_std_pp(t)                         # noqa: F821
    return cv_post_pay_ratio * cv_std_pp(t)                          # noqa: F821


# ===== Cells: roll-forward and ledger checks =====


def check_pols_roll_fwd_resid(t):
    """The in-force roll-forward residual in month t; zero everywhere.

    ``pols_if(t) - BEF_NB(t + 1) - deaths - lapses - maturities``: the count carried into
    month t + 1 before its new business, so that a point issued then does not count its
    issue as this month's survivors.  A diagnosis cancels out of this identity because it
    moves a life between states rather than out of the book.
    """
    return (pols_if(t) - pols_if_at(t + 1, BEF_NB) - pols_death(t)    # noqa: F821
            - pols_lapse(t) - pols_maturity(t))


def check_pols_roll_fwd():
    """True when the in-force roll-forward closes in every projected month.

    Its tolerance is ``roll_fwd_tol`` times ``max(policy_count(), 1)``, every count its
    residual carries being ``policy_count()`` times a share, so that it closes at any count.
    """
    proj_len()
    tol = roll_fwd_tol * max(policy_count(), 1.0)                    # noqa: F821
    return all(abs(check_pols_roll_fwd_resid(t)) <= tol
               for t in range(proj_len()))


def check_cancer_roll_fwd_resid(t):
    """The diagnosed-state roll-forward residual in month t; zero everywhere.

    ``pols_cancer(t+1)`` against the exposures of month ``t`` carried forward on each
    bucket's own survival factor: every bucket carries a graduation term of opposite sign
    to its neighbour's, so their sum must telescope to this one line, the companion's
    cohorts graduating among them.  0 before issue, where nothing is in force and no rate
    is read.
    """
    if t < t_entry():
        return 0.0
    built = 0.0
    for k in range(1, 7):
        built = built + pols_waived_exp(t, k) * surv_waived(t, k)
        built = built + pols_minor_exp(t, k) * surv_minor(t, k)
    return pols_cancer(t + 1) - built


def check_cancer_roll_fwd():
    """True when the diagnosed-state roll-forward closes in every projected month but the
    last; its tolerance scaled by ``max(policy_count(), 1)``."""
    proj_len()
    tol = roll_fwd_tol * max(policy_count(), 1.0)                    # noqa: F821
    return all(abs(check_cancer_roll_fwd_resid(t)) <= tol
               for t in range(proj_len() - 1))


def check_canc_dur_ledger_resid(t):
    """The first duration bucket's residual in month t; zero everywhere.

    Both diagnosed states' bucket 1 rebuilt **independently of their recursions**,
    straight off the entry history: the diagnoses of the previous twelve months, each
    carried forward on that bucket's own survival factors.  The months before the valuation
    date are the companion's: on a point in force, the cohorts diagnosed ``lag`` months
    before it, 1 to ``12 - t``, still in bucket 1, :func:`pols_waived_init` and
    :func:`pols_minor_init`, each already carried to the valuation instant, times the
    count and the survival since.  So a delay released a month early or late, or a cohort
    carried forward on the wrong bucket's hazard, fails here while every aggregate still
    adds up.
    """
    resid = 0.0
    built = 0.0
    factor = 1.0
    for s in range(t - 1, max(t - 13, t_entry() - 1), -1):
        factor = factor * surv_waived(s, 1)
        built = built + diag_gen(s) * factor
    if duration_mth_init() > 0:
        for lag in range(1, 13 - t):
            built = built + policy_count() * pols_waived_init(lag) * factor
    resid = resid + pols_waived_dur(t, 1) - built
    built = 0.0
    factor = 1.0
    for s in range(t - 1, max(t - 13, t_entry() - 1), -1):
        factor = factor * surv_minor(s, 1)
        built = built + diag_minor(s) * factor
    if duration_mth_init() > 0:
        for lag in range(1, 13 - t):
            built = built + policy_count() * pols_minor_init(lag) * factor
    resid = resid + pols_minor_dur(t, 1) - built
    return resid


def check_canc_dur_ledger():
    """True when both first duration buckets rebuild exactly in every projected month; its
    tolerance scaled by ``max(policy_count(), 1)``."""
    proj_len()
    tol = roll_fwd_tol * max(policy_count(), 1.0)                    # noqa: F821
    return all(abs(check_canc_dur_ledger_resid(t)) <= tol
               for t in range(proj_len()))


def check_similar_ledger_resid(t):
    """The once-only 유사암 ledger residual in month t; zero everywhere.

    ``similar_avail(t) + similar_used(t) - 1``: what was paid and what remains still sum to
    one, per policy, from the valuation date on.
    """
    return similar_avail(t) + similar_used(t) - 1.0


def check_similar_ledger():
    """True when the once-only 유사암 ledger closes in every month it is observable in.

    The identity is read off the claim line, so it says nothing in months where no policy
    is in force; those months are excluded, as :mod:`~.Cancer_KR_S` excludes them.
    """
    proj_len()
    return all(abs(check_similar_ledger_resid(t)) <= roll_fwd_tol    # noqa: F821
               for t in range(proj_len()) if pols_if(t) > 0.0)


def check_treat_ledger_resid(t):
    """The 최초 1회한 treatment ledger's excursion past 1 in month t; zero everywhere.

    ``max(treat_cum_pp(t) - 1, 0)``, the floor written value first, so that a NaN reaches
    the check.  ``t`` is the months since a diagnosis, as :func:`treat_cum_pp`'s is.
    """
    return max(treat_cum_pp(t) - 1.0, 0.0)


def check_treat_ledger():
    """True when the once-only treatment ledger stays inside its cap in every month."""
    proj_len()
    return all(abs(check_treat_ledger_resid(t)) <= roll_fwd_tol      # noqa: F821
               for t in range(proj_len()))


def check_tier_shares_resid(t):
    """The tier decomposition residual at month t; zero everywhere.

    Three properties in one line: the 일반암 and 특정소액암 monthly rates sum to the base rate;
    the 고액암 rate does not exceed the 일반암 rate, ``max(i_h - i_g, 0)``; and the 유사암 rate
    is not negative, ``min(i_z, 0)``.  The two floors are written value first, so that a
    NaN reaches the check.  0 outside the frame, where every rate is, and before issue
    read at no month: nothing is in force there and no rate is read.
    """
    if t < t_entry():
        return 0.0
    part = (inc_rate_gen_mth(t) + inc_rate_minor_mth(t)
            - inc_rate(t) / 12.0)
    subset = max(inc_rate_high_mth(t) - inc_rate_gen_mth(t), 0.0)
    additive = min(inc_rate_similar_mth(t), 0.0)
    return part + subset + additive


def check_tier_shares():
    """True when the tier decomposition holds at every projected age."""
    proj_len()
    return all(abs(check_tier_shares_resid(t)) <= roll_fwd_tol       # noqa: F821
               for t in range(proj_len()))


def check_waiting_period_resid(t):
    """Invasive-tier benefit paid inside the 면책기간 in month t; zero everywhere.

    The three invasive diagnosis benefits and every transition out of the healthy state
    must be exactly nil before the 암보장개시일, policy month ``W``, on the policy clock.
    The 유사암 tier is deliberately not in this sum: it has no waiting period [S1] [S2] [S7].
    """
    if duration_mth(t) >= tier_wait_months(GENERAL):                 # noqa: F821
        return 0.0
    return (claims(t, DIAG_GEN) + claims(t, DIAG_HIGH)               # noqa: F821
            + claims(t, DIAG_MINOR) + diag_first(t))                 # noqa: F821


def check_waiting_period():
    """True when nothing invasive is paid or transitioned inside the 면책기간."""
    proj_len()
    return all(abs(check_waiting_period_resid(t)) <= roll_fwd_tol    # noqa: F821
               for t in range(proj_len()))


def check_cv_floor_resid(t):
    """The 해약환급금's excursion outside its regulatory and contractual bounds; zero.

    Three bounds in one line: the value is non-negative, ``min(CV, 0)``, it never exceeds
    the 표준형 value, ``max(CV - CV_std, 0)`` [REG-R19], and on the 미지급형 form it is
    **exactly nil for the whole 납입기간** [S3 제41조제2항], on the policy clock.  Each
    floor is written value first, so that a NaN reaches the check.
    """
    resid = min(cv_pp(t), 0.0) + max(cv_pp(t) - cv_std_pp(t), 0.0)
    if not is_pyojun() and duration_mth(t) < pay_months():
        resid = resid + cv_pp(t)
    return resid


def check_cv_floor():
    """True when the 해약환급금 stays inside its bounds in every projected month."""
    proj_len()
    tol = roll_fwd_tol * max(sum_assured(), 1.0)                     # noqa: F821
    return all(abs(check_cv_floor_resid(t)) <= tol
               for t in range(proj_len()))


def check_net_cf_resid(t):
    """The published cash-flow statement's residual in month t; zero everywhere.

    Rebuilds ``net_cf`` from the columns of :func:`result_cf` rather than from
    :func:`net_cf`: the benefit side is every column whose name begins ``claims_``, so a
    column wired to the wrong cells, a benefit line dropped from the table or a
    double-counted claim expense shows up as a non-zero residual in the very table a reader
    is looking at.  Written on the cells each column is made of, the ten kinds of
    :func:`claims` one by one, in the report's order, added left to right from 0 as
    :mod:`~.Cancer_KR_S`'s ``sum`` adds the report's row, numpy's floats, on which it does
    not compensate, and the other columns taken off in its order: the same floats in the
    same order as :mod:`~.Cancer_KR_S`'s reading of the report's row, so that the residual
    compiles, a report being a reporting cell no compiled cell calls (USLIB-SEC-PLAN.md
    R17), and is :mod:`~.Cancer_KR_S`'s to the last bit, on every Python.  0 outside the
    frame, where the table has no row: from ``t = proj_len()`` on, where
    :mod:`~.Cancer_KR_S`'s lookup raised ``KeyError``.
    """
    if not 0 <= t < proj_len():
        return 0.0
    outgo = 0.0
    for k in range(DIAG_GEN, MATURITY + 1):                          # noqa: F821
        outgo = outgo + claims(t, k)
    return (premiums(t) - outgo - expenses(t) - claim_expenses(t) - commissions(t)
            - net_cf(t))


def check_net_cf():
    """True when the published cash flow statement adds up in every projected month.

    Its tolerance is ``roll_fwd_tol`` times the sum assured, as in :mod:`~.Cancer_KR_S`,
    and times ``max(policy_count(), 1)``, every flow being counted, so that it closes at
    any count, where :mod:`~.Cancer_KR_S`'s failed at 2 x 10^8 policies (KRLIB-SEC-PLAN.md
    §6.5, *Decided* 6).
    """
    proj_len()
    tol = (roll_fwd_tol * max(sum_assured(), 1.0)                    # noqa: F821
           * max(policy_count(), 1.0))
    return all(abs(check_net_cf_resid(t)) <= tol
               for t in range(proj_len()))


def check_hosp_cap_resid(t):
    """The inpatient benefit's excursion past the 180-day per-stay cap; zero everywhere.

    The largest mean stay in *care_table.csv* against :func:`hosp_day_cap`, ``max(stay -
    cap, 0)``, the floor written value first.  :func:`proj_len` refuses a cap below the
    longest stay, so the residual is 0 on every accepted input: the cap is a property of the
    contract and of a stochastic model, inert on an expected-value projection.  The longest
    stay is the first of the largest, in the select years' order, as :mod:`~.Cancer_KR_S`'s
    ``max`` over them takes it, each read by :func:`hosp_days_adm`.
    """
    longest = hosp_days_adm(1)
    for k in range(2, 7):
        days = hosp_days_adm(k)
        if days > longest:
            longest = days
    return max(longest - hosp_day_cap(), 0.0) * in_force(t)


def check_hosp_cap():
    """True when no bucket's mean stay passes the 180-day per-stay cap."""
    proj_len()
    return all(abs(check_hosp_cap_resid(t)) <= roll_fwd_tol          # noqa: F821
               for t in range(proj_len()))


# ===== Cells: result tables =====


def result_cf():
    """Result table of cash flows, indexed by month t from the valuation date.

    ``pols_if`` is the start-of-month count and the weight on ``expenses`` of the same row
    -- but *not* on ``premiums``, which is carried by ``pols_healthy`` plus ``pols_minor``,
    nor on the benefit lines, three of which are carried by the diagnosed buckets.  The ten
    benefit lines are published as splits and **no bare ``claims`` subtotal beside them**,
    so the table's columns add to ``net_cf`` as they stand, which :func:`check_net_cf`
    asserts in every projected month.  Its last row is the 100세 계약해당일, which carries
    the expiring exposure and no cash flow.
    """
    ts = list(range(proj_len()))
    return pd.DataFrame(                                             # noqa: F821
        {
            "pols_if": [pols_if(t) for t in ts],
            "pols_healthy": [pols_healthy(t) for t in ts],
            "pols_minor": [pols_minor(t) for t in ts],
            "pols_waived": [pols_waived(t) for t in ts],
            "premiums": [premiums(t) for t in ts],
            "claims_diag_gen": [claims(t, DIAG_GEN) for t in ts],
            "claims_diag_high": [claims(t, DIAG_HIGH) for t in ts],
            "claims_diag_minor": [claims(t, DIAG_MINOR) for t in ts],
            "claims_diag_similar": [claims(t, DIAG_SIMILAR) for t in ts],
            "claims_hosp": [claims(t, HOSP) for t in ts],
            "claims_surgery": [claims(t, SURGERY) for t in ts],
            "claims_treat": [claims(t, TREAT) for t in ts],
            "claims_death": [claims(t, DEATH) for t in ts],
            "claims_lapse": [claims(t, LAPSE) for t in ts],
            "claims_maturity": [claims(t, MATURITY) for t in ts],
            "expenses": [expenses(t) for t in ts],
            "claim_expenses": [claim_expenses(t) for t in ts],
            "commissions": [commissions(t) for t in ts],
            "net_cf": [net_cf(t) for t in ts],
        },
        index=pd.Index(ts, name="t"),                                # noqa: F821
    )


def result_pols():
    """Result table of policy counts, decrement rates and ledgers, indexed by month t.

    :mod:`~.Cancer_KR_S`'s columns, with ``pols_new_biz``, the month's new business, beside
    ``pols_if``.  The rates are read in the frame alone, at its last row, the 100세
    계약해당일, too, outside cover as :mod:`~.Cancer_KR_S`'s report reads them there, and
    are 0 outside the frame; before issue they are not read at all: a rate is evaluated at
    no month before the policy is on the books (R1).
    """
    ts = list(range(proj_len()))
    return pd.DataFrame(                                             # noqa: F821
        {
            "pols_if": [pols_if(t) for t in ts],
            "pols_new_biz": [pols_new_biz(t) for t in ts],
            "pols_healthy": [pols_healthy(t) for t in ts],
            "pols_minor": [pols_minor(t) for t in ts],
            "pols_waived": [pols_waived(t) for t in ts],
            "pols_death": [pols_death(t) for t in ts],
            "pols_lapse": [pols_lapse(t) for t in ts],
            "pols_maturity": [pols_maturity(t) for t in ts],
            "diag_gen": [diag_gen(t) for t in ts],
            "diag_high": [diag_high(t) for t in ts],
            "diag_minor": [diag_minor(t) for t in ts],
            "diag_similar": [diag_similar(t) for t in ts],
            "similar_avail": [similar_avail(t) for t in ts],
            "inc_rate": [inc_rate(t) if t >= t_entry() else 0.0 for t in ts],
            "mort_rate": [mort_rate(t) if t >= t_entry() else 0.0 for t in ts],
            "lapse_rate": [lapse_rate(t) if t >= t_entry() else 0.0 for t in ts],
            "av_pp": [av_pp(t) for t in ts],
            "cv_pp": [cv_pp(t) for t in ts],
            "cv_std_pp": [cv_std_pp(t) for t in ts],
            "surr_chg_pp": [surr_chg_pp(t) for t in ts],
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

DIAG_GEN = 0

DIAG_HIGH = 1

DIAG_MINOR = 2

DIAG_SIMILAR = 3

HOSP = 4

SURGERY = 5

TREAT = 6

DEATH = 7

LAPSE = 8

MATURITY = 9

ALL = 10

HIGH = 0

GENERAL = 1

MINOR = 2

SIMILAR = 3

MINOR_SHARE = 0

HIGH_SHARE = 1

SIMILAR_SHARE = 2

issue_age_min = 15

issue_age_max = 65

expiry_age_max = 100

mort_be_factor = 1.0

inc_be_factor = 1.0

void_adjust = 0.0

lapse_canc_factor = 1.0

renew_reprice_rate = 0.0

renewal_months = 120.0

sa_ref = 30000000.0

hosp_daily_base = 50000.0

hosp_day_cap_days = 180.0

surg_open_base = 5000000.0

surg_closed_base = 1000000.0

treat_base = 10000000.0

prem_int_rate = 0.025

prem_load_acq = 0.10

prem_load_maint = 0.05

surr_chg_period_y = 7.0

surr_chg_coef = 20.0

surr_chg_cap_months = 13.0

notional_sa_ratio = 0.60

cv_floor_ratio = 0.0

cv_post_pay_ratio = 0.5

expense_acq = 300000.0

expense_maint = 2500.0

expense_claim_diag = 150000.0

expense_claim_hosp = 30000.0

inflation_rate = 0.02

comm_init_rate = 0.6

comm_renewal_rate = 0.03

comm_renewal_start = 12.0

roll_fwd_tol = 1e-10

pd = ("Module", "pandas")
