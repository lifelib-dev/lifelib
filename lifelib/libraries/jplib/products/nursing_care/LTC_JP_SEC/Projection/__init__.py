# modelx: pseudo-python
# This file is part of a modelx model.
# It can be imported as a Python module, but functions defined herein
# are model formulas and may not be executable as standard Python.

"""The by-policy projection of the :mod:`~.LTC_JP_SEC` model.

The Space is parameterized by ``idx``, the position of a model point in the table and in
every :mod:`~.LTC_JP_SEC.Data` vector, as ``basiclife.BasicTerm_SC`` is:
``Projection[10]`` is an ItemSpace projecting the table's eleventh row, model point 11,
:mod:`~.LTC_JP_S`'s anchor cell restated in force 240 months, and :func:`point_id` is its
label::

    >>> Projection[10].result_cf()         # one row per month from the valuation date
    >>> Projection[10].result_pols()       # the counts, the entrants and the rates
    >>> Projection[10].point_id()          # 11, the row's point_id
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

This is :mod:`~.LTC_JP_S` taught to run in force at a valuation date, as lifelib's
``basiclife.BasicTerm_SE`` extends ``basiclife.BasicTerm_S`` (JPLIB-SEC-PLAN.md §6.8), and
then made to compile, as ``basiclife.BasicTerm_SC`` is made from ``basiclife.BasicTerm_S``.
A formula of :mod:`~.LTC_JP_S` is rewritten where it depends on where the projection
starts, where it must answer for a month outside cover, where it read a policy month as
``t``, or where it would hold a per-policy value as a ratio of counts; every other formula
is :mod:`~.LTC_JP_S`'s own, the two mortality caps, with their bound second, among them.
``products/nursing_care/model-sec.md`` lists the rewritten cells with the reason for
each. Making it compile changed how each cell reads its inputs and spells its codes, and
no number: every model point attribute a projection cell uses is read as a number from a
``Data`` vector, every table as an array indexed by integers, every timing and kind is an
int code (*Codes*, below), every text column is decoded into the number a formula
branches on or multiplies by, the prevalence is read from a vector by age, and the four
cells of a grade the projection called are written inline in the cells of each limb, and
the care-state survival re-keyed by the month and the months survived (*Reporting cells*
and *The annuity ledger*).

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
most ten years later. Everything contractual reads it: the attained age
``age(t) = issue_age() + duration_mth(t) // 12``, at which the mortality table, the
prevalence logistic and the 65 gate are read; the 1-based policy year
``duration_mth(t) // 12`` plus 1, at which the lapse table is read; the 1-year
不担保期間 and the rider's 認知症診断責任開始期; and renewal commission from the second policy
year. :func:`end_mth` is :mod:`~.LTC_JP_S`'s frame from issue on that clock,
``12 (omega_age() - issue_age() + 1)``, the policy month cover ends at, the end of the
terminal age. The annuity cohorts run on neither: each counts the months since its
介護年金支払基準日.

One input reads the valuation clock instead: expense inflation, ``(1 + inflation_rate)``
to the power ``t // 12`` in :func:`inflation_factor`, stepping on each anniversary of the
valuation date, so that the maintenance charge is in valuation-date yen for every point
alike, :mod:`~.LTC_JP_S`'s own expression. Acquisition and the initial commission are
charged per policy issued, in the issue month, and not inflated, as in
``basiclife.BasicTerm_SE``, where :mod:`~.LTC_JP_S` charges them once a point at
``t = 0``, whatever its count.

On a point issued at ``t = 0`` with one policy, the count every point of
:mod:`~.LTC_JP_S`'s table carries, the two clocks coincide and this model computes what
:mod:`~.LTC_JP_S` computes: every cell the two share agrees at every argument
:mod:`~.LTC_JP_S` evaluates in its sweep, but ``pols_if_init``, now the count already in
force at the valuation date, ``model_point``, a row of another table, and
:func:`result_pols`, which gains the month's new business beside the count.
``tests/test_model_conventions_jp.py`` asserts it cell by cell.

.. rubric:: Counts

``pols_if(t)`` is the count that weights row ``t``, the active and the waived lives
together, ``pols_act(t) + care_w(t)``: ``pols_if_at(t, BEF_DECR)``, the count carried in
from ``t - 1`` (``BEF_NB``) plus the month's new business, before the month's
incidence, deaths, lapses and terminations. A point in force at the valuation date opens
with its ``policy_count``, :func:`pols_if_init`, split between the active and the waived
by its opening shares; one issued at or after the valuation date opens with none, and
takes its ``policy_count`` as new business in its issue month, every policy active. The
recursions' base is :func:`t_entry`, the first month on the books, and nothing is counted
before issue: there every count, and so every cash flow, is zero.

Each state is carried **per policy counted**, as a share of the point's ``policy_count``
that holds no count: :func:`pols_act_frac`, :func:`care_w_frac`, :func:`care_l_frac`,
:func:`care_n_frac` and :func:`care_dem_frac`, with the month's entrants and terminations
beside them, run :mod:`~.LTC_JP_S`'s recursions in its own products and order, and each
count is ``policy_count()`` times its share. So a count scaled moves no per-policy value,
and a point that counts no policy carries its ledgers as one that counts one.
:mod:`~.LTC_JP_S`'s three timings are kept, ``BEF_DECR``, ``BEF_LAPSE``, after the
month's incidence and deaths, and ``AFT_DECR``, and ``BEF_NB`` is the one running in
force adds. The counts carried past the frame are :mod:`~.LTC_JP_S`'s survivors.

.. rubric:: The opening state

A point in force carries, beside its count, what :mod:`~.LTC_JP_S` carries into the month
a point is valued at, measured at the valuation instant, the start of month 0, before
any month-0 incidence, death, lapse or termination, each a share of the policies in
force:

* :func:`pols_act_init` and :func:`care_w_init`, the active share and the share on
  waiver, which sum to 1. Neither is read from the other: a waived share rebuilt as
  ``1 - active`` cancels;
* :func:`care_l_init`, the share already paid the 介護一時金, which is history: the lump
  sum is drawn from the lives in force not yet paid it, so a paid life is never paid
  again;
* :func:`care_n_init`, :mod:`~.LTC_JP_S`'s annuity ledger, a column of its own: it is not
  the sum of the annuity cohorts, since :mod:`~.LTC_JP_S` takes a terminating cohort's
  deaths out of it twice (``model-sec.md``, S's first defect), and it enters only the pool
  new 介護年金 entrants are drawn from;
* :func:`care_dem_init`, the share already paid the 認知症一時金特約's benefit, 0 without
  the rider;
* the **annuity cohorts**, :func:`ann_coh_init`, the lives in force whose 介護年金 is in
  payment, by the months ``z`` since their 介護年金支払基準日, from 1 to
  ``12 (annuity_max() - 1)``, each a share of the policies in force, read from the
  companion ``ann_cohorts_sec.csv``. :mod:`~.LTC_JP_S` pays each cohort of the last
  ``12 (n_A - 1)`` months on its anniversaries and extinguishes the oldest, so the cohorts
  are history no scalar holds: ``z`` fixes the instalments paid, ``(z - 1) // 12 + 1``, the
  next at ``t = 12 ceil(z / 12) - z`` and the last at ``t = 12 (n_A - 1) - z``, where
  :func:`pols_term` takes the cohort out, so the companion needs no counter column;
* :func:`lapse_cum_init` and :func:`cohort_frac_init`, the issued cohort's share lapsed
  and its share in force and active, from which :func:`lapse_cum`, which the
  selective-lapse loading on incidence reads, and :func:`cohort_frac`, a chain that holds
  no count, carry on.

Each is read from the model point or its companion, never recomputed from a Reference,
which is an assumption from the valuation date on. Every cohort survives from the
valuation date on one product, ``care_surv(t, t - t_entry())``, the survival over the
``t - t_entry()`` months to ``t``, since the care-state mortality goes by attained age
and recovery is flat. The incidence needs no column: it is
the prevalence-to-incidence identity at the attained age, from the logistic and its
analytic derivative read at that age, with no difference of prevalences and no look-back.

.. rubric:: Input data

Inputs are **external files**: plain CSVs living in the model folder's parent directory,
``products/nursing_care/``, read at run time rather than stored inside the model. The
model folder therefore holds nothing but formulas — no ``_data/``, no IOSpec, no embedded
values — so a diff of the model shows logic changes only, and an input can be edited or
swapped without rewriting the model. This follows ``annuallife.TradLife_A``; contrast
``basiclife.BasicTerm_S``, which keeps its inputs *inside* the model through modelx's
IOSpec machinery.

The consequence worth knowing: **the model is not portable on its own.** Copying the
``LTC_JP_SEC`` folder without its parent's CSVs produces a model that reads and then
fails on first evaluation.

The four assumption tables are the files :mod:`~.LTC_JP_S` reads, read in place; the
model point table and the annuity cohorts are this model's own. Each table has a filename
Reference and a reader Cells, both on :mod:`~.LTC_JP_SEC.Data`, reached here through the
``data`` Reference:

======================  ==================================  ==========================
Reference               Cells                               File
======================  ==================================  ==========================
model_point_file        data.model_point_table()            model_point_table_sec.csv
ann_cohorts_file        data.ann_cohorts()                  ann_cohorts_sec.csv
mort_table_file         data.mort_table()                   mort_table.csv
lapse_table_file        data.lapse_table()                  lapse_table.csv
prevalence_file         data.prevalence_table()             prevalence_table.csv
grade_share_file        data.grade_share_table()            grade_share_table.csv
======================  ==================================  ==========================

No cell here but :func:`model_point`, a reporting cell, and the label accessors that read
through it, reads the readers' DataFrames, nor any but the engine cells
:func:`prev_param` and :func:`grade_share`. Every other reads
:mod:`~.LTC_JP_SEC.Data`'s vectors and arrays, one element at a time: a model point's
attribute at its position, ``data.issue_age()[idx]``, decoded already into the number the
formula needs, the three grades into their shares of the certified; the annuity cohorts at
the point's row and ``z``, ``data.ann_cohorts_array()[idx, z]``; the mortality table at the
sex's row and the attained age less the table's first,
``data.mort_table_array()[sex_code(), a - data.mort_age_first()]``; the lapse
table at the policy year; and the prevalence logistic's three parameters, from which
:func:`prev_rate` computes the prevalence at the attained age with Python's ``math.exp``,
the one Python call a compiled cell keeps. ``Data``'s docstring lists them.

.. rubric:: Codes

What :mod:`~.LTC_JP_S` spells as text, a timing or a kind, is here an int Reference
named as the text it replaces, so that every cell takes and returns C numbers. A call site
reads as it did, less the quotes: ``pols_if_at(t, BEF_DECR)``, ``claims(t, LUMP)``.

=============  =====  ===========================================================
Reference      Value  Meaning
=============  =====  ===========================================================
BEF_NB         0      :func:`pols_if_at`: the count carried in from month t - 1
BEF_DECR       1      :func:`pols_if_at`: that count plus month t's new business
BEF_LAPSE      2      :func:`pols_if_at`: after incidence and deaths, before lapses
AFT_DECR       3      :func:`pols_if_at`: the end of the month, after its decrements
LUMP           0      :func:`claims`: the 介護一時金
ANNUITY        1      :func:`claims`: the 介護年金
DEMENTIA       2      :func:`claims`: the 認知症一時金特約
LAPSE          3      :func:`claims`: the surrender value, nil at every duration
ALL            4      :func:`claims`: the three benefit limbs' total
=============  =====  ===========================================================

A code a cell takes indexes that cell's cache, a C array of five codes a month for
:func:`claims` and as wide for :func:`pols_if_at`, whose four timings share the width, so
codes are numbered densely from 0. Timings are numbered in the order of their instants
within the month, ``BEF_NB`` before ``BEF_DECR``, as in every SEC model, then
:mod:`~.LTC_JP_S`'s two others in its processing order; kinds in :func:`result_cf`'s
order, then ``ALL``, which is :mod:`~.LTC_JP_S`'s ``kind=None``, the explicit
left-to-right ``+`` of the three benefit limbs it writes, kept in its order. A code a cell
does not take raises, ``invalid timing`` or ``invalid kind``, timing 4 among them, inside
the width. They are References, not cells, so the symbol map below does not list them.

.. rubric:: Reporting cells

:func:`model_point`, the label accessors :func:`policy_id`, :func:`sex`,
:func:`grade_lump`, :func:`grade_annuity`, :func:`grade_waiver`, :func:`annuity_test`,
:func:`prem_mode` and :func:`prem_period_type`, and the reports :func:`result_cf` and
:func:`result_pols` return Python values, a table row, text and DataFrames, for a reader
and for the comparison with :mod:`~.LTC_JP_S`, which has every one of them but
:func:`result_pols`'s new column. No cell but these calls a label accessor or a report:
every other reads the number ``Data`` decoded from the same column instead, the sex's
row, the annuity test's flag and each grade's share. So they stay Python when the model
compiles, and every other cell returns a C ``bint``, ``long long`` or ``double``. Each
label returns text on every table ``Data`` accepts: :func:`policy_id`, the three grades
and :func:`prem_mode` ``str`` of their column, as :mod:`~.LTC_JP_S`'s do, on a column
``Data`` holds to text, refusing nothing, so that each compiles to a Python object, which
``spec_sec.py`` declares; and :func:`sex`, :func:`annuity_test` and
:func:`prem_period_type` each validate their column, as :mod:`~.LTC_JP_S`'s do, on a
column ``Data`` holds to its codes, and compile to ``str``. The four checks,
:func:`check_pols_roll_fwd`, :func:`check_nesting`, :func:`check_ann_ledger` and
:func:`check_net_cf`, are reporting cells too, which no cell calls, and each compiles to
a ``bint``, a verdict over residual cells that compile.

Five cells of a text parameter compile with C signatures and dict caches, their bodies
Python, the engine cells :func:`prev_param`, :func:`grade_share`, :func:`prev_grade`,
:func:`inc_rate` and :func:`inc_rate_mth`: :mod:`~.LTC_JP_S`'s own, kept for a reader who
asks a parameter or a grade's rate by name, and for the comparison with
:mod:`~.LTC_JP_S`, whose tests call them. A grade is text, which no int code can name,
since the waiver and the lump-sum grade are one on point 8, and a cell keyed by text
compiles with a Python dict for a cache, so the registry admits them by name, and no
projection cell calls them. Each is written inline in the cells that called it: the three
limbs' :func:`inc_rate_w`, :func:`inc_rate_l` and :func:`inc_rate_n` are
:func:`inc_rate` at the limb's grade, its operations in its order, the grade's share read
from ``Data``, :func:`grade_share_w`, :func:`grade_share_l` and :func:`grade_share_n`, and
their ``_mth`` cells :func:`inc_rate_mth` on them; and :func:`prev_rate` and
:func:`prev_slope` read the logistic's three parameters from ``Data``, which
:func:`prev_param` reads by name.

.. rubric:: Naming

Cells names follow lifelib's ``basiclife.BasicTerm_S`` wherever that model has an
analogue — ``pols_*`` for policy counts, plural nouns for cash flows, ``*_rate`` for
annual rates with ``*_rate_mth`` for their monthly counterparts, ``*_pp`` for per-policy
amounts, ``claims(t, kind)`` with a ``kind`` code, ``pols_if_at(t, timing)`` for the
within-month in-force reads. What running in force adds is named as
``basiclife.BasicTerm_SE`` names it: ``duration_mth`` read from the model point,
``policy_count``, ``pols_new_biz``, ``pols_if_at``'s ``BEF_NB`` timing, ``is_active``
and ``result_pols``'s new column. ``duration_mth_init``, the policy months completed at
the valuation date, takes ``UL_US_S``'s name; ``t_entry``, ``end_mth`` and
``cohort_frac`` are uslib's and uklib's; each opening-state cell is the cell it opens with
``_init`` added, the annuity cohorts' the notes' ``ann_coh``; and each share a count is
``policy_count()`` times is the count's name with ``_frac`` added. What compiling adds is
named as ``basiclife.BasicTerm_SC`` names it: ``idx``, ``point_id`` and the ``Data``
vectors under their columns' names; a decoded text column is the number it selects,
``sex_code`` the sex's row of the mortality table, ``is_state_test`` the annuity test's
flag, and ``grade_share_w``, ``grade_share_l`` and ``grade_share_n`` the three grades'
shares, after the notes' ``s_W``, ``s_L`` and ``s_N``. The technical notes use compact
actuarial symbols instead. The mapping is:

=========================  ==================================  ============================
Notes symbol               Cells                               Meaning
=========================  ==================================  ============================
(model point row)          model_point()                       The selected model point
(none)                     point_id()                          The model point's label
t                          (the index of result_cf)            Month from valuation, 0-based
(none)                     duration_mth_init()                 Policy months at t = 0
(none)                     duration_mth(t)                     Policy months at month t
(none)                     t_entry()                           First month on the books
(none)                     is_active(t)                        Whether month t is in cover
(none)                     end_mth()                           Policy month cover ends at
x                          issue_age()                         Issue age, 満年齢
age(t)                     age(t)                              Attained age in month t
y(t)                       policy_year(t)                      Policy year label, 1-based
(terminal age)             omega_age()                         Terminal age of the table
(sex decoded)              sex_code()                          The sex's row of the table
(horizon)                  proj_len()                          Months to the end of cover
A_L                        lump_amount()                       介護一時金額
A_N                        annuity_amount()                    基準介護年金額 per instalment
n_A                        annuity_max()                       Maximum annuity instalments
G_L, G_N, G_W              grade_lump(), grade_annuity(),      Benefit and waiver thresholds
                           grade_waiver()
s_W, s_L, s_N              grade_share_w(), grade_share_l(),   Grade shares of the certified
                           grade_share_n()
s_G                        grade_share(grade)                  The same, by grade (engine)
prev(x)                    prev_rate(t)                        All-grade prevalence
prev'(x)                   prev_slope(t)                       Its derivative in age
prev_G(x)                  prev_grade(t, grade)                Grade-G prevalence (engine)
beta, x_mid, prev_ceil     prev_param(name)                    Logistic parameters (engine)
i_G, i_G_m                 inc_rate(t, grade),                 Entry rates by grade (engine)
                           inc_rate_mth(t, grade)
k                          care_mort_mult                      Care-state mortality multiple
f_age(x)                   f_age(t)                            Sub-65 特定疾病 gate
i_W, i_L, i_N              inc_rate_w(t), inc_rate_l(t),       Annual entry rates
                           inc_rate_n(t)
i_W_m, i_L_m, i_N_m        inc_rate_w_mth(t),                  Monthly entry rates
                           inc_rate_l_mth(t),
                           inc_rate_n_mth(t)
(table)                    mort_rate_base(t)                   Table rate before mort_be_factor
(none)                     mort_rate(t)                        Best-estimate annual mortality
q_H(t)                     mort_rate_mth(t)                    Monthly healthy mortality
(none)                     mort_rate_care(t)                   Annual care-state mortality
q_C(t)                     mort_rate_care_mth(t)               Monthly care-state mortality
(table)                    lapse_rate(t)                       Annual lapse rate
w(t)                       lapse_rate_mth(t)                   Monthly lapse rate
w_cum(t)                   lapse_cum(t)                        Cumulative lapse share
(w_cum at t = 0)           lapse_cum_init()                    The share at the valuation date
(none)                     cohort_frac(t)                      Issued cohort, active
(none)                     cohort_frac_init()                  The share at the valuation date
lam, w_ref                 sel_lapse_lambda(), sel_lapse_ref   Anti-selective lapse module
rec_rate                   rec_rate(), rec_rate_mth()          Recovery out of the care state
(annuity test decoded)     is_state_test()                     The state test's flag
(none)                     policy_count()                      Policies the point stands for
act(0)                     pols_if_init()                      In force at t = 0
(none)                     pols_new_biz(t)                     Policies issued in month t
act(t)                     pols_act(t)                         Active, premium-paying lives
care_w(t)                  care_w(t)                           Entered G_W: waiver running
care_l(t)                  care_l(t)                           Entered G_L: lump sum paid
care_n(t)                  care_n(t)                           Entered G_N: annuity running
(per policy counted)       pols_act_frac(t), care_w_frac(t),   The same, as shares
                           care_l_frac(t), care_n_frac(t)
(act at t = 0)             pols_act_init()                     Active share at t = 0
(care_w at t = 0)          care_w_init()                       Waived share at t = 0
(care_l at t = 0)          care_l_init()                       Lump-paid share at t = 0
(care_n at t = 0)          care_n_init()                       Annuity ledger at t = 0
ann_coh                    ann_coh_init(z)                     Annuity cohort z at t = 0
pols_if(t)                 pols_if(t)                          act(t) + care_w(t)
(per policy counted)       pols_if_frac(t)                     The same, as a share
(intra-month timing)       pols_if_at(t, timing)               BEF_NB / BEF_DECR / ...
n_W, n_L, n_N              pols_entry_w(t), pols_entry_l(t),   Expected entrants of the month
                           pols_entry_n(t)
(per policy counted)       pols_entry_w_frac(t),               The same, as shares
                           pols_entry_l_frac(t),
                           pols_entry_n_frac(t)
(none)                     pols_death(t)                       Deaths of the month
(none)                     pols_lapse(t)                       Lapses of the month
term(t)                    pols_term(t)                        Lives extinguished by the cap
(per policy counted)       pols_term_frac(t)                   The same, as a share
S_C(t - k, t)              care_surv(t, k)                     Care-state survival, k months
                                                               to t
ann_count(t)               ann_count(t)                        Instalments due in month t
(rider)                    dem_inc_rate_mth(t)                 認知症 diagnosis rate
(rider)                    care_dem(t), care_dem_frac(t)       Paid the rider's benefit
(rider at t = 0)           care_dem_init()                     The share at t = 0
(rider)                    pols_entry_dem(t),                  認知症一時金特約 first diagnoses
                           pols_entry_dem_frac(t)
P                          premium_mth_pp()                    Monthly office premium
P x act(t)                 premiums(t)                         Premium income
A_L n_L, A_N ann_count     claims(t, kind)                     Benefit outgo by kind
ec                         claim_expenses(t)                   Claim handling expense
e(t), E0                   expenses(t)                         Maintenance and acquisition
(none)                     inflation_factor(t)                 Expense inflation factor
c0                         comm_init_pp()                      Initial commission per policy
c_r                        comm_renewal_rate                   Renewal commission rate
c0, c_r x premiums         commissions(t)                      Commission outgo
net_cf(t)                  net_cf(t)                           Net cash flow, income positive
=========================  ==================================  ============================

Three names needed care in :mod:`~.LTC_JP_S`, and keep their reasons here. The notes'
``act(t)`` is spelled :func:`pols_act`, as every policy count in the library starts
``pols_``; a bare ``*_rate`` is annual and ``*_rate_mth`` monthly, so
:func:`inc_rate_l` is the notes' annual ``i_L`` and :func:`inc_rate_l_mth` its monthly
rate; and ``term(t)`` is spelled :func:`pols_term`, a policy count, not a term of the
contract, which is whole of life.

.. rubric:: The three-state chain, and why the ledgers are nested rather than disjoint

Healthy, in care, dead, with the care state absorbing in the base run. The three care
ledgers are **cumulative first-entry counters** riding on one survival ledger, not three
disjoint compartments:

    care_n(t) <= care_l(t) <= care_w(t) <= pols_if(t)   at every t

so they must never be added together; :func:`check_nesting` asserts the ordering, and
``Data`` holds the opening shares to it, the annuity cohorts between ``care_n`` and
``care_l``. :func:`pols_entry_w` is drawn from :func:`pols_act` alone;
:func:`pols_entry_l` and :func:`pols_entry_n` from everyone in force who has not yet
reached that grade, which includes lives already in a lower care grade. Only
:func:`care_w` is a component of :func:`pols_if`, and :func:`check_pols_roll_fwd` closes
it against the month's decrements: deaths at ``q_H`` and ``q_C``, lapses of the active
population only, and the benefit-driven termination.

Premium rides on :func:`pols_act` and lapse applies to :func:`pols_act` alone, as in
:mod:`~.LTC_JP_S`: a life on waiver pays nothing and, with no 解約返戻金, has nothing to
lapse for.

.. rubric:: 認定率 is a prevalence, and the conversion has two terms

What the government publishes is a point-in-time count of certified persons, not a flow
of new certifications. In an illness-death model with no recovery the conversion is an
identity:

    i_G(x) = prev_G'(x) / (1 - prev_G(x)) + prev_G(x) (mu_C(x) - mu_H(x))

and the second term is not a refinement. :func:`inc_rate` carries both terms at the
attained age, as each limb's cell does inline, and :func:`prev_slope` is the analytic
derivative of the logistic, not a difference quotient, so running in force needs no
prevalence history: the incidence of any month is read at that month's age alone.

.. rubric:: The annuity ledger, in advance, capped, and computed as a partial product

Instalments fall on the annual anniversaries of the 介護年金支払基準日, so the cohort
entering in month ``s`` is paid in months ``s, s+12, ..., s+12(n_A - 1)`` while it
survives, the first **in advance, on the entry date**. :func:`care_surv` is a partial
product over the months from ``s`` to ``t``, never a ratio of cumulative products. It is
keyed by the month ``t`` and the months survived, ``k = t - s``, 0 to ``12 (n_A - 1)``,
where :mod:`~.LTC_JP_S` keys it ``(s, t)``: one cache, by month and by the months a
cohort has run, with each month's ``12 (n_A - 1) + 1`` chains in it, its product
:mod:`~.LTC_JP_S`'s, factor for factor and in its order (USLIB-SEC-PLAN.md R15). A
cohort that entered before the valuation date is the companion's, carried from the
valuation date on ``care_surv(t, t - t_entry())``; :func:`ann_count`, :func:`pols_term`
and :func:`check_ann_ledger_resid` read it where :mod:`~.LTC_JP_S` would read a month
before the frame. The cap binds: :func:`pols_term` is the cohort taking its last
permitted instalment, removed from ``care_n``, ``care_l``, ``care_w`` and hence from
``pols_if``.

.. rubric:: Modules that are off in the base run

As in :mod:`~.LTC_JP_S`: the state-tested annuity and its recovery decrement (point 5),
anti-selective lapse (point 8), the 認知症一時金特約 (point 6) and the 1-year 不担保期間
(point 7), each a model point column, so each in-force row carries its own.

.. rubric:: The contract's bounds

:func:`proj_len` refuses, by name, what the contract does not issue and what the tables
and References would carry past the bounds the model is sized from, each bound a
lower-case Reference a test variant can move: an issue age outside ``issue_age_min`` to
``issue_age_max``, 40 to 79, below which :mod:`~.LTC_JP_S` raises in the table and above
which it projects; a terminal age, the mortality table's last for the sex, above
``omega_age_max``, 118; and an ``annuity_max`` outside ``instalments_min`` to
``instalments_max``, 2 to 10. At one instalment :mod:`~.LTC_JP_S`'s ledger goes negative,
and at none :func:`pols_term` reads ahead. It refuses every Reference a point reads that
is not a finite number, and the monthly entry rate, which :mod:`~.LTC_JP_S` leaves
unbounded, is capped at 1 in :func:`inc_rate_mth`.

The compiled model holds each bound as a C ``long long``, the seven of ``Projection``,
``issue_age_min``, ``issue_age_max``, ``omega_age_max``, ``instalments_min``,
``instalments_max``, ``sub65_age`` and ``dementia_wait_mths``, and ``Data``'s
``future_horizon_mth``, as it holds the codes: a NaN or an infinity
cannot be set on one, and a fraction is cut as it is set, 12.5 to 12. So the refusals of a
bound that is not a whole number are modelx's alone, and the compiled model projects at
the whole number below. Its caches are sized from the bounds (``spec_sec.py``), so a
bound moved past them needs the sizes derived again and the model rebuilt: a month or a
cohort past a cache raises ``IndexError`` there.

.. rubric:: Sign convention, and the zeros that are product facts

:func:`net_cf` is **income positive**, the library-wide sign. ``claims(t, LAPSE)``
exists and returns zero, and ``result_cf()`` carries the zero column, because there is no
解約返戻金 at any duration. There is deliberately **no** ``claims_death`` and **no**
``cv_pp``: the contract pays nothing on death and has no surrender value.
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
    """The selected model point as a Series, a row of ``model_point_table_sec.csv``.

    Row ``idx`` of this model's own table, which carries the in-force interface beside
    :mod:`~.LTC_JP_S`'s columns, checked as :mod:`~.LTC_JP_SEC.Data` reads it, for a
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
    """The policy identifier of the selected model point; nothing reads it.

    A reporting cell (the Space docstring), :mod:`~.LTC_JP_S`'s, which returns ``str`` of
    the column, in modelx as compiled, where it is a Python object, which ``spec_sec.py``
    declares, since it refuses nothing.  ``Data`` refuses a ``policy_id`` that is not
    text, naming the file, the column and every point at fault, so the label is its
    point's column as the table holds it, as the compiled conventions hold every label to
    be (USLIB-SEC-PLAN.md R17).
    """
    return str(model_point()["policy_id"])


def issue_age():
    """x: the 契約年齢, the attained age at the 契約日 with the fraction discarded.

    満年齢 (*man-nenrei*), incremented at each 年単位の契約応当日.  An issue column, read
    from the model point whatever the policy's duration; :func:`proj_len` refuses one
    outside ``issue_age_min`` to ``issue_age_max``.  From ``Data.issue_age``, ``int`` of
    the column as :mod:`~.LTC_JP_S` reads it.
    """
    return int(data.issue_age()[idx])                                # noqa: F821


def sex():
    """The sex (M / F) of the insured, a rating factor and a mortality table key.

    A reporting cell (the Space docstring), :mod:`~.LTC_JP_S`'s, which returns the column
    as read, refusing any other value: no projection cell reads it here, and each reads
    ``Data``'s decode of the same column instead, :func:`sex_code`.
    """
    v = model_point()["sex"]
    if v not in ("M", "F"):
        raise ValueError("invalid sex")
    return v


def sex_code():
    """The row of the mortality table the sex selects, from ``Data.sex_code``: 0 for M,
    1 for F.

    ``Data`` decodes the ``sex`` column into the row ``Data.mort_table_array`` and
    ``Data.mort_age_last`` number the sexes by, and refuses a sex other than the two.
    """
    return int(data.sex_code()[idx])                                 # noqa: F821


def lump_amount():
    """A_L: the 介護一時金額, paid once per contract on first entry into ``grade_lump``.

    Paying it does **not** terminate the contract.  From ``Data.lump_amount``.
    """
    return float(data.lump_amount()[idx])                            # noqa: F821


def annuity_amount():
    """A_N: the 基準介護年金額, one annual 介護年金 instalment.  From
    ``Data.annuity_amount``."""
    return float(data.annuity_amount()[idx])                         # noqa: F821


def grade_lump():
    """G_L: the certification grade at or above which the lump sum is paid.

    An issue column; ``Data`` refuses a grade the grade table lacks, or out of the order
    ``grade_waiver <= grade_lump <= grade_annuity``.  A reporting cell (the Space
    docstring), :mod:`~.LTC_JP_S`'s, ``str`` of the column, which no projection cell reads:
    each reads the grade's share instead, :func:`grade_share_l`.
    """
    return str(model_point()["grade_lump"])


def grade_annuity():
    """G_N: the certification grade at or above which the 介護年金 starts.

    A reporting cell, as :func:`grade_lump` is; its share is :func:`grade_share_n`.
    """
    return str(model_point()["grade_annuity"])


def grade_waiver():
    """G_W: the certification grade at or above which 保険料払込免除 starts.

    At or **below** both benefit thresholds: that ordering creates a band of lives paying
    nothing and receiving nothing.  A reporting cell, as :func:`grade_lump` is; its share
    is :func:`grade_share_w`.
    """
    return str(model_point()["grade_waiver"])


def grade_share_w():
    """s_W: the share of the certified at the waiver grade ``G_W`` or above, from
    ``Data.grade_share_w``.

    :mod:`~.LTC_JP_S`'s ``grade_share(grade_waiver())``: ``Data`` reads it from
    *grade_share_table.csv* at the point's ``grade_waiver``, through ``Data.grade_shares``,
    which checks the table first.
    """
    return float(data.grade_share_w()[idx])                          # noqa: F821


def grade_share_l():
    """s_L: the share of the certified at the lump-sum grade ``G_L`` or above, from
    ``Data.grade_share_l``; :mod:`~.LTC_JP_S`'s ``grade_share(grade_lump())``."""
    return float(data.grade_share_l()[idx])                          # noqa: F821


def grade_share_n():
    """s_N: the share of the certified at the annuity grade ``G_N`` or above, from
    ``Data.grade_share_n``; :mod:`~.LTC_JP_S`'s ``grade_share(grade_annuity())``."""
    return float(data.grade_share_n()[idx])                          # noqa: F821


def annuity_max():
    """n_A: the maximum number of 介護年金 instalments before the contract is
    extinguished.

    An issue column; :func:`proj_len` refuses one outside ``instalments_min`` to
    ``instalments_max``, 2 to 10, and the annuity cohorts' companion holds up to
    ``12 (n_A - 1)`` cohorts a point.  From ``Data.annuity_max``.
    """
    return int(data.annuity_max()[idx])                              # noqa: F821


def annuity_test():
    """The annuity metering basis: ``survival`` or ``state``.

    ``survival``
        each instalment needs only that the insured be alive on the payment date.

    ``state``
        the instalment additionally requires the care state to persist, and a life that
        re-qualifies gets a **new** 介護年金支払基準日.  The only consumer of
        :func:`rec_rate`.

    A reporting cell (the Space docstring), :mod:`~.LTC_JP_S`'s, which returns the column
    as read, refusing any other value: no projection cell reads it here, and
    :func:`rec_rate` reads ``Data``'s decode of the same column instead,
    :func:`is_state_test`.
    """
    v = model_point()["annuity_test"]
    if v not in ("survival", "state"):
        raise ValueError("invalid annuity_test")
    return v


def is_state_test():
    """Whether the annuity test is ``state``, from ``Data.is_state_test``.

    ``Data`` decodes the ``annuity_test`` column as :mod:`~.LTC_JP_S`'s ``annuity_test()
    == "state"`` compares it, and refuses a test other than ``survival`` and ``state``.
    """
    return bool(data.is_state_test()[idx])                           # noqa: F821


def company_limb():
    """True where the 約款-defined company-basis trigger limb is written.

    Its only effect is on :func:`f_age`, the sub-65 gate.  From ``Data.company_limb``,
    ``bool`` of the column as :mod:`~.LTC_JP_S` reads it.
    """
    return bool(data.company_limb()[idx])                            # noqa: F821


def dementia_rider():
    """True where the 認知症一時金特約 is attached.  From ``Data.dementia_rider``."""
    return bool(data.dementia_rider()[idx])                          # noqa: F821


def dementia_amount():
    """The 認知症診断一時金 amount of the rider, paid once per contract.  From
    ``Data.dementia_amount``."""
    return float(data.dementia_amount()[idx])                        # noqa: F821


def mci_fraction():
    """The 軽度認知障害 (MCI) limb as a fraction of :func:`dementia_amount`.  From
    ``Data.mci_fraction``."""
    return float(data.mci_fraction()[idx])                           # noqa: F821


def waiting_1y():
    """True where the 1-year 不担保期間 of the simplified-underwriting design applies.
    From ``Data.waiting_1y``."""
    return bool(data.waiting_1y()[idx])                              # noqa: F821


def waiting_mths():
    """The 不担保期間 in policy months: 12 where :func:`waiting_1y`, otherwise 0.

    Read on the policy clock: :func:`inc_rate_mth` is zero while ``duration_mth(t)`` is
    below it, so a policy in force past its 不担保期間 at the valuation date has none
    left.
    """
    return 12 if waiting_1y() else 0


def sel_lapse_lambda():
    """lam: the anti-selective lapse loading on *incidence*, a model point column.  From
    ``Data.sel_lapse_lambda``."""
    return float(data.sel_lapse_lambda()[idx])                       # noqa: F821


def rec_rate():
    """The annual rate of falling **below the annuity grade** ``G_N``.

    Read under the ``state`` annuity test alone, and 0 under ``survival``, as in
    :mod:`~.LTC_JP_S`: it acts on :func:`care_n` alone, so a recovered life keeps its
    waiver.  ``Data`` refuses a rate outside 0 to 1, where :mod:`~.LTC_JP_S`'s monthly
    rate would go complex.  From ``Data.rec_rate``, on the decoded test,
    :func:`is_state_test`.
    """
    return float(data.rec_rate()[idx]) if is_state_test() else 0.0   # noqa: F821


def rec_rate_mth():
    """The monthly recovery rate, ``1 - (1 - rec_rate())^(1/12)`` **[std]**."""
    return 1.0 - (1.0 - rec_rate()) ** (1.0 / 12.0)


def premium_mth_pp():
    """P: the level monthly office premium per policy, a model point **input**.  From
    ``Data.premium``."""
    return float(data.premium()[idx])                                # noqa: F821


def prem_mode():
    """The 払込回数, monthly.

    No formula reads it, as in :mod:`~.LTC_JP_S`, which would charge a semi-annual point
    monthly; ``Data`` refuses any mode but ``monthly``.  A reporting cell (the Space
    docstring), :mod:`~.LTC_JP_S`'s, ``str`` of the column.
    """
    return str(model_point()["prem_mode"])


def prem_period_type():
    """The 保険料払込期間 as a category: 終身払 (whole of life).

    No formula calls it, as in :mod:`~.LTC_JP_S`; ``Data`` refuses any period but
    ``whole_life``, so it raises on no table ``Data`` accepts.  A reporting cell (the Space
    docstring), :mod:`~.LTC_JP_S`'s, reading the ``prem_period`` column.
    """
    v = model_point()["prem_period"]
    if v != "whole_life":
        raise ValueError("only 終身払 is in scope")
    return v


# --- the opening state ---

def pols_act_init():
    """act at the valuation instant, as a share of the policies in force.

    :mod:`~.LTC_JP_S`'s ``pols_act`` entering the month a point is valued at, over its
    ``pols_if``: the share in force, not yet certified at ``G_W``, paying premium and
    exposed to lapse.  Read from the model point, ``Data.pols_act_init``; 1 on a point not
    yet in force, which ``Data`` requires, with :func:`care_w_init` summing to 1 within
    ``state_sum_tol``.
    """
    return float(data.pols_act_init()[idx])                          # noqa: F821


def care_w_init():
    """care_w at the valuation instant, as a share of the policies in force.

    The share already certified at ``G_W``, whose premium is waived for life.  Read from
    the model point, ``Data.care_w_init``, never ``1 - pols_act_init()``, which cancels; 0
    on a point not yet in force or in force no longer than :func:`waiting_mths`, which
    ``Data`` requires.
    """
    return float(data.care_w_init()[idx])                            # noqa: F821


def care_l_init():
    """care_l at the valuation instant, as a share of the policies in force.

    The share already paid the 介護一時金: history, since a paid life is never paid
    again and :func:`pols_entry_l` draws from ``pols_if - care_l``.  Read from the model
    point, ``Data.care_l_init``; 0 where :func:`care_w_init` must be, and no more than it,
    within half :func:`check_nesting`'s tolerance (:func:`proj_len`).
    """
    return float(data.care_l_init()[idx])                            # noqa: F821


def care_n_init():
    """care_n at the valuation instant, as a share of the policies in force.

    :mod:`~.LTC_JP_S`'s annuity ledger, read from the model point, ``Data.care_n_init``.
    Not the sum of the annuity cohorts, :func:`ann_coh_init`: :mod:`~.LTC_JP_S` takes a
    terminating cohort's deaths out of the ledger twice, so from the first termination on
    it runs below its cohorts, which ``Data`` allows (``care_n_init <= sum of
    ann_coh_init``).  It enters only the pool :func:`pols_entry_n` draws from.
    """
    return float(data.care_n_init()[idx])                            # noqa: F821


def care_dem_init():
    """The rider's ledger at the valuation instant, as a share of the policies in force.

    The share already paid the 認知症一時金特約's benefit: history.  Read from the model
    point, ``Data.care_dem_init``; 0 without the rider, which ``Data`` requires, and at a
    duration no longer than ``dementia_wait_mths``, which :func:`proj_len` requires.
    """
    return float(data.care_dem_init()[idx])                          # noqa: F821


def ann_coh_init(z):
    """The annuity cohort ``z`` months past its 介護年金支払基準日 at the valuation
    instant, as a share of the policies in force.

    :mod:`~.LTC_JP_S`'s ``pols_entry_n(d - z) x care_surv(d - z, d) / pols_if(d)`` for a
    point valued at policy month ``d``: the lives entering ``G_N`` in month ``d - z`` and
    surviving in the care state to the valuation instant.  Read from the companion
    ``ann_cohorts_sec.csv``, ``Data.ann_cohorts_array``, at the point's row and ``z``, for
    ``z`` from 1 to ``min(12 (annuity_max() - 1), duration_mth_init() -
    waiting_mths())``: a cohort entering before cover attached is none, and one past
    ``12 (n_A - 1)`` had its last instalment before the valuation date.  0 for any other
    ``z``, without a read.  It asks :func:`proj_len` before it reads, which refuses by
    name a companion that does not hold the point's cohorts, whoever asks, so that the
    array's column ``z`` is the cohort at that ``z``, and no read meets its padding.
    """
    if z < 1 or z > min(12 * (annuity_max() - 1),
                        duration_mth_init() - waiting_mths()):
        return 0.0
    proj_len()
    return float(data.ann_cohorts_array()[idx, z])                   # noqa: F821


def lapse_cum_init():
    """w_cum at the valuation instant: the share of the issued cohort lapsed before
    month 0.

    :mod:`~.LTC_JP_S`'s ``lapse_cum`` entering the month a point is valued at, its lapses
    since issue over its policies issued, which its selective-lapse loading compares with
    ``sel_lapse_ref``: what a point in force carries so that the loading reads the lapses
    of the *original* block, not of the block in force at the valuation date.  History,
    read from the model point, ``Data.lapse_cum_init``; 0 on a point not yet in force,
    which ``Data`` requires.
    """
    return float(data.lapse_cum_init()[idx])                         # noqa: F821


def cohort_frac_init():
    """The share of the issued cohort in force and active at the valuation instant.

    :mod:`~.LTC_JP_S`'s ``pols_act`` entering the month a point is valued at, over its
    policies issued, from which :func:`cohort_frac` carries the share on.  History, read
    from the model point, ``Data.cohort_frac_init``; 1 on a point not yet in force, which
    ``Data`` requires, with ``lapse_cum_init`` no more than 1 less it.
    """
    return float(data.cohort_frac_init()[idx])                       # noqa: F821


# --- the count and the clocks ---

def pols_if_init():
    """The policies in force at the valuation date, before month 0's new business.

    ``policy_count()`` on a point in force, ``duration_mth_init() > 0``, and 0 on one
    issued at or after the valuation date, whose policies enter through
    :func:`pols_new_biz` in their issue month.  :mod:`~.LTC_JP_S`'s count at issue, read
    by its ``pols_act(0)``, is :func:`policy_count` here.
    """
    return policy_count() if duration_mth_init() > 0 else 0.0


def policy_count():
    """The policies the model point stands for, in force at the valuation date or to be
    issued; ``basiclife.BasicTerm_SE``'s column, from ``Data.policy_count``."""
    return float(data.policy_count()[idx])                           # noqa: F821


def duration_mth_init():
    """The policy months completed at the valuation date.

    Positive for a policy in force, 0 for one issued at the valuation date, ``-k`` for one
    issued ``k`` months after it.  From ``Data.duration_mth``.
    """
    return int(data.duration_mth()[idx])                             # noqa: F821


def duration_mth(t):
    """The policy months completed at month t: ``duration_mth_init() + t``.

    The policy clock, a closed form: no recursion runs on it.
    """
    return duration_mth_init() + t


def t_entry():
    """The first month the point is on the books: 0 in force, ``k`` for a policy issued
    ``k`` months after the valuation date.  Every recursion is based here."""
    return max(0, -duration_mth_init())


def is_active(t):
    """Whether month t is in cover: from issue to :func:`end_mth`, on the policy clock."""
    return 0 <= duration_mth(t) < end_mth()


def omega_age():
    """The terminal age of the mortality table for this life's sex.

    The table's last age for the sex, 116 for males and 118 for females on the shipped
    table, read through ``Data.mort_age_last``, which checks the table first, at the sex's
    code, :func:`sex_code`, where :mod:`~.LTC_JP_S` takes its generator's ``max`` over the
    sex's ages.  It lengthens cover, so :func:`proj_len` refuses one above
    ``omega_age_max``.
    """
    return int(data.mort_age_last()[sex_code()])                     # noqa: F821


def end_mth():
    """The policy month cover ends at, ``12 (omega_age() - issue_age() + 1)``.

    :mod:`~.LTC_JP_S`'s ``proj_len()``, its frame from issue: the end of the terminal age.
    """
    return 12 * (omega_age() - issue_age() + 1)


def proj_len():
    """The number of projected months from the valuation date: ``end_mth() -
    duration_mth_init()``.

    A **row count**, and so the frame's exclusive end: the frame is ``range(proj_len())``,
    and on a point issued at the valuation date it is :mod:`~.LTC_JP_S`'s, 684 on the
    anchor cell.  Before returning it refuses, by name and in this order:

    1. a bound not a whole number, ``issue_age_min``, ``issue_age_max``,
       ``omega_age_max``, ``instalments_min``, ``instalments_max``, ``sub65_age`` and
       ``dementia_wait_mths`` (``dementia_wait_mths`` 0 or more), each printed as
       ``float()``;
    2. a Reference any point reads, or a kind of point reads, that is not a finite
       number, with the ranges every point reads it in: ``mort_be_factor`` 0 or more,
       ``care_mort_mult`` 1 or more, where the incidence identity's second term would
       turn negative, ``sel_lapse_ref`` from 0 to 1, and ``f_sub65``,
       ``f_sub65_no_limb``, ``dementia_share`` and ``roll_fwd_tol`` finite;
    3. what the contract does not issue: an issue age outside ``issue_age_min`` to
       ``issue_age_max``, a terminal age above ``omega_age_max`` or below the issue age,
       and an ``annuity_max`` outside ``instalments_min`` to ``instalments_max``;
    4. a point at or past the end of cover;
    5. an annuity cohorts' companion that does not hold one row for each of the point's
       cohorts, ``z`` from 1 to ``min(12 (annuity_max - 1), duration_mth -
       waiting_mths)``;
    6. a rate outside its range on the points that read it: ``f_sub65`` on a point with
       the company limb, ``f_sub65_no_limb`` on one without, and ``dementia_share`` on a
       point with the rider, each from 0 to 1;
    7. an opening state :func:`check_nesting` would fail at month 0: ``care_l_init``
       above ``care_w_init``, or ``care_n_init`` above ``care_l_init``, by more than
       ``roll_fwd_tol / 2``, half the check's tolerance, the other half bounding the
       rounding a frame adds; and a rider's ledger, ``care_dem_init``, above 0 at a
       duration no longer than ``dementia_wait_mths``, before any diagnosis is covered.
    """
    if not issue_age_min % 1.0 == 0.0:                               # noqa: F821
        raise ValueError(f"point_id {point_id()}: issue_age_min must be a whole number of "
                         f"years, not {float(issue_age_min)}")       # noqa: F821
    if not issue_age_max % 1.0 == 0.0:                               # noqa: F821
        raise ValueError(f"point_id {point_id()}: issue_age_max must be a whole number of "
                         f"years, not {float(issue_age_max)}")       # noqa: F821
    if not omega_age_max % 1.0 == 0.0:                               # noqa: F821
        raise ValueError(f"point_id {point_id()}: omega_age_max must be a whole number of "
                         f"years, not {float(omega_age_max)}")       # noqa: F821
    if not instalments_min % 1.0 == 0.0:                             # noqa: F821
        raise ValueError(f"point_id {point_id()}: instalments_min must be a whole number, "
                         f"not {float(instalments_min)}")            # noqa: F821
    if not instalments_max % 1.0 == 0.0:                             # noqa: F821
        raise ValueError(f"point_id {point_id()}: instalments_max must be a whole number, "
                         f"not {float(instalments_max)}")            # noqa: F821
    if not sub65_age % 1.0 == 0.0:                                   # noqa: F821
        raise ValueError(f"point_id {point_id()}: sub65_age must be a whole number of "
                         f"years, not {float(sub65_age)}")           # noqa: F821
    if not (dementia_wait_mths >= 0 and dementia_wait_mths % 1.0 == 0.0):  # noqa: F821
        raise ValueError(f"point_id {point_id()}: dementia_wait_mths must be a whole number "
                         f"of months, 0 or more, not "
                         f"{float(dementia_wait_mths)}")             # noqa: F821
    if not (mort_be_factor >= 0.0 and mort_be_factor - mort_be_factor == 0.0):  # noqa: F821
        raise ValueError(f"point_id {point_id()}: mort_be_factor must be a finite number, "
                         f"0 or more, not {float(mort_be_factor)}")  # noqa: F821
    if not (care_mort_mult >= 1.0 and care_mort_mult - care_mort_mult == 0.0):  # noqa: F821
        raise ValueError(f"point_id {point_id()}: care_mort_mult must be a finite number, "
                         f"1 or more, not {float(care_mort_mult)}")  # noqa: F821
    if not f_sub65 - f_sub65 == 0.0:                                 # noqa: F821
        raise ValueError(f"point_id {point_id()}: f_sub65 must be a finite number, not "
                         f"{float(f_sub65)}")                        # noqa: F821
    if not f_sub65_no_limb - f_sub65_no_limb == 0.0:                 # noqa: F821
        raise ValueError(f"point_id {point_id()}: f_sub65_no_limb must be a finite number, "
                         f"not {float(f_sub65_no_limb)}")            # noqa: F821
    if not (sel_lapse_ref >= 0.0 and sel_lapse_ref <= 1.0):          # noqa: F821
        raise ValueError(f"point_id {point_id()}: sel_lapse_ref must be a number from 0 to "
                         f"1, not {float(sel_lapse_ref)}")           # noqa: F821
    if not dementia_share - dementia_share == 0.0:                   # noqa: F821
        raise ValueError(f"point_id {point_id()}: dementia_share must be a finite number, "
                         f"not {float(dementia_share)}")             # noqa: F821
    if not roll_fwd_tol - roll_fwd_tol == 0.0:                       # noqa: F821
        raise ValueError(f"point_id {point_id()}: roll_fwd_tol must be a finite number, not "
                         f"{float(roll_fwd_tol)}")                   # noqa: F821
    x = issue_age()
    if x < issue_age_min or x > issue_age_max:                       # noqa: F821
        raise ValueError(
            f"point_id {point_id()}: the issue age, {x}, is outside issue_age_min to "
            f"issue_age_max, {int(issue_age_min)} to {int(issue_age_max)}")  # noqa: F821
    w = omega_age()
    if w > omega_age_max:                                            # noqa: F821
        raise ValueError(
            f"point_id {point_id()}: the terminal age for sex "
            f"{'M' if sex_code() == 0 else 'F'}, {w}, the last age "
            f"mort_table.csv holds for the sex, is above omega_age_max, "
            f"{int(omega_age_max)}")                                 # noqa: F821
    if w < x:
        raise ValueError(
            f"point_id {point_id()}: the terminal age for sex "
            f"{'M' if sex_code() == 0 else 'F'}, {w}, is below the issue age, {x}")
    k = annuity_max()
    if k < instalments_min or k > instalments_max:                   # noqa: F821
        raise ValueError(
            f"point_id {point_id()}: annuity_max, {k}, is outside instalments_min to "
            f"instalments_max, {int(instalments_min)} to "
            f"{int(instalments_max)}")                               # noqa: F821
    n = end_mth() - duration_mth_init()
    if n <= 0:
        raise ValueError(
            f"point_id {point_id()}: duration_mth {duration_mth_init()} is at or past the "
            f"end of cover, policy month {end_mth()}")
    cohorts = min(12 * (k - 1), max(duration_mth_init() - waiting_mths(), 0))
    held = data.ann_cohorts_count()[idx]                             # noqa: F821
    if held != cohorts:
        raise ValueError(
            f"point_id {point_id()}: ann_cohorts_sec.csv holds {held} cohorts, where a point "
            f"in force {max(duration_mth_init(), 0)} months holds one for each z from 1 "
            f"to {cohorts}, min(12 (annuity_max - 1), duration_mth - waiting months)")
    if company_limb():
        if not (f_sub65 >= 0.0 and f_sub65 <= 1.0):                  # noqa: F821
            raise ValueError(f"point_id {point_id()}: f_sub65 must be a number from 0 to 1, "
                             f"not {float(f_sub65)}")                # noqa: F821
    else:
        if not (f_sub65_no_limb >= 0.0 and f_sub65_no_limb <= 1.0):  # noqa: F821
            raise ValueError(f"point_id {point_id()}: f_sub65_no_limb must be a number from "
                             f"0 to 1, not {float(f_sub65_no_limb)}")  # noqa: F821
    if dementia_rider():
        if not (dementia_share >= 0.0 and dementia_share <= 1.0):    # noqa: F821
            raise ValueError(f"point_id {point_id()}: dementia_share must be a number from 0 "
                             f"to 1, not {float(dementia_share)}")   # noqa: F821
    half = roll_fwd_tol / 2.0                                        # noqa: F821
    cw = care_w_init()
    cl = care_l_init()
    cn = care_n_init()
    if cl > cw and cl - cw > half:
        raise ValueError(
            f"point_id {point_id()}: care_l_init, {cl!r}, is above care_w_init, {cw!r}, by "
            f"more than roll_fwd_tol / 2, {float(half)!r}, half what check_nesting "
            f"allows")
    if cn > cl and cn - cl > half:
        raise ValueError(
            f"point_id {point_id()}: care_n_init, {cn!r}, is above care_l_init, {cl!r}, by "
            f"more than roll_fwd_tol / 2, {float(half)!r}, half what check_nesting "
            f"allows")
    if care_dem_init() != 0.0 and duration_mth_init() <= dementia_wait_mths:  # noqa: F821
        raise ValueError(
            f"point_id {point_id()}: care_dem_init must be 0 at a duration_mth of "
            f"dementia_wait_mths, {int(dementia_wait_mths)}, or less, before the rider "
            f"covers a diagnosis; it is {care_dem_init()!r}")        # noqa: F821
    return n


def age(t):
    """age(t): the attained 満年齢 in month t, ``x + duration_mth(t) // 12``.

    On the policy clock: it steps at each 年単位の契約応当日, wherever that falls from the
    valuation date.
    """
    return issue_age() + duration_mth(t) // 12


def policy_year(t):
    """y(t): the policy year of month t, ``duration_mth(t) // 12 + 1``.

    The **contractual, 1-based label**, on the policy clock: the policy month
    ``duration_mth(t) = 0`` sits in policy year 1, and 12 opens policy year 2.  It keys
    the lapse table (:func:`lapse_rate`); renewal commission starts at the same boundary,
    ``duration_mth(t) >= 12`` (:func:`commissions`).
    """
    return duration_mth(t) // 12 + 1


# --- mortality ---

def mort_rate_base(t):
    """The mortality table rate at ``age(t)``, before ``mort_be_factor``.

    Read in cover alone, 0 outside it: before issue the attained age is one the policy
    does not have, which :mod:`~.LTC_JP_S` would read at a younger age or raise on below
    the table's first, and past the terminal age the table has none.  An age below the
    table's first, which a moved ``issue_age_min`` could reach, is refused by name,
    where :mod:`~.LTC_JP_S`'s lookup raised ``KeyError``.  From ``Data.mort_table_array``,
    at the sex's row, :func:`sex_code`, and the attained age less the table's first, its
    index: ``Data.mort_age_first`` checks the table first, and in cover the age is at most
    the sex's terminal age, which :func:`proj_len` holds to the table's last for the sex,
    so the cell reads no padding.
    """
    if not is_active(t):
        return 0.0
    a = age(t)
    first = data.mort_age_first()                                    # noqa: F821
    if a < first:
        raise ValueError(f"point_id {point_id()}: mort_table.csv has no rate at attained "
                         f"age {a}")
    return float(data.mort_table_array()[sex_code(), a - first])     # noqa: F821


def mort_rate(t):
    """The best-estimate annual mortality of a healthy life at ``age(t)``.

    ``mort_be_factor x q_third_sector(age, sex)``, capped at 1 with the bound second,
    ``min(q, 1.0)``, so that a NaN stays NaN, as :mod:`~.LTC_JP_S`'s.  0 outside cover.
    """
    if not is_active(t):
        return 0.0
    return min(mort_be_factor * mort_rate_base(t), 1.0)              # noqa: F821


def mort_rate_mth(t):
    """q_H(t): monthly healthy mortality, ``1 - (1 - mort_rate(t))^(1/12)`` **[std]**."""
    return 1.0 - (1.0 - mort_rate(t)) ** (1.0 / 12.0)


def mort_rate_care(t):
    """The annual mortality of a life in the care state at ``age(t)``.

    ``k x mort_rate(t)`` with ``k = care_mort_mult = 2.75``, capped at 1 with the bound
    second, as :mod:`~.LTC_JP_S`'s.  The cap binds from male age 105 and female age 111
    on the shipped table.  0 outside cover.
    """
    if not is_active(t):
        return 0.0
    return min(care_mort_mult * mort_rate(t), 1.0)                   # noqa: F821


def mort_rate_care_mth(t):
    """q_C(t): monthly care-state mortality, from :func:`mort_rate_care` **[std]**."""
    return 1.0 - (1.0 - mort_rate_care(t)) ** (1.0 / 12.0)


# --- lapse ---

def lapse_rate(t):
    """The annual lapse rate in the policy year of month t, from *lapse_table.csv*.

    Read at ``policy_year(t)``, on the policy clock, capped at the table's last year,
    which ``Data.lapse_last_year`` reads once the table is checked.  0 outside cover:
    before issue the policy year is 0 or less, where :mod:`~.LTC_JP_S` raises.  From
    ``Data.lapse_table_array``, at the policy year, which is its index, 1 or more in
    cover and at most the last year, so the cell reads no padding.
    """
    if not is_active(t):
        return 0.0
    y = min(policy_year(t), data.lapse_last_year())                  # noqa: F821
    return float(data.lapse_table_array()[y])                        # noqa: F821


def lapse_rate_mth(t):
    """w(t): the monthly lapse rate, ``1 - (1 - lapse_rate(t))^(1/12)`` **[std]**.

    Applied to :func:`pols_act` only.
    """
    return 1.0 - (1.0 - lapse_rate(t)) ** (1.0 / 12.0)


def cohort_frac(t):
    """The share of the issued cohort in force and active at the start of month t.

    :mod:`~.LTC_JP_S`'s ``pols_act`` on its policies issued, here a chain of its own that
    holds no count: at :func:`t_entry` it is :func:`cohort_frac_init`, 1 on a point
    issued at or after the valuation date; then :mod:`~.LTC_JP_S`'s recursion,
    ``(act(t) - act(t) i_W_m(t)) (1 - q_H(t)) (1 - w(t))``, its products in its order.
    Held so, and not as a count over a count, the share is the same floats whatever the
    count, so that a count scaled moves no incidence its lapses load.  Only
    :func:`lapse_cum` reads it.  0 before :func:`t_entry`.
    """
    if t < t_entry():
        return 0.0
    if t == t_entry():
        return cohort_frac_init()
    active = cohort_frac(t - 1)
    return ((active - active * inc_rate_w_mth(t - 1))
            * (1.0 - mort_rate_mth(t - 1))
            * (1.0 - lapse_rate_mth(t - 1)))


def lapse_cum(t):
    """w_cum(t): the share of the issued cohort lapsed before month t.

    A proportion of the policies **issued**, not a running total of
    :func:`lapse_rate_mth`, and it drives a loading on **incidence**: see
    :func:`sel_lapse_factor`.  :func:`lapse_cum_init` at :func:`t_entry`, 0 on a point
    issued at or after the valuation date; then each month adds the active share's own
    lapses, ``(act(t) - act(t) i_W_m(t)) (1 - q_H(t)) w(t)`` on :func:`cohort_frac`, where
    :mod:`~.LTC_JP_S` adds the month's lapses of its one policy issued: its products in
    its order, so that no count enters it.  0 before :func:`t_entry`.
    """
    if t < t_entry():
        return 0.0
    if t == t_entry():
        return lapse_cum_init()
    active = cohort_frac(t - 1)
    lapsed = ((active - active * inc_rate_w_mth(t - 1))
              * (1.0 - mort_rate_mth(t - 1))
              * lapse_rate_mth(t - 1))
    return lapse_cum(t - 1) + lapsed


def sel_lapse_factor(t):
    """The anti-selective lapse loading on incidence; 1.0 where ``lam`` is 0.

    ``1 + lam max(0, w_cum(t) - w_ref)`` with ``w_ref = sel_lapse_ref`` and
    ``lam = sel_lapse_lambda()`` **[std]**.  The ``max`` keeps :mod:`~.LTC_JP_S`'s
    operands, ``max(0.0, excess)``, wherever the excess is a number, a zero's sign
    among them, and keeps a NaN excess as NaN, where :mod:`~.LTC_JP_S`'s would read it
    as 0.
    """
    excess = lapse_cum(t) - sel_lapse_ref                            # noqa: F821
    loaded = excess if excess != excess else max(0.0, excess)
    return 1.0 + sel_lapse_lambda() * loaded


# --- the morbidity basis ---

def prev_param(name):
    """One parameter of the certification prevalence logistic, from the input table.

    ``prev_ceil``, ``prev_beta`` and ``prev_x_mid``, read through
    ``Data.prevalence_params``, which checks the table first.

    An engine cell (the Space docstring's *Reporting cells*), :mod:`~.LTC_JP_S`'s formula,
    kept for a reader who asks a parameter by name, and for the comparison with
    :mod:`~.LTC_JP_S`: no projection cell calls it.  ``Data.prev_ceil``,
    ``Data.prev_beta`` and ``Data.prev_x_mid`` hold the same three floats, which
    :func:`prev_rate` and :func:`prev_slope` read.
    """
    return float(data.prevalence_params().loc[name, "value"])        # noqa: F821


def grade_share(grade):
    """s_G: the share of all certified persons at ``grade`` **or above**.

    Read through ``Data.grade_shares``, which checks the table first.

    An engine cell (the Space docstring's *Reporting cells*), :mod:`~.LTC_JP_S`'s formula,
    kept for a reader who asks a grade's share by name, and for the comparison with
    :mod:`~.LTC_JP_S`: no projection cell calls it.  ``Data.grade_share_w``,
    ``Data.grade_share_l`` and ``Data.grade_share_n`` hold it at each point's three
    grades, which :func:`grade_share_w`, :func:`grade_share_l` and :func:`grade_share_n`
    read.
    """
    return float(data.grade_shares().loc[grade, "share_ge"])         # noqa: F821


def prev_rate(t):
    """prev(x): the all-grade certification prevalence at ``age(t)``.

    A logistic in attained age **[std]**, ``prev_ceil / (1 + exp(-beta (x - x_mid)))``,
    read at the attained age alone, so that running in force needs no prevalence
    history.  :mod:`~.LTC_JP_S`'s formula, its operations in its order, from
    ``Data.prev_ceil``, ``Data.prev_beta`` and ``Data.prev_x_mid``, :mod:`~.LTC_JP_S`'s
    ``prev_param`` of each, at every attained age, past the frame too.  Its ``math.exp``,
    Python's own function, is the one Python call a compiled projection cell keeps: the
    ages a frame reads are decided by ``omega_age_max``, which ``Data`` cannot read, so no
    vector of ``Data``'s holds them.  The registry admits it in this cell alone by its
    dotted name (``"python_calls"``), wrapped in ``float(...)`` so that every local stays a
    C double; so a compiled rate is modelx's on every platform, and an exponent past the
    largest float raises Python's own ``OverflowError`` here in both engines, as in
    :mod:`~.LTC_JP_S`.
    """
    ceil = data.prev_ceil()                                          # noqa: F821
    beta = data.prev_beta()                                          # noqa: F821
    x_mid = data.prev_x_mid()                                        # noqa: F821
    return ceil / (1.0 + float(math.exp(-beta * (age(t) - x_mid))))  # noqa: F821


def prev_slope(t):
    """prev'(x): the derivative of :func:`prev_rate` in age, a rate per year.

    The **analytic** derivative of the logistic, ``beta prev (1 - prev / prev_ceil)``,
    read at the attained age: no difference quotient and no look-back across ages.  The
    ceiling and the slope are ``Data.prev_ceil`` and ``Data.prev_beta``,
    :mod:`~.LTC_JP_S`'s ``prev_param`` of each.
    """
    ceil = data.prev_ceil()                                          # noqa: F821
    beta = data.prev_beta()                                          # noqa: F821
    p = prev_rate(t)
    return beta * p * (1.0 - p / ceil)


def prev_grade(t, grade):
    """prev_G(x): the prevalence of certification at ``grade`` or above at ``age(t)``.

    An engine cell (the Space docstring's *Reporting cells*), :mod:`~.LTC_JP_S`'s formula,
    kept for a reader who asks a grade's prevalence by name, and for the comparison with
    :mod:`~.LTC_JP_S`: no projection cell calls it.  Each limb's incidence,
    :func:`inc_rate_w` among them, forms it inline at the limb's share.
    """
    return grade_share(grade) * prev_rate(t)


def f_age(t):
    """f_age(x): the sub-65 特定疾病 gate on the entry rates **[std]**.

    ``f_sub65`` below ``sub65_age`` with the company limb written, ``f_sub65_no_limb``
    without it, and 1 at ``sub65_age`` and over, on the attained age.
    """
    if age(t) >= sub65_age:                                          # noqa: F821
        return 1.0
    return f_sub65 if company_limb() else f_sub65_no_limb            # noqa: F821


def inc_rate(t, grade):
    """i_G(x): the annual rate of first entry into ``grade`` or above at ``age(t)``.

    The two-term prevalence-to-incidence identity, gated below 65:

        i_G(x) = f_age(x) [ prev_G'(x) / (1 - prev_G(x))
                            + prev_G(x) (mu_C(x) - mu_H(x)) ]

    with ``mu_C - mu_H = (k - 1) mort_rate(x)``, all at the attained age.  Read in cover
    alone, 0 outside it.

    An engine cell (the Space docstring's *Reporting cells*), :mod:`~.LTC_JP_S`'s formula,
    kept for a reader who asks a grade's rate by name, and for the comparison with
    :mod:`~.LTC_JP_S`: no projection cell calls it.  :func:`inc_rate_w`,
    :func:`inc_rate_l` and :func:`inc_rate_n` are this at each limb's grade, its
    operations in its order.

    Where the grade's prevalence is 1, the slope term divides by 0, and the cell raises
    ``ZeroDivisionError: float division by zero``, the message of the division
    :mod:`~.LTC_JP_S` makes there, written out so that the compiled cell, whose C
    division says ``float division``, says the same.  ``Data`` holds the ceiling at 1 or
    below, so only a ceiling of 1 reaches it, at a grade every certified life is at and
    an age where the logistic rounds to its ceiling.
    """
    if not is_active(t):
        return 0.0
    pg = prev_grade(t, grade)
    if pg == 1.0:
        raise ZeroDivisionError("float division by zero")
    slope_term = grade_share(grade) * prev_slope(t) / (1.0 - pg)
    mort_term = pg * (care_mort_mult - 1.0) * mort_rate(t)           # noqa: F821
    return f_age(t) * (slope_term + mort_term)


def inc_rate_mth(t, grade):
    """The monthly rate of first entry into ``grade`` or above, ``i_G(x) / 12`` **[std]**.

    Loaded by :func:`sel_lapse_factor`, zero inside the 不担保期間, while
    ``duration_mth(t)`` is below :func:`waiting_mths`, and outside cover; and capped at 1,
    with the bound second, ``min(r, 1.0)``, so that a NaN stays NaN.
    :mod:`~.LTC_JP_S` leaves the rate unbounded, and a loading or a basis could take it
    past 1, where the pool it draws from would go below 0; the shipped points peak at
    0.10, so the cap moves no number there.

    An engine cell (the Space docstring's *Reporting cells*), kept for a reader who asks a
    grade's rate by name, and for the comparison with :mod:`~.LTC_JP_S`: no projection
    cell calls it.  :func:`inc_rate_w_mth`, :func:`inc_rate_l_mth` and
    :func:`inc_rate_n_mth` are this at each limb's grade, on the limb's annual rate.
    """
    if not is_active(t) or duration_mth(t) < waiting_mths():
        return 0.0
    return min(inc_rate(t, grade) / 12.0 * sel_lapse_factor(t), 1.0)


def inc_rate_w(t):
    """i_W: the annual rate of entry into the waiver grade ``G_W`` at ``age(t)``.

    :mod:`~.LTC_JP_S`'s ``inc_rate(t, G_W)``, written inline at the grade's share,
    :func:`grade_share_w`, its operations in its order: the grade's prevalence, the slope
    term over the lives not yet at the grade, and the excess mortality term, gated below
    65.  0 outside cover.  :func:`inc_rate_w_mth` reads it, where :mod:`~.LTC_JP_S`'s
    monthly rate read ``inc_rate`` at the grade, which left this cell to a reader.  Where
    the grade's prevalence is 1 it raises Python's ``ZeroDivisionError``, as
    :func:`inc_rate` does.
    """
    if not is_active(t):
        return 0.0
    share = grade_share_w()
    pg = share * prev_rate(t)
    if pg == 1.0:
        raise ZeroDivisionError("float division by zero")
    slope_term = share * prev_slope(t) / (1.0 - pg)
    mort_term = pg * (care_mort_mult - 1.0) * mort_rate(t)           # noqa: F821
    return f_age(t) * (slope_term + mort_term)


def inc_rate_l(t):
    """i_L: the annual rate of entry into the lump-sum grade ``G_L`` at ``age(t)``.

    :mod:`~.LTC_JP_S`'s ``inc_rate(t, G_L)``, written inline at the grade's share,
    :func:`grade_share_l`, as :func:`inc_rate_w` is.  0 outside cover.
    """
    if not is_active(t):
        return 0.0
    share = grade_share_l()
    pg = share * prev_rate(t)
    if pg == 1.0:
        raise ZeroDivisionError("float division by zero")
    slope_term = share * prev_slope(t) / (1.0 - pg)
    mort_term = pg * (care_mort_mult - 1.0) * mort_rate(t)           # noqa: F821
    return f_age(t) * (slope_term + mort_term)


def inc_rate_n(t):
    """i_N: the annual rate of entry into the annuity grade ``G_N`` at ``age(t)``.

    :mod:`~.LTC_JP_S`'s ``inc_rate(t, G_N)``, written inline at the grade's share,
    :func:`grade_share_n`, as :func:`inc_rate_w` is.  0 outside cover.
    :func:`inc_rate_n_mth` reads it, as :func:`inc_rate_w_mth` reads :func:`inc_rate_w`.
    """
    if not is_active(t):
        return 0.0
    share = grade_share_n()
    pg = share * prev_rate(t)
    if pg == 1.0:
        raise ZeroDivisionError("float division by zero")
    slope_term = share * prev_slope(t) / (1.0 - pg)
    mort_term = pg * (care_mort_mult - 1.0) * mort_rate(t)           # noqa: F821
    return f_age(t) * (slope_term + mort_term)


def inc_rate_w_mth(t):
    """i_W_m: the monthly rate of entry into the waiver grade in month t.

    :mod:`~.LTC_JP_S`'s ``inc_rate_mth(t, G_W)``, written inline on :func:`inc_rate_w`:
    zero outside cover and inside the 不担保期間, then the annual rate over 12, loaded by
    :func:`sel_lapse_factor` and capped at 1 with the bound second.
    """
    if not is_active(t) or duration_mth(t) < waiting_mths():
        return 0.0
    return min(inc_rate_w(t) / 12.0 * sel_lapse_factor(t), 1.0)


def inc_rate_l_mth(t):
    """i_L_m: the monthly rate of entry into the lump-sum grade in month t.

    :mod:`~.LTC_JP_S`'s ``inc_rate_mth(t, G_L)``, written inline on :func:`inc_rate_l`, as
    :func:`inc_rate_w_mth` is.
    """
    if not is_active(t) or duration_mth(t) < waiting_mths():
        return 0.0
    return min(inc_rate_l(t) / 12.0 * sel_lapse_factor(t), 1.0)


def inc_rate_n_mth(t):
    """i_N_m: the monthly rate of entry into the annuity grade in month t.

    :mod:`~.LTC_JP_S`'s ``inc_rate_mth(t, G_N)``, written inline on :func:`inc_rate_n`, as
    :func:`inc_rate_w_mth` is.
    """
    if not is_active(t) or duration_mth(t) < waiting_mths():
        return 0.0
    return min(inc_rate_n(t) / 12.0 * sel_lapse_factor(t), 1.0)


# --- the three-state chain ---

def pols_new_biz(t):
    """The policies issued in month t: ``policy_count()`` in the issue month,
    ``duration_mth(t) == 0``, and 0 in every other month, on a point in force among
    them."""
    return policy_count() if duration_mth(t) == 0 else 0.0


def pols_act_frac(t):
    """act(t) per policy counted: the active share at the start of month t.

    :func:`pols_act_init` at :func:`t_entry`, 1 on a point issued at or after the
    valuation date; then :mod:`~.LTC_JP_S`'s recursion,

        act(t+1) = ( act(t) - n_W(t) ) (1 - q_H(t)) (1 - w(t))

    on the shares, its products in its order.  0 before :func:`t_entry`.
    """
    if t < t_entry():
        return 0.0
    if t == t_entry():
        return pols_act_init()
    return ((pols_act_frac(t - 1) - pols_entry_w_frac(t - 1))
            * (1.0 - mort_rate_mth(t - 1))
            * (1.0 - lapse_rate_mth(t - 1)))


def pols_act(t):
    """act(t): the **active** population at the start of month t.

    In force and not yet certified at ``G_W``: the premium-paying and lapse-exposed
    population, ``policy_count()`` times :func:`pols_act_frac`.
    """
    return policy_count() * pols_act_frac(t)


def care_w_frac(t):
    """care_w(t) per policy counted: the share on waiver at the start of month t.

    :func:`care_w_init` at :func:`t_entry`, then :mod:`~.LTC_JP_S`'s recursion,
    ``(care_w(t) + n_W(t)) (1 - q_C(t)) - term(t)``, on the shares.  0 before
    :func:`t_entry`.
    """
    if t < t_entry():
        return 0.0
    if t == t_entry():
        return care_w_init()
    return ((care_w_frac(t - 1) + pols_entry_w_frac(t - 1))
            * (1.0 - mort_rate_care_mth(t - 1))
            - pols_term_frac(t - 1))


def care_w(t):
    """care_w(t): in force and entered ``G_W`` — waiver running, premium zero.

    ``policy_count()`` times :func:`care_w_frac`.  Lapse is suspended for these lives, and
    :func:`rec_rate` does not act on this ledger.
    """
    return policy_count() * care_w_frac(t)


def care_l_frac(t):
    """care_l(t) per policy counted: the share paid the lump sum at the start of month t.

    :func:`care_l_init` at :func:`t_entry`, then :mod:`~.LTC_JP_S`'s recursion,
    ``(care_l(t) + n_L(t)) (1 - q_C(t)) - term(t)``, on the shares.  0 before
    :func:`t_entry`.
    """
    if t < t_entry():
        return 0.0
    if t == t_entry():
        return care_l_init()
    return ((care_l_frac(t - 1) + pols_entry_l_frac(t - 1))
            * (1.0 - mort_rate_care_mth(t - 1))
            - pols_term_frac(t - 1))


def care_l(t):
    """care_l(t): in force and entered ``G_L`` — the lump sum has been paid.

    A cumulative first-entry counter nested inside :func:`care_w`, never added to it;
    ``policy_count()`` times :func:`care_l_frac`.
    """
    return policy_count() * care_l_frac(t)


def care_n_frac(t):
    """care_n(t) per policy counted: the annuity ledger's share at the start of month t.

    :func:`care_n_init` at :func:`t_entry`, then :mod:`~.LTC_JP_S`'s recursion,
    ``(care_n(t) + n_N(t)) (1 - q_C(t)) (1 - rec) - term(t)``, on the shares.  0 before
    :func:`t_entry`.
    """
    if t < t_entry():
        return 0.0
    if t == t_entry():
        return care_n_init()
    return ((care_n_frac(t - 1) + pols_entry_n_frac(t - 1))
            * (1.0 - mort_rate_care_mth(t - 1))
            * (1.0 - rec_rate_mth())
            - pols_term_frac(t - 1))


def care_n(t):
    """care_n(t): in force and entered ``G_N`` — the 介護年金 is in payment.

    Carries the recovery decrement under the ``state`` annuity test;
    ``policy_count()`` times :func:`care_n_frac`.
    """
    return policy_count() * care_n_frac(t)


def pols_if_frac(t):
    """l(t) per policy counted: ``pols_act_frac(t) + care_w_frac(t)``.

    Zero before :func:`t_entry` and past ``t = proj_len()``, the closing state of the last
    projected month, as :mod:`~.LTC_JP_S`'s ``pols_if`` is past its frame.
    """
    if t < t_entry() or t > proj_len():
        return 0.0
    return pols_act_frac(t) + care_w_frac(t)


def pols_if(t):
    """l(t): the policies in force at the **start** of month t, the row's weight.

    ``policy_count()`` times :func:`pols_if_frac`, the active and the waived together:
    ``pols_if_at(t, BEF_DECR)``.
    """
    return policy_count() * pols_if_frac(t)


def pols_if_at(t, timing):
    """The policies in force at a point inside month t, at one of four int codes.

    ``BEF_NB``
        before the month's new business: the count carried in from ``t - 1``.

    ``BEF_DECR``
        l(t), after new business and before any decrement; :func:`pols_if`.

    ``BEF_LAPSE``
        after care incidence and mortality, before lapse; 0 outside cover.

    ``AFT_DECR``
        after lapse and the benefit-driven termination, which is ``BEF_NB`` of month
        ``t + 1``; 0 outside cover.

    These are int References, 0 to 3, named as :mod:`~.LTC_JP_S`'s strings (the Space
    docstring's *Codes*), and any other raises, ``invalid timing``, as :mod:`~.LTC_JP_S`
    refuses a timing it does not know.
    """
    if timing == BEF_NB:                                             # noqa: F821
        return pols_if(t) - pols_new_biz(t)
    if timing == BEF_DECR:                                           # noqa: F821
        return pols_if(t)
    if timing == BEF_LAPSE:                                          # noqa: F821
        if not is_active(t):
            return 0.0
        return ((pols_act(t) - pols_entry_w(t)) * (1.0 - mort_rate_mth(t))
                + (care_w(t) + pols_entry_w(t)) * (1.0 - mort_rate_care_mth(t)))
    if timing == AFT_DECR:                                           # noqa: F821
        if not is_active(t):
            return 0.0
        return pols_if_at(t + 1, BEF_NB)                             # noqa: F821
    raise ValueError("invalid timing")


def pols_entry_w_frac(t):
    """n_W(t) per policy counted: ``act(t) i_W_m(t)`` on the shares; 0 outside cover."""
    if not is_active(t):
        return 0.0
    return pols_act_frac(t) * inc_rate_w_mth(t)


def pols_entry_w(t):
    """n_W(t): expected entrants into ``G_W`` in month t, from the active population."""
    return policy_count() * pols_entry_w_frac(t)


def pols_entry_l_frac(t):
    """n_L(t) per policy counted: ``(l(t) - care_l(t)) i_L_m(t)`` on the shares; 0
    outside cover."""
    if not is_active(t):
        return 0.0
    return (pols_if_frac(t) - care_l_frac(t)) * inc_rate_l_mth(t)


def pols_entry_l(t):
    """n_L(t): expected entrants into ``G_L`` in month t.

    Drawn from **everyone in force who has not yet reached that grade**, lives already on
    waiver among them.
    """
    return policy_count() * pols_entry_l_frac(t)


def pols_entry_n_frac(t):
    """n_N(t) per policy counted: ``(l(t) - care_n(t)) i_N_m(t)`` on the shares; 0
    outside cover."""
    if not is_active(t):
        return 0.0
    return (pols_if_frac(t) - care_n_frac(t)) * inc_rate_n_mth(t)


def pols_entry_n(t):
    """n_N(t): expected entrants into ``G_N`` in month t, and the annuity cohort of t.

    This cohort is paid its first instalment **immediately**: see :func:`ann_count`.
    """
    return policy_count() * pols_entry_n_frac(t)


def pols_death(t):
    """Expected deaths in month t, across both the active and the care populations.

    Active lives carry ``q_H``, care lives ``q_C``, after the month's care incidence.
    Death pays nothing.  0 outside cover.
    """
    if not is_active(t):
        return 0.0
    return ((pols_act(t) - pols_entry_w(t)) * mort_rate_mth(t)
            + (care_w(t) + pols_entry_w(t)) * mort_rate_care_mth(t))


def pols_lapse(t):
    """Lapses at the end of month t, from the survivors of mortality in ``pols_act``.

    Pays nothing; lives on waiver are not exposed.  0 outside cover.
    """
    if not is_active(t):
        return 0.0
    return ((pols_act(t) - pols_entry_w(t)) * (1.0 - mort_rate_mth(t))
            * lapse_rate_mth(t))


def pols_term_frac(t):
    """term(t) per policy counted: the cohort taking its last permitted instalment.

    The cohort that entered ``G_N`` in month ``s = t - 12 (n_A - 1)``, surviving to ``t``.
    Where ``s`` is before :func:`t_entry` on a point in force, the cohort entered before
    the valuation date, ``z = -s`` months before it, and is the companion's,
    :func:`ann_coh_init`, carried on ``care_surv(t, t - t_entry())``; on a point not yet
    in force there is none.  0 outside cover.
    """
    if not is_active(t):
        return 0.0
    s = t - 12 * (annuity_max() - 1)
    if s < t_entry():
        if duration_mth_init() <= 0:
            return 0.0
        return ann_coh_init(-s) * care_surv(t, t - t_entry())
    return pols_entry_n_frac(s) * care_surv(t, t - s)


def pols_term(t):
    """term(t): lives extinguished by taking their last permitted annuity instalment.

    Removed from :func:`care_n`, :func:`care_l`, :func:`care_w` and hence from
    :func:`pols_if`; ``policy_count()`` times :func:`pols_term_frac`.
    """
    return policy_count() * pols_term_frac(t)


def care_surv(t, k):
    """S_C(t - k, t): survival in the care state over the ``k`` months to month t.

    The **partial product** of ``(1 - q_C(u)) (1 - rec)`` over ``u = t - k ... t - 1``,
    never a ratio of cumulative products, as in :mod:`~.LTC_JP_S`, whose
    ``care_surv(s, t)`` it is at ``s = t - k``.  Keyed by the month and the months
    survived where :mod:`~.LTC_JP_S` keys it by the entry month and the month
    (USLIB-SEC-PLAN.md R15), so that its cache is one C array, by ``t`` and by ``k`` from
    0 to ``12 (n_A - 1)``, 108 at the contract's ten instalments, the most months a cohort
    is carried.  The product is :mod:`~.LTC_JP_S`'s, factor for factor and in its order:
    ``care_surv(t - 1, k - 1)``, :mod:`~.LTC_JP_S`'s ``care_surv(s, t - 1)``, times the
    month's two survival factors; and 1 at ``k`` 0 or less, where :mod:`~.LTC_JP_S`'s is 1
    at ``t <= s``.  A cohort that entered before the valuation date is carried on
    ``care_surv(t, t - t_entry())``.
    """
    if k <= 0:
        return 1.0
    return (care_surv(t - 1, k - 1)
            * (1.0 - mort_rate_care_mth(t - 1))
            * (1.0 - rec_rate_mth()))


def ann_count(t):
    """The expected number of 介護年金 instalments falling due in month t.

    ``sum over j = 0 ... n_A-1 of n_N(t - 12j) S_C(t - 12j, t)``, the ``j = 0`` term
    paid in advance on the entry date.  Where ``s = t - 12j`` is before :func:`t_entry`
    on a point in force, the cohort is the companion's, ``z = -s``: ``pols_if_init()``
    times :func:`ann_coh_init` on ``care_surv(t, t - t_entry())``.  0 outside cover.
    """
    if not is_active(t):
        return 0.0
    total = 0.0
    for j in range(annuity_max()):
        s = t - 12 * j
        if s < t_entry():
            if duration_mth_init() > 0:
                total += (pols_if_init() * ann_coh_init(-s)
                          * care_surv(t, t - t_entry()))
            continue
        total += pols_entry_n(s) * care_surv(t, t - s)
    return total


# --- the dementia rider ---

def dem_inc_rate_mth(t):
    """The monthly rate of a first 器質性認知症 diagnosis under the rider **[std]**.

    ``dementia_share`` of the entry rate into the lump-sum grade, zero while
    ``duration_mth(t)`` is below ``dementia_wait_mths``, the 認知症診断責任開始期 on the
    policy clock, and zero when the rider is not attached.
    """
    if not dementia_rider() or duration_mth(t) < dementia_wait_mths:  # noqa: F821
        return 0.0
    return dementia_share * inc_rate_l_mth(t)                        # noqa: F821


def care_dem_frac(t):
    """The rider's ledger per policy counted at the start of month t.

    :func:`care_dem_init` at :func:`t_entry`, then :mod:`~.LTC_JP_S`'s recursion on the
    shares, carried on the care-state mortality and held at or below :func:`pols_if_frac`:
    the ``min`` keeps :mod:`~.LTC_JP_S`'s operands, ``min(carried, bound)``, wherever the
    bound is a number, and keeps a NaN bound as NaN, which :mod:`~.LTC_JP_S`'s would read
    as no bound.  0 without the rider and before :func:`t_entry`.
    """
    if t < t_entry() or not dementia_rider():
        return 0.0
    if t == t_entry():
        return care_dem_init()
    carried = ((care_dem_frac(t - 1) + pols_entry_dem_frac(t - 1))
               * (1.0 - mort_rate_care_mth(t - 1)))
    bound = pols_if_frac(t)
    return bound if bound != bound else min(carried, bound)


def care_dem(t):
    """In force and already paid the rider's 認知症 benefit; a first-event counter.

    ``policy_count()`` times :func:`care_dem_frac`.
    """
    return policy_count() * care_dem_frac(t)


def pols_entry_dem_frac(t):
    """The rider's first diagnoses per policy counted:
    ``(l(t) - care_dem(t)) x dem_inc_rate_mth(t)`` on the shares; 0 outside cover."""
    if not is_active(t):
        return 0.0
    return (pols_if_frac(t) - care_dem_frac(t)) * dem_inc_rate_mth(t)


def pols_entry_dem(t):
    """Expected first 認知症 diagnoses under the rider in month t."""
    return policy_count() * pols_entry_dem_frac(t)


# --- cash flows ---

def premiums(t):
    """Premium income at the start of month t: ``P x pols_act(t)``; 0 outside cover.

    **Not** ``P x pols_if(t)``: a band of lives on waiver pays nothing.
    """
    if not is_active(t):
        return 0.0
    return premium_mth_pp() * pols_act(t)


def claims(t, kind):
    """Benefit outgo at the end of month t, by ``kind``, and the three limbs' total; 0
    outside cover.

    ``LUMP``
        ``A_L n_L(t)``: the 介護一時金, once per contract on first entry into ``G_L``.

    ``ANNUITY``
        A **living** benefit, paid on survival in the certified care state and stopped by
        death: ``A_N ann_count(t)``, the 介護年金, in advance, capped at ``n_A``
        instalments, the cohorts carried in among them.

    ``DEMENTIA``
        the 認知症一時金特約, ``(1 + mci_fraction) x dementia_amount`` per first
        diagnosis.  Zero unless the rider is attached.

    ``LAPSE``
        identically **zero**, and published rather than dropped: there is no 解約返戻金.

    ``ALL``
        the three benefit limbs' total, :mod:`~.LTC_JP_S`'s ``claims(t)``, whose
        ``kind=None`` adds them with an explicit left-to-right ``+``, not ``sum``, so the
        total is written as :mod:`~.LTC_JP_S` writes it, in its order, one IEEE addition at
        a time in both engines, with no compensated loop (JPLIB-SEC-PLAN.md §6.8).

    These are int References, 0 to 4, named as :mod:`~.LTC_JP_S`'s strings (the Space
    docstring's *Codes*), and any other raises, ``invalid kind``, in cover or out, as
    :mod:`~.LTC_JP_S` refuses a kind it does not know.
    """
    if kind == ALL:                                                  # noqa: F821
        return (claims(t, LUMP) + claims(t, ANNUITY)                 # noqa: F821
                + claims(t, DEMENTIA))                               # noqa: F821
    if not (kind == LUMP or kind == ANNUITY or kind == DEMENTIA      # noqa: F821
            or kind == LAPSE):                                       # noqa: F821
        raise ValueError("invalid kind")
    if not is_active(t):
        return 0.0
    if kind == LUMP:                                                 # noqa: F821
        return lump_amount() * pols_entry_l(t)
    if kind == ANNUITY:                                              # noqa: F821
        return annuity_amount() * ann_count(t)
    if kind == DEMENTIA:                                             # noqa: F821
        return (1.0 + mci_fraction()) * dementia_amount() * pols_entry_dem(t)
    return 0.0


def claim_expenses(t):
    """ec x (n_L(t) + ann_count(t) + the rider's diagnoses): the claim-handling expense
    of month t **[std]**, uninflated; 0 outside cover."""
    if not is_active(t):
        return 0.0
    return expense_claim * (pols_entry_l(t) + ann_count(t)           # noqa: F821
                            + pols_entry_dem(t))


def inflation_factor(t):
    """The expense inflation factor in month t: ``(1 + pi)^floor(t/12)`` **[std]**.

    On the **valuation clock**, stepping at each anniversary of the valuation date, so
    that maintenance is in valuation-date yen for every point alike: the one input
    :mod:`~.LTC_JP_S` reads from issue that this model reads from the valuation date
    (D7).  A power past the largest float raises Python's ``OverflowError``, as
    :mod:`~.LTC_JP_S`'s does, and an infinite base its infinity.
    """
    base = 1.0 + inflation_rate                                      # noqa: F821
    n = t // 12
    factor = base ** n
    if factor - factor != 0.0 and base - base == 0.0:
        raise float.__pow__(base, n)
    return factor


def expenses(t):
    """E0 and e(t): **acquisition and maintenance** expense in month t **[std]**.

    ``expense_acq`` per policy issued, in the issue month, on :func:`pols_new_biz`, where
    :mod:`~.LTC_JP_S` charges it once a point at ``t = 0``; then ``expense_maint`` per
    policy in force per month, inflating on the valuation clock (:func:`inflation_factor`),
    charged on :func:`pols_if`, lives on waiver included.  0 outside cover.
    """
    if not is_active(t):
        return 0.0
    acq = expense_acq * pols_new_biz(t)                              # noqa: F821
    return acq + expense_maint * inflation_factor(t) * pols_if(t)    # noqa: F821


def comm_init_pp():
    """c0: initial commission per policy issued, ``1.5 x 12 P`` **[std]**."""
    return comm_init_rate * 12.0 * premium_mth_pp()                  # noqa: F821


def commissions(t):
    """Commission outgo in month t **[std]**; 0 outside cover.

    The initial commission per policy issued, in the issue month, on
    :func:`pols_new_biz`, then ``comm_renewal_rate`` of premium income from policy year
    2, ``duration_mth(t) >= 12``, on the policy clock.  Renewal commission rides on
    :func:`premiums`, so it stops when the waiver stops the premium.
    """
    if not is_active(t):
        return 0.0
    init = comm_init_pp() * pols_new_biz(t)
    renew = (comm_renewal_rate * premiums(t)                         # noqa: F821
             if duration_mth(t) >= 12 else 0.0)
    return init + renew


def net_cf(t):
    """CF(t): the net cash flow of month t, **income positive**.

    Premiums less the three benefit limbs, acquisition and maintenance expense, the
    claim-handling expense and commission; 0 outside cover.
    """
    return (premiums(t) - claims(t, ALL) - expenses(t) - claim_expenses(t)  # noqa: F821
            - commissions(t))


# --- checks ---

def check_pols_roll_fwd_resid(t):
    """The in-force roll-forward residual in month t; zero everywhere.

    ``pols_if(t) - pols_if_at(t+1, BEF_NB) - deaths - lapses - terminations``: the
    count carried into month ``t + 1``, before its new business, closes against the
    month's three decrements.
    """
    return (pols_if(t) - pols_if_at(t + 1, BEF_NB)                   # noqa: F821
            - pols_death(t) - pols_lapse(t) - pols_term(t))


def check_pols_roll_fwd():
    """True when the in-force roll-forward closes in every projected month.

    Within ``roll_fwd_tol`` times ``max(policy_count(), 1)``, since the residual rounds on
    the count.
    """
    n = proj_len()
    tol = roll_fwd_tol * max(policy_count(), 1.0)                    # noqa: F821
    return all(abs(check_pols_roll_fwd_resid(t)) <= tol for t in range(n))


def check_nesting_resid(t):
    """The smallest slack in the ledger ordering at month t; non-negative everywhere.

    ``min(pols_if - care_w, care_w - care_l, care_l - care_n)``, :mod:`~.LTC_JP_S`'s
    ``min`` wherever the three are numbers, and NaN wherever one is not, so that a NaN
    reaches :func:`check_nesting`.
    """
    a = pols_if(t) - care_w(t)
    b = care_w(t) - care_l(t)
    c = care_l(t) - care_n(t)
    if a != a or b != b or c != c:
        return a + b + c
    return min(a, b, c)


def check_nesting():
    """True when the three care ledgers stay nested inside the in-force in every month.

    Over ``range(proj_len() + 1)``, the closing state of the last projected month
    included, within ``roll_fwd_tol`` times ``max(policy_count(), 1)``.
    """
    n = proj_len()
    tol = roll_fwd_tol * max(policy_count(), 1.0)                    # noqa: F821
    return all(check_nesting_resid(t) >= -tol for t in range(n + 1))


def check_ann_ledger_resid(t):
    """The annuity ledger residual in month t; zero everywhere.

    :func:`ann_count` less an independent rebuild that scans **every** month ``s`` in the
    window ``t - 12 n_A < s <= t`` and keeps those on an annual anniversary of the entry
    month, rather than stepping back in twelves; a month before :func:`t_entry` on a
    point in force is the companion's cohort ``z = -s``.
    """
    built = 0.0
    for s in range(t - 12 * annuity_max() + 1, t + 1):
        if (t - s) % 12 == 0:
            if s >= t_entry():
                built += pols_entry_n(s) * care_surv(t, t - s)
            elif duration_mth_init() > 0:
                built += (pols_if_init() * ann_coh_init(-s)
                          * care_surv(t, t - t_entry()))
    return ann_count(t) - built


def check_ann_ledger():
    """True when the annuity ledger closes in every projected month.

    Within ``roll_fwd_tol`` times ``max(policy_count(), 1)``.
    """
    n = proj_len()
    tol = roll_fwd_tol * max(policy_count(), 1.0)                    # noqa: F821
    return all(abs(check_ann_ledger_resid(t)) <= tol for t in range(n))


def check_net_cf_resid(t):
    """The residual between :func:`net_cf` and the published components; zero everywhere.

    ``net_cf`` less ``premiums - claims_lump - claims_annuity - claims_dementia -
    claims_lapse - expenses - claim_expenses - commissions``, the columns of
    :func:`result_cf`.
    """
    return net_cf(t) - (premiums(t)
                        - claims(t, LUMP) - claims(t, ANNUITY)       # noqa: F821
                        - claims(t, DEMENTIA) - claims(t, LAPSE)     # noqa: F821
                        - expenses(t) - claim_expenses(t) - commissions(t))


def check_net_cf():
    """True when the cash flow statement re-adds to :func:`net_cf` in every month.

    Within :mod:`~.LTC_JP_S`'s 1e-6 yen times ``max(policy_count(), 1)``.
    """
    n = proj_len()
    tol = 1e-6 * max(policy_count(), 1.0)
    return all(abs(check_net_cf_resid(t)) <= tol for t in range(n))


# --- result tables ---

def result_cf():
    """Result table of cash flows, indexed by the month from the valuation date, t.

    One row per projected month over ``range(proj_len())``: row ``t`` is what happens
    **during** month ``t`` from the valuation date, the same month for every point.
    The columns are :mod:`~.LTC_JP_S`'s: ``pols_if``, the row's weight, its active part
    ``pols_act``, the three care ledgers, the premiums, the four claim kinds, the
    expenses, the claim-handling expense, the commission and ``net_cf``, income positive.
    ``claims_annuity`` is a **living** benefit, and ``claims_lapse`` a column of zeros by
    product design.
    """
    ts = list(range(proj_len()))
    return pd.DataFrame(                                             # noqa: F821
        {
            "pols_if": [pols_if(t) for t in ts],
            "pols_act": [pols_act(t) for t in ts],
            "care_w": [care_w(t) for t in ts],
            "care_l": [care_l(t) for t in ts],
            "care_n": [care_n(t) for t in ts],
            "premiums": [premiums(t) for t in ts],
            "claims_lump": [claims(t, LUMP) for t in ts],            # noqa: F821
            "claims_annuity": [claims(t, ANNUITY) for t in ts],      # noqa: F821
            "claims_dementia": [claims(t, DEMENTIA) for t in ts],    # noqa: F821
            "claims_lapse": [claims(t, LAPSE) for t in ts],          # noqa: F821
            "expenses": [expenses(t) for t in ts],
            "claim_expenses": [claim_expenses(t) for t in ts],
            "commissions": [commissions(t) for t in ts],
            "net_cf": [net_cf(t) for t in ts],
        },
        index=pd.Index(ts, name="t"),                                # noqa: F821
    )


def result_pols():
    """Policy counts and decrement rates on the same frame as :func:`result_cf`.

    :mod:`~.LTC_JP_S`'s columns with ``pols_new_biz``, the month's new business within
    ``pols_if``, second, D5's place for it.  The three published rates, ``mort_rate``,
    ``lapse_rate`` and ``inc_rate_l``, are read in cover alone, 0 on a row before issue.
    """
    ts = list(range(proj_len()))
    return pd.DataFrame(                                             # noqa: F821
        {
            "pols_if": [pols_if(t) for t in ts],
            "pols_new_biz": [pols_new_biz(t) for t in ts],
            "pols_act": [pols_act(t) for t in ts],
            "pols_death": [pols_death(t) for t in ts],
            "pols_lapse": [pols_lapse(t) for t in ts],
            "pols_term": [pols_term(t) for t in ts],
            "pols_entry_w": [pols_entry_w(t) for t in ts],
            "pols_entry_l": [pols_entry_l(t) for t in ts],
            "pols_entry_n": [pols_entry_n(t) for t in ts],
            "ann_count": [ann_count(t) for t in ts],
            "mort_rate": [mort_rate(t) if is_active(t) else 0.0 for t in ts],
            "lapse_rate": [lapse_rate(t) if is_active(t) else 0.0 for t in ts],
            "inc_rate_l": [inc_rate_l(t) if is_active(t) else 0.0 for t in ts],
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

LAPSE = 3

ALL = 4

issue_age_min = 40

issue_age_max = 79

omega_age_max = 118

instalments_min = 2

instalments_max = 10

mort_be_factor = 1.25

care_mort_mult = 2.75

sub65_age = 65

f_sub65 = 0.20

f_sub65_no_limb = 0.05

sel_lapse_ref = 0.20

dementia_share = 0.35

dementia_wait_mths = 6

expense_acq = 20000.0

expense_maint = 250.0

expense_claim = 5000.0

inflation_rate = 0.01

comm_init_rate = 1.5

comm_renewal_rate = 0.03

roll_fwd_tol = 1e-12

math = ("Module", "math")

pd = ("Module", "pandas")
