# modelx: pseudo-python
# This file is part of a modelx model.
# It can be imported as a Python module, but functions defined herein
# are model formulas and may not be executable as standard Python.

"""The by-policy projection of the :mod:`~.LTC_KR_SEC` model; holds all formulas.

The Space is parameterized by ``idx``, the position of a model point in the table and in
every :mod:`~.LTC_KR_SEC.Data` vector, as ``basiclife.BasicTerm_SC`` is:
``Projection[12]`` is an ItemSpace projecting the table's thirteenth row, model point 13,
:mod:`~.LTC_KR_S`'s anchor cell restated in force 130 months, and :func:`point_id` is its
label::

    >>> Projection[12].result_cf()          # one row per month from the valuation date
    >>> Projection[12].result_pols()        # the counts behind it
    >>> Projection[12].point_id()           # 13, the row's point_id
    >>> Projection.idx = 4                  # or switch the default, before it computes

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

This is :mod:`~.LTC_KR_S` taught to run in force at a valuation date, as lifelib's
``basiclife.BasicTerm_SE`` extends ``basiclife.BasicTerm_S`` (KRLIB-SEC-PLAN.md §6.6), and
then made to compile, as ``basiclife.BasicTerm_SC`` is made from ``basiclife.BasicTerm_S``.
A formula of :mod:`~.LTC_KR_S` is rewritten where it depends on where the projection
starts, where it must answer for a month outside cover, where it read a policy month as
``t``, or where it rebuilt history from today's References and tables; every other formula
is :mod:`~.LTC_KR_S`'s own, its caps with their bounds second among them.
``products/long_term_care/model-sec.md`` lists the rewritten cells with the reason for
each. Making it compile changed how each cell reads its inputs and spells its codes, and
no number: every model point attribute a projection cell uses is read as a number from a
``Data`` vector, every table as an array or a number indexed by integers, every timing and
kind is an int code (*Codes*, below), every text column is decoded into the number a
formula branches on, the age-keyed basis is keyed by the whole age it reads, the
care-state survival by the month and the months survived, and the 계약자적립액's run-off by
the policy month. :mod:`~.LTC_KR_S` sums nothing with ``sum``: its claims' total is an
explicit chain of ``+``, kept in its order, and its cohort loops accumulate in its order,
so no total here is a compensated loop.

.. rubric:: Two clocks

``t`` counts months from the **valuation date**, 0-based, the clock
``basiclife.BasicTerm_SE`` runs on: ``t = 0`` is the valuation month for every model point,
however old the policy, month ``t`` runs from time ``t`` to time ``t + 1``, and the frame is
``t = 0 .. proj_len() - 1``, where :func:`proj_len` counts the months from the valuation
date to the end of the frame. Row ``t`` is the same month for every point, so the frames of
a block line up and sum row by row.

``duration_mth(t)`` counts **policy months**, the months the policy has been in force at
time ``t``: ``duration_mth(t) = duration_mth_init() + t``, where :func:`duration_mth_init`
is read from the model point -- positive for a policy in force at the valuation date, 0 for
one issued at it, ``-k`` for one issued ``k`` months later, at most ten years later.
Everything contractual reads it: the contractual 1-based label ``policy_year(t) =
duration_mth(t) // 12 + 1``, the attained 만나이 ``age(t) = issue_age() + duration_mth(t)
// 12`` and with it the 65 gate, the 장기요양상태 보장개시일 (the waiting period) and the void
inside it, the 감액기간 (*gamaekgigan*, the reduced-benefit period), the rider's own wait,
the lapse curve, the 납입기간 (*napipgigan*, the payment period) and the 미지급형 cliff at
its end, the 계약자적립액's accumulation and run-off, the 해약공제액's run-off, renewal
commission from the second policy year and the 계약해당일 (contract anniversary) at
``term_age`` on which the contract matures. :func:`end_mth` is :mod:`~.LTC_KR_S`'s frame
from issue on that clock.

One input reads the valuation clock instead: expense inflation, ``inflation_factor(t) =
(1 + inflation_rate) ** (t // 12)``, its text unchanged, now stepping on each anniversary
of the valuation date, so that the maintenance charge is in valuation-date won for every
point alike. Acquisition and the initial commission are charged per policy issued, in the
issue month, and not inflated, as in ``basiclife.BasicTerm_SE``. The months since a
cohort's 진단확정일 (*jindan hwakjeongil*, the date its certification is confirmed), on
which its guarantee, its annual survival test and its cap run, are a third clock, the
cohort's own, which no valuation date moves.

On a point issued at ``t = 0`` the two clocks coincide and this model computes what
:mod:`~.LTC_KR_S` computes: every cell the two share agrees at every argument
:mod:`~.LTC_KR_S` evaluates in its sweep, but ``pols_if_init``, now the count already in
force at the valuation date, ``model_point``, a row of another table, and
:func:`result_pols`, which gains the month's new business beside the count.
``tests/test_model_conventions_kr.py`` asserts it cell by cell.

.. rubric:: Counts, and the shares behind them

Every count of lives is ``policy_count()`` times a share **per policy counted**, a
recursion that holds no count, as in ``LTC_JP_SEC``: the three compartments,
:func:`pols_healthy_frac`, :func:`pols_light_frac` and :func:`pols_care_frac`; the rider's
first-event ledger, :func:`pols_dem_frac`; and the month's certifications and diagnoses
(the ``pols_entry_*_frac`` cells). :mod:`~.LTC_KR_S`'s counts are each ``policy_count()``
times its share, so that the count enters the projection once and no value per policy, the
계약자적립액 and the 해약환급금 among them, moves with it: a point counting two policies is
two of a point counting one. The annuity cohorts carried in are the exception, and why is
below.

``pols_if(t)`` is the count that weights row ``t``, healthy, light and care together:
``pols_if_at(t, BEF_DECR)``. A point in force at the valuation date opens with its
``policy_count``, split by its opening shares; one issued at or after the valuation date
opens with none, and takes its ``policy_count`` as new business in its issue month,
:func:`pols_new_biz`, entering the healthy compartment. ``BEF_NB`` is the count carried
in, ``pols_if`` less the month's new business. The recursions' base is :func:`t_entry`, the
first month on the books, and nothing is counted before issue: there every count, and so
every cash flow, is zero. :mod:`~.LTC_KR_S`'s three timings are kept, ``BEF_DECR``,
``BEF_LAPSE`` and ``AFT_DECR``, and ``BEF_NB`` is the one running in force adds. The
frame's last row is the 만기 instant, the 계약해당일 at ``term_age``: :func:`pols_maturity`
takes the lives left and no cash flow moves, so the count carried into ``t = proj_len()``
is 0.0, as :mod:`~.LTC_KR_S`'s ``pols_if(proj_len())`` is.

.. rubric:: The opening state

A point in force carries, beside its count, what :mod:`~.LTC_KR_S` carries into the month a
point is valued at, measured at the valuation instant, the start of month 0, before any
month-0 certification, death, lapse, void or maturity:

* :func:`pols_healthy_init`, :func:`pols_light_init` and :func:`pols_care_init`, the three
  compartments as shares of the count in force, summing to 1: the never certified, the
  certified below ``benefit_grade`` (still paying and lapsing) and the certified at or above
  it, on waiver and absorbing;
* :func:`pols_dem_init`, the rider's 치매진단급여금 already paid, a share of the count in
  force, on the rider's points;
* the **annuity cohorts in payment**, in the companion ``ann_cohorts_sec.csv``: for each
  ``z`` from 1 to ``min(n_A - 1, duration_mth - W)``, the months since a cohort's
  진단확정일, the cohort's lives alive in care, :func:`ann_live_init`, the lives its block of
  instalments under way is paid on, :func:`ann_paid_init`, and its monthly 간병연금,
  :func:`ann_amount_init`, the grade blend and the 감액 factor both frozen at certification.
  The 간병연금 is paid **monthly** on an **annual** survival test, so a cohort needs two
  counts: deaths since its last test do not stop the block under way, inside the guarantee
  every entrant is paid, and from each anniversary the survivors carry it. The cohort's
  length is the point's, ``annuity_max_mths`` and ``wait_mths``;
* the **basis fixed at issue**, three columns of the point where :mod:`~.LTC_KR_S` holds a
  Reference each for the whole block: :func:`prem_int_rate`, the 예정이율 the 계약자적립액
  accumulates at, and :func:`surr_chg_ratio` and :func:`surr_chg_years`, the 표준형's
  해약공제액 (KRLIB-SEC-PLAN.md §6.6, *Decided* 4; §9 item 11).

The compartments and the rider's ledger are shares; the cohorts' two columns are **counts
beside** ``policy_count``, counted as the policies are and never a ratio to it
(KRLIB-SEC-PLAN.md §9 item 13): inside the guarantee a cohort's paid lives include those
who have died, so that a point whose lives have all died owes instalments on a count of 0.
Each column is history: :mod:`~.LTC_KR_S` rebuilds every one from issue on today's
incidence, grade, mortality and lapse bases, ``red_fraction``, ``disease_share`` and its
basis References, which no splice can see (UKLIB-SEC-PLAN.md K14). An event that falls at
the valuation date itself is month 0's, the projection's first, made at the valuation date's
References and tables, as on a point issued then: a cohort's survival test at the valuation
instant is made on its live lives, so its paid column is blank there. Acquisition and the
initial commission were charged at issue.

.. rubric:: Input data

Inputs are **external files**: plain CSVs living in the model folder's parent directory,
``products/long_term_care/``, read at run time rather than stored inside the model. The
model folder therefore holds nothing but formulas -- no ``_data/``, no IOSpec, no embedded
values -- so a diff of the model shows logic changes only, and an input can be edited or
swapped without rewriting the model. This follows ``annuallife.TradLife_A``; contrast
``basiclife.BasicTerm_S``, which keeps its inputs *inside* the model.

The consequence worth knowing: **the model is not portable on its own.** Copying the
``LTC_KR_SEC`` folder without its parent's CSVs produces a model that reads and then fails
on first evaluation.

The seven assumption tables are the files :mod:`~.LTC_KR_S` reads, read in place; the
model point table and the annuity cohorts are this model's own. Each table has a filename
Reference and a reader Cells, both on :mod:`~.LTC_KR_SEC.Data`, reached here through the
``data`` Reference:

=======================  ====================================  ==========================
Reference                Cells                                 File
=======================  ====================================  ==========================
model_point_file         data.model_point_table()              model_point_table_sec.csv
ann_cohorts_file         data.ann_cohorts()                    ann_cohorts_sec.csv
mort_table_file          data.mort_table()                     mort_table.csv
prevalence_file          data.prevalence_table()               prevalence_table.csv
grade_share_file         data.grade_share_table()              grade_share_table.csv
incidence_file           data.incidence_table()                incidence_table.csv
dementia_file            data.dementia_table()                 dementia_table.csv
lapse_table_file         data.lapse_table()                    lapse_table.csv
av_table_file            data.av_table()                       av_table.csv
=======================  ====================================  ==========================

No cell here but the reporting cells, :func:`model_point`, the label accessors and the
engine cells, reads the readers' DataFrames. Every other reads
:mod:`~.LTC_KR_SEC.Data`'s vectors and arrays, one element at a time: a model point's
attribute at its position, ``data.issue_age()[idx]``, decoded already into the number the
formula needs, the sex into its row, the benefit grade into its row of the grade shares,
the surrender-value form into a code and the lapse form into a flag; the mortality table
at the sex's row and the attained age less the table's first,
``data.mort_table_array()[sex_code(), x - data.mort_age_first()]``; the cohorts at the
point and ``z``, ``data.ann_live_init()[idx, z]``; the logistics' parameters, by sex where
the file keys them so; the grade shares at the grade and each band; the disclosed incidence
by sex and age; the lapse table's four values; and the 계약자적립액 progression's anchors.
``Data``'s docstring lists them.

.. rubric:: Codes

What :mod:`~.LTC_KR_S` spells as text, a timing or a kind, is here an int Reference named
as the text it replaces, so that every cell takes and returns C numbers. A call site reads
as it did, less the quotes: ``pols_if_at(t, BEF_DECR)``, ``claims(t, LUMP)``.

=============  =====  ===========================================================
Reference      Value  Meaning
=============  =====  ===========================================================
BEF_NB         0      :func:`pols_if_at`: the count carried in from month t - 1
BEF_DECR       1      :func:`pols_if_at`: that count plus month t's new business
BEF_LAPSE      2      :func:`pols_if_at`: after certification and mortality
AFT_DECR       3      :func:`pols_if_at`: the end of the month, after its decrements
LUMP           0      :func:`claims`: the 장기요양진단급여금
ANNUITY        1      :func:`claims`: the 간병연금
DEMENTIA       2      :func:`claims`: the 치매진단급여금 rider
DEATH          3      :func:`claims`: the 계약자적립액 on a death the cover excludes
LAPSE          4      :func:`claims`: the 해약환급금
VOID           5      :func:`claims`: the premiums returned on a voided cover
MATURITY       6      :func:`claims`: the 만기환급금, identically nil
ALL            7      :func:`claims`: the seven kinds' total
=============  =====  ===========================================================

A code a cell takes indexes that cell's cache, a C array of eight codes a month for
:func:`pols_if_at` and :func:`claims` alike, whose eight kinds set the width, so codes are
numbered densely from 0. Timings are numbered in the order of their instants within the
month, ``BEF_NB`` before ``BEF_DECR``, as in every SEC model, then :mod:`~.LTC_KR_S`'s two
others in its processing order; kinds in :func:`result_cf`'s order, the order
:mod:`~.LTC_KR_S` adds them in its total, and then ``ALL``, which is :mod:`~.LTC_KR_S`'s
``kind=None``. A code a cell does not take raises, ``invalid timing`` or ``invalid kind``:
the timings 4 to 7, inside the width, among them. They are References, not cells, so the
symbol map below does not list them.

.. rubric:: Reporting cells

:func:`model_point`, the label accessors :func:`policy_id`, :func:`sex`,
:func:`benefit_grade`, :func:`prem_mode`, :func:`cv_form` and :func:`lapse_form`, and the
reports :func:`result_cf` and :func:`result_pols` return Python values, a table row, text
and DataFrames, for a reader and for the comparison with :mod:`~.LTC_KR_S`, which has every
one of them but :func:`result_pols`. No cell but these calls a label accessor or a report:
every other reads the number ``Data`` decoded from the same column instead. So they stay
Python when the model compiles, and every other cell returns a C ``bint``, ``long long`` or
``double``. :func:`sex`, :func:`benefit_grade`, :func:`prem_mode`, :func:`cv_form` and
:func:`lapse_form` validate their column, as :mod:`~.LTC_KR_S`'s do, so each returns text
or raises; :func:`policy_id` returns ``str()`` of its column, as :mod:`~.LTC_KR_S`'s does,
and refuses nothing, ``Data`` refusing a label that is not text. The six checks,
:func:`check_pols_roll_fwd`, :func:`check_nesting`, :func:`check_ann_ledger`,
:func:`check_av_continuity`, :func:`check_cv_form` and :func:`check_net_cf`, are reporting
cells too, which no cell calls, and each compiles to a ``bint``, a verdict over cells that
compile.

**Engine cells.** Six of :mod:`~.LTC_KR_S`'s cells take a text or a fractional parameter
and stay its formulas, for a reader who asks by name and for the twin identity, which
compares each at every argument :mod:`~.LTC_KR_S` asks: :func:`prev_param`,
:func:`lapse_param` and :func:`dem_param`, a table's value by its name;
:func:`share_ge_at` and :func:`share_slope_at`, the grade shares at a grade named as text;
and :func:`av_ratio_at`, the 계약자적립액's ratio at a fraction of its run-off. No compiled
cell calls one: each reads ``Data``'s floats and arrays in its place, the grade shares
through :func:`share_ge_g1`, :func:`share_ge_gb` and :func:`share_slope_gb`, at the grade
each names, and the run-off through :func:`av_ratio_m`, keyed by the policy month, whose
fraction it computes as :mod:`~.LTC_KR_S`'s :func:`av_pp` does.

**The age-keyed basis is keyed by the whole age.** :mod:`~.LTC_KR_S` evaluates its
morbidity and mortality basis at ``age(t)``, an int, and at ``max(float(x),
float(sub65_age))``, a float, every one of them a whole number. Each cell of an age here
takes the int, ``max(x, sub65_age_int())``, :func:`sub65_age_int` being the whole age of
``sub65_age``, a float Reference, which is the same number: an int's float is exact, and
every comparison and operation of an int with a float is the float's. So each is cached in
a C array by age, and computes :mod:`~.LTC_KR_S`'s float at every age it reads. The
logistics, the sub-65 carry-down and the disclosed incidence stay formulas of the age in
their cells, as :mod:`~.LTC_KR_S` writes them, Python's ``math.exp`` and ``math.log`` in
them, each the one argument of a ``float(...)``, admitted by the registry in those cells
alone (``"python_calls"``): so an exponent past the largest float raises Python's own
``OverflowError`` in both engines, as in :mod:`~.LTC_KR_S`, and each rate is
:mod:`~.LTC_KR_S`'s on every platform.

.. rubric:: The age basis

The projection runs on **만나이** (*man nai*, age last birthday), incremented at each
계약해당일 on the policy clock, as :mod:`~.LTC_KR_S` does: every public series the
decrements are built from -- the 노인장기요양보험 통계연보 연령별 인정률, the 치매역학조사
prevalence and the 생명표 behind the mortality -- is published on 만나이, and the benefit
definition itself carries a 만나이 test, 「만 65세 이상 노인」. The contract ages on
**보험나이** (*boheom nai*, insurance age), whose offset survives only in the premium, a
model point input. ``age(t)`` is 만나이, stepping at each policy anniversary wherever the
valuation date falls, and the model point's ``issue_age`` column is 만나이.

.. rubric:: Naming

Cells names follow lifelib's ``basiclife.BasicTerm_S`` wherever that model has an analogue
-- ``pols_*`` for policy counts, plural nouns for cash flows, ``*_rate`` for annual rates
and ``*_mth`` for their monthly counterparts, ``claims(t, kind)`` with an uppercase ``kind``
code. What running in force adds is named as ``basiclife.BasicTerm_SE`` names it:
``duration_mth`` read from the model point, ``policy_count``, ``pols_new_biz``,
``pols_if_at``'s ``BEF_NB`` timing, ``is_active`` and ``result_pols``'s new column.
``duration_mth_init``, the policy months completed at the valuation date, takes
``UL_US_S``'s name; ``t_entry`` and ``end_mth`` are uslib's and uklib's; each opening-state
cell is the cell it opens with ``_init`` added, and each share the count it is the share of
with ``_frac`` added. What compiling adds is named as ``basiclife.BasicTerm_SC`` names it:
``point_id``, the label of the point at ``idx``, and each decode the column it decodes with
``_code`` added, ``sex_code``, ``grade_code`` and ``cv_form_code``, or the flag it is,
``is_level_lapse``; each cell of the grade shares at a grade the grade it is read at,
``share_ge_g1`` and ``share_ge_gb``, ``gb`` the benefit grade, and ``share_slope_gb``;
``av_ratio_m``, :func:`av_ratio_at` at the policy month ``m``; and ``sub65_age_int``,
``sub65_age`` as the int every cell of an age reads. The technical notes use compact
symbols instead. The mapping is:

=========================  ====================================  ========================
Notes symbol               Cells                                 Meaning
=========================  ====================================  ========================
(model point row)          model_point()                         The selected model point
(label)                    point_id()                            The point at idx
(sex row)                  sex_code()                            M 0, F 1, from Data
t                          (the index of result_cf)              Month from valuation
(none)                     duration_mth_init()                   Policy months at t = 0
(none)                     duration_mth(t)                       Policy months at month t
(none)                     t_entry()                             First month on the books
(none)                     is_active(t)                          Whether month t is framed
(none)                     in_cover(t)                           Whether t is in cover
(frame)                    end_mth()                             The frame from issue
n                          proj_len()                            Months to the frame's end
x                          issue_age()                           만나이 at issue
x + floor(m/12)            age(t)                                Attained 만나이
y(t)                       policy_year(t)                        Policy year, 1-based
P                          premium_mth_pp()                      Level monthly premium
A_B                        lump_amount()                         진단급여금 sum insured
A_1 / A_2                  annuity_high() / annuity_low()        간병연금 by entry grade
n_A                        annuity_max_mths()                    간병연금 cap in months
G_B                        benefit_grade()                       The 등급 threshold
(G_B row)                  grade_code()                          G_B as its row, 1 to 6
(CV form)                  cv_form_code()                        cv_form as 0, 1 or 2
(lapse form)               is_level_lapse()                      lapse_form is pyojun
q(x)                       mort_rate(t)                          Healthy annual mortality
q_C(x)                     mort_rate_care(t)                     Care-state mortality
P(x)                       prev_rate_at(x)                       All-grade prevalence
P_C(x) / P_L(x)            prev_care_at(x) / prev_light_at(x)    Prevalence at, below G_B
s_G1(x)                    share_ge_g1(x)                        Share at 1등급
s_G(x)                     share_ge_gb(x)                        Share at G_B or above
s_G'(x)                    share_slope_gb(x)                     Its slope in age
i_D(x)                     inc_rate_direct_at(x)                 Healthy to care, direct
i_L(x)                     inc_rate_light_at(x)                  Healthy to light grade
rho(x)                     prog_rate_at(x)                       Light to care, progress
(age 65)                   sub65_age_int()                       sub65_age as an int
(none)                     policy_count()                        Policies the point counts
l(0)                       pols_if_init()                        Count in force at t = 0
(none)                     pols_new_biz(t)                       Policies issued in month t
(h at t = 0)               pols_healthy_init()                   Healthy share at t = 0
(l_L at t = 0)             pols_light_init()                     Light share at t = 0
(l_C at t = 0)             pols_care_init()                      Care share at t = 0
(dementia at t = 0)        pols_dem_init()                       Rider ledger at t = 0
(cohort at t = 0)          ann_live_init(z)                      Cohort alive in care
(cohort at t = 0)          ann_paid_init(z)                      Cohort's block paid on
A(s) frozen                ann_amount_init(z)                    Cohort's frozen amount
(cohorts at t = 0)         ann_window()                          Cohorts the point holds
(cohort, month t)          ann_carried(t, z)                     Its instalments in t
(cohorts at t = 0)         ann_held_init()                       Their instalments at 0
i (basis)                  prem_int_rate()                       The point's 예정이율
(basis)                    surr_chg_ratio()                      해약공제 in premiums
(basis)                    surr_chg_years()                      해약공제기간 cap, years
h(t)                       pols_healthy(t)                       Never certified
(share)                    pols_healthy_frac(t)                  The same, per policy
l_L(t)                     pols_light(t)                         Certified below G_B
(share)                    pols_light_frac(t)                    The same, per policy
l_C(t)                     pols_care(t)                          Certified at G_B or above
(share)                    pols_care_frac(t)                     The same, per policy
l(t)                       pols_if(t)                            Total in force
(share)                    pols_if_frac(t)                       The same, per policy
(intra-month timing)       pols_if_at(t, timing)                 BEF_NB / BEF_DECR / ...
(rider ledger)             pols_dem(t)                           Rider benefit paid
(share)                    pols_dem_frac(t)                      The same, per policy
n_L(t)                     pols_entry_light(t)                   Entrants to light grade
(share)                    pols_entry_light_frac(t)              The same, per policy
n_D(t)                     pols_entry_care_direct(t)             Direct entrants to care
(share)                    pols_entry_care_direct_frac(t)        The same, per policy
n_P(t)                     pols_entry_care_prog(t)               Entrants by progression
(share)                    pols_entry_care_prog_frac(t)          The same, per policy
n_C(t)                     pols_entry_care(t)                    Certifications that pay
(share)                    pols_entry_care_frac(t)               The same, per policy
(rider entry)              pols_entry_dem(t)                     First rider diagnoses
(share)                    pols_entry_dem_frac(t)                The same, per policy
S_C(t - k, t)              care_surv(t, k)                       Care survival, k to t
(run-off ratio)            av_ratio_m(m)                         AV ratio at month m
AV(t)                      av_pp(t)                              계약자적립액 per policy
CV(t)                      cv_pp(t)                              해약환급금 per policy
CF(t)                      net_cf(t)                             Net cash flow, income +
=========================  ====================================  ========================

``m`` in ``age``'s symbol is ``duration_mth(t)``, the policy month.

.. rubric:: Four compartments, and the annuity that is not one

As in :mod:`~.LTC_KR_S`: the contract is a three-state model -- healthy, in long-term
care, dead -- carried in three compartments and a fourth absorbing one. :func:`pols_healthy`
is never certified, pays premium and lapses; :func:`pols_light` is certified below
``benefit_grade()``, still paying and lapsing, on an impaired mortality, and is the pool
progression draws from; :func:`pols_care` is certified at or above it, on waiver, barred
from surrender and on the care-state mortality. The 간병연금 is **not** a ledger on
:func:`pols_care`: :func:`ann_count` and :func:`ann_pay` sum the cohorts certified in month
``t`` and the ``n_A - 1`` months before it, each weighted 1 inside the guarantee and, after
it, by its care-state survival to the anniversary of its 진단확정일 on or before ``t``,
each valued at its own frozen amount. On a point in force the cohorts certified before the
valuation date are the companion's, read through :func:`ann_carried`; those certified
since are the projection's own.

.. rubric:: Prevalence to incidence

As in :mod:`~.LTC_KR_S`: the public statistics are a prevalence, converted to an incidence
by the compartment identities of a stationary population at the attained age, from the
logistic's analytic slope and the piecewise-linear grade share's exact one, with no
look-back, so no opening column carries the incidence. ``direct_entry_share`` closes the
two identities' three unknowns, and below ``sub65_age`` the entry rates are carried down on
the one disclosed 예정위험률's age gradient. The logistics stay formulas of the age in their
cells, ``math.exp`` in them.

.. rubric:: The contract's bounds

:mod:`~.LTC_KR_S` enforces its three text codes and the grade, and nothing else.
:func:`proj_len` holds a point to the contract through lower-case References: an issue age
from ``issue_age_min``, 30, to ``issue_age_max``, 70; a ``term_age`` at most
``term_age_max``, 100, the 100세만기; a 간병연금 cap a whole number of years from 12 months
to ``instalments_max``, 120, and a guarantee a whole number of years within it; and the
mortality table holding every age from the first to the last of them. ``Data`` holds the
codes to their sets and the other columns to ranges, not menus (KRLIB-SEC-PLAN.md §6.6,
*Decided* 7): a term above the issue age, a 납입기간 from one year to the cover's, the two
waiting windows and the 해약공제기간 whole and 0 or more, the amounts 0 or more and the
간편심사 loading 1 or more. Each bound is an int, read only by :func:`proj_len`'s refusals:
set each as a whole number.

.. rubric:: What S lets leave its range

:mod:`~.LTC_KR_S` reads a blank flag as on, a lapse or mortality rate past 1 as a complex
count, a prevalence ceiling past 1 as a negative incidence, and divides by zero at a
paying period of 0, a 예정이율 of 0, a first-year lapse rate of 0, a disclosed incidence of
0 and a grade share of 0 at the gate, each without naming the point. ``Data`` refuses each
before a projection reads it, and :func:`proj_len` each Reference outside the domain it has
on every point (KRLIB-SEC-PLAN.md §6.6, *S's own defects met*). :mod:`~.LTC_KR_S` raises a
bare ``OverflowError`` too where a logistic's exponent or the sub-65 carry-down's passes
what ``math.exp`` takes, a bare ``ZeroDivisionError`` where a prevalence rounds to 1, and
lets the healthy share fall below 0 where a month's entry rate passes 1; :func:`proj_len`
refuses each table so, at any age of the contract, naming the point (M13's review, finding
2). The caps are
:mod:`~.LTC_KR_S`'s, bound second, and its three floors keep its operands where each is a
number and the NaN where it is not, so that a NaN reaches the checks. One defect that moves
numbers is kept, as :mod:`~.LTC_KR_S` has it: the rider's ledger is carried on the dementia
mortality alone, held at or below the count by its ``min`` (§6.6, *Decided* 6).

.. rubric:: Sign convention

:func:`net_cf` is **income positive** -- premiums less every benefit line, less expenses,
less the claim handling expense, less commission -- the library-wide sign, so there is no
outgo-positive ``liability_cf`` companion. Premium and maintenance expense fall at the
start of month ``t``; certifications, every benefit and the decrements at the end, in the
order certification, then mortality, then lapse.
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
    :mod:`~.LTC_KR_S`'s columns, checked as :mod:`~.LTC_KR_SEC.Data` reads it, for a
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

    A reporting cell (the Space docstring), :mod:`~.LTC_KR_S`'s, which returns ``str`` of
    the column, in modelx as compiled, where it is a Python object, which ``spec_sec.py``
    declares, since it refuses nothing.  ``Data`` refuses a ``policy_id`` that is not
    text, naming the file, the column and every point at fault, so the label is its
    point's column as the table holds it, as the compiled conventions hold every label to
    be (USLIB-SEC-PLAN.md R17).  No formula reads it.
    """
    return str(model_point()["policy_id"])


def issue_age():
    """x: the 만나이 (*man nai*, age last birthday) at the 계약일.

    The age at issue, not at the valuation date: ``age(0)`` is the attained age then.  The
    composite issues from 30 to 70, the modal envelope of the long-term-care benefit itself
    **[std]**; :func:`proj_len` holds it there, ``issue_age_min`` to ``issue_age_max``,
    where :mod:`~.LTC_KR_S` raised a bare ``KeyError`` below the mortality table and
    projected above 70.  From ``Data.issue_age``, ``int`` of the column as
    :mod:`~.LTC_KR_S` reads it, which ``Data`` holds to a whole number.  The contract ages
    on 보험나이; see the Space docstring for why this model does not convert.
    """
    return int(data.issue_age()[idx])                                # noqa: F821


def sex():
    """The sex (M / F) of the insured: a rating factor, and a key into every basis table.

    It is the only rating factor besides age.  A reporting cell (the Space docstring),
    :mod:`~.LTC_KR_S`'s, which returns the column as read, refusing any other value: no
    projection cell reads it here, and each reads ``Data``'s decode of the same column
    instead, :func:`sex_code`.
    """
    v = model_point()["sex"]
    if v not in ("M", "F"):
        raise ValueError("invalid sex")
    return v


def sex_code():
    """The row of the mortality, prevalence, incidence and dementia tables the sex
    selects, from ``Data.sex_code``: 0 for M, 1 for F.

    ``Data`` decodes the ``sex`` column into the row ``Data.mort_table_array`` and every
    vector by sex number the sexes by, and refuses a sex other than the two.
    """
    return int(data.sex_code()[idx])                                 # noqa: F821


def term_age():
    """The 만나이 at which the 보험기간 ends: 90 on the composite **[std]**.

    Observed 85 / 90 / 95 / 100세만기 and 종신; 90세만기 is the modal Korean maturity.
    ``Data`` holds it to a whole number above the issue age, and :func:`proj_len` at or
    below ``term_age_max``, 100, where :mod:`~.LTC_KR_S` projected 110 without a word.
    From ``Data.term_age``.
    """
    return int(data.term_age()[idx])                                 # noqa: F821


def prem_period_years():
    """The 납입기간 in years: 20 on the composite **[std]**.

    20년납 is the basis of both published rate cards and the 해약공제계수 cap of 별표 14
    [REG-R20].  ``Data`` holds it to a whole number from 1 to the years of cover, where
    :mod:`~.LTC_KR_S` divided by zero at 0 and charged premium to the 만기 past the cover.
    From ``Data.prem_period_years``.
    """
    return int(data.prem_period_years()[idx])                        # noqa: F821


def prem_period_mths():
    """n_P: the 납입기간 in policy months, ``12 x prem_period_years()``."""
    return 12 * prem_period_years()


def prem_mode():
    """The 납입주기: 월납 on every model point, which is why the grid is monthly.

    A reporting cell (the Space docstring), read by no formula: ``Data`` refuses any other
    mode, which :mod:`~.LTC_KR_S` would project as monthly with every number unchanged.  It
    returns the column and refuses any other value, as :mod:`~.LTC_KR_S`'s does, so that
    it returns text or raises, whatever ``Data`` holds.  감독규정 제7-65조제2항 permits the
    계약자적립액 to be computed 「연납보험료를 기준으로」 [REG-R18].
    """
    v = str(model_point()["prem_mode"])
    if v != "monthly":
        raise ValueError("only 월납 is in scope")
    return v


def benefit_grade():
    """G_B: the contractual 장기요양등급 threshold, cumulative from the top of the scale.

    ``g1`` is 1등급 only, ``g2`` is 1~2등급 (the composite), through to ``g6`` for
    1~인지지원등급.  A reporting cell (the Space docstring), :mod:`~.LTC_KR_S`'s, which
    returns the column, refusing any other code, where :mod:`~.LTC_KR_S` raised a
    ``ValueError`` naming no point: each projection cell reads ``Data``'s decode of the
    same column instead, :func:`grade_code`.
    """
    v = str(model_point()["benefit_grade"])
    if v not in ("g1", "g2", "g3", "g4", "g5", "g6"):
        raise ValueError("invalid benefit_grade")
    return v


def grade_code():
    """The benefit grade's row of the grade shares, from ``Data.grade_code``: 1 for ``g1``
    to 6 for ``g6``.

    ``Data`` decodes the ``benefit_grade`` column into the row ``Data.grade_share_array``
    numbers the grades by, and refuses a grade other than the six; :func:`share_ge_gb` and
    :func:`share_slope_gb` read the shares at it, where :mod:`~.LTC_KR_S` read
    ``share_ge_at(benefit_grade(), x)``.
    """
    return int(data.grade_code()[idx])                               # noqa: F821


def lump_amount():
    """A_B: the 장기요양진단급여금, ₩10,000,000 on the composite.

    Paid **최초 1회한** on the first award at or above ``benefit_grade()``, extinguishing
    that benefit line but **not** the contract.  ``Data`` holds it to a number, 0 or more.
    """
    return float(data.lump_amount()[idx])                            # noqa: F821


def annuity_on():
    """True where the 간병연금 rider is attached.  On in the base run.

    ``bool`` of ``Data.annuity_on``, the column ``Data`` holds to True or False, reading
    the text of either as itself, where :mod:`~.LTC_KR_S`'s ``bool`` read a blank as on,
    and any text, ``"False"`` among it, as on too.
    """
    return bool(data.annuity_on()[idx])                              # noqa: F821


def annuity_high():
    """A_1: the monthly 간병연금 where the **entry** grade is 1등급, ₩500,000 [S1].

    Frozen at first certification, so a life entering at 2등급 and deteriorating keeps the
    lower rate.  ``Data`` holds it to a number, 0 or more.
    """
    return float(data.annuity_high()[idx])                           # noqa: F821


def annuity_low():
    """A_2: the monthly 간병연금 at any other grade inside the gate, ₩300,000 [S1].

    One carrier grades its annuity in two steps only [S1], so every grade below 1등급 inside
    the threshold is carried at the lower amount **[std]**.  ``Data`` holds it to a number,
    0 or more.
    """
    return float(data.annuity_low()[idx])                            # noqa: F821


def annuity_max_mths():
    """n_A: the 간병연금 ceiling in months -- 「10년(120개월)을 최고한도로 지급」 [S1].

    :func:`proj_len` holds it to a whole number of years from 12 months to
    ``instalments_max``, 120: at 30 :mod:`~.LTC_KR_S`'s ``ann_tests`` charged no test for
    the instalments past 24, and at 0 its loops were empty, a second switch beside
    ``annuity_on`` (KRLIB-SEC-PLAN.md §6.6, *Decided* 2).  It sizes the companion's cohorts,
    ``z`` from 1 to ``n_A - 1``.
    """
    return int(data.annuity_max_mths()[idx])                         # noqa: F821


def annuity_guar_mths():
    """The guaranteed months of 간병연금, 「최초 1년(12개월) 보증지급」 [S1].

    Instalments inside the guarantee are paid whether or not the insured survives; after it
    each block of twelve is released only by the annual survival test on the anniversary of
    the 진단확정일.  :func:`proj_len` holds it to a whole number of years, 0 to
    ``annuity_max_mths``: the two counts a cohort carries, the live and the paid, describe a
    cohort only where the guarantee ends on an anniversary (§6.6, *Decided* 2).  At 0 it is
    the 12 of the composite, the first block released at certification.
    """
    return int(data.annuity_guar_mths()[idx])                        # noqa: F821


def dementia_rider():
    """True where the 치매진단급여금 rider is attached.  Off on the anchor cell.

    A different trigger, the CDR 척도, with its own wait, ``dementia_wait_mths``, on the
    policy clock.  ``bool`` of ``Data.dementia_rider``, the column ``Data`` holds to True
    or False, as it holds :func:`annuity_on`'s.
    """
    return bool(data.dementia_rider()[idx])                          # noqa: F821


def dementia_amount():
    """The 치매진단급여금 at CDR 1 이상 (경도치매상태), ₩10,000,000 where attached.

    Paid once only.  ``Data`` holds it to a number, 0 or more.
    """
    return float(data.dementia_amount()[idx])                        # noqa: F821


def wait_mths():
    """W: the 장기요양상태 보장개시일 in whole policy months: 3 on the composite **[std]**.

    A certification inside the window does **not** defer the claim: it makes the benefit
    **무효** and the premiums paid for it come back (:func:`pols_void`).  On the policy
    clock, so a point in force inside its window attaches its cover at the policy month the
    contract does.  ``Data`` holds it to a whole number, 0 or more, where
    :mod:`~.LTC_KR_S` accepted -3 without a word.
    """
    return int(data.wait_mths()[idx])                                # noqa: F821


def red_mths():
    """The 감액기간 in policy months: 12 on the composite **[std]**.

    Where the certification is 질병-caused and dated inside the window the benefit is
    halved, and the 감액 decision is **frozen at first certification** for the whole life of
    the annuity.  ``Data`` holds it to a whole number, 0 or more.
    """
    return int(data.red_mths()[idx])                                 # noqa: F821


def cv_form():
    """The surrender-value form: ``mijigeup``, ``half_during`` or ``pyojun``.

    ``mijigeup`` (해약환급금 미지급형) pays nothing during the 납입기간 and 50% of the
    계약자적립액 after it; ``half_during`` pays 50% during and 100% after; ``pyojun``
    (표준형) the 계약자적립액 less the 해약공제액 from year 1.  A reporting cell (the Space
    docstring), :mod:`~.LTC_KR_S`'s, which returns the column, refusing any other code:
    each projection cell reads ``Data``'s decode of the same column instead,
    :func:`cv_form_code`.
    """
    v = str(model_point()["cv_form"])
    if v not in ("mijigeup", "half_during", "pyojun"):
        raise ValueError("invalid cv_form")
    return v


def cv_form_code():
    """The surrender-value form, from ``Data.cv_form_code``: 0 for ``mijigeup``, 1 for
    ``half_during``, 2 for ``pyojun``.

    ``Data`` decodes the ``cv_form`` column as :mod:`~.LTC_KR_S`'s comparisons of
    ``cv_form()`` with the three codes read it, and refuses any other form.
    """
    return int(data.cv_form_code()[idx])                             # noqa: F821


def lapse_form():
    """The lapse vector: ``mujihae`` (the regulated log-linear model) or ``pyojun``.

    A reporting cell (the Space docstring), :mod:`~.LTC_KR_S`'s, which returns the column,
    refusing any other code: :func:`lapse_rate` reads ``Data``'s decode of the same column
    instead, :func:`is_level_lapse`.
    """
    v = str(model_point()["lapse_form"])
    if v not in ("mujihae", "pyojun"):
        raise ValueError("invalid lapse_form")
    return v


def is_level_lapse():
    """Whether the lapse vector is the 표준형's level one, ``lapse_form`` ``pyojun``, from
    ``Data.is_level_lapse``.

    ``Data`` decodes the column as :mod:`~.LTC_KR_S`'s comparison, ``lapse_form() ==
    "pyojun"``, reads it, and refuses a form other than ``mujihae`` and ``pyojun``.
    """
    return bool(data.is_level_lapse()[idx])                          # noqa: F821


def uw_loading():
    """The 간편심사 premium multiplier: 1.0 fully underwritten, 1.40 simplified **[std]**.

    A **premium** multiplier only.  ``Data`` holds it to a number, 1 or more, where a
    negative loading failed :mod:`~.LTC_KR_S`'s ``check_cv_form``.
    """
    return float(data.uw_loading()[idx])                             # noqa: F821


def premium_mth_pp():
    """P: the level monthly office premium per policy, a model point **input**.

    ``uw_loading()`` times the ``premium`` column, ``Data.premium``, which ``Data`` holds
    to a number, 0 or more.
    """
    return uw_loading() * float(data.premium()[idx])                 # noqa: F821


def prem_int_rate():
    """i: the 예정이율 at which the 계약자적립액 accumulates, fixed at issue, the point's own.

    Its ``prem_int_rate`` column, ``Data.prem_int_rate``, where :mod:`~.LTC_KR_S` holds one
    Reference of the name for the whole block, 2.0% 연단위 복리, the one carrier's 기초서류
    extract states [S1], of which every generated row carries the value.  A 2023-vintage
    rate that moves with the market, so a block of several vintages holds it at several
    values (KRLIB-SEC-PLAN.md §6.6, *Decided* 4; §9 item 11): it fixes
    :func:`net_prem_ratio` and so the account, its run-off's anchor and the 해약환급금 on it.
    ``Data`` holds it to a number at most 1, a domain chosen, at which the monthly rate
    :func:`prem_accum_factor` divides by is above 0: at 0, or at a rate so small that ``1 +
    i`` rounds to 1, :mod:`~.LTC_KR_S`'s divides by zero.
    """
    return float(data.prem_int_rate()[idx])                          # noqa: F821


def surr_chg_ratio():
    """The 표준해약공제액 as a multiple of the monthly premium, fixed at issue, the point's
    own.

    Its ``surr_chg_ratio`` column, ``Data.surr_chg_ratio``, where :mod:`~.LTC_KR_S` holds one
    Reference, 13 times the monthly premium, the supervisor's rule of thumb for a 보장성보험
    [REG-R29], of which every generated row carries the value; the 표준형's 해약공제 basis,
    which a block holds by vintage (§6.6, *Decided* 4).  ``Data`` holds it to a number, 0
    or more.
    """
    return float(data.surr_chg_ratio()[idx])                         # noqa: F821


def surr_chg_years():
    """The cap on the 해약공제기간 in years, fixed at issue, the point's own.

    Its ``surr_chg_years`` column, ``Data.surr_chg_years``, where :mod:`~.LTC_KR_S` holds
    one Reference, 7 years [REG-R19 제7-66조제1항], of which every generated row carries the
    value.  ``Data`` holds it to a whole number, 0 or more.
    """
    return int(data.surr_chg_years()[idx])                           # noqa: F821


# ===== Cells: the in-force interface =====


def policy_count():
    """The number of policies the model point stands for, its ``policy_count`` column.

    A point in force at the valuation date counts the policies in force then, before any
    month-0 event; any other point counts the policies it issues.  Either way the count
    enters the projection once: every count of lives is ``policy_count()`` times a share per
    policy counted (:func:`pols_healthy_frac` and its kin), and the opening compartments and
    the rider's ledger are shares of it, which no count moves.  The annuity cohorts carried
    in are counts beside it (:func:`ann_live_init`).  From ``Data.policy_count``.
    """
    return float(data.policy_count()[idx])                           # noqa: F821


def duration_mth_init():
    """Completed policy months at the valuation date, the ``duration_mth`` column.

    The policy's age in months at ``t = 0``: 130 for the anchor cell in force 130 months,
    0 for a point issued at the valuation date, and -13 for one to be issued 13 months after
    it, which ``Data`` admits up to ``future_horizon_mth`` months ahead.  It is read as
    ``basiclife.BasicTerm_SE`` reads it, and is the one fact the policy clock takes from the
    model point, ``Data.duration_mth``.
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

    0 for a point in force at the valuation date or issued at it, ``k`` for one issued ``k``
    months later.  It is the base of every recursion: the three compartments and the
    rider's ledger open there, from the opening state, and none reads a month before it.
    """
    return max(0, -duration_mth_init())


def end_mth():
    """The policy month the frame ends at: :mod:`~.LTC_KR_S`'s frame from issue.

    ``12 (term_age - x) + 1``, the frame's exclusive end on the policy clock: 601 on the
    anchor cell.  Its last row, policy month ``end_mth() - 1``, is the 계약해당일 at
    ``term_age``, the 만기 instant, where cover has ended, :func:`pols_maturity` takes the
    lives left and no cash flow moves; the months of cover are policy months 0 to
    ``end_mth() - 2``.  Nothing shortens it: a certification neither terminates the
    contract nor exhausts it.
    """
    return 12 * (term_age() - issue_age()) + 1


def is_active(t):
    """Whether month t is inside the frame from issue: issued, and not past the 만기 instant.

    ``0 <= duration_mth(t) < end_mth()``.  False before issue and from ``t = proj_len()``
    on.  Outside it every count is zero and no cell evaluates a rate there: no table is read
    at a policy year or an attained age the policy does not have.  The frame's last row, the
    만기 instant, is inside it, its rates read for the report as :mod:`~.LTC_KR_S` reads
    them, and outside cover: :func:`in_cover` is False there.
    """
    return 0 <= duration_mth(t) < end_mth()


def in_cover(t):
    """Whether month t is a month of cover: issued, and before the 만기 instant.

    ``0 <= duration_mth(t) < end_mth() - 1``, on the policy clock: the months in which
    certifications, deaths, lapses and voids happen and every cash flow moves.  False at the
    frame's last row, the 만기 instant, which carries the maturing count and no flow, and
    outside the frame.
    """
    return 0 <= duration_mth(t) < end_mth() - 1


def pols_if_init():
    """Policies in force at the valuation date, before any month-0 event.

    ``policy_count()`` for a point already in force at ``t = 0``
    (``duration_mth_init() > 0``), and 0 for one issued at or after it, whose policies enter
    through :func:`pols_new_biz` in the issue month instead, as in
    ``basiclife.BasicTerm_SE``.  So on a point issued at ``t = 0`` this is 0, and
    ``pols_if(0)`` is the issued count.
    """
    return policy_count() if duration_mth_init() > 0 else 0.0


def pols_new_biz(t):
    """The number of policies issued in month t: ``policy_count()`` in the issue month.

    The issue month is the one with ``duration_mth(t) == 0``: ``t = 0`` for a point issued
    at the valuation date, ``t = k`` for one issued ``k`` months later.  A point already in
    force at the valuation date has none.  Acquisition and the initial commission are
    charged on it.
    """
    return policy_count() if duration_mth(t) == 0 else 0.0


# ===== Cells: the opening state =====


def pols_healthy_init():
    """The share of the policies in force at the valuation date never certified.

    :mod:`~.LTC_KR_S`'s ``pols_healthy`` entering the month a point is valued at, over its
    ``pols_if`` there: the lives that pay the premium, lapse and are the only ones a first
    certification is made from.  1 on a point not yet in force, which ``Data`` requires.
    History, read from the model point; with the light and care shares it sums to 1, which
    ``Data`` holds within ``state_sum_tol``.  From ``Data.pols_healthy_init``.
    """
    return float(data.pols_healthy_init()[idx])                      # noqa: F821


def pols_light_init():
    """The share of the policies in force at the valuation date certified **below**
    ``benefit_grade``.

    :mod:`~.LTC_KR_S`'s ``pols_light`` entering the valuation month, over its ``pols_if``:
    still paying and lapsing, on an impaired mortality, and the pool progression draws
    from.  A column of its own, never rebuilt as ``1 - healthy - care``, which cancels.  0
    on a ``g6`` point, whose gate leaves no light state, and on a point not yet in force,
    each of which ``Data`` requires.  From ``Data.pols_light_init``.
    """
    return float(data.pols_light_init()[idx])                        # noqa: F821


def pols_care_init():
    """The share of the policies in force at the valuation date certified at or above
    ``benefit_grade``: on waiver, barred from surrender and on the care-state mortality.

    :mod:`~.LTC_KR_S`'s ``pols_care`` entering the valuation month, over its ``pols_if``.
    A column of its own: rebuilt as ``1 - healthy - light`` it cancels to 8.1e-10 of itself
    early in cover (KRLIB-SEC-PLAN.md §6.6).  0 at a ``duration_mth`` at or before the
    보장개시일, ``wait_mths``, no certification paying before it, and on a point not yet in
    force, each of which ``Data`` requires.  From ``Data.pols_care_init``.
    """
    return float(data.pols_care_init()[idx])                         # noqa: F821


def pols_dem_init():
    """The rider's ledger at the valuation instant: the share of the policies in force
    already paid the 치매진단급여금.

    :mod:`~.LTC_KR_S`'s ``pols_dem`` entering the valuation month, over its ``pols_if``.
    History no Reference gives: :mod:`~.LTC_KR_S` rebuilds it from issue on today's
    dementia basis.  0 without the rider, and on a point not yet in force, which ``Data``
    requires, and at a ``duration_mth`` of ``dementia_wait_mths`` or less, which
    :func:`proj_len` refuses: the first diagnoses are the rider's first month past its wait,
    in the ledger from the month after.  Never above the three compartments' sum by more
    than half ``check_nesting``'s tolerance (:func:`proj_len`).  From
    ``Data.pols_dem_init``.
    """
    return float(data.pols_dem_init()[idx])                          # noqa: F821


def ann_window():
    """The cohorts the point holds in the companion: ``min(n_A - 1, duration_mth - W)``.

    On a point in force with the 간병연금 attached, the months from its oldest cohort still
    in payment to its newest, each a ``z`` of ``ann_cohorts_sec.csv``: a cohort certified at
    or before the 보장개시일 voided its cover, and one ``n_A`` months or more past its
    진단확정일 took its last instalment before the valuation date.  0, clipped, on a point
    in force inside its window, and on a point not in force or without the annuity, which
    carry no cohort.
    """
    if duration_mth_init() <= 0 or not annuity_on():
        return 0
    return max(0, min(annuity_max_mths() - 1, duration_mth_init() - wait_mths()))


def ann_live_init(z):
    """The cohort ``z`` months past its 진단확정일 at the valuation instant: its lives alive
    in care then, a count.

    :mod:`~.LTC_KR_S`'s ``pols_entry_care(d - z) x care_surv(d - z, d)`` for a point valued
    at policy month ``d``, read from the companion ``ann_cohorts_sec.csv``,
    ``Data.ann_live_init``, at the point's row and ``z``, for ``z`` from 1 to
    :func:`ann_window`; 0 for any other ``z``, without a read.  Counted as the policies
    are, a count beside ``policy_count`` and never a ratio to it
    (KRLIB-SEC-PLAN.md §9 item 13).  Every survival test of the cohort from month 0 on is
    made on it, at the valuation date's care mortality: the block opening at the cohort's
    anniversary ``a`` months past its 진단확정일 is paid on
    ``ann_live_init(z) x care_surv(t_entry() + a - z, a - z)`` (:func:`ann_carried`).  It
    asks :func:`proj_len` before it reads, which refuses by name a companion that does not
    hold the point's cohorts, whoever asks, so that the array's column ``z`` is the cohort
    at that ``z``, and no read meets its padding.
    """
    if z < 1 or z > ann_window():
        return 0.0
    proj_len()
    return float(data.ann_live_init()[idx, z])                       # noqa: F821


def ann_paid_init(z):
    """The cohort ``z`` months past its 진단확정일 at the valuation instant: the lives its
    block of instalments under way is paid on, a count.

    :mod:`~.LTC_KR_S`'s ``pols_entry_care(d - z) x weight(z)``: every entrant inside the
    guarantee, ``weight`` 1, and after it those who passed the cohort's last survival test,
    ``care_surv(d - z, d - z + 12 floor(z / 12))``.  History no splice of the live count can
    give: deaths since the last test do not stop the block, so it is read from month 0 to
    the cohort's next anniversary, or to the guarantee's end (:func:`ann_carried`).  Blank
    where it is read nowhere, at a ``z`` that is a whole number of years at or past the
    guarantee, whose test is month 0's event, made on :func:`ann_live_init`; there it reads
    as NaN, ``Data.ann_paid_init``'s padding of the blank, which no formula reads.  Counted
    as the policies are, as :func:`ann_live_init` is, and at least it.  0 outside
    :func:`ann_window`, without a read, which asks :func:`proj_len` first, as
    :func:`ann_live_init` does.
    """
    if z < 1 or z > ann_window():
        return 0.0
    proj_len()
    return float(data.ann_paid_init()[idx, z])                       # noqa: F821


def ann_amount_init(z):
    """The cohort ``z`` months past its 진단확정일 at the valuation instant: its monthly
    간병연금, frozen at certification.

    :mod:`~.LTC_KR_S`'s ``ann_amount_at(d - z)``: the grade blend of ``annuity_high`` and
    ``annuity_low`` at ``max(age, sub65_age)`` at certification, times the 감액 factor of
    the certification month, both frozen then -- 「최초 진단 확정일을 기준으로 … 지급액이
    결정되며」 [S1].  One column holds both freezes, the product the instalment reads, since
    no formula reads the blend or the factor alone (KRLIB-SEC-PLAN.md §6.6, *Decided* 9).
    History: :mod:`~.LTC_KR_S` rebuilds it from today's grade table, ``red_fraction`` and
    ``disease_share``.  From ``Data.ann_amount_init``, read as :func:`ann_live_init` reads;
    0 outside :func:`ann_window`, without a read.
    """
    if z < 1 or z > ann_window():
        return 0.0
    proj_len()
    return float(data.ann_amount_init()[idx, z])                     # noqa: F821


def ann_held_init():
    """The instalments due at the valuation instant to the cohorts carried in, a count.

    The sum over :func:`ann_window` of each cohort's count then: its paid lives, or its live
    ones where its survival test falls at the instant.  No later month pays a cohort carried
    in on more, the block being paid on the same count to the next anniversary and the
    survivors of a test after it, so it bounds the count the companion adds to any month's
    instalments.  The checks whose residuals carry those instalments scale their tolerances
    by it beside ``policy_count`` (JPLIB-SEC-PLAN.md §4, *Decided at the reviews of M10, M4
    and Term's pool*: a tolerance counts every count its residual's terms carry).
    """
    total = 0.0
    for z in range(1, ann_window() + 1):
        if z < annuity_guar_mths() or z % 12 != 0:
            total += ann_paid_init(z)
        else:
            total += ann_live_init(z)
    return total


# ===== Cells: the projection frame =====


def proj_len():
    """The number of months from the valuation date to the end of the frame.

    ``end_mth() - duration_mth_init()``: 601 for the anchor cell issued at ``t = 0``, 471
    for it in force 130 months, 1 at its 만기 instant, a frame of one row whose count
    matures with no flow, and the frame from issue plus ``k`` for a point issued ``k``
    months after the valuation date.  The frame is ``t = 0, 1, ..., proj_len() - 1``;
    ``proj_len()`` is its exclusive end and the row count of :func:`result_cf`, whose last
    row is the 만기 instant.

    It refuses, raising ``ValueError`` naming the point, each in this order:

    * on every point, first, a Reference outside the domain it has on every point, so that a
      value one point refuses every point refuses, whatever the point (KRLIB-SEC-PLAN.md §4,
      after JPLIB-SEC-PLAN.md §4, *Decided at the reviews of M10, M4 and Term's pool*, *of
      M5* and *of M7*).  A bound of the contract that is not a whole number,
      ``issue_age_min``, ``issue_age_max``, ``term_age_max`` or ``instalments_max``, which
      only refusals read: no comparison with NaN holds, so at NaN each would bound nothing,
      and at an infinity it bounds nothing, or its refusal's ``int()`` raises
      ``OverflowError`` in place of the message.  ``term_age_max`` past 120, the age
      :func:`mort_rate_at_age` clamps to, a domain chosen.  ``sub65_age`` not a whole number
      of years at most ``term_age_max``, where :mod:`~.LTC_KR_S`'s table lookup raised a
      bare ``KeyError`` at 65.5; and ``dementia_wait_mths`` not a whole number of months, 0
      or more.  Each of the two is a parameter the projection computes with, six cells
      reading the first, through :func:`sub65_age_int`, and :func:`dem_inc_rate_mth` the
      second, so each is a float, 65.0 and 15.0, which the compiled model holds as set, and
      a fraction, NaN or an infinity is refused in both engines, by name, where a compiled
      int would cut a fraction and compute on the cut (JPLIB-SEC-PLAN.md §4, *Settled by
      Term's C step*).  ``roll_fwd_tol`` and ``val_tol`` not finite numbers: at infinity
      every check would pass whatever it compares, and at NaN or minus infinity each would
      fail.  The three mortality multiples, ``care_mort_mult``, ``light_mort_mult`` and
      ``dem_mort_mult``, and the progression cap, ``prog_rate_cap``, not finite numbers, 0
      or more, a domain chosen, where a cap would read an infinity as certain death, a NaN
      cap be lost and a negative multiple add lives; and ``direct_entry_share``,
      ``disease_share`` and ``red_fraction`` not numbers from 0 to 1, shares, outside which
      an entry rate or the 감액 factor would leave its range.  The three expenses, the two
      commission rates and the inflation are not refused: a value not finite reaches
      :func:`net_cf` and fails :func:`check_net_cf`, or, on a frame it does not reach,
      changes no number;
    * a point the contract does not issue: an issue age below ``issue_age_min``, 30, or
      above ``issue_age_max``, 70; a ``term_age`` above ``term_age_max``, 100, where a frame
      would outrun the contract's longest cover; an ``annuity_max_mths`` not a whole number
      of years from 12 months to ``instalments_max``, 120, and an ``annuity_guar_mths`` not a
      whole number of years at most ``annuity_max_mths``, which :mod:`~.LTC_KR_S` projected
      without a word (KRLIB-SEC-PLAN.md §6.6, *Decided* 2); and a mortality table that does
      not hold every age of the contract, ``issue_age_min`` to ``term_age_max``, where
      :mod:`~.LTC_KR_S` raised a bare ``KeyError``.  So no frame runs past the 100세만기:
      at most 841 months from an issue age of ``issue_age_min``, the contract's longest
      cover;
    * tables on which a formula of :mod:`~.LTC_KR_S`'s would raise without a name, or an
      entry rate leave its range without a word, at a whole age of the contract,
      ``issue_age_min`` to ``term_age_max``, each in the cells' own arithmetic
      (KRLIB-SEC-PLAN.md §6.6, M13's review, finding 2), in this order: *prevalence_table.csv*'s
      logistic, its exponent ``-prev_beta (x - prev_x_mid)`` past 709.782712893384, the
      largest ``math.exp`` takes, at any age ``x``, the progression reading it at the
      attained age; *incidence_table.csv*'s carry-down below ``sub65_age``, its exponent
      ``-sub65_gradient() (sub65_age - x)`` past it; on a point with the rider,
      *dementia_table.csv*'s logistic past it at ``max(x, sub65_age)``, where the rider
      reads it; the prevalence rounding to 1 at ``max(x, sub65_age)``, where the entry rates
      divide by ``1 - P``, raising ``ZeroDivisionError`` in :mod:`~.LTC_KR_S`, and on the
      rider the dementia prevalence the same; the month's entry rate from health,
      ``(inc_rate_direct_at(x) + inc_rate_light_at(x)) / 12``, past 1, where the healthy
      share would fall below 0 with :func:`check_nesting` alone failing; and on the rider
      the month's dementia rate, ``dem_inc_rate_at(x) / 12``, past 1.  Each table is the
      point's own: its sex's logistic, its gate's shares, the rider's table on the rider
      alone.  A NaN rate is not refused here: it reaches a check and fails it;
    * one whose frame ended before the valuation date, ``duration_mth`` at or past
      :func:`end_mth`, which an in-force extract should not carry.  A point valued at the
      만기 instant itself, ``end_mth() - 1``, is a frame of one row (§6.6, *Decided* 1);
    * annuity cohorts that do not hold exactly the ``z`` the point reads: ``z`` 1 to
      :func:`ann_window`, one each, and none on any other point.  ``Data`` refuses a ``z``
      that is not whole, a ``z`` twice and a ``z`` outside 1 to its point's window, so the
      count of its cohorts, ``Data.ann_cohorts_count``, is the one thing left to hold;
    * a rider's ledger above 0 at a ``duration_mth`` of ``dementia_wait_mths`` or less,
      before any diagnosis reaches it, and one above the three compartments' sum by more
      than half ``roll_fwd_tol``, the other half bounding the rounding the frame adds
      (JPLIB-SEC-PLAN.md §4, *Decided at the review of M11*), so that
      :func:`check_nesting` closes in month 0.

    Every report and check reads this cell first, so no point outside them is projected.
    They are the contract the compiled model's caches will be sized from: a frame of at most
    841 months, issued ``Data.future_horizon_mth``, 120 months, on.  A refusal prints a
    Reference as the compiled model will hold it, a rate, a share, a multiple, a tolerance,
    ``sub65_age`` and ``dementia_wait_mths`` as a float and an age or month bound as an int,
    so that the message is the same in both; the ledger's refusal inside the rider's wait
    prints the wait as the whole months it is, an int.
    """
    if not issue_age_min % 1.0 == 0.0:                               # noqa: F821
        raise ValueError(f"point_id {point_id()}: issue_age_min must be a whole number of "
                         f"years, not {float(issue_age_min)}")       # noqa: F821
    if not issue_age_max % 1.0 == 0.0:                               # noqa: F821
        raise ValueError(f"point_id {point_id()}: issue_age_max must be a whole number of "
                         f"years, not {float(issue_age_max)}")       # noqa: F821
    if not term_age_max % 1.0 == 0.0:                                # noqa: F821
        raise ValueError(f"point_id {point_id()}: term_age_max must be a whole number of "
                         f"years, not {float(term_age_max)}")        # noqa: F821
    if not instalments_max % 1.0 == 0.0:                             # noqa: F821
        raise ValueError(f"point_id {point_id()}: instalments_max must be a whole number of "
                         f"months, not {float(instalments_max)}")    # noqa: F821
    if term_age_max > 120:                                           # noqa: F821
        raise ValueError(f"point_id {point_id()}: term_age_max must be at most 120, the age "
                         f"mort_rate_at_age clamps to, not {int(term_age_max)}")  # noqa: F821
    if not (sub65_age % 1.0 == 0.0 and sub65_age <= term_age_max):   # noqa: F821
        raise ValueError(f"point_id {point_id()}: sub65_age must be a whole number of years, "
                         f"at most term_age_max, {int(term_age_max)}, not "
                         f"{float(sub65_age)}")                      # noqa: F821
    if not (dementia_wait_mths >= 0 and dementia_wait_mths % 1.0 == 0.0):  # noqa: F821
        raise ValueError(f"point_id {point_id()}: dementia_wait_mths must be a whole number "
                         f"of months, 0 or more, not {float(dementia_wait_mths)}")  # noqa: F821
    if not roll_fwd_tol - roll_fwd_tol == 0.0:                       # noqa: F821
        raise ValueError(f"point_id {point_id()}: roll_fwd_tol must be a finite number, not "
                         f"{float(roll_fwd_tol)}")                   # noqa: F821
    if not val_tol - val_tol == 0.0:                                 # noqa: F821
        raise ValueError(f"point_id {point_id()}: val_tol must be a finite number, not "
                         f"{float(val_tol)}")                        # noqa: F821
    if not (care_mort_mult >= 0.0 and care_mort_mult - care_mort_mult == 0.0):  # noqa: F821
        raise ValueError(f"point_id {point_id()}: care_mort_mult must be a finite number, 0 "
                         f"or more, not {float(care_mort_mult)}")    # noqa: F821
    if not (light_mort_mult >= 0.0                                   # noqa: F821
            and light_mort_mult - light_mort_mult == 0.0):           # noqa: F821
        raise ValueError(f"point_id {point_id()}: light_mort_mult must be a finite number, 0 "
                         f"or more, not {float(light_mort_mult)}")   # noqa: F821
    if not (dem_mort_mult >= 0.0 and dem_mort_mult - dem_mort_mult == 0.0):  # noqa: F821
        raise ValueError(f"point_id {point_id()}: dem_mort_mult must be a finite number, 0 "
                         f"or more, not {float(dem_mort_mult)}")     # noqa: F821
    if not (prog_rate_cap >= 0.0 and prog_rate_cap - prog_rate_cap == 0.0):  # noqa: F821
        raise ValueError(f"point_id {point_id()}: prog_rate_cap must be a finite number, 0 "
                         f"or more, not {float(prog_rate_cap)}")     # noqa: F821
    if not (direct_entry_share >= 0.0 and direct_entry_share <= 1.0):  # noqa: F821
        raise ValueError(f"point_id {point_id()}: direct_entry_share must be a number from 0 "
                         f"to 1, not {float(direct_entry_share)}")   # noqa: F821
    if not (disease_share >= 0.0 and disease_share <= 1.0):          # noqa: F821
        raise ValueError(f"point_id {point_id()}: disease_share must be a number from 0 to 1, "
                         f"not {float(disease_share)}")              # noqa: F821
    if not (red_fraction >= 0.0 and red_fraction <= 1.0):            # noqa: F821
        raise ValueError(f"point_id {point_id()}: red_fraction must be a number from 0 to 1, "
                         f"not {float(red_fraction)}")               # noqa: F821
    x = issue_age()
    if x < issue_age_min or x > issue_age_max:                       # noqa: F821
        raise ValueError(
            f"point_id {point_id()}: the issue age, {x}, is outside issue_age_min to "
            f"issue_age_max, {int(issue_age_min)} to {int(issue_age_max)}")  # noqa: F821
    e = term_age()
    if e > term_age_max:                                             # noqa: F821
        raise ValueError(
            f"point_id {point_id()}: the term age, {e}, is above term_age_max, "
            f"{int(term_age_max)}: a frame would outrun the contract's longest "
            f"cover")                                                # noqa: F821
    n_a = annuity_max_mths()
    if not (n_a % 12 == 0 and 12 <= n_a <= instalments_max):         # noqa: F821
        raise ValueError(
            f"point_id {point_id()}: annuity_max_mths, {n_a}, must be a whole number of "
            f"years from 12 months to instalments_max, {int(instalments_max)}")  # noqa: F821
    g = annuity_guar_mths()
    if not (g % 12 == 0 and 0 <= g <= n_a):
        raise ValueError(
            f"point_id {point_id()}: annuity_guar_mths, {g}, must be a whole number of "
            f"years, 0 to annuity_max_mths, {n_a}")
    first = data.mort_age_first()                                    # noqa: F821
    last = data.mort_age_last()                                      # noqa: F821
    if first > issue_age_min or last < term_age_max:                 # noqa: F821
        raise ValueError(
            f"point_id {point_id()}: mort_table.csv holds ages {first} to {last}, where a "
            f"frame of the contract reads every age from issue_age_min, "
            f"{int(issue_age_min)}, to term_age_max, {int(term_age_max)}")  # noqa: F821
    floor = sub65_age_int()
    beta = float(data.prev_beta()[sex_code()])                       # noqa: F821
    x_mid = float(data.prev_x_mid()[sex_code()])                     # noqa: F821
    a = issue_age_min                                                # noqa: F821
    while a <= term_age_max:                                         # noqa: F821
        arg = -beta * (a - x_mid)
        if arg > 709.782712893384:
            raise ValueError(
                f"point_id {point_id()}: prevalence_table.csv's logistic overflows at age "
                f"{int(a)}: its exponent, -prev_beta (x - prev_x_mid), is {arg!r}, past "
                f"709.782712893384, the largest exp() takes")
        a = a + 1
    gradient = sub65_gradient()
    a = issue_age_min                                                # noqa: F821
    while a <= term_age_max:                                         # noqa: F821
        arg = -gradient * (floor - a)
        if a < floor and arg > 709.782712893384:
            raise ValueError(
                f"point_id {point_id()}: incidence_table.csv's carry-down below sub65_age "
                f"overflows at age {int(a)}: its exponent, -sub65_gradient() (sub65_age - "
                f"x), is {arg!r}, past 709.782712893384, the largest exp() takes")
        a = a + 1
    rider = dementia_rider()
    if rider:
        beta = data.dem_beta()                                       # noqa: F821
        x_mid = data.dem_x_mid()                                     # noqa: F821
        a = issue_age_min                                            # noqa: F821
        while a <= term_age_max:                                     # noqa: F821
            xe = max(a, floor)
            arg = -beta * (xe - x_mid)
            if arg > 709.782712893384:
                raise ValueError(
                    f"point_id {point_id()}: dementia_table.csv's logistic overflows at "
                    f"age {int(xe)}: its exponent, -dem_beta (x - dem_x_mid), is "
                    f"{arg!r}, past 709.782712893384, the largest exp() takes")
            a = a + 1
    a = issue_age_min                                                # noqa: F821
    while a <= term_age_max:                                         # noqa: F821
        xe = max(a, floor)
        if 1.0 - prev_rate_at(xe) <= 0.0:
            raise ValueError(
                f"point_id {point_id()}: prevalence_table.csv's prevalence rounds to 1 at "
                f"age {int(xe)}, where the entry rates divide by 1 less it")
        a = a + 1
    a = issue_age_min                                                # noqa: F821
    while a <= term_age_max:                                         # noqa: F821
        xe = max(a, floor)
        if rider and 1.0 - dem_prev_at(xe) <= 0.0:
            raise ValueError(
                f"point_id {point_id()}: dementia_table.csv's prevalence rounds to 1 at age "
                f"{int(xe)}, where the dementia rate divides by 1 less it")
        a = a + 1
    a = issue_age_min                                                # noqa: F821
    while a <= term_age_max:                                         # noqa: F821
        v = inc_rate_direct_at(a) / 12.0 + inc_rate_light_at(a) / 12.0
        if v > 1.0:
            raise ValueError(
                f"point_id {point_id()}: the month's entry rate from health, "
                f"(inc_rate_direct_at + inc_rate_light_at) / 12, is {v!r} at age {int(a)}, "
                f"past 1")
        a = a + 1
    a = issue_age_min                                                # noqa: F821
    while a <= term_age_max:                                         # noqa: F821
        v = dem_inc_rate_at(a) / 12.0 if rider else 0.0
        if v > 1.0:
            raise ValueError(
                f"point_id {point_id()}: the month's dementia rate, dem_inc_rate_at / 12, "
                f"is {v!r} at age {int(a)}, past 1")
        a = a + 1
    n = end_mth() - duration_mth_init()
    if n <= 0:
        raise ValueError(
            f"point_id {point_id()}: duration_mth {duration_mth_init()} is past the end of "
            f"the frame, whose last row, the 만기 instant, is policy month "
            f"{end_mth() - 1}")
    cohorts = data.ann_cohorts_count()[idx]                          # noqa: F821
    if cohorts != ann_window():
        raise ValueError(
            f"point_id {point_id()}: ann_cohorts_sec.csv holds {cohorts} cohorts, where the "
            f"point holds one for each z from 1 to {ann_window()}: min(annuity_max_mths - "
            f"1, duration_mth - wait_mths) on a point in force with the annuity, and none "
            f"on any other")
    dem = pols_dem_init()
    if duration_mth_init() <= dementia_wait_mths and dem != 0.0:     # noqa: F821
        raise ValueError(
            f"point_id {point_id()}: pols_dem_init, {dem!r}, must be 0 at a duration_mth of "
            f"dementia_wait_mths, {int(dementia_wait_mths)}, or less: no diagnosis has "
            f"reached the rider's ledger")                           # noqa: F821
    held = (pols_healthy_init() + pols_light_init()) + pols_care_init()
    if dem - held > roll_fwd_tol / 2.0:                              # noqa: F821
        raise ValueError(
            f"point_id {point_id()}: pols_dem_init, {dem!r}, is above the three compartments' "
            f"sum, {held!r}, by more than half roll_fwd_tol, {float(roll_fwd_tol)}, where "
            f"check_nesting would fail")                             # noqa: F821
    return n


def age(t):
    """age(t): the attained **만나이** in month t, ``x + duration_mth(t) // 12``.

    On the policy clock: ``age(0)`` is the attained age at the valuation date, and the age
    steps at each policy anniversary, wherever the valuation date falls.
    """
    return issue_age() + duration_mth(t) // 12


def policy_year(t):
    """y(t): the policy year containing month t, ``duration_mth(t) // 12 + 1``.

    The **contractual** policy-year label, 1-based by convention, on the policy clock; only
    :func:`lapse_rate` reads it, the 로그-선형 lapse model being written in policy years.  0
    or less before issue, where no rate reads it.
    """
    return duration_mth(t) // 12 + 1


# ===== Cells: mortality =====


def mort_rate_at_age(x):
    """The healthy-life annual mortality of this life's sex at 만나이 ``x``.

    A **[std] Makeham-Gompertz construction** calibrated on the published 제10회 경험생명표
    65세 기대여명 [REG-R33]; the table itself is not published [REG-R34].  Read at 만나이
    without adjustment, through :mod:`~.LTC_KR_S`'s clamp to 120, the table's last age.
    From ``Data.mort_table_array``, at the sex's row, :func:`sex_code`, and the clamped age
    less the table's first, its index: ``Data.mort_age_first`` checks the table first, and
    :func:`proj_len` holds it to every age of the contract, so every age a frame reads is
    one it holds; an age below its first, which :mod:`~.LTC_KR_S` met as a bare
    ``KeyError``, and one past its last, are refused naming the point.  Keyed by the whole
    age, an int, where :mod:`~.LTC_KR_S`'s cells passed it the float of one too: an int's
    float is exact, so it reads :mod:`~.LTC_KR_S`'s rate at every age (the Space
    docstring), and the clamped age is passed through ``int`` before it indexes the table,
    so that an age modelx is passed as a whole float reads as its int, as a compiled
    ``long long`` holds it.  Keyed by age rather than by ``t`` because the morbidity
    construction evaluates the whole basis at ``sub65_age`` when the life is younger than
    that.
    """
    first = data.mort_age_first()                                    # noqa: F821
    if x < first:
        raise ValueError(f"point_id {point_id()}: mort_table.csv has no rate at age {x}")
    if min(x, 120) > data.mort_age_last():                           # noqa: F821
        raise ValueError(f"point_id {point_id()}: mort_table.csv has no rate at age "
                         f"{min(x, 120)}")
    return float(data.mort_table_array()[sex_code(), int(min(x, 120)) - first])  # noqa: F821


def mort_rate(t):
    """q(x): the healthy-life annual mortality at ``age(t)``; 0 outside the frame, where
    ``age(t)`` is not an age the policy has, before the table is read."""
    if not is_active(t):
        return 0.0
    return mort_rate_at_age(age(t))


def mort_rate_mth(t):
    """q_H(t): monthly healthy mortality, ``1 - (1 - q)^(1/12)`` **[std]**; 0 outside the
    frame."""
    return 1.0 - (1.0 - mort_rate(t)) ** (1.0 / 12.0)


def mort_rate_light(t):
    """The annual mortality of a life certified **below** the benefit threshold.

    ``light_mort_mult x q(x)``, capped at 1 with the bound second, so that a NaN stays NaN,
    with ``light_mort_mult = 1.8`` **[std]**.  No retrieved source gives a
    post-certification mortality table by grade; there is **no observed range**.  0 outside
    the frame.
    """
    return min(light_mort_mult * mort_rate(t), 1.0)                  # noqa: F821


def mort_rate_light_mth(t):
    """q_L(t): monthly light-grade mortality **[std]**; 0 outside the frame."""
    return 1.0 - (1.0 - mort_rate_light(t)) ** (1.0 / 12.0)


def mort_rate_care(t):
    """q_C(x): the annual mortality of a life in the certified care state at ``age(t)``.

    ``care_mort_mult x q(x)``, capped at 1 with the bound second, with ``care_mort_mult =
    3.0`` **[std]**, a mean certified duration of 4 to 5.5 years at 만나이 82.  It is also
    the excess-mortality term of the incidence identity in :func:`inflow_care_at`, so it
    moves the entry rate and the annuity's run-off in opposite directions at once.  The cap
    binds in frame only at a multiple of 5.85 or more.  0 outside the frame.
    """
    return min(care_mort_mult * mort_rate(t), 1.0)                   # noqa: F821


def mort_rate_care_mth(t):
    """q_C(t): monthly care-state mortality **[std]**; 0 outside the frame."""
    return 1.0 - (1.0 - mort_rate_care(t)) ** (1.0 / 12.0)


def mort_rate_dem_mth(t):
    """The monthly mortality carried by the dementia rider's own ledger **[std]**.

    ``dem_mort_mult x q(x)`` on an annual basis, capped at 1 with the bound second, with
    ``dem_mort_mult = 2.5``.  The ledger takes no lapse and no care mortality off the paid
    lives, only this, :mod:`~.LTC_KR_S`'s fourth defect, kept in both models
    (KRLIB-SEC-PLAN.md §6.6, *Decided* 6).  0 outside the frame.
    """
    return 1.0 - (1.0 - min(dem_mort_mult * mort_rate(t), 1.0)) ** (1.0 / 12.0)  # noqa: F821


# ===== Cells: lapse =====


def lapse_param(name):
    """One parameter of the lapse vector, from *lapse_table.csv*, through
    ``Data.lapse_params``, which checks the table before a value of it is read.

    An engine cell (the Space docstring), :mod:`~.LTC_KR_S`'s formula, kept for a reader
    who asks a parameter by name and for the twin identity: no projection cell calls it.
    ``Data.lapse_year1``, ``Data.lapse_completion``, ``Data.lapse_ultimate`` and
    ``Data.lapse_level_std`` hold the same four floats, which :func:`lapse_rate` reads.
    """
    return float(data.lapse_params().loc[name, "value"])             # noqa: F821


def lapse_rate(t):
    """The **annual** lapse rate in the policy year of month t.

    On the ``mujihae`` form the regulated **log-linear** principle model [REG-R27]: the
    first-year rate decays geometrically in policy year to the 0.1% convergence point in the
    year 납입완료 falls in, and the post-완납 ultimate rate is 0.8%; on the ``pyojun`` form a
    level rate at every duration, :func:`is_level_lapse`.  Read at the policy year, on the
    policy clock, from ``Data``'s four floats, :mod:`~.LTC_KR_S`'s ``lapse_param`` of each.
    0 outside the frame, where :mod:`~.LTC_KR_S`'s curve would extrapolate past its first
    year without a word.
    """
    if not is_active(t):
        return 0.0
    if is_level_lapse():
        return data.lapse_level_std()                                # noqa: F821
    y = policy_year(t)
    n = prem_period_years()
    if y > n:
        return data.lapse_ultimate()                                 # noqa: F821
    first = data.lapse_year1()                                       # noqa: F821
    last = data.lapse_completion()                                   # noqa: F821
    if n <= 1:
        return last
    return first * (last / first) ** ((y - 1) / (n - 1))


def lapse_rate_mth(t):
    """w(t): the monthly lapse rate, ``1 - (1 - lapse_rate(t))^(1/12)`` **[std]**.

    Applied to :func:`pols_healthy` and :func:`pols_light` only: a life in the care state
    is barred from surrender once the annuity has started.  0 outside the frame.
    """
    return 1.0 - (1.0 - lapse_rate(t)) ** (1.0 / 12.0)


# ===== Cells: the morbidity basis, prevalence =====


def prev_param(name):
    """One parameter of the certification-prevalence logistic for this life's sex, through
    ``Data.prevalence_params``, which checks the table before a value of it is read.

    ``prev_ceil``, ``prev_beta`` and ``prev_x_mid`` are the **[std]** parameters of the
    three-parameter logistic fitted to the five sourced 연령별 인정률 of the 2024
    노인장기요양보험 통계연보 [R4]; the file also carries the five anchors themselves.  An
    engine cell (the Space docstring), :mod:`~.LTC_KR_S`'s formula, kept for a reader who
    asks a parameter by name and for the twin identity: no projection cell calls it.
    ``Data.prev_ceil``, ``Data.prev_beta`` and ``Data.prev_x_mid`` hold the same floats by
    sex, which :func:`prev_rate_at` and :func:`prev_slope_at` read.
    """
    return float(data.prevalence_params().loc[(sex(), name), "value"])  # noqa: F821


def prev_rate_at(x):
    """P(x): the all-grade certification prevalence at 만나이 ``x``.

    A logistic in age **[std]**, ``prev_ceil / (1 + exp(-beta (x - x_mid)))``, fitted to the
    five sourced band rates [R4].  **Nothing above 88.5 is sourced, and that is where the
    claims are.**  A formula of the age, :mod:`~.LTC_KR_S`'s, its operations in its order,
    from the sex's ``Data.prev_ceil``, ``Data.prev_beta`` and ``Data.prev_x_mid``: its
    ``math.exp``, Python's own, is one of the Python calls a compiled projection cell keeps,
    admitted in this cell by the registry, wrapped in ``float(...)`` so that every local
    stays a C double; so an exponent past the largest float raises Python's own
    ``OverflowError`` here in both engines, which :func:`proj_len` refuses at every age of
    the contract first.
    """
    ceil = float(data.prev_ceil()[sex_code()])                       # noqa: F821
    beta = float(data.prev_beta()[sex_code()])                       # noqa: F821
    x_mid = float(data.prev_x_mid()[sex_code()])                     # noqa: F821
    return ceil / (1.0 + float(math.exp(-beta * (x - x_mid))))       # noqa: F821


def prev_slope_at(x):
    """P'(x): the **analytic** derivative of :func:`prev_rate_at` in age, ``beta P (1 -
    P / ceil)``, a rate per year, from the sex's ``Data.prev_ceil`` and
    ``Data.prev_beta``."""
    ceil = float(data.prev_ceil()[sex_code()])                       # noqa: F821
    beta = float(data.prev_beta()[sex_code()])                       # noqa: F821
    p = prev_rate_at(x)
    return beta * p * (1.0 - p / ceil)


def share_ge_at(grade, x):
    """s_G(x): the share of certified lives at ``grade`` or above at 만나이 ``x``.

    Linear in age between the six sourced band representative ages -- 60 for the under-65
    band, then 67, 72, 77, 82 and 88.5 -- and flat outside them [R4], read through
    ``Data.grade_shares``, which checks the table first.  A **proportion of a population**,
    never a rate.  An engine cell (the Space docstring), :mod:`~.LTC_KR_S`'s formula, of a
    grade named as text, kept for a reader and for the twin identity: no projection cell
    calls it, :func:`share_ge_g1` and :func:`share_ge_gb` reading it at the two grades the
    projection reads, from ``Data``'s arrays.
    """
    tbl = data.grade_shares().loc[grade]                             # noqa: F821
    ages = sorted(float(a) for a in tbl.index)
    if x <= ages[0]:
        return float(tbl.loc[ages[0], "share_ge"])
    if x >= ages[-1]:
        return float(tbl.loc[ages[-1], "share_ge"])
    for lo, hi in zip(ages[:-1], ages[1:]):
        if lo <= x <= hi:
            v_lo = float(tbl.loc[lo, "share_ge"])
            v_hi = float(tbl.loc[hi, "share_ge"])
            return v_lo + (v_hi - v_lo) * (x - lo) / (hi - lo)
    raise ValueError("age out of range")


def share_slope_at(grade, x):
    """s_G'(x): the slope of :func:`share_ge_at` in age, per year: the constant slope of the
    bracketing segment, zero outside the sourced range.

    An engine cell (the Space docstring), :mod:`~.LTC_KR_S`'s formula, of a grade named as
    text: no projection cell calls it, :func:`share_slope_gb` reading it at the benefit
    grade, from ``Data``'s arrays.
    """
    tbl = data.grade_shares().loc[grade]                             # noqa: F821
    ages = sorted(float(a) for a in tbl.index)
    if x < ages[0] or x >= ages[-1]:
        return 0.0
    for lo, hi in zip(ages[:-1], ages[1:]):
        if lo <= x < hi:
            v_lo = float(tbl.loc[lo, "share_ge"])
            v_hi = float(tbl.loc[hi, "share_ge"])
            return (v_hi - v_lo) / (hi - lo)
    return 0.0


def share_ge_g1(x):
    """s_G1(x): the share of certified lives at 1등급 at 만나이 ``x``, the 간병연금 blend's
    high share.

    :mod:`~.LTC_KR_S`'s ``share_ge_at("g1", x)``, its scan and its interpolation in its
    order, over ``Data.grade_band_age`` and the grade's row of ``Data.grade_share_array``,
    row 1: flat below the first band age and past the last, and linear between the two
    band ages about ``x`` otherwise, the first pair that holds it.
    """
    n = data.grade_band_count()                                      # noqa: F821
    if x <= data.grade_band_age()[0]:                                # noqa: F821
        return float(data.grade_share_array()[1, 0])                        # noqa: F821
    if x >= data.grade_band_age()[n - 1]:                            # noqa: F821
        return float(data.grade_share_array()[1, n - 1])                    # noqa: F821
    for k in range(n - 1):
        lo = float(data.grade_band_age()[k])                                # noqa: F821
        hi = float(data.grade_band_age()[k + 1])                            # noqa: F821
        if lo <= x <= hi:
            v_lo = float(data.grade_share_array()[1, k])                    # noqa: F821
            v_hi = float(data.grade_share_array()[1, k + 1])                # noqa: F821
            return v_lo + (v_hi - v_lo) * (x - lo) / (hi - lo)
    raise ValueError("age out of range")


def share_ge_gb(x):
    """s_G(x): the share of certified lives at ``benefit_grade()`` or above at 만나이 ``x``.

    :mod:`~.LTC_KR_S`'s ``share_ge_at(benefit_grade(), x)``, read as :func:`share_ge_g1`
    reads, at the benefit grade's row of ``Data.grade_share_array``, :func:`grade_code`.
    """
    g = grade_code()
    n = data.grade_band_count()                                      # noqa: F821
    if x <= data.grade_band_age()[0]:                                # noqa: F821
        return float(data.grade_share_array()[g, 0])                        # noqa: F821
    if x >= data.grade_band_age()[n - 1]:                            # noqa: F821
        return float(data.grade_share_array()[g, n - 1])                    # noqa: F821
    for k in range(n - 1):
        lo = float(data.grade_band_age()[k])                                # noqa: F821
        hi = float(data.grade_band_age()[k + 1])                            # noqa: F821
        if lo <= x <= hi:
            v_lo = float(data.grade_share_array()[g, k])                    # noqa: F821
            v_hi = float(data.grade_share_array()[g, k + 1])                # noqa: F821
            return v_lo + (v_hi - v_lo) * (x - lo) / (hi - lo)
    raise ValueError("age out of range")


def share_slope_gb(x):
    """s_G'(x): the slope of :func:`share_ge_gb` in age, per year.

    :mod:`~.LTC_KR_S`'s ``share_slope_at(benefit_grade(), x)``: the constant slope of the
    bracketing segment of ``Data.grade_band_age``, the first that holds ``x`` below its
    upper end, at the benefit grade's row of ``Data.grade_share_array``; zero outside the
    sourced range.
    """
    g = grade_code()
    n = data.grade_band_count()                                      # noqa: F821
    if x < data.grade_band_age()[0] or x >= data.grade_band_age()[n - 1]:  # noqa: F821
        return 0.0
    for k in range(n - 1):
        lo = float(data.grade_band_age()[k])                                # noqa: F821
        hi = float(data.grade_band_age()[k + 1])                            # noqa: F821
        if lo <= x < hi:
            v_lo = float(data.grade_share_array()[g, k])                    # noqa: F821
            v_hi = float(data.grade_share_array()[g, k + 1])                # noqa: F821
            return (v_hi - v_lo) / (hi - lo)
    return 0.0


def prev_care_at(x):
    """P_C(x): the prevalence of certification at or above ``benefit_grade()``,
    ``s_G(x) P(x)``."""
    return share_ge_gb(x) * prev_rate_at(x)


def prev_care_slope_at(x):
    """P_C'(x): the full derivative of :func:`prev_care_at`, by the product rule,
    ``s_G'(x) P(x) + s_G(x) P'(x)``."""
    return (share_slope_gb(x) * prev_rate_at(x)
            + share_ge_gb(x) * prev_slope_at(x))


def prev_light_at(x):
    """P_L(x): the prevalence of certification **below** ``benefit_grade()``, ``P(x) -
    P_C(x)``; exactly 0 where the gate is ``g6``, whose share ``Data`` holds at 1."""
    return prev_rate_at(x) - prev_care_at(x)


def prev_light_slope_at(x):
    """P_L'(x): the derivative of :func:`prev_light_at`, ``P'(x) - P_C'(x)``."""
    return prev_slope_at(x) - prev_care_slope_at(x)


# ===== Cells: the morbidity basis, prevalence to incidence =====


def mort_force_at(x):
    """mu_H(x): the force of healthy mortality at 만나이 ``x``, ``-ln(1 - q(x))``, the rate
    capped at 0.999999 with the bound second; Python's ``math.log``, admitted here by the
    registry."""
    return -float(math.log(1.0 - min(mort_rate_at_age(x), 0.999999)))  # noqa: F821


def mort_force_light_at(x):
    """mu_L(x): the force of mortality of a light-grade life **[std]**, its rate capped at
    0.999999 with the bound second; Python's ``math.log``, admitted here by the
    registry."""
    q = min(light_mort_mult * mort_rate_at_age(x), 0.999999)         # noqa: F821
    return -float(math.log(1.0 - q))                                 # noqa: F821


def mort_force_care_at(x):
    """mu_C(x): the force of mortality of a life in the care state **[std]**, its rate
    capped at 0.999999 with the bound second; Python's ``math.log``, admitted here by the
    registry."""
    q = min(care_mort_mult * mort_rate_at_age(x), 0.999999)          # noqa: F821
    return -float(math.log(1.0 - q))                                 # noqa: F821


def mort_force_avg_at(x):
    """mu_bar(x): the population-average force of mortality at 만나이 ``x``, ``(1 - P) mu_H
    + P_L mu_L + P_C mu_C``."""
    return ((1.0 - prev_rate_at(x)) * mort_force_at(x)
            + prev_light_at(x) * mort_force_light_at(x)
            + prev_care_at(x) * mort_force_care_at(x))


def inflow_care_at(x):
    """The gross rate of entry into the care compartment per unit of population at ``x``.

    ``P_C'(x) + P_C(x) (mu_C(x) - mu_bar(x))``, floored at zero: :mod:`~.LTC_KR_S`'s
    ``max(0.0, ...)``, its operands in its order, wherever the inflow is a number, and the
    inflow itself where it is NaN, which :mod:`~.LTC_KR_S`'s ``max`` would read as 0, so
    that a NaN reaches the checks.  The floor binds at no age 65 to 100 of either sex on
    any gate.
    """
    v = prev_care_slope_at(x) + prev_care_at(x) * (mort_force_care_at(x)
                                                   - mort_force_avg_at(x))
    return v if v != v else max(0.0, v)


def prog_rate_at(x):
    """rho(x): the annual rate at which a light-grade life progresses to the benefit grade.

    ``(1 - direct_entry_share) x inflow_C(x) / P_L(x)``, capped at ``prog_rate_cap`` with
    the bound second, and zero where the gate admits every certified life so that there is
    no light state.  The cap **binds on two shipped points**: point 4 (F55, ``g5``) in every
    month of cover and point 9 (M45, ``g4``) from policy month 492, where the identity's
    progression outruns the small light prevalence below those gates (KRLIB-SEC-PLAN.md
    §6.6, *S's own defects met*, 1).  :func:`proj_len` refuses a cap that is not a finite
    number, 0 or more, which the ``min`` would lose.
    """
    pl = prev_light_at(x)
    if pl <= 1e-12:
        return 0.0
    return min((1.0 - direct_entry_share) * inflow_care_at(x) / pl,  # noqa: F821
               prog_rate_cap)                                        # noqa: F821


def inc_rate_direct_at(x):
    """i_D(x): the annual rate of **direct** entry into the care state from health.

    ``direct_entry_share x inflow_C(x) / (1 - P(x))`` where there is a light state, and the
    whole inflow where the gate leaves none.  Below ``sub65_age`` the rate is carried down
    from its value there on :func:`sub65_factor_at`, the whole basis read at ``xe =
    max(x, sub65_age)``, :mod:`~.LTC_KR_S`'s ``max(float(x), float(sub65_age))``, the same
    whole number as an int.  The divisor is 0 where the prevalence rounds to 1, which
    :func:`proj_len` refuses at every age of the contract; it is tested first, raising
    Python's words, ``float division by zero``, where a compiled division by a C double
    says ``float division``, so that both engines raise :mod:`~.LTC_KR_S`'s error at any
    age a cell is asked at.
    """
    xe = max(x, sub65_age_int())
    pl = prev_light_at(xe)
    share = direct_entry_share if pl > 1e-12 else 1.0                # noqa: F821
    inflow = share * inflow_care_at(xe)
    divisor = 1.0 - prev_rate_at(xe)
    if divisor == 0.0:
        raise ZeroDivisionError("float division by zero")
    return inflow / divisor * sub65_factor_at(x)


def inc_rate_light_at(x):
    """i_L(x): the annual rate of entry from health into a grade below the threshold.

    ``[P_L'(x) + P_L(x) (rho(x) + mu_L(x) - mu_bar(x))] / (1 - P(x))``, floored at zero as
    :mod:`~.LTC_KR_S` floors it, its operands in its order wherever the inflow is a number
    and the inflow itself where it is NaN, and carried below ``sub65_age`` on
    :func:`sub65_factor_at` like the direct rate.  Exactly 0 on ``g6``.  Its divisor is
    tested first, as :func:`inc_rate_direct_at`'s is, raising Python's words.
    """
    xe = max(x, sub65_age_int())
    inflow = (prev_light_slope_at(xe)
              + prev_light_at(xe) * (prog_rate_at(xe) + mort_force_light_at(xe)
                                     - mort_force_avg_at(xe)))
    floored = inflow if inflow != inflow else max(0.0, inflow)
    divisor = 1.0 - prev_rate_at(xe)
    if divisor == 0.0:
        raise ZeroDivisionError("float division by zero")
    return floored / divisor * sub65_factor_at(x)


def disclosed_inc_at(x):
    """The disclosed 예정위험률 for a combined 1·2등급 benefit at 만나이 ``x``.

    The sum of the 요양(1등급) and 요양(2등급) 발생률 of the one carrier that publishes
    them [S1], log-linearly graduated between the quoted ages and extrapolated on the end
    gradients, read from ``Data.inc_table_age`` and ``Data.inc_table_rate`` at the sex's
    row, :mod:`~.LTC_KR_S`'s scan and its arithmetic in its order: the lowest two ages at
    or below the first, the highest two at or past the last, and otherwise the first pair
    of ages about ``x``.  A *pricing* rate, read for its gradient and its sex ratio, and
    published against the model's own by :func:`disclosed_inc_ratio_at`; no report or check
    reads it.  Its ``math.log`` and ``math.exp`` are Python's, admitted here by the
    registry.
    """
    s = sex_code()
    n = data.inc_table_count()[s]                                    # noqa: F821
    if x <= data.inc_table_age()[s, 0]:                              # noqa: F821
        k = 0
    elif x >= data.inc_table_age()[s, n - 1]:                        # noqa: F821
        k = n - 2
    else:
        k = 0
        while not (data.inc_table_age()[s, k] <= x                   # noqa: F821
                   and x <= data.inc_table_age()[s, k + 1]):         # noqa: F821
            k = k + 1
    a = float(data.inc_table_age()[s, k])                            # noqa: F821
    b = float(data.inc_table_age()[s, k + 1])                        # noqa: F821
    r_a = float(data.inc_table_rate()[s, k])                         # noqa: F821
    r_b = float(data.inc_table_rate()[s, k + 1])                     # noqa: F821
    g = float(math.log(r_b / r_a)) / (b - a)                         # noqa: F821
    return r_a * float(math.exp(g * (x - a)))                        # noqa: F821


def sub65_gradient():
    """The log-gradient of the disclosed 예정위험률 per year of age, for this life's sex.

    ``ln(i(hi) / i(lo)) / (hi - lo)`` over the table's lowest and highest ages, 40 and 60,
    on the combined 1·2등급 rate: 0.1222 for men and 0.1648 for women [S1].  From
    ``Data.sub65_gradient``, at the sex, :mod:`~.LTC_KR_S`'s formula computed there with
    Python's ``math.log``.  ``Data`` holds each sex to two ages or more and each rate above
    0, where :mod:`~.LTC_KR_S` divided by zero.
    """
    return float(data.sub65_gradient()[sex_code()])                  # noqa: F821


def sub65_age_int():
    """``sub65_age``, the age below which the entry rates are carried down, as an int, the
    whole age every cell of an age reads it as.

    ``sub65_age`` is a float Reference, 65.0, a parameter the projection computes with,
    which :func:`proj_len` refuses when it is not a whole number, in both engines, as it
    refuses a fraction or a value not finite of any Reference (JPLIB-SEC-PLAN.md §4,
    *Settled by Term's C step*).  So its int is the same number, and the cells of an age
    read it here, once a point, the cell being cached: ``int`` of a double, the one the
    model keeps, a Python int converted back to a C ``long long`` compiled, since Cython
    will not pass a ``double`` where an age-keyed cell takes its ``long long``.
    :func:`proj_len` reads it after its refusal of ``sub65_age``; asked first on a value
    not finite, it raises Python's own ``ValueError`` or ``OverflowError`` in both engines.
    """
    return int(sub65_age)                                            # noqa: F821


def sub65_factor_at(x):
    """The factor carrying the entry rates below ``sub65_age``, ``exp(-g (sub65_age -
    x))``; 1 at ``sub65_age`` and over **[std]**, at its whole age,
    :func:`sub65_age_int`.  Python's ``math.exp``, admitted here by the registry."""
    if x >= sub65_age_int():
        return 1.0
    return float(math.exp(-sub65_gradient() * (sub65_age_int() - x)))  # noqa: F821


def disclosed_inc_ratio_at(x):
    """The model's own first-entry rate at ``x`` over the disclosed 예정위험률 at ``x``.

    ``i_D(x) + P_L(xe) rho(xe) sub65_factor_at(x) / (1 - P_C(xe))`` over
    :func:`disclosed_inc_at`, the whole basis read at ``xe = max(x, sub65_age)``: roughly
    one fifth at ages 40 to 60, the largest single uncertainty in the model, published
    rather than hidden.  No report or check reads it.  Each divisor is tested first, raising
    Python's words where it is 0, as :func:`inc_rate_direct_at`'s is: the disclosed rate's
    graduation can underflow to 0 at an age far from its ages.
    """
    xe = max(x, sub65_age_int())
    direct = inc_rate_direct_at(x)
    progressed = prev_light_at(xe) * prog_rate_at(xe) * sub65_factor_at(x)
    divisor = 1.0 - prev_care_at(xe)
    if divisor == 0.0:
        raise ZeroDivisionError("float division by zero")
    model_rate = direct + progressed / divisor
    disclosed = disclosed_inc_at(x)
    if disclosed == 0.0:
        raise ZeroDivisionError("float division by zero")
    return model_rate / disclosed


def inc_rate_direct(t):
    """i_D: the annual direct-entry rate into the care state in month t, at ``age(t)``; 0
    outside the frame, before any table is read."""
    if not is_active(t):
        return 0.0
    return inc_rate_direct_at(age(t))


def inc_rate_light(t):
    """i_L: the annual entry rate into a light grade in month t; 0 outside the frame."""
    if not is_active(t):
        return 0.0
    return inc_rate_light_at(age(t))


def prog_rate(t):
    """rho: the annual progression rate from a light grade to the benefit grade in month t;
    0 outside the frame."""
    if not is_active(t):
        return 0.0
    return prog_rate_at(age(t))


def inc_rate_direct_mth(t):
    """The monthly direct-entry rate, ``i_D / 12`` **[std]**, uniform within the policy
    year."""
    return inc_rate_direct(t) / 12.0


def inc_rate_light_mth(t):
    """The monthly light-grade entry rate, ``i_L / 12`` **[std]**."""
    return inc_rate_light(t) / 12.0


def prog_rate_mth(t):
    """The monthly progression rate, ``rho / 12`` **[std]**."""
    return prog_rate(t) / 12.0


# ===== Cells: the dementia rider's own basis =====


def dem_param(name):
    """One parameter of the dementia-prevalence logistic, from *dementia_table.csv*, through
    ``Data.dementia_params``, which checks the table before a value of it is read.

    An engine cell (the Space docstring), :mod:`~.LTC_KR_S`'s formula, kept for a reader
    who asks a parameter by name and for the twin identity: no projection cell calls it.
    ``Data.dem_ceil``, ``Data.dem_beta``, ``Data.dem_x_mid`` and ``Data.dem_factor``, by
    sex, hold the same floats, which :func:`dem_prev_at` and :func:`dem_prev_slope_at`
    read.
    """
    return float(data.dementia_params().loc[name, "value"])          # noqa: F821


def dem_prev_at(x):
    """The prevalence of dementia at CDR 1 or above at 만나이 ``x``, for this life's sex.

    A logistic **[std]** fitted to the five sourced band prevalences of the 2023
    치매역학조사 [R7], times the sourced 65+ sex factor, the sex's ``Data.dem_factor``.
    ``Data`` holds each factor times the ceiling at 1 or less, so that the prevalence stays
    below 1.  Python's ``math.exp``, admitted here by the registry, as in
    :func:`prev_rate_at`.
    """
    ceil = data.dem_ceil()                                           # noqa: F821
    beta = data.dem_beta()                                           # noqa: F821
    x_mid = data.dem_x_mid()                                         # noqa: F821
    factor = float(data.dem_factor()[sex_code()])                    # noqa: F821
    return factor * ceil / (1.0 + float(math.exp(-beta * (x - x_mid))))  # noqa: F821


def dem_prev_slope_at(x):
    """The analytic derivative of :func:`dem_prev_at` in age."""
    ceil = data.dem_ceil()                                           # noqa: F821
    beta = data.dem_beta()                                           # noqa: F821
    factor = float(data.dem_factor()[sex_code()])                    # noqa: F821
    p = dem_prev_at(x) / factor
    return factor * beta * p * (1.0 - p / ceil)


def dem_inc_rate_at(x):
    """The annual rate of a first CDR 1 이상 diagnosis at 만나이 ``x``.

    The same prevalence-to-incidence identity the certification basis uses, with the
    dementia state's own excess mortality in it, its rate capped at 0.999999 with the bound
    second and the inflow floored at 0 as :mod:`~.LTC_KR_S` floors it, its operands in its
    order wherever the inflow is a number and the inflow itself where it is NaN; carried
    below ``sub65_age`` on :func:`sub65_factor_at`.  Python's ``math.log``, admitted here
    by the registry; the divisor tested first, raising Python's words, as
    :func:`inc_rate_direct_at`'s is.
    """
    xe = max(x, sub65_age_int())
    p = dem_prev_at(xe)
    q = min(dem_mort_mult * mort_rate_at_age(xe), 0.999999)          # noqa: F821
    mu_d = -float(math.log(1.0 - q))                                 # noqa: F821
    mu_h = mort_force_at(xe)
    mu_bar = (1.0 - p) * mu_h + p * mu_d
    inflow = dem_prev_slope_at(xe) + p * (mu_d - mu_bar)
    floored = inflow if inflow != inflow else max(0.0, inflow)
    divisor = 1.0 - p
    if divisor == 0.0:
        raise ZeroDivisionError("float division by zero")
    return floored / divisor * sub65_factor_at(x)


def dem_inc_rate_mth(t):
    """The monthly rate of a first CDR 1 이상 diagnosis in month t **[std]**.

    Zero unless the rider is attached, zero while ``duration_mth(t)`` is below
    ``dementia_wait_mths``, 15, the one-year 보장개시일 plus the 90-day persistence test, on
    the policy clock, and zero outside the frame.
    """
    if (not dementia_rider() or not is_active(t)
            or duration_mth(t) < dementia_wait_mths):                # noqa: F821
        return 0.0
    return dem_inc_rate_at(age(t)) / 12.0


# ===== Cells: the compartments, as shares per policy counted =====


def pols_healthy_frac(t):
    """h(t) per policy counted: the never-certified share at the start of month t.

    :func:`pols_healthy_init` at :func:`t_entry`, 1 on a point issued at or after the
    valuation date; then :mod:`~.LTC_KR_S`'s recursion on the shares, its products in its
    order, one cell a month::

        h(t+1) = ( h(t) - n_L(t) - n_D(t) ) (1 - q_H(t)) (1 - w(t))

    The lives leaving by :func:`pols_entry_care_direct_frac` leave whether the
    certification pays or voids the cover inside the 보장개시일.  0 before :func:`t_entry`
    and outside the frame.
    """
    if t < t_entry() or not is_active(t):
        return 0.0
    if t == t_entry():
        return pols_healthy_init()
    s = t - 1
    return ((pols_healthy_frac(s) - pols_entry_light_frac(s)
             - pols_entry_care_direct_frac(s))
            * (1.0 - mort_rate_mth(s)) * (1.0 - lapse_rate_mth(s)))


def pols_light_frac(t):
    """l_L(t) per policy counted: the share certified below ``benefit_grade()``.

    :func:`pols_light_init` at :func:`t_entry`, then :mod:`~.LTC_KR_S`'s recursion on the
    shares, ``( l_L(t) + n_L(t) - n_P(t) ) (1 - q_L(t)) (1 - w(t))``.  0 before
    :func:`t_entry` and outside the frame.
    """
    if t < t_entry() or not is_active(t):
        return 0.0
    if t == t_entry():
        return pols_light_init()
    s = t - 1
    return ((pols_light_frac(s) + pols_entry_light_frac(s)
             - pols_entry_care_prog_frac(s))
            * (1.0 - mort_rate_light_mth(s)) * (1.0 - lapse_rate_mth(s)))


def pols_care_frac(t):
    """l_C(t) per policy counted: the share certified at or above ``benefit_grade()``.

    :func:`pols_care_init` at :func:`t_entry`, then :mod:`~.LTC_KR_S`'s recursion on the
    shares, ``( l_C(t) + n_C(t) ) (1 - q_C(t))``: absorbing, no lapse and no premium.  0
    before :func:`t_entry` and outside the frame.
    """
    if t < t_entry() or not is_active(t):
        return 0.0
    if t == t_entry():
        return pols_care_init()
    s = t - 1
    return (pols_care_frac(s) + pols_entry_care_frac(s)) * (1.0 - mort_rate_care_mth(s))


def pols_if_frac(t):
    """l(t) per policy counted: ``(h(t) + l_L(t)) + l_C(t)``, :mod:`~.LTC_KR_S`'s
    ``pols_act + pols_care`` on the shares; 0 before :func:`t_entry` and from ``t =
    proj_len()``."""
    return (pols_healthy_frac(t) + pols_light_frac(t)) + pols_care_frac(t)


def pols_healthy(t):
    """h(t): in force and **never certified**, at the start of month t.

    ``policy_count()`` times :func:`pols_healthy_frac`.  Premium-paying and lapse-exposed,
    on healthy mortality.
    """
    return policy_count() * pols_healthy_frac(t)


def pols_light(t):
    """l_L(t): in force and certified at a grade **below** ``benefit_grade()``.

    ``policy_count()`` times :func:`pols_light_frac`.  The contract does nothing for these
    lives, so they keep paying premium and keep lapsing, on an impaired mortality; they are
    the pool :func:`pols_entry_care_prog` draws from.
    """
    return policy_count() * pols_light_frac(t)


def pols_care(t):
    """l_C(t): in force and certified at or above ``benefit_grade()``.

    ``policy_count()`` times :func:`pols_care_frac`.  Absorbing: the 진단급여금 cannot be
    re-triggered, the 간병연금's amount is fixed at first certification and its instalments
    are metered on survival, and the premium is waived and surrender barred.
    """
    return policy_count() * pols_care_frac(t)


def pols_healthy_mid(t):
    """The never-certified count after the month's certifications, before mortality."""
    return (pols_healthy(t) - pols_entry_light(t)
            - pols_entry_care_direct(t))


def pols_light_mid(t):
    """The light-grade count after the month's certifications, before mortality."""
    return pols_light(t) + pols_entry_light(t) - pols_entry_care_prog(t)


def pols_care_mid(t):
    """The care-state count after the month's certifications, before mortality.

    The month's voided certifications are **not** here: inside the 보장개시일 window the
    benefit is 무효 and the life leaves the model, so they appear in :func:`pols_void`.
    """
    return pols_care(t) + pols_entry_care(t)


def pols_act(t):
    """The **premium-paying, lapse-exposed** population: healthy plus light-grade."""
    return pols_healthy(t) + pols_light(t)


def pols_if(t):
    """l(t): the number of policies in force at the **start** of month t, the row's weight.

    ``policy_count()`` times :func:`pols_if_frac`, healthy, light and care together, alive,
    not lapsed, not voided and not matured: ``pols_if_at(t, BEF_DECR)``.  On the frame's
    last row, the 만기 instant, it is the count that reaches the 계약해당일 at
    ``term_age``, paid **nothing**; 0 before :func:`t_entry` and from ``t = proj_len()``.
    """
    return policy_count() * pols_if_frac(t)


def pols_if_at(t, timing):
    """The number of policies in force at a point inside month t.

    ``BEF_NB``
        before the month's new business: the count carried in from ``t - 1``,
        ``pols_if_init()`` at ``t = 0``.

    ``BEF_DECR``
        l(t), after new business and before any decrement; :func:`pols_if`, the weight on
        that month's cash flows.

    ``BEF_LAPSE``
        after certification and mortality, before lapse -- the processing order is
        **certification, then mortality, then lapse** **[std order]** -- so the population
        lapses are taken from, plus the care lives that are not exposed to them.  On the
        만기 row it applies a month's mortality that :func:`pols_death`, 0 there, does not
        take, as :mod:`~.LTC_KR_S`'s does; nothing reads it.  0 outside the frame.

    ``AFT_DECR``
        after the month's decrements, which is ``BEF_NB`` of month ``t + 1``; 0 outside
        the frame.

    These are int References, 0 to 3, named as :mod:`~.LTC_KR_S`'s strings (the Space
    docstring's *Codes*), and any other raises, ``invalid timing``, the codes 4 to 7 inside
    the cache's width among them, as :mod:`~.LTC_KR_S` refuses a timing it does not know.
    """
    if timing == BEF_NB:                                             # noqa: F821
        return pols_if(t) - pols_new_biz(t)
    if timing == BEF_DECR:                                           # noqa: F821
        return pols_if(t)
    if timing == BEF_LAPSE:                                          # noqa: F821
        if not is_active(t):
            return 0.0
        return (pols_healthy_mid(t) * (1.0 - mort_rate_mth(t))
                + pols_light_mid(t) * (1.0 - mort_rate_light_mth(t))
                + pols_care_mid(t) * (1.0 - mort_rate_care_mth(t)))
    if timing == AFT_DECR:                                           # noqa: F821
        if not is_active(t):
            return 0.0
        return pols_if_at(t + 1, BEF_NB)                             # noqa: F821
    raise ValueError("invalid timing")


# ===== Cells: certifications =====


def pols_entry_light_frac(t):
    """n_L(t) per policy counted, ``h(t) i_L_m(t)`` on the shares; 0 outside cover."""
    if not in_cover(t):
        return 0.0
    return pols_healthy_frac(t) * inc_rate_light_mth(t)


def pols_entry_light(t):
    """n_L(t): expected entrants into a light grade in month t, from the never-certified
    population alone; ``policy_count()`` times :func:`pols_entry_light_frac`."""
    return policy_count() * pols_entry_light_frac(t)


def pols_entry_care_direct_frac(t):
    """n_D(t) per policy counted, ``h(t) i_D_m(t)`` on the shares; 0 outside cover."""
    if not in_cover(t):
        return 0.0
    return pols_healthy_frac(t) * inc_rate_direct_mth(t)


def pols_entry_care_direct(t):
    """n_D(t): expected **direct** entrants into the care state, the catastrophic route;
    ``policy_count()`` times :func:`pols_entry_care_direct_frac`."""
    return policy_count() * pols_entry_care_direct_frac(t)


def pols_entry_care_prog_frac(t):
    """n_P(t) per policy counted, ``l_L(t) rho_m(t)`` on the shares; 0 outside cover."""
    if not in_cover(t):
        return 0.0
    return pols_light_frac(t) * prog_rate_mth(t)


def pols_entry_care_prog(t):
    """n_P(t): expected entrants into the care state **by progression**, the dominant route
    above 65; ``policy_count()`` times :func:`pols_entry_care_prog_frac`."""
    return policy_count() * pols_entry_care_prog_frac(t)


def pols_entry_care_frac(t):
    """n_C(t) per policy counted, ``n_D(t) + n_P(t)`` on the shares from the 보장개시일, on
    the policy clock; 0 inside the window and outside cover."""
    if not in_cover(t) or duration_mth(t) < wait_mths():
        return 0.0
    return pols_entry_care_direct_frac(t) + pols_entry_care_prog_frac(t)


def pols_entry_care(t):
    """n_C(t): expected first certifications at or above the threshold that **pay**.

    ``policy_count()`` times :func:`pols_entry_care_frac`, and **zero inside the
    보장개시일 window**, policy months before ``wait_mths()``: a certification there makes
    the benefit 무효 and those lives are :func:`pols_void`.
    """
    return policy_count() * pols_entry_care_frac(t)


def pols_void(t):
    """Lives certified inside the 보장개시일 window, whose cover is void.

    ``n_D(t) + n_P(t)`` in a policy month before ``wait_mths()``: the benefit is 무효 and
    **the premiums paid for it are returned** (``claims(t, VOID)``); the contract ends.
    0 from the window's end and outside cover.
    """
    if not in_cover(t) or duration_mth(t) >= wait_mths():
        return 0.0
    return pols_entry_care_direct(t) + pols_entry_care_prog(t)


# ===== Cells: the other decrements =====


def pols_death_act(t):
    """Deaths in month t among lives that have **not** claimed: healthy and light-grade.

    These pay the **계약자적립액**: 감독규정 제7-63조제1항제1호 requires a 제3보험 contract
    to pay it on death from a cause the policy does not cover, and terminate [REG-R17]
    [REG-R25 제22조].  0 outside cover.
    """
    if not in_cover(t):
        return 0.0
    return (pols_healthy_mid(t) * mort_rate_mth(t)
            + pols_light_mid(t) * mort_rate_light_mth(t))


def pols_death_care(t):
    """Deaths in month t among lives in the certified care state; they pay **nothing**.
    0 outside cover."""
    if not in_cover(t):
        return 0.0
    return pols_care_mid(t) * mort_rate_care_mth(t)


def pols_death(t):
    """Expected deaths in month t across all three compartments."""
    return pols_death_act(t) + pols_death_care(t)


def pols_lapse(t):
    """Lapses at the end of month t, from the mortality survivors of the paying population.

    Care lives are not exposed.  What a lapse pays is :func:`cv_pp`.  0 outside cover.
    """
    if not in_cover(t):
        return 0.0
    return ((pols_healthy_mid(t) * (1.0 - mort_rate_mth(t))
             + pols_light_mid(t) * (1.0 - mort_rate_light_mth(t)))
            * lapse_rate_mth(t))


def pols_maturity(t):
    """Policies reaching the 보험기간's end on the frame's last row, the 만기 instant, policy
    month ``end_mth() - 1``; nil in every other month.

    They are paid **nothing**: 「이 상품은 순수보장성보험으로 보험계약 만기시 지급받는
    금액(만기환급금)이 없습니다」.
    """
    return pols_if(t) if duration_mth(t) == end_mth() - 1 else 0.0


# ===== Cells: the dementia rider's ledger =====


def pols_dem_frac(t):
    """The rider's ledger per policy counted at the start of month t.

    :func:`pols_dem_init` at :func:`t_entry`, 0 on a point issued at or after the valuation
    date; then :mod:`~.LTC_KR_S`'s recursion on the shares, carried on the dementia
    mortality alone and held at or below :func:`pols_if_frac`: the ``min`` keeps
    :mod:`~.LTC_KR_S`'s operands, ``min(carried, bound)``, wherever the bound is a number,
    and keeps a NaN bound as NaN, which :mod:`~.LTC_KR_S`'s would read as no bound.  0
    without the rider, before :func:`t_entry` and outside the frame.
    """
    if t < t_entry() or not is_active(t) or not dementia_rider():
        return 0.0
    if t == t_entry():
        return pols_dem_init()
    s = t - 1
    carried = ((pols_dem_frac(s) + pols_entry_dem_frac(s))
               * (1.0 - mort_rate_dem_mth(s)))
    bound = pols_if_frac(t)
    return bound if bound != bound else min(carried, bound)


def pols_dem(t):
    """In force and already paid the 치매진단급여금; a first-event counter, not a compartment.

    ``policy_count()`` times :func:`pols_dem_frac`.  Once only, nested inside the in-force
    block and never added to the three compartments.  Carried on the dementia mortality
    alone, it takes no lapse and no care mortality off the paid lives, and is held at or
    below :func:`pols_if` by its ``min``, which binds on no shipped point and on a heavy
    lapse table does: then the ledger says every policy in force has been paid, and no
    further diagnosis is.  :mod:`~.LTC_KR_S`'s fourth defect, kept (KRLIB-SEC-PLAN.md §6.6,
    *Decided* 6).
    """
    return policy_count() * pols_dem_frac(t)


def pols_entry_dem_frac(t):
    """The rider's first diagnoses per policy counted, ``(l(t) - pols_dem(t)) x
    dem_inc_rate_mth(t)`` on the shares; 0 outside cover."""
    if not in_cover(t):
        return 0.0
    return (pols_if_frac(t) - pols_dem_frac(t)) * dem_inc_rate_mth(t)


def pols_entry_dem(t):
    """Expected first CDR 1 이상 diagnoses under the rider in month t; ``policy_count()``
    times :func:`pols_entry_dem_frac`.  Zero unless the rider is attached."""
    return policy_count() * pols_entry_dem_frac(t)


# ===== Cells: the 간병연금 =====


def care_surv(t, k):
    """S_C(t - k, t): survival in the care state over the ``k`` months to month t.

    The **partial product** of ``(1 - q_C(u))`` over ``u = t - k ... t - 1``, never a ratio
    of cumulative products, as in :mod:`~.LTC_KR_S`, whose ``care_surv(s, t)`` it is at ``s
    = t - k``.  Keyed by the month and the months survived where :mod:`~.LTC_KR_S` keys it by
    the entry month and the month (USLIB-SEC-PLAN.md R15), so that its cache is one C
    array, by ``t`` and by ``k`` from 0 to 108, ``12 (instalments_max // 12 - 1)``, the
    most months a survival is read over: a cohort's test is at most 108 months past its
    진단확정일, and a cohort carried in is read at most 107 months past the valuation
    instant.  The product is :mod:`~.LTC_KR_S`'s, factor for factor and in its order:
    ``care_surv(t - 1, k - 1)``, :mod:`~.LTC_KR_S`'s ``care_surv(s, t - 1)``, times the
    month's factor; and 1 at ``k`` 0 or less, where :mod:`~.LTC_KR_S`'s is 1 at ``t <= s``.
    Both months are on the valuation clock.  A cohort carried in is carried from the
    valuation instant, ``t - k = t_entry()``, its survival before it being in its opening
    counts.  Every formula asks it at ``t - k`` the row's first month on the books or
    later; asked at more months survived than ``t``, it recurses to a month below 0, which
    modelx computes and the compiled cache does not hold, raising ``IndexError``.
    """
    if k <= 0:
        return 1.0
    return care_surv(t - 1, k - 1) * (1.0 - mort_rate_care_mth(t - 1))


def red_factor(t):
    """r(t): the 감액 factor applying to a certification dated in month t.

    ``1`` from policy month ``red_mths()`` on, on the policy clock; before that ``1 - (1 -
    red_fraction) x disease_share``, a 질병-caused certification paid at ``red_fraction`` =
    50% and an 상해/재해-caused one in full [S1], with ``disease_share`` = 0.95 **[std]**.
    Frozen at first certification for the whole life of the annuity (:func:`ann_amount_at`);
    a cohort carried in carries its own, in :func:`ann_amount_init`.
    """
    if duration_mth(t) >= red_mths():
        return 1.0
    return 1.0 - (1.0 - red_fraction) * disease_share                # noqa: F821


def ann_amount_at(s):
    """A(s): the monthly 간병연금 of the cohort first certified in month s, frozen at entry.

    The blend of ``annuity_high()`` at 1등급 and ``annuity_low()`` at every other grade
    inside the gate, weighted by the **age-specific** grade shares at ``max(age(s),
    sub65_age)``, times the 감액 factor at ``s``: :mod:`~.LTC_KR_S`'s ``share_ge_at("g1",
    x)`` and ``share_ge_at(benefit_grade(), x)``, :func:`share_ge_g1` and
    :func:`share_ge_gb` here, at the whole age.  A cohort certified before the valuation
    date carries its own, :func:`ann_amount_init`, which today's tables need not rebuild.
    0 without the annuity and outside cover.  Keyed by ``s``, a month on the valuation
    clock, as :mod:`~.LTC_KR_S`'s is, its cache ``t``'s size.
    """
    if not annuity_on() or not in_cover(s):
        return 0.0
    x = max(age(s), sub65_age_int())
    s_g1 = share_ge_g1(x)
    s_gb = share_ge_gb(x)
    blended = (s_g1 * annuity_high() + (s_gb - s_g1) * annuity_low()) / s_gb
    return blended * red_factor(s)


def ann_carried(t, z):
    """The 간병연금 instalments due in month t to the cohort the valuation date carries at
    ``z``, a count.

    The cohort is ``u = t - t_entry() + z`` months past its 진단확정일 in month t.  Inside the
    guarantee, ``u < annuity_guar_mths()``, its block is paid on every entrant,
    :func:`ann_paid_init`; after it, on the survivors of its test at the anniversary ``a =
    12 floor(u / 12)``: where that test fell before the valuation instant, ``a < z``, the
    paid count again, and where it fell at or after it, its live count carried from the
    instant on the valuation date's care mortality, ``ann_live_init(z) x
    care_surv(t_entry() + a - z, a - z)``.  0 past the cap, outside :func:`ann_window`,
    without the annuity and outside cover.  Only a point in force holds a cohort, so
    ``t_entry()`` is 0 wherever one is read, and a formula asks it at ``t + z`` at most
    ``n_A - 1``, ``z`` at least 1: ``t`` at most 118 at the contract's 120-month cap, its
    cache 119 months by 120 ``z``, an outer size of its own.
    """
    if not annuity_on() or not in_cover(t) or z < 1 or z > ann_window():
        return 0.0
    u = t - t_entry() + z
    if u > annuity_max_mths() - 1:
        return 0.0
    if u < annuity_guar_mths():
        return ann_paid_init(z)
    a = 12 * (u // 12)
    if a < z:
        return ann_paid_init(z)
    return ann_live_init(z) * care_surv(t_entry() + a - z, a - z)


def ann_count(t):
    """The expected number of 간병연금 instalments falling due in month t.

    Instalments are **monthly**; the cohort certified in month ``s`` is paid in months ``s
    ... s + n_A - 1``, of which the first ``annuity_guar_mths()`` are guaranteed against
    death and each later block of twelve is released only by the annual survival test on the
    anniversary of the 진단확정일::

        ann_count(t) = sum over u = 0 ... n_A-1 of  n_C(t - u) x weight(u)
        weight(u)    = 1                        for u < annuity_guar_mths()
                     = S_C(t - u, t - u + 12 floor(u / 12))   otherwise

    ``u`` runs to the policy month, as :mod:`~.LTC_KR_S`'s does from issue.  Where ``t - u``
    is before the valuation instant on a point in force, the cohort is the companion's, ``z
    = t_entry() - (t - u)``, :func:`ann_carried`, added in :mod:`~.LTC_KR_S`'s order, the
    oldest last.  Nothing is paid on the 만기 row: 0 outside cover.
    """
    if not annuity_on() or not in_cover(t):
        return 0.0
    total = 0.0
    for u in range(0, min(duration_mth(t), annuity_max_mths() - 1) + 1):
        s = t - u
        if s < t_entry():
            z = t_entry() - s
            if z <= ann_window():
                total += ann_carried(t, z)
            continue
        if u < annuity_guar_mths():
            w = 1.0
        else:
            w = care_surv(s + 12 * (u // 12), 12 * (u // 12))
        total += pols_entry_care(s) * w
    return total


def ann_pay(t):
    """The 간병연금 outgo of month t, the instalment ledger valued at each cohort's own
    amount.

    The same sum as :func:`ann_count` with ``ann_amount_at(s)`` inside it, which carries the
    freeze, and each cohort carried in at its own :func:`ann_amount_init`.  0 outside cover.
    """
    if not annuity_on() or not in_cover(t):
        return 0.0
    total = 0.0
    for u in range(0, min(duration_mth(t), annuity_max_mths() - 1) + 1):
        s = t - u
        if s < t_entry():
            z = t_entry() - s
            if z <= ann_window():
                total += ann_amount_init(z) * ann_carried(t, z)
            continue
        if u < annuity_guar_mths():
            w = 1.0
        else:
            w = care_surv(s + 12 * (u // 12), 12 * (u // 12))
        total += ann_amount_at(s) * pols_entry_care(s) * w
    return total


def ann_tests(t):
    """The expected number of annual 간병연금 survival tests falling due in month t.

    One per surviving claimant on each anniversary of the 진단확정일 after the first, up to
    the cap: an **administrative event**, on which the claim-handling expense is charged.
    A cohort carried in is tested on its live count carried from the valuation instant,
    ``ann_live_init(z) x care_surv(t, t - t_entry())``, a test at the instant itself among
    them.  0 in the issue month, before which no cohort is a year old, and outside cover.
    """
    if not annuity_on() or not in_cover(t) or duration_mth(t) <= 0:
        return 0.0
    total = 0.0
    for k in range(1, annuity_max_mths() // 12):
        s = t - 12 * k
        if s < t_entry():
            z = t_entry() - s
            if z <= ann_window():
                total += ann_live_init(z) * care_surv(t, t - t_entry())
            continue
        total += pols_entry_care(s) * care_surv(t, t - s)
    return total


# ===== Cells: the 계약자적립액 and the 해약환급금 =====


def cum_prem_pp(t):
    """The cumulative office premium paid per policy by the start of month t.

    ``P x min(duration_mth(t), n_P)`` -- the premiums received in the policy months before
    month t's own, on the policy clock.  The refund on a voided cover is ``cum_prem_pp(t +
    1)``: the premium of month t is received at its start and the void recognised at its
    end, so a life voided in month t has paid every premium to ``t + 1``.
    """
    return premium_mth_pp() * min(duration_mth(t), prem_period_mths())


def prem_accum_factor(m):
    """The accumulated value at policy month ``m`` of ``m`` monthly payments of 1 in
    advance, at the point's 예정이율.

    ``(1 + j) ((1 + j)^m - 1) / j`` with ``j = (1 + prem_int_rate())^(1/12) - 1``.  Keyed
    by the **policy month**, which :func:`av_pp` passes as ``duration_mth(t)`` and
    :func:`net_prem_ratio` as ``n_P``, where :mod:`~.LTC_KR_S` keys it by its ``t``, the
    same month from issue: no valuation date moves it.  ``prem_int_rate`` is the point's
    column, the 2.0% 연단위 복리 one carrier states in a 기초서류 extract [S1], a
    2023-vintage rate written outside 보험업법 that prices a different benefit mix, carried
    per point because a block holds several vintages (KRLIB-SEC-PLAN.md §6.6, *Decided* 4).
    0 at ``m`` 0 or less.
    """
    if m <= 0:
        return 0.0
    j = (1.0 + prem_int_rate()) ** (1.0 / 12.0) - 1.0
    return (1.0 + j) * ((1.0 + j) ** m - 1.0) / j


def av_ratio_at(fraction):
    """The 계약자적립액 as a ratio to cumulative premiums, at ``fraction`` of the way from
    납입완료 to maturity.

    Linear between the four sourced anchors of *av_table.csv*, read through
    ``Data.av_anchors``, which checks the table first: **0.974** at 납입완료, 1.088 one
    third of the way on, 1.010 two thirds, and **0.000** at maturity [S2], the published
    해약환급금 미지급형 환급률 progression doubled.  The one file both models read: it has no
    per-vintage rows to carry (KRLIB-SEC-PLAN.md §6.6, *Decided* 4).

    An engine cell (the Space docstring), :mod:`~.LTC_KR_S`'s formula, of a fraction, kept
    for a reader and for the twin identity, which compares it at every fraction
    :mod:`~.LTC_KR_S` asks: no projection cell calls it.  :func:`av_pp` reads
    :func:`av_ratio_m` at the policy month instead, and :func:`net_prem_ratio` and
    :func:`check_av_continuity_resid` ``Data.av_ratio_start``, this cell's value at 0.
    """
    tbl = data.av_anchors()                                          # noqa: F821
    xs = sorted(float(v) for v in tbl.index)
    if fraction <= xs[0]:
        return float(tbl.loc[xs[0], "av_ratio"])
    if fraction >= xs[-1]:
        return float(tbl.loc[xs[-1], "av_ratio"])
    for lo, hi in zip(xs[:-1], xs[1:]):
        if lo <= fraction <= hi:
            v_lo = float(tbl.loc[lo, "av_ratio"])
            v_hi = float(tbl.loc[hi, "av_ratio"])
            return v_lo + (v_hi - v_lo) * (fraction - lo) / (hi - lo)
    raise ValueError("fraction out of range")


def av_ratio_m(m):
    """The 계약자적립액 as a ratio to cumulative premiums at policy month ``m`` of the
    run-off, :func:`av_ratio_at` at ``(m - n_P) / (end_mth() - 1 - n_P)``.

    :mod:`~.LTC_KR_S`'s ``av_ratio_at`` of the fraction :func:`av_pp` computes, keyed by the
    policy month, an int, where :mod:`~.LTC_KR_S` keyed it by the fraction, a float
    (USLIB-SEC-PLAN.md R14): the fraction is computed here as :func:`av_pp` computed it, and
    the scan and the line between the two anchors about it are :mod:`~.LTC_KR_S`'s, in its
    order, over ``Data.av_fraction`` and ``Data.av_ratio``, the anchors in the order of
    their fractions.  :func:`av_pp` reads it past 납입완료 alone, where ``m`` is above
    ``n_P``, so that the fraction's divisor is above 0.
    """
    n = prem_period_mths()
    fraction = (m - n) / (end_mth() - 1 - n)
    count = data.av_count()                                          # noqa: F821
    if fraction <= data.av_fraction()[0]:                            # noqa: F821
        return float(data.av_ratio()[0])                                    # noqa: F821
    if fraction >= data.av_fraction()[count - 1]:                    # noqa: F821
        return float(data.av_ratio()[count - 1])                            # noqa: F821
    for k in range(count - 1):
        lo = float(data.av_fraction()[k])                                   # noqa: F821
        hi = float(data.av_fraction()[k + 1])                               # noqa: F821
        if lo <= fraction <= hi:
            v_lo = float(data.av_ratio()[k])                                # noqa: F821
            v_hi = float(data.av_ratio()[k + 1])                            # noqa: F821
            return v_lo + (v_hi - v_lo) * (fraction - lo) / (hi - lo)
    raise ValueError("fraction out of range")


def net_prem_ratio():
    """The net premium as a fraction of the office premium, **derived** not assumed.

    ``av_ratio_at(0) x n_P / prem_accum_factor(n_P)``: the fraction that, accumulated at the
    point's 예정이율 over the 납입기간, reproduces the sourced 계약자적립액 at 납입완료; 0.7932
    on the anchor cell at 2.0%.  ``av_ratio_at(0)`` is ``Data.av_ratio_start``, computed
    there as :mod:`~.LTC_KR_S`'s ``av_ratio_at(0.0)`` computes it.
    """
    n = prem_period_mths()
    return data.av_ratio_start() * n / prem_accum_factor(n)          # noqa: F821


def av_pp(t):
    """AV(t): the 계약자적립액 per policy at the start of month t.

    Two branches meeting at 납입완료, on the policy clock ``m = duration_mth(t)``: up to it,
    the net premium accumulated at the point's 예정이율, ``net_prem_ratio() x P x
    prem_accum_factor(m)``; after it, the sourced run-off, ``av_ratio_at((m - n_P) /
    (end_mth() - 1 - n_P)) x P x n_P``, :func:`av_ratio_m` at ``m``, 0 at the 만기
    instant.  Payable on death from a cause the contract does not cover [REG-R17], and the
    해약환급금's base.  0 outside the frame.
    """
    if not is_active(t):
        return 0.0
    n = prem_period_mths()
    m = duration_mth(t)
    if m <= n:
        return net_prem_ratio() * premium_mth_pp() * prem_accum_factor(m)
    return av_ratio_m(m) * premium_mth_pp() * n


def surr_chg_pp(t):
    """The 해약공제액 per policy in month t, on the 표준형 form only.

    ``surr_chg_ratio() x P`` running off straight-line over the 해약공제기간, the 납입기간
    capped at ``surr_chg_years()`` [REG-R19 제7-66조제1항], on the policy clock, both the
    point's basis fixed at issue.  0 from the 해약공제기간's end and outside the frame,
    where :mod:`~.LTC_KR_S`'s run-off would extrapolate before issue.
    """
    if not is_active(t):
        return 0.0
    n_chg = 12 * min(surr_chg_years(), prem_period_years())
    m = duration_mth(t)
    if m >= n_chg:
        return 0.0
    return surr_chg_ratio() * premium_mth_pp() * (1.0 - m / n_chg)


def cv_pp(t):
    """CV(t): the 해약환급금 per policy paid on a lapse in month t.

    ``mijigeup``
        **nil for the whole 납입기간**, then 50% of the 계약자적립액 -- a cliff, not a
        curve [REG-R19].

    ``half_during``
        50% during the 납입기간, restored to the full account after it.

    ``pyojun``
        the statutory form, ``max(AV(t) - 해약공제액, 0)`` from year 1, its ``max`` value
        first as :mod:`~.LTC_KR_S` has it [REG-R19 제7-66조제1항].

    On the policy clock, the form's code :func:`cv_form_code`, 0, 1 or 2; 0 outside the
    frame.
    """
    if not is_active(t):
        return 0.0
    a = av_pp(t)
    n = prem_period_mths()
    m = duration_mth(t)
    form = cv_form_code()
    if form == 0:
        return 0.0 if m < n else 0.5 * a
    if form == 1:
        return 0.5 * a if m < n else a
    return max(a - surr_chg_pp(t), 0.0)


# ===== Cells: cash flows =====


def premiums(t):
    """Premium income at the start of month t: ``P x pols_act(t)``.

    **Not** ``P x pols_if(t)``: the 납입면제 waives the premium from the award.  Nil from
    policy month ``prem_period_mths()`` on and outside cover.
    """
    if not in_cover(t) or duration_mth(t) >= prem_period_mths():
        return 0.0
    return premium_mth_pp() * pols_act(t)


def claims(t, kind):
    """Benefit outgo at the end of month t, by ``kind``, and the seven kinds' total.

    ``LUMP``
        ``A_B r(t) n_C(t)``: the 장기요양진단급여금, **최초 1회한**, at the 감액 factor of
        the certification month.

    ``ANNUITY``
        :func:`ann_pay` -- a **living** benefit, the cohorts carried in among it.

    ``DEMENTIA``
        the 치매진단급여금 rider, once per contract.  Zero unless attached.

    ``DEATH``
        ``AV(t) x pols_death_act(t)``: the **계약자적립액** on death from a cause the
        contract does not cover [REG-R17]; deaths in the care state pay nothing.

    ``LAPSE``
        ``CV(t) x pols_lapse(t)``: the 해약환급금.

    ``VOID``
        ``cum_prem_pp(t + 1) x pols_void(t)``: every premium paid returned where a
        certification inside the 보장개시일 window makes the cover 무효.

    ``MATURITY``
        identically **zero**: there is no 만기환급금.

    ``ALL``
        the seven kinds' total, :mod:`~.LTC_KR_S`'s ``claims(t)``, whose ``kind=None`` adds
        them with an explicit left-to-right ``+``, not a ``sum``, so the total is written as
        :mod:`~.LTC_KR_S` writes it, in its order, one IEEE addition at a time in both
        engines, with no compensated loop (KRLIB-SEC-PLAN.md §6.6, *C*).

    These are int References, 0 to 7, named as :mod:`~.LTC_KR_S`'s strings (the Space
    docstring's *Codes*), and any other raises, ``invalid kind``, in cover or out, as
    :mod:`~.LTC_KR_S` refuses a kind it does not know; every kind is 0 outside cover.
    """
    if kind == ALL:                                                  # noqa: F821
        return (claims(t, LUMP) + claims(t, ANNUITY)                 # noqa: F821
                + claims(t, DEMENTIA) + claims(t, DEATH)             # noqa: F821
                + claims(t, LAPSE) + claims(t, VOID)                 # noqa: F821
                + claims(t, MATURITY))                               # noqa: F821
    if not (kind == LUMP or kind == ANNUITY or kind == DEMENTIA      # noqa: F821
            or kind == DEATH or kind == LAPSE or kind == VOID        # noqa: F821
            or kind == MATURITY):                                    # noqa: F821
        raise ValueError("invalid kind")
    if not in_cover(t):
        return 0.0
    if kind == LUMP:                                                 # noqa: F821
        return lump_amount() * red_factor(t) * pols_entry_care(t)
    if kind == ANNUITY:                                              # noqa: F821
        return ann_pay(t)
    if kind == DEMENTIA:                                             # noqa: F821
        return dementia_amount() * pols_entry_dem(t)
    if kind == DEATH:                                                # noqa: F821
        return av_pp(t) * pols_death_act(t)
    if kind == LAPSE:                                                # noqa: F821
        return cv_pp(t) * pols_lapse(t)
    if kind == VOID:                                                 # noqa: F821
        return cum_prem_pp(t + 1) * pols_void(t)
    return 0.0


def inflation_factor(t):
    """The expense inflation factor in month t: ``(1 + pi)^floor(t/12)`` **[std]**.

    On the **valuation** clock: ``t`` counts months from the valuation date, so the
    maintenance charge it inflates is in valuation-date won, whatever the policy's age, and
    every point of a block inflates alike, stepping on each anniversary of the valuation
    date (D7).  :mod:`~.LTC_KR_S`'s text, which inflated from issue on its own clock; on a
    point issued at ``t = 0`` the two are the same.  2.0% a year, the Bank of Korea's
    inflation target **[std]**.

    Written in uslib's M22 form: where the power is infinite from a finite base, which
    Python's float power refuses with ``OverflowError`` and C's ``pow`` gives as an
    infinity, the cell calls Python's own power, so that the compiled model raises as
    :mod:`~.LTC_KR_S` does; from a base that is not finite, an inflation of NaN or
    infinity, it returns the NaN or the infinity Python's power gives, in both engines.
    """
    base = 1.0 + inflation_rate                                      # noqa: F821
    n = t // 12
    factor = base ** n
    if factor - factor != 0.0 and base - base == 0.0:
        raise float.__pow__(base, n)
    return factor


def expenses(t):
    """Acquisition and maintenance expense in month t **[std]**; not claim handling.

    ``expense_acq_mths x P`` per policy issued, ``x pols_new_biz(t)``, in the issue month,
    never for a point already in force at the valuation date and not inflated, as in
    ``basiclife.BasicTerm_SE``; :mod:`~.LTC_KR_S` charges it once at its ``t = 0``, which
    on a point issued then is the count issued.  Then ``expense_maint`` per policy in force
    a month, inflating on the valuation clock, on :func:`pols_if`, lives on waiver
    included.  0 outside cover.
    """
    if not in_cover(t):
        return 0.0
    acq = expense_acq_mths * premium_mth_pp() * pols_new_biz(t)      # noqa: F821
    return acq + expense_maint * inflation_factor(t) * pols_if(t)    # noqa: F821


def claim_expenses(t):
    """The claim-handling expense of month t **[std]**.

    ``expense_claim`` per claim **event**: the first certification, each **annual**
    간병연금 survival test and a dementia diagnosis; not inflated.  0 outside cover.
    """
    if not in_cover(t):
        return 0.0
    return expense_claim * (pols_entry_care(t) + ann_tests(t)        # noqa: F821
                            + pols_entry_dem(t))


def comm_init_pp():
    """c0: the initial commission per policy issued, ``comm_init_mths x P`` **[std]**:
    7.8 months' premium, 60% of the 13-month 표준해약공제액 [REG-R29] [REG-R22]."""
    return comm_init_mths * premium_mth_pp()                         # noqa: F821


def commissions(t):
    """Commission outgo in month t **[std]**.

    The initial commission per policy issued, in the issue month, on :func:`pols_new_biz`,
    with no clawback, never for a point already in force at the valuation date; then 3.0%
    of premium income from policy month 12, on the policy clock.  0 outside cover.
    """
    if not in_cover(t):
        return 0.0
    init = comm_init_pp() * pols_new_biz(t)
    renew = comm_renewal_rate * premiums(t) if duration_mth(t) >= 12 else 0.0  # noqa: F821
    return init + renew


def net_cf(t):
    """CF(t): the net cash flow of month t, **income positive**.

    Premiums less the lump sum, the annuity, the dementia rider, the 계약자적립액 on death,
    the 해약환급금 on lapse, the premiums returned on a voided cover, acquisition and
    maintenance expense, the claim-handling expense and commission; 0 outside cover.
    """
    return (premiums(t) - claims(t, ALL) - expenses(t) - claim_expenses(t)  # noqa: F821
            - commissions(t))


# ===== Cells: checks =====


def check_pols_roll_fwd_resid(t):
    """The in-force roll-forward residual in month t; zero everywhere.

    ``pols_if(t) - pols_if_at(t + 1, BEF_NB) - deaths - lapses - voids - maturities``:
    the count carried into month ``t + 1``, before its new business, closes against the
    month's four decrements.
    """
    return (pols_if(t) - pols_if_at(t + 1, BEF_NB) - pols_death(t)  # noqa: F821
            - pols_lapse(t) - pols_void(t) - pols_maturity(t))


def check_pols_roll_fwd():
    """True when the in-force roll-forward closes in every projected month.

    Within ``roll_fwd_tol`` times ``max(policy_count(), 1)``, since the residual rounds on
    the count.
    """
    n = proj_len()
    tol = roll_fwd_tol * max(policy_count(), 1.0)                    # noqa: F821
    return all(abs(check_pols_roll_fwd_resid(t)) <= tol for t in range(n))


def check_nesting_resid(t):
    """The smallest slack in the compartment structure at month t; non-negative everywhere.

    The three compartments non-negative and adding to :func:`pols_if`, and the rider's
    ledger inside the in-force block: :mod:`~.LTC_KR_S`'s ``min`` of five slacks wherever
    each is a number, and NaN wherever one is not, so that a NaN reaches
    :func:`check_nesting`.
    """
    a = pols_healthy(t)
    b = pols_light(t)
    c = pols_care(t)
    d = pols_if(t) - pols_dem(t)
    e = -abs(pols_if(t) - pols_act(t) - pols_care(t))
    if a != a or b != b or c != c or d != d or e != e:
        return a + b + c + d + e
    return min(a, b, c, d, e)


def check_nesting():
    """True when the compartments stay non-negative and add to the in-force count.

    Within ``roll_fwd_tol`` times ``max(policy_count(), 1)``.
    """
    n = proj_len()
    tol = roll_fwd_tol * max(policy_count(), 1.0)                    # noqa: F821
    return all(check_nesting_resid(t) >= -tol for t in range(n))


def check_ann_ledger_resid(t):
    """The 간병연금 ledger residual in month t; zero everywhere.

    :func:`ann_count` less a rebuild that scans **every** month ``s`` in the window ``t -
    n_A < s <= t`` from issue and re-derives each cohort's weight from its own age, in the
    other order; a month before :func:`t_entry` on a point in force is the companion's
    cohort ``z = t_entry() - s``, its weight re-derived from its ``z``.  It catches an edit
    to :func:`ann_count`'s loop, not a wrong cohort or survival, which both read alike
    (KRLIB-SEC-PLAN.md §6.6, *S's own defects met*, 5).  0 outside cover.
    """
    if not annuity_on() or not in_cover(t):
        return 0.0
    built = 0.0
    for s in range(max(t - duration_mth(t), t - annuity_max_mths() + 1), t + 1):
        u = t - s
        if s < t_entry():
            z = t_entry() - s
            if z <= ann_window():
                a = 12 * (u // 12)
                if u < annuity_guar_mths() or a < z:
                    built += ann_paid_init(z)
                else:
                    built += ann_live_init(z) * care_surv(t_entry() + a - z, a - z)
        elif u < annuity_guar_mths():
            built += pols_entry_care(s)
        else:
            built += pols_entry_care(s) * care_surv(s + 12 * (u // 12), 12 * (u // 12))
    return ann_count(t) - built


def check_ann_ledger():
    """True when the 간병연금 ledger closes in every projected month.

    Within ``roll_fwd_tol`` times ``max(policy_count() + ann_held_init(), 1)``: the
    residual's terms carry the cohorts carried in beside the count.
    """
    n = proj_len()
    tol = roll_fwd_tol * max(policy_count() + ann_held_init(), 1.0)  # noqa: F821
    return all(abs(check_ann_ledger_resid(t)) <= tol for t in range(n))


def check_av_continuity_resid(t):
    """The residual between the two branches of :func:`av_pp` at 납입완료; zero, and zero
    elsewhere by construction.

    ``net_prem_ratio() x P x prem_accum_factor(n_P) - av_ratio_at(0) x P x n_P`` in the
    policy month of 납입완료, on the policy clock, ``av_ratio_at(0)`` being
    ``Data.av_ratio_start``.  An identity for any input, since
    :func:`net_prem_ratio` is that quotient: it guards the derivation, and fires only where
    납입완료 falls in the frame (KRLIB-SEC-PLAN.md §6.6, *S's own defects met*, 5).
    """
    n = prem_period_mths()
    if duration_mth(t) != n:
        return 0.0
    return (net_prem_ratio() * premium_mth_pp() * prem_accum_factor(n)
            - data.av_ratio_start() * premium_mth_pp() * n)          # noqa: F821


def check_av_continuity():
    """True when the 계약자적립액's two branches meet at 납입완료, within ``val_tol``, money
    per policy."""
    n = proj_len()
    return all(abs(check_av_continuity_resid(t)) <= val_tol          # noqa: F821
               for t in range(n))


def check_cv_form_resid(t):
    """The smallest slack in the surrender-value form at month t; non-negative everywhere.

    The 해약환급금 never negative and never above the 계약자적립액, and on the 미지급형 form
    **exactly nil** for the whole 납입기간, on the policy clock.  :mod:`~.LTC_KR_S`'s two
    ``min`` calls, which keep a NaN as they stand: a NaN in the value is a NaN in the first
    slack too, and one in the account in the first slack alone, and each ``min`` holds the
    NaN-able slack first, where Python's ``min`` returns it.  The 미지급형 is the form's
    code 0, :func:`cv_form_code`.
    """
    slack = min(av_pp(t) - cv_pp(t), cv_pp(t))
    if cv_form_code() == 0 and duration_mth(t) < prem_period_mths():
        slack = min(slack, -abs(cv_pp(t)))
    return slack


def check_cv_form():
    """True when the surrender-value form behaves in every projected month, within
    ``val_tol``, money per policy."""
    n = proj_len()
    return all(check_cv_form_resid(t) >= -val_tol                    # noqa: F821
               for t in range(n))


def check_net_cf_resid(t):
    """The residual between :func:`net_cf` and the published components; zero everywhere.

    ``net_cf`` less ``premiums - claims_lump - claims_annuity - claims_dementia -
    claims_death - claims_lapse - claims_void - claims_maturity - expenses - claim_expenses
    - commissions``, which are exactly the columns of :func:`result_cf`.
    """
    return net_cf(t) - (premiums(t)
                        - claims(t, LUMP) - claims(t, ANNUITY)       # noqa: F821
                        - claims(t, DEMENTIA) - claims(t, DEATH)     # noqa: F821
                        - claims(t, LAPSE) - claims(t, VOID)         # noqa: F821
                        - claims(t, MATURITY)                        # noqa: F821
                        - expenses(t) - claim_expenses(t) - commissions(t))


def check_net_cf():
    """True when the cash flow statement re-adds to :func:`net_cf` in every month.

    Within ``val_tol`` won times ``max(policy_count() + ann_held_init(), 1)``: the statement
    carries every flow of the count and the instalments of the cohorts carried in.
    """
    n = proj_len()
    tol = val_tol * max(policy_count() + ann_held_init(), 1.0)       # noqa: F821
    return all(abs(check_net_cf_resid(t)) <= tol for t in range(n))


# ===== Cells: result tables =====


def result_cf():
    """Result table of cash flows, indexed by the month from the valuation date, ``t``.

    One row per projected month over ``range(proj_len())``: row ``t`` is what happens
    **during** month ``t`` from the valuation date, the same month for every point.  The
    columns are :mod:`~.LTC_KR_S`'s: ``pols_if``, the row's weight, its paying part
    ``pols_act`` and the three compartments, the premiums, the seven claim kinds, the
    expenses, the claim-handling expense, the commission and ``net_cf``, income positive.
    ``claims_annuity`` is a **living** benefit, and ``claims_death`` the **계약자적립액**,
    not a death benefit.  The last row is the 만기 instant: an in-force count and no cash
    flow.
    """
    ts = list(range(proj_len()))
    return pd.DataFrame(                                             # noqa: F821
        {
            "pols_if": [pols_if(t) for t in ts],
            "pols_act": [pols_act(t) for t in ts],
            "pols_healthy": [pols_healthy(t) for t in ts],
            "pols_light": [pols_light(t) for t in ts],
            "pols_care": [pols_care(t) for t in ts],
            "premiums": [premiums(t) for t in ts],
            "claims_lump": [claims(t, LUMP) for t in ts],  # noqa: F821
            "claims_annuity": [claims(t, ANNUITY) for t in ts],  # noqa: F821
            "claims_dementia": [claims(t, DEMENTIA) for t in ts],  # noqa: F821
            "claims_death": [claims(t, DEATH) for t in ts],  # noqa: F821
            "claims_lapse": [claims(t, LAPSE) for t in ts],  # noqa: F821
            "claims_void": [claims(t, VOID) for t in ts],  # noqa: F821
            "claims_maturity": [claims(t, MATURITY) for t in ts],  # noqa: F821
            "expenses": [expenses(t) for t in ts],
            "claim_expenses": [claim_expenses(t) for t in ts],
            "commissions": [commissions(t) for t in ts],
            "net_cf": [net_cf(t) for t in ts],
        },
        index=pd.Index(ts, name="t"),                                # noqa: F821
    )


def result_pols():
    """Policy counts, decrement rates and per-policy values on the frame of
    :func:`result_cf`.

    :mod:`~.LTC_KR_S`'s columns with ``pols_new_biz``, the month's new business within
    ``pols_if``, second, D5's place for it.  The five rates and the two values per policy
    are read in the frame alone, 0.0 on a row before issue without a read, where
    :mod:`~.LTC_KR_S`'s report read each on every row.
    """
    ts = list(range(proj_len()))
    return pd.DataFrame(                                             # noqa: F821
        {
            "pols_if": [pols_if(t) for t in ts],
            "pols_new_biz": [pols_new_biz(t) for t in ts],
            "pols_healthy": [pols_healthy(t) for t in ts],
            "pols_light": [pols_light(t) for t in ts],
            "pols_care": [pols_care(t) for t in ts],
            "pols_dem": [pols_dem(t) for t in ts],
            "pols_entry_light": [pols_entry_light(t) for t in ts],
            "pols_entry_care": [pols_entry_care(t) for t in ts],
            "pols_death": [pols_death(t) for t in ts],
            "pols_lapse": [pols_lapse(t) for t in ts],
            "ann_count": [ann_count(t) for t in ts],
            "mort_rate": [mort_rate(t) if is_active(t) else 0.0 for t in ts],
            "lapse_rate": [lapse_rate(t) if is_active(t) else 0.0 for t in ts],
            "inc_rate_direct": [inc_rate_direct(t) if is_active(t) else 0.0 for t in ts],
            "inc_rate_light": [inc_rate_light(t) if is_active(t) else 0.0 for t in ts],
            "prog_rate": [prog_rate(t) if is_active(t) else 0.0 for t in ts],
            "av_pp": [av_pp(t) if is_active(t) else 0.0 for t in ts],
            "cv_pp": [cv_pp(t) if is_active(t) else 0.0 for t in ts],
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

LUMP = 0

ANNUITY = 1

DEMENTIA = 2

DEATH = 3

LAPSE = 4

VOID = 5

MATURITY = 6

ALL = 7

issue_age_min = 30

issue_age_max = 70

term_age_max = 100

instalments_max = 120

care_mort_mult = 3.0

light_mort_mult = 1.8

dem_mort_mult = 2.5

direct_entry_share = 0.20

prog_rate_cap = 1.0

sub65_age = 65.0

disease_share = 0.95

red_fraction = 0.50

dementia_wait_mths = 15.0

expense_acq_mths = 5.2

expense_maint = 200.0

expense_claim = 30000.0

inflation_rate = 0.02

comm_init_mths = 7.8

comm_renewal_rate = 0.03

roll_fwd_tol = 1e-12

val_tol = 1e-06

math = ("Module", "math")

pd = ("Module", "pandas")
