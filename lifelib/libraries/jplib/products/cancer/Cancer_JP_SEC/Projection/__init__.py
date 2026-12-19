# modelx: pseudo-python
# This file is part of a modelx model.
# It can be imported as a Python module, but functions defined herein
# are model formulas and may not be executable as standard Python.

"""The by-policy projection of the :mod:`~.Cancer_JP_SEC` model.

The Space is parameterized by ``idx``, the position of a model point in the table and in
every :mod:`~.Cancer_JP_SEC.Data` vector, as ``basiclife.BasicTerm_SC`` is:
``Projection[9]`` is an ItemSpace projecting the table's tenth row, model point 10,
:mod:`~.Cancer_JP_S`'s anchor cell restated in force 27 months, and :func:`point_id` is
its label::

    >>> Projection[9].result_cf()          # one row per month from the valuation date
    >>> Projection[9].result_pols()        # the counts, the three states and the ledgers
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

This is :mod:`~.Cancer_JP_S` taught to run in force at a valuation date, as lifelib's
``basiclife.BasicTerm_SE`` extends ``basiclife.BasicTerm_S`` (JPLIB-SEC-PLAN.md §6.7), and
then made to compile, as ``basiclife.BasicTerm_SC`` is made from ``basiclife.BasicTerm_S``.
A formula of :mod:`~.Cancer_JP_S` is rewritten where it depends on where the projection
starts, where it must answer for a month outside cover, where it read a policy month as
``t``, or where it divided by a count; every other formula is :mod:`~.Cancer_JP_S`'s own,
the cap on mortality, with its bound second, among them. ``products/cancer/model-sec.md``
lists the rewritten cells with the reason for each. Making it compile changed how each
cell reads its inputs and spells its codes, and no number: every model point attribute a
projection cell uses is read as a number from a ``Data`` vector, every table as an array
indexed by integers, every timing and kind is an int code (*Codes*, below), every text
column is decoded into the number a formula branches on, every sum Python's ``sum`` took
is written out as the loop ``sum`` runs, and the two cells of a float parameter the
projection called are written inline in the cells that called them (*Reporting cells*).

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
``age(t) = issue_age() + duration_mth(t) // 12``, at which the mortality, incidence, sex
factor and stay tables are read, the 1-based policy year ``duration_mth(t) // 12`` plus 1,
at which the lapse table is read, the 90-day waiting period, the 65歳払済 premium end, the
ten-year renewals of the 定期 flag, renewal commission from the second policy year, and
the two-year cycle of the diagnosis benefit. :func:`end_mth` is :mod:`~.Cancer_JP_S`'s
frame from issue on that clock, the policy month cover ends at.

One input reads the valuation clock instead: expense inflation, ``(1 + inflation_rate)``
to the power ``t // 12`` in :func:`inflation_factor`, stepping on each anniversary of the
valuation date, so that the maintenance charge is in valuation-date yen for every point
alike, :mod:`~.Cancer_JP_S`'s own expression. Acquisition and the initial commission are
charged per policy issued, in the issue month, and not inflated, as in
``basiclife.BasicTerm_SE``, where :mod:`~.Cancer_JP_S` charges them once a point at
``t = 0``, whatever its count.

On a point issued at ``t = 0`` with one policy, the count every point of
:mod:`~.Cancer_JP_S`'s table carries, the two clocks coincide and this model computes what
:mod:`~.Cancer_JP_S` computes: every cell the two share agrees at every argument
:mod:`~.Cancer_JP_S` evaluates in its sweep, but ``pols_if_init``, now the count already
in force at the valuation date, ``model_point``, a row of another table, and
:func:`result_pols`, which gains the month's new business beside the count.
``tests/test_model_conventions_jp.py`` asserts it cell by cell.

.. rubric:: Counts

``pols_if(t)`` is the count that weights row ``t``, the healthy, locked and open lives
together: ``pols_if_at(t, BEF_DECR)``, the count carried in from ``t - 1``
(``BEF_NB``) plus the month's new business, before the month's decrements. A point in
force at the valuation date opens with its ``policy_count``, :func:`pols_if_init`, split
between the three states by its opening shares; one issued at or after the valuation date
opens with none, and takes its ``policy_count`` as new business in its issue month, every
policy never diagnosed, less the validity adjustment where ``void_adjust`` is on. The
recursions' base is :func:`t_entry`, the first month on the books, and nothing is counted
before issue: there every count, and so every cash flow, is zero.

Each state is carried **per policy counted**, as a share of the point's ``policy_count``
that holds no count: :func:`pols_healthy_frac`, :func:`pols_locked_frac` and
:func:`pols_open_frac`, with the month's transitions beside them, run
:mod:`~.Cancer_JP_S`'s recursions in its own products and order, and each count is
``policy_count()`` times its share. So a count scaled moves no per-policy value: the two
ledgers of the diagnosed lives, diluted by first diagnoses, and the in-situ tier's
consumption, which :mod:`~.Cancer_JP_S` writes as ratios of its counts, read the shares,
and a point that counts no policy carries its ledgers as one that counts one.
:mod:`~.Cancer_JP_S`'s three timings are kept, ``BEF_DECR``, ``BEF_LAPSE``, each state
decremented on its own basis, and ``AFT_DECR``, and ``BEF_NB`` is the one running in
force adds. The counts carried past the frame are :mod:`~.Cancer_JP_S`'s survivors, 0 at
the shipped rates, the terminal age's rate of 1 having taken every life in its first
month.

.. rubric:: The opening state

A point in force carries, beside its count, what :mod:`~.Cancer_JP_S` carries into the
month a point is valued at, measured at the valuation instant, the start of month 0,
before any month-0 event:

* :func:`pols_healthy_init` and :func:`pols_open_init`, the shares of the policies in
  force never diagnosed and diagnosed with the cycle run out, eligible for a repeat
  payment. A cycle ending at the valuation instant is open, since
  :mod:`~.Cancer_JP_S`'s state at that month already holds the cohort it releases;
* the **cycle pipeline**, :func:`pols_locked_init`, the diagnosed lives still inside the
  two-year cycle, by the months ``lag`` since the trigger that started it, from 1 to
  ``cycle_months() - 1``, each a share of the policies in force, read from the companion
  ``locked_pipeline_sec.csv``. The diagnosis benefit repeats at most once in C months from
  the previous payment trigger, and :mod:`~.Cancer_JP_S` writes the delay as a look-back
  over C months of triggers, so the locked cohorts are history no scalar holds: the cohort
  at ``lag`` unlocks at ``t = C - lag`` (:func:`unlock_frac`);
* :func:`insitu_avail_init`, the probability that the once-only 上皮内新生物 tier is unused,
  per never-diagnosed policy; :func:`treat_months_init`, the treatment months paid toward
  the cap, and :func:`adv_paid_init`, the 先進医療 技術料 paid toward the lifetime cap, each
  per diagnosed life, with :func:`adv_capped_init`, whether the rider was exhausted;
* :func:`lapse_cum_init` and :func:`cohort_frac_init`, the issued cohort's share lapsed
  while never diagnosed and its share in force never diagnosed, from which
  :func:`lapse_cum`, which the selective-lapse loading on incidence reads, and
  :func:`cohort_frac`, a chain that holds no count, carry on;
* :func:`premium_factor_init`, the repricing the 定期 flag's renewals so far have given,
  the factor in force before a renewal at the valuation instant.

Each is read from the model point or its companion, never recomputed from a Reference,
which is an assumption from the valuation date on. Diagnosed lives are not carried by the
months since diagnosis: :func:`mu_ex` is flat for the whole diagnosed lifetime, so the
diagnosed state needs no cohorts but the cycle's. A rider exhausted before the valuation
date stays exhausted: the flag beside its ledger holds the room at what it was drawn
under (:func:`adv_cap_eff`), where a cap raised at the valuation date would otherwise
reopen it in :mod:`~.Cancer_JP_S`'s formula. An event that falls at the valuation date
itself is month 0's, the projection's first, made at the References of the valuation
date, as on a point issued then: a renewal at the valuation instant reprices at
``renew_reprice_rate``. The validity adjustment, made at issue, is in an in-force count
already, so :func:`void_prob` is new business's alone.

.. rubric:: Input data

Inputs are **external files**: plain CSVs living in the model folder's parent directory,
``products/cancer/``, read at run time rather than stored inside the model. The model
folder therefore holds nothing but formulas — no ``_data/``, no IOSpec, no embedded
values — so a diff of the model shows logic changes only, and an input can be edited or
swapped without rewriting the model. This follows ``annuallife.TradLife_A``; contrast
``basiclife.BasicTerm_S``, which keeps its inputs *inside* the model through modelx's
IOSpec machinery.

The consequence worth knowing: **the model is not portable on its own.** Copying the
``Cancer_JP_SEC`` folder without its parent's CSVs produces a model that reads and then
fails on first evaluation.

The six assumption tables are the files :mod:`~.Cancer_JP_S` reads, read in place; the
model point table and the cycle pipeline are this model's own. Each table has a filename
Reference and a reader Cells, both on :mod:`~.Cancer_JP_SEC.Data`, reached here through
the ``data`` Reference:

======================  ==================================  ==========================
Reference               Cells                               File
======================  ==================================  ==========================
model_point_file        data.model_point_table()            model_point_table_sec.csv
locked_pipeline_file    data.locked_pipeline()              locked_pipeline_sec.csv
mort_table_file         data.mort_table()                   mort_table.csv
incidence_table_file    data.incidence_table()              incidence_table.csv
sex_factor_file         data.sex_factor_table()             sex_factor_table.csv
survival_table_file     data.survival_table()               survival_table.csv
lapse_table_file        data.lapse_table()                  lapse_table.csv
hosp_stay_file          data.hosp_stay_table()              hosp_stay_table.csv
======================  ==================================  ==========================

No cell here but :func:`model_point`, a reporting cell, and the label accessors that read
through it, reads the readers' DataFrames, nor any but the two engine cells,
:func:`mort_rate_at_age` and :func:`sex_factor`. Every other reads
:mod:`~.Cancer_JP_SEC.Data`'s vectors and arrays, one element at a time: a model point's
attribute at its position, ``data.issue_age()[idx]``, decoded already into the number the
formula needs; the pipeline at the point's row and the lag,
``data.locked_pipeline_array()[idx, lag]``; the mortality table at the sex's row and the
attained age less the table's first,
``data.mort_table_array()[sex_code(), a - data.mort_age_first()]``; the lapse table at the
policy year; the incidence table and its sex limbs at the band's position,
:func:`inc_band_index`; the survival ratio, its excess hazard and the month's excess
survival at the sex's code; and the stay table at the basis's row, scanned to its count.
``Data``'s docstring lists them.

.. rubric:: Codes

What :mod:`~.Cancer_JP_S` spells as text, a timing or a kind, is here an int Reference
named as the text it replaces, so that every cell takes and returns C numbers. A call site
reads as it did, less the quotes: ``pols_if_at(t, BEF_DECR)``, ``claims(t, DIAG)``.

=============  =====  ===========================================================
Reference      Value  Meaning
=============  =====  ===========================================================
BEF_NB         0      :func:`pols_if_at`: the count carried in from month t - 1
BEF_DECR       1      :func:`pols_if_at`: that count plus month t's new business
BEF_LAPSE      2      :func:`pols_if_at`: after the month's deaths, before its lapses
AFT_DECR       3      :func:`pols_if_at`: the end of the month, after its decrements
DIAG           0      :func:`claims`: the がん診断一時金
INSITU         1      :func:`claims`: the 上皮内新生物 tier
HOSP           2      :func:`claims`: the がん入院給付金
SURGERY        3      :func:`claims`: the がん手術給付金
TREAT          4      :func:`claims`: the がん治療給付金
OUTPATIENT     5      :func:`claims`: the がん通院給付金
ADVANCED       6      :func:`claims`: the 先進医療給付金
DISCHARGE      7      :func:`claims`: the がん退院一時金
LAPSE          8      :func:`claims`: the surrender value, nil at every duration
ALL            9      :func:`claims`: the nine kinds' total
=============  =====  ===========================================================

A code a cell takes indexes that cell's cache, a C array of ten codes a month for
:func:`claims` and as wide for :func:`pols_if_at`, whose four timings share the width, so
codes are numbered densely from 0. Timings are numbered in the order of their instants
within the month, ``BEF_NB`` before ``BEF_DECR``, as in every SEC model, then
:mod:`~.Cancer_JP_S`'s two others in its processing order; kinds in :func:`result_cf`'s
order, the order :mod:`~.Cancer_JP_S` adds them in its total, and then ``ALL``, which is
:mod:`~.Cancer_JP_S`'s ``kind=None``. A code a cell does not take raises, ``invalid
timing`` or ``invalid kind``. They are References, not cells, so the symbol map below does
not list them.

.. rubric:: Reporting cells

:func:`model_point`, the label accessors :func:`policy_id`, :func:`chassis`,
:func:`sex`, :func:`prem_period_type`, :func:`prem_mode` and :func:`waiver_trigger`, and
the reports :func:`result_cf` and :func:`result_pols` return Python values, a table row,
text and DataFrames, for a reader and for the comparison with :mod:`~.Cancer_JP_S`, which
has every one of them but :func:`result_pols`'s new column. No cell but these calls a
label accessor or a report: every other reads the number ``Data`` decoded from the same
column instead, the sex's row and the chassis's, the premium period's and the waiver
trigger's flags. So they stay Python when the model compiles, and every other cell
returns a C ``bint``, ``long long`` or ``double``. Each label returns text on every table
``Data`` accepts: :func:`policy_id` ``str`` of its column, as :mod:`~.Cancer_JP_S`'s
does, on a column ``Data`` holds to text, refusing nothing, so that it compiles to a
Python object, which ``spec_sec.py`` declares; and each other validates its column, as
:mod:`~.Cancer_JP_S`'s first four do, on a column ``Data`` holds to its codes, and
compiles to ``str``. The seven checks, :func:`check_pols_roll_fwd`,
:func:`check_cancer_roll_fwd`, :func:`check_cycle_ledger`, :func:`check_insitu_ledger`,
:func:`check_treat_cap`, :func:`check_adv_cap` and :func:`check_net_cf`, are reporting
cells too, which no cell calls, and each compiles to a ``bint``, a verdict over residual
cells that compile.

Two cells of float parameters compile with C signatures and dict caches, their bodies
Python, the engine cells :func:`mort_rate_at_age` and :func:`sex_factor`:
:mod:`~.Cancer_JP_S`'s own, kept for a reader who reads the mortality table at a
fractional age or the sex factor at any age, and for the comparison with
:mod:`~.Cancer_JP_S`, whose tests call both. No projection cell calls them, and a cell
keyed by a float compiles with a Python dict for a cache, so the registry admits them by
name. Each is written inline in the cells that called it: :func:`mort_rate` reads the
table at the age plus ``mort_age_offset`` as :func:`mort_rate_at_age` does, and ``Data``
holds each band's sex limb at its midpoint as :func:`sex_factor` gives it,
``Data.inc_limb``, which :func:`inc_rate` reads.

.. rubric:: Naming

Cells names follow lifelib's ``basiclife.BasicTerm_S`` wherever that model has an
analogue — ``pols_*`` for policy counts, plural nouns for cash flows, ``*_rate`` for
annual rates and ``*_rate_mth`` for their monthly counterparts, ``claims(t, kind)`` with
a ``kind`` code. What running in force adds is named as ``basiclife.BasicTerm_SE`` names
it: ``duration_mth`` read from the model point, ``policy_count``, ``pols_new_biz``,
``pols_if_at``'s ``BEF_NB`` timing, ``is_active`` and ``result_pols``'s new column.
``duration_mth_init``, the policy months completed at the valuation date, takes
``UL_US_S``'s name; ``t_entry``, ``end_mth`` and ``cohort_frac`` are uslib's and uklib's;
each opening-state cell is the cell it opens with ``_init`` added, the flag beside a
rider's ledger named for the state it records; and each share a count is
``policy_count()`` times is the count's name with ``_frac`` added. What compiling adds is
named as ``basiclife.BasicTerm_SC`` names it: ``idx``, ``point_id`` and the ``Data``
vectors under their columns' names; a decoded text column is the number it selects,
``sex_code`` the sex's row of the tables, ``is_teiki``, ``is_short_pay`` and
``is_diag_waiver`` the chassis's, the premium period's and the waiver trigger's flags;
and ``inc_band_index`` is the position of a band in ``Data``'s incidence vectors, where
:func:`inc_band_at_age` is its lower edge. The technical notes use compact symbols
instead. The mapping is:

=========================  ==================================  ========================
Notes symbol               Cells                               Meaning
=========================  ==================================  ========================
(model point row)          model_point()                       The selected model point
(none)                     point_id()                          The model point's label
t                          (the index of result_cf)            Month from valuation, 0-based
(none)                     duration_mth_init()                 Policy months at t = 0
(none)                     duration_mth(t)                     Policy months at month t
(none)                     t_entry()                           First month on the books
(none)                     is_active(t)                        Whether month t is in cover
(none)                     end_mth()                           Policy month cover ends at
x                          issue_age()                         契約年齢 (満年齢) at issue
age(t)                     age(t)                              Attained age in month t
(none)                     sex()                               M or F
(sex decoded)              sex_code()                          The sex's row of the tables
(chassis)                  chassis()                           shushin (終身) or teiki (定期)
(chassis decoded)          is_teiki()                          The 定期 chassis's flag
y(t)                       policy_year(t)                      Contractual policy year
(terminal age)             omega_age()                         116 male / 118 female
(horizon)                  proj_len()                          Months to the end of cover
W                          wait_months()                       Waiting period in months
cover(t)                   cover(t)                            1 from policy month W
A                          base_amount()                       基本給付金額
DB                         diag_benefit()                      がん診断一時金, 100 x A
u                          insitu_pct()                        上皮内新生物 grading of DB
D                          daily_amount()                      がん入院給付金日額
m_s                        surg_mult()                         Surgery multiple of A
B_tr                       treat_benefit()                     がん治療給付金 per month
K                          treat_cap()                         Lifetime cap in months
(outpatient rate)          outp_daily()                        がん通院給付金日額
C                          cycle_months()                      Repeat cycle in months
(payment period)           prem_period_type()                  終身払 or 65歳払済
(period decoded)           is_short_pay()                      The 65歳払済 period's flag
P                          premium_mth_pp()                    Monthly office premium
(waiver trigger)           waiver_trigger()                    cancer_diag, disability, none
(trigger decoded)          is_diag_waiver()                    The waiver-on-diagnosis flag
(band)                     inc_band_at_age(x)                  Band containing age x
(none)                     inc_band_index(t)                   Its position in Data
(band rate)                inc_rate_both(t)                    罹患率 of the age band
f_male(a)                  sex_factor(a)                       Male / both-sexes factor
inc_rate(age, sex)         inc_rate(t)                         Annual first-diagnosis rate
i(t)                       inc_rate_mth(t)                     Monthly incidence
iz(t)                      insitu_rate_mth(t)                  Monthly 上皮内新生物 incidence
(table rate)               mort_rate_at_age(a)                 第三分野2018 proxy at age a
mort_rate(age)             mort_rate(t)                        Annual best-estimate q
q(t)                       mort_rate_mth(t)                    Monthly q, never diagnosed
S5                         surv_5y()                           5年相対生存率
mu_ex                      mu_ex()                             Annual excess hazard
q_c(t)                     mort_rate_canc_mth(t)               Monthly q, diagnosed
(table)                    lapse_rate(t)                       Annual lapse rate
w(t)                       lapse_rate_mth(t)                   Monthly lapse, healthy
w_c(t)                     lapse_rate_canc_mth(t)              Monthly lapse, diagnosed
w_cum(t)                   lapse_cum(t)                        Cumulative lapse share
(w_cum at t = 0)           lapse_cum_init()                    The share at the valuation date
(none)                     cohort_frac(t)                      Issued cohort, never diagnosed
(none)                     cohort_frac_init()                  The share at the valuation date
lam                        sel_lapse_lambda                    Anti-selective loading
r                          relapse_rate_mth(t)                 Monthly relapse hazard
sc(t)                      surv_canc(t)                        Diagnosed survival factor
(void rule)                void_prob()                         In-window voidness, at issue
(none)                     policy_count()                      Policies the point stands for
(initial exposure)         pols_if_init()                      In force at t = 0
(none)                     pols_new_biz(t)                     Policies issued in month t
pols_healthy(t)            pols_healthy(t)                     Never diagnosed
pols_locked(t)             pols_locked(t)                      Diagnosed, cycle running
pols_open(t)               pols_open(t)                        Diagnosed, cycle expired
(per policy counted)       pols_healthy_frac(t)                Never diagnosed, a share
(per policy counted)       pols_locked_frac(t)                 Cycle running, a share
(per policy counted)       pols_open_frac(t)                   Cycle expired, a share
(healthy at t = 0)         pols_healthy_init()                 Never-diagnosed share at t = 0
(open at t = 0)            pols_open_init()                    Open share at t = 0
(pipeline)                 pols_locked_init(lag)               Locked share at lag, at t = 0
pols_cancer(t)             pols_cancer(t)                      locked + open
pols_if(t)                 pols_if(t)                          healthy + cancer
(intra-month timing)       pols_if_at(t, timing)               BEF_NB / BEF_DECR / ...
diag_first(t)              diag_first(t)                       First diagnoses
diag_rep(t)                diag_rep(t)                         Repeat triggers
trig(t)                    trig(t)                             All payment triggers
unlock(t)                  unlock(t)                           Cycle expiries arriving
(per policy counted)       diag_first_frac(t)                  First diagnoses, a share
(per policy counted)       diag_rep_frac(t)                    Repeat triggers, a share
(per policy counted)       trig_frac(t)                        All triggers, a share
(per policy counted)       unlock_frac(t)                      Expiries arriving, a share
insitu_ev(t)               insitu_ev(t)                        上皮内新生物 diagnoses
(per policy counted)       insitu_ev_frac(t)                   The same, as a share
Z(t)                       insitu_avail(t)                     Once-only tier unused at the start of month t
(Z at t = 0)               insitu_avail_init()                 The probability at t = 0
(consumed)                 insitu_used(t)                      Once-only tier consumed
(decrement)                pols_death(t)                       Deaths, both states
(decrement)                pols_lapse(t)                       Lapses, both states
h                          hosp_rate_mth(t)                    Monthly admissions
L                          hosp_stay_days(t)                   Mean stay in days
s_h, s_z                   surg_per_hosp, surg_per_insitu      Surgeries per event
p_tr                       treat_prob                          Qualifying-month chance
M(t)                       treat_months(t)                     Treatment-month ledger at the start of month t
(M at t = 0)               treat_months_init()                 The ledger at t = 0
(capped draw)              paid_months(t)                      Months paid in month t
o                          outp_days                           Outpatient days per year
f_a                        adv_freq_mth()                      Monthly 先進医療 frequency
S_a                        adv_sev                             Mean 技術料
LV                         adv_cap                             先進医療 lifetime cap
(LV in force)              adv_cap_eff()                       The cap the ledger draws on
V(t)                       adv_paid(t)                         先進医療 ledger at the start of month t
(V at t = 0)               adv_paid_init()                     The ledger at t = 0
(rider exhausted)          adv_capped_init()                   Whether V reached LV before t = 0
pay(t)                     adv_pay(t)                          先進医療 draw in month t
(repricing)                premium_factor(t)                   定期 renewal factor
(repricing at t = 0)       premium_factor_init()               The factor before month 0
P x pols_healthy           premiums(t)                         Premium income
(claim lines)              claims(t, kind)                     Benefit outgo by kind
(claims total)             claims(t, ALL)                      All benefit outgo
e(t)                       maint_expenses(t)                   Maintenance expense
ec_d, ec_h                 claim_expenses(t)                   Claim handling expense
E0, e(t)                   expenses(t)                         Acquisition + maintenance
(commission)               commissions(t)                      Commission outgo
net_cf(t)                  net_cf(t)                           Net cash flow, income +
=========================  ==================================  ========================

Five names needed care in :mod:`~.Cancer_JP_S`, and keep their reasons here.

``pols_if_at(t, timing)`` carries the library-wide ``BEF_DECR`` / ``BEF_LAPSE`` /
``AFT_DECR`` vocabulary, with ``BEF_NB`` before them, and ``BEF_LAPSE`` is the sum
over the **two states**, each decremented on its own mortality basis — a blended rate on
``pols_if`` does not reproduce it. What the vocabulary cannot show here is the movement
that defines the product: the timings are *decrement* timings, and a first diagnosis is
not a decrement. :func:`diag_first` moves a life from :func:`pols_healthy` to
:func:`pols_cancer` before the decrement, changing which benefits and which premium the
life carries while leaving ``pols_if`` identical at every timing. Read
:func:`pols_healthy`, :func:`pols_cancer` and :func:`diag_first` for the state movement;
``pols_if_at`` answers only how many lives are left, never which state they are in.

``pols_open`` is the population **eligible for a repeat payment**, not the population in
payment. The two-year cycle is a *clock keyed to an event* — the previous payment trigger
— so the flow out of ``pols_locked`` is a **C-month delay**, not a rate: :func:`unlock` is
the trigger cohort of month ``t - C`` carried forward on diagnosed decrements alone, read
from the pipeline where that month is before the valuation date. This clock is
emphatically **not** the 180-day one-hospitalization memory of the medical chassis:
different length, different trigger, different consequence.

``insitu_ev`` is a *second benefit tier*, not a discount on the first. It attaches to
:func:`pols_healthy` alone, carries its own once-only ledger :func:`insitu_avail`, does
not move the life into the diagnosed state, does not start the two-year cycle and does
not trigger the premium waiver.

``treat_months`` and ``adv_paid`` are ledgers **per diagnosed life**, not per block. They
measure what an individual has consumed against the treatment-month and ¥20,000,000 caps,
so they are carried as a cohort average diluted by new entrants — and only by first
diagnoses, because a repeat trigger is an already-diagnosed life whose ledgers continue.
The dilution reads the shares, :func:`pols_locked_frac`, :func:`pols_open_frac` and
:func:`diag_first_frac`, so that no count enters a per-life value.

``claims(t, LAPSE)`` exists and returns zero. There is no surrender value at any
duration under 終身払, so a lapse is a pure decrement that pays nothing. There is no
``claims_death`` at all, because the composite carries no death benefit.

.. rubric:: Three states, and why two will not do

The diagnosis benefit repeats on a two-year cycle, the inpatient benefit has no day limit
and the treatment benefit pays by the month, so all three run on **how long the insured
lives after diagnosis**. The model therefore carries :func:`pols_healthy`,
:func:`pols_locked` and :func:`pols_open`. The single roll-forward that ties them together
is

    pols_cancer(t+1) = ( pols_cancer(t) + diag_first(t) ) x sc(t)

which :func:`check_cancer_roll_fwd` asserts against the separate ``locked`` / ``open``
recursions in every projected month, the pipeline's cohorts among them.

.. rubric:: The waiting period is a hard zero

:func:`cover` multiplies **every** cancer benefit, the incidence transition and the
in-situ transition. In the first three policy months, ``duration_mth(t) < W``, the model
pays nothing, transitions nobody, and collects the premium. A point in force past them
has its waiting period behind it; one inside them runs out the rest of it on the policy
clock.

.. rubric:: Premiums ride on pols_healthy, claims on pols_cancer

The waiver fires on the same first invasive diagnosis that starts every benefit, so the
premium stream is carried by the never-diagnosed sub-population alone and the two weights
are disjoint. :func:`pols_payer` is where the choice is made, and it is a *product*
choice: on the ``waiver_trigger = "none"`` and ``"disability"`` designs the diagnosed keep
paying and can lapse, which is why :func:`lapse_rate_canc_mth` is not simply zero. The
choice reads ``Data``'s decode of the trigger, :func:`is_diag_waiver`, which reads
``disability`` as ``none``, as :mod:`~.Cancer_JP_S` does.

.. rubric:: Dimensions

``D x hosp_stay_days`` is JPY per admission, so the inpatient benefit is
``D x L x h x pols_cancer``. ``B_tr`` is JPY per **month**, so the treatment benefit is
``B_tr x paid_months x pols_cancer`` — **no day count enters it at all**.

.. rubric:: Modules that are off in the base run

The eight optional constructions of :mod:`~.Cancer_JP_S` are kept, each at its inert base
value: the validity adjustment (``void_adjust``), anti-selective lapse
(``sel_lapse_lambda = 0``), conditioned repeats (the ``repeat_conditioned`` flag, on
model point 3), the stay's age gradient (``hosp_age_gradient``), the 保険年齢 age offset
(``mort_age_offset``), the cancer-free mortality baseline (``net_of_cancer``), repricing
at renewal (``renew_reprice_rate``) and the diagnosed lapse loading
(``lapse_canc_factor``). Each carries its state in force, so a point valued at any month
continues as it would have from issue, and a module a Reference switches on at the
valuation date reads the state the model point carries: the lapse ratio and the cohort's
share are carried on every point in force, the loading on or off, and the repricing the
renewals have given on every 定期 point, the rate 0 or not. The validity adjustment is
made at issue, so it reaches new business alone. The two constructions
:mod:`~.Cancer_JP_S` leaves out stay out: a duration-banded excess hazard, which would
need the diagnosed lives by the months since diagnosis, and 復活, modelled as a new point.

.. rubric:: The contract's bounds

:mod:`~.Cancer_JP_S` enforces only its issue ages, 20 to 75, and its text codes.
:func:`proj_len` holds a point to the rest, through lower-case References: an issue age
from ``issue_age_min``, 20, to ``issue_age_max``, 75; a terminal age, ``omega_age_male``
116 or ``omega_age_female`` 118, no later than ``omega_age_max``, 118, nor than the
mortality table's last age for the sex, so that no frame runs past that age, at most 1,188
months from an issue age of 20, the contract's longest cover, from which the compiled
model's caches are sized; and a cycle from 1 to ``cycle_months_max``, 24 months, the
pipeline's width.

Each bound is an int, which the compiled model holds as a C ``long long``: a float set on
one is truncated as it is set, 74.5 to 74, and a NaN or an infinity cannot be set at all,
which changes which points are refused, never a number of a point both engines accept,
since no formula but :func:`proj_len`'s refusals reads a bound. So each is set as a whole
number, and each refusal prints a bound as the int the compiled model holds. The
References the projection computes with, ``omega_age_male``, ``omega_age_female``,
``renewal_months`` and ``comm_renewal_start``, are floats, refused where read when not
whole, as a non-whole value would change the frame, the renewals or the commission
without a word, and held as set in both engines. So are the three switches,
``net_of_cancer``, ``hosp_age_gradient`` and ``void_adjust``, 0.0 as shipped, where
:mod:`~.Cancer_JP_S` ships False: floats, so that a value other than 0 or 1, which True
and False are, is held as set and refused in both engines, where a C ``bint`` would read
NaN, 2 or 0.5 as on. A rate is not capped where :mod:`~.Cancer_JP_S` leaves it uncapped:
an input that would carry a month's incidence, relapse or diagnosed lapse past 1, or a
diagnosed survival above 1, is refused instead, naming it.

.. rubric:: One divergence from the technical notes

As in :mod:`~.Cancer_JP_S`: the notes carry ``disch_rider`` as a model point attribute but
their cash-flow section does not define the がん退院一時金 benefit, so :func:`claims`
``(t, DISCHARGE)`` supplies a **[std]** formula built from ``product-spec.md``:
``disch_mult x A`` per qualifying discharge, on the ``disch_qual_share`` of admissions
whose stay reaches the contractual ten days. The rider is off on every model point but 8.

.. rubric:: Sign convention

The notes' ``net_cf(t)`` is already **income positive** — premiums less claims, expenses
and commission — which is the library-wide sign of :func:`net_cf`, so there is no
outgo-positive ``liability_cf`` companion to publish: one stream, one sign, one name.

.. rubric:: What the shape of the answer is

A point issued at the valuation date bears the issue-month strain, ¥74,000 of acquisition
and initial commission on the anchor cell, and then the product's cost runs almost
entirely in front of it: the sourced incidence curve rises by a factor of 11.3 from the
40-44 band to the 85-89 band. A point in force bears no strain, and carries its diagnosed
lives, its cycle and its ledgers into the projection, which a new point at the attained
age, the one restatement :mod:`~.Cancer_JP_S` admits, drops (JPLIB-SEC-PLAN.md §6.7).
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
    :mod:`~.Cancer_JP_S`'s columns, checked as :mod:`~.Cancer_JP_SEC.Data` reads it, for a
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
    """The model point's label, the ``policy_id`` column; nothing reads it.

    A reporting cell (the Space docstring), :mod:`~.Cancer_JP_S`'s, which returns ``str``
    of the column, in modelx as compiled, where it is a Python object, which
    ``spec_sec.py`` declares, since it refuses nothing.  ``Data`` refuses a ``policy_id``
    that is not text, naming the file, the column and every point at fault, where
    :mod:`~.Cancer_JP_S` reads a number as its digits and a blank as ``nan``: so the label
    is its point's column as the table holds it, as the compiled conventions hold every
    label to be (USLIB-SEC-PLAN.md R17).  ``Data`` reads no label of a point's but its
    ``point_id``.
    """
    return str(model_point()["policy_id"])


def chassis():
    """The cover chassis: ``shushin`` (終身) or ``teiki`` (10年更新 定期).

    終身 is the composite because four of the seven retrieved carriers write it, against a
    ten-year renewable term at two and a five-year one at the expense carrier.  The 定期
    flag carries automatic renewal with benefit history, waiver history and 責任開始期
    continuous across the renewal, so the frame is unchanged; what the renewal really does
    is reprice, and that is the ``renew_reprice_rate`` switch, on the policy clock.  A
    reporting cell (the Space docstring), :mod:`~.Cancer_JP_S`'s, which returns the column
    as read, refusing any other value: each projection cell branches on ``Data``'s decode
    of the same column instead, :func:`is_teiki`.
    """
    v = model_point()["chassis"]
    if v not in ("shushin", "teiki"):
        raise ValueError("invalid chassis")
    return v


def is_teiki():
    """Whether the chassis is the 10年更新 定期 flag, ``teiki``, from ``Data.is_teiki``.

    ``Data`` decodes the ``chassis`` column as :mod:`~.Cancer_JP_S`'s ``chassis() ==
    "teiki"`` compares it, and refuses a chassis other than ``shushin`` and ``teiki``.
    """
    return bool(data.is_teiki()[idx])                                # noqa: F821


def issue_age():
    """x: the 契約年齢 at issue, on a 満年齢 basis, in the composite's 20-75 range.

    The age at issue, not at the valuation date: ``age(0)`` is the attained age then.
    ``Data`` holds it to a whole number, and :func:`proj_len` refuses one outside
    ``issue_age_min`` to ``issue_age_max``, 20 to 75, naming the point, where
    :mod:`~.Cancer_JP_S` raises without naming it.  第三分野標準生命表2018 is constructed for
    use on a 保険年齢方式 (nearest-birthday) basis, so reading it at 満年齢 understates the
    valuation age by about half a year; the base run accepts the offset **[std]** and
    ``mort_age_offset`` is the switch that removes it.  From ``Data.issue_age``, ``int`` of
    the column as :mod:`~.Cancer_JP_S` reads it.
    """
    return int(data.issue_age()[idx])                                # noqa: F821


def sex():
    """The sex (M / F) of the insured.

    A unisex basis would be materially wrong at every age on this product, because the
    male and female incidence curves cross: female incidence is nearly three times male at
    35-39 and half of it at 70-74.  A reporting cell (the Space docstring),
    :mod:`~.Cancer_JP_S`'s, which returns the column as read, refusing any other value: no
    projection cell reads it here, and each reads ``Data``'s decode of the same column
    instead, :func:`sex_code`.
    """
    v = model_point()["sex"]
    if v not in ("M", "F"):
        raise ValueError("invalid sex")
    return v


def sex_code():
    """The row of the mortality table, the survival ratios and the sex limbs the sex
    selects, from ``Data.sex_code``: 0 for M, 1 for F.

    ``Data`` decodes the ``sex`` column into the row ``Data.mort_table_array``,
    ``Data.mort_age_last``, ``Data.survival_rates`` and ``Data.inc_limb`` number the sexes
    by, and refuses a sex other than the two.
    """
    return int(data.sex_code()[idx])                                 # noqa: F821


def base_amount():
    """A: the 基本給付金額, the amount every benefit in the composite is a multiple of.

    The only published course menu is ¥5,000 and ¥10,000; ¥10,000 is the composite default
    because it is the amount at which the published multiples and the published ¥1,000,000
    headline diagnosis benefit are mutually consistent.  From ``Data.base_amount``.
    """
    return float(data.base_amount()[idx])                            # noqa: F821


def diag_benefit():
    """DB: the がん診断一時金, 100 x A = ¥1,000,000 on the anchor cell.

    Payable on the first diagnosis of an 悪性新生物 on or after the がん責任開始日 and again on
    each fresh 再発 / 転移 / 新生 once the cycle has expired, with **no lifetime cap** and no
    termination on payment.  From ``Data.diag_benefit``.
    """
    return float(data.diag_benefit()[idx])                           # noqa: F821


def cycle_months():
    """C: the repeat cycle in months, measured from the **previous payment trigger**.

    At most one diagnosis payment in any two years.  The three sourced two-year designs
    measure the clock from the trigger date, from the first day of the calendar month of
    the previous payment, and from the start date of the last hospitalisation; only the
    first needs no second date carried alongside, and it is the one modelled.  ``Data``
    holds it to a whole number of months, and :func:`proj_len` to 1 to
    ``cycle_months_max``, 24, the width of the pipeline.  From ``Data.cycle_months``.
    """
    return int(data.cycle_months()[idx])                             # noqa: F821


def insitu_pct():
    """u: the 上皮内新生物 grading of the diagnosis benefit, in {1.00, 0.50, 0.10}.

    The three sourced treatments of in-situ disease — full rate, half rate and 10% — are a
    single model-point parameter, which ``Data`` holds from 0 to 1.  Whatever the grading,
    the benefit is payable **once**, on its own cap, is not payable after a full-rate
    benefit, and does not trigger the premium waiver.  From ``Data.insitu_pct``.
    """
    return float(data.insitu_pct()[idx])                             # noqa: F821


def daily_amount():
    """D: the がん入院給付金日額, equal to A in the composite.

    Paid per day of a cancer hospitalisation with **no per-hospitalization day limit and
    no 通算 lifetime limit** — the structural difference from the medical chassis.  From
    ``Data.daily_amount``.
    """
    return float(data.daily_amount()[idx])                           # noqa: F821


def surg_mult():
    """m_s: the がん手術給付金 as a multiple of A, 20 on the composite.

    Unlimited count; simultaneous procedures count as one.  Payable in full on 上皮内新生物 as
    well, which is why :func:`claims` ``(t, SURGERY)`` has two limbs.  From
    ``Data.surg_mult``.
    """
    return float(data.surg_mult()[idx])                              # noqa: F821


def treat_benefit():
    """B_tr: the がん治療給付金 per qualifying **calendar month**, 10 x A on the composite.

    An indicator per month, not a count and not a duration: a prescription covering two
    months pays one month, and two triggers in one month pay once.  From
    ``Data.treat_benefit``.
    """
    return float(data.treat_benefit()[idx])                          # noqa: F821


def treat_cap():
    """K: the lifetime cap on the monthly treatment benefit, in months.

    60 at the two carriers that write the benefit; 12 on model point 4.  ``Data`` holds it
    to a whole number of months, zero or more.  A life diagnosed at the anchor age
    accumulates an expected 12.98 qualifying months against it, so the cap binds for a
    long-course minority, which is why :func:`treat_months` cannot be dropped.  From
    ``Data.treat_cap``.
    """
    return int(data.treat_cap()[idx])                                # noqa: F821


def outp_daily():
    """The がん通院給付金日額, equal to A in the composite.

    Treatment-linked — attendance *for* surgery, radiation, thermal therapy or non-oral
    chemotherapy, not attendance for follow-up — and with no day limit.  From
    ``Data.outp_daily``.
    """
    return float(data.outp_daily()[idx])                             # noqa: F821


def wait_months():
    """W: the 90-day waiting period expressed on the monthly grid, 3 months.

    がん責任開始日 is the 91st day counting the 責任開始日 as day 1 at five carriers; two write
    three calendar months instead.  On a monthly grid these are the same boundary
    **[std]**.  Counted in policy months, on the policy clock; ``Data`` holds it to a whole
    number of months, zero or more.  From ``Data.wait_months``.
    """
    return int(data.wait_months()[idx])                              # noqa: F821


def prem_period_type():
    """The premium-paying period **as a category**: ``whole_life`` (終身払) or ``to_65``.

    Named ``prem_period_type`` and not ``prem_period`` because the library reserves
    ``prem_period`` for a **duration in the model's own grid unit**; this returns one of
    two labels.  The model point column keeps the name ``prem_period``.  終身払 is the
    composite default and the design under which **no surrender value ever arises**.  A
    reporting cell (the Space docstring), :mod:`~.Cancer_JP_S`'s, which returns the column
    as read, refusing any other value: each projection cell branches on ``Data``'s decode
    of the same column instead, :func:`is_short_pay`.
    """
    v = model_point()["prem_period"]
    if v not in ("whole_life", "to_65"):
        raise ValueError("invalid prem_period")
    return v


def is_short_pay():
    """Whether the premium-paying period is 65歳払済, ``to_65``, from ``Data.is_short_pay``.

    ``Data`` decodes the ``prem_period`` column as :mod:`~.Cancer_JP_S`'s
    ``prem_period_type() == "to_65"`` compares it, and refuses a period other than
    ``whole_life`` and ``to_65``.  The period's end is :mod:`~.Cancer_JP_S`'s age 65, which
    :func:`prem_payable` and :func:`proj_len` read as it does.
    """
    return bool(data.is_short_pay()[idx])                            # noqa: F821


def premium_mth_pp():
    """P: the level **monthly** office premium per policy at issue **[std]**.

    An input, not a computed quantity: no carrier publishes a rate table for a cancer main
    contract, and the anchor's ¥3,000 is a round modelling figure.  ``Data`` holds it above
    0.  On the 定期 flag a renewal reprices it by :func:`premium_factor`.  From
    ``Data.premium``.
    """
    return float(data.premium()[idx])                                # noqa: F821


def prem_mode():
    """The premium frequency; 月払 (monthly) throughout the composite.

    Carried because the product documentation distinguishes 月払 / 半年払 / 年払, and inert on
    a monthly grid whose step *is* the payment interval.  ``Data`` holds it to the three.
    A reporting cell (the Space docstring), which returns the column as read, refusing any
    other value: no formula reads the mode, so it has no decode, and the label validates
    its column, as the other four do, so that it returns text or raises in either engine.
    """
    v = model_point()["prem_mode"]
    if v not in ("monthly", "semiannual", "annual"):
        raise ValueError("invalid prem_mode")
    return v


def waiver_trigger():
    """The 保険料払込免除 trigger: ``cancer_diag``, ``disability`` or ``none``.

    ``cancer_diag`` is the composite: the waiver fires on the first 悪性新生物 diagnosis on or
    after the がん責任開始日, and 上皮内新生物 does not trigger it.  Premiums ride on
    :func:`pols_healthy`, and a diagnosed life has no premium to miss and no surrender
    value to take, so it cannot lapse.  On the other two designs both of those reverse;
    see :func:`pols_payer` and :func:`lapse_rate_canc_mth`.  The disability incidence
    itself is out of scope **[std scope]**.  A reporting cell (the Space docstring),
    :mod:`~.Cancer_JP_S`'s, which returns the column as read, refusing any other value:
    each projection cell branches on ``Data``'s decode of the same column instead,
    :func:`is_diag_waiver`.
    """
    v = model_point()["waiver_trigger"]
    if v not in ("cancer_diag", "disability", "none"):
        raise ValueError("invalid waiver_trigger")
    return v


def is_diag_waiver():
    """Whether the waiver fires on the first 悪性新生物 diagnosis, ``cancer_diag``, from
    ``Data.is_diag_waiver``.

    ``Data`` decodes the ``waiver_trigger`` column as :mod:`~.Cancer_JP_S`'s
    ``waiver_trigger() == "cancer_diag"`` compares it, so that ``disability`` reads as
    ``none`` does, as in :mod:`~.Cancer_JP_S`, and refuses a trigger other than the three.
    """
    return bool(data.is_diag_waiver()[idx])                          # noqa: F821


def adv_rider():
    """Whether the がん先進医療特約 is attached.

    A reimbursement of the 技術料 in full against a ¥20,000,000 lifetime cap, with a 10% cash
    top-up capped at ¥500,000 per 療養; the rider terminates when the cap is reached, which
    :func:`adv_pay` implements as a draw against :func:`adv_paid`.  ``bool`` of the
    column, which ``Data`` holds to True or False, or 0 or 1.
    """
    return bool(data.adv_rider()[idx])                               # noqa: F821


def disch_rider():
    """Whether the がん退院一時金 rider is attached; false on the anchor cell.

    ¥100,000 on discharge from a covered stay of ten or more consecutive days, a **[std]**
    construction here; see the Space docstring.  ``bool`` of the column, which ``Data``
    holds to True or False, or 0 or 1.
    """
    return bool(data.disch_rider()[idx])                             # noqa: F821


def repeat_conditioned():
    """Whether second and later diagnosis payments require the insured to be in treatment.

    False in the composite.  Two of the three sourced two-year designs do condition it,
    and the switch multiplies the relapse hazard by ``treat_prob``.  ``bool`` of the
    column, which ``Data`` holds to True or False, or 0 or 1.
    """
    return bool(data.repeat_conditioned()[idx])                      # noqa: F821


# ===== Cells: the opening state =====


def pols_healthy_init():
    """The share of the policies in force at the valuation date never diagnosed.

    :mod:`~.Cancer_JP_S`'s ``pols_healthy`` entering the month a point is valued at, over
    its ``pols_if`` there: the policies that still pay premium on the composite and still
    carry the first-diagnosis benefit.  1 while the point is inside its waiting period, and
    on a point not yet in force, which ``Data`` requires.  History, read from the model
    point; with :func:`pols_open_init` and the pipeline it sums to 1.
    """
    return float(data.pols_healthy_init()[idx])                      # noqa: F821


def pols_open_init():
    """The share of the policies in force at the valuation date diagnosed with the cycle run
    out: eligible for a repeat payment.

    :mod:`~.Cancer_JP_S`'s ``pols_open`` entering the month a point is valued at, over its
    ``pols_if`` there.  A cycle that ends at the valuation instant is open: the cohort it
    releases is in :mod:`~.Cancer_JP_S`'s state at that month already.  0 before
    ``duration_mth = C + W``, 27 as shipped, since no cycle can have run out sooner, and on
    a point not yet in force, both of which ``Data`` requires.
    """
    return float(data.pols_open_init()[idx])                         # noqa: F821


def pols_locked_init(lag):
    """The share of the policies in force at the valuation date diagnosed ``lag`` months
    after their last payment trigger, still inside the cycle.

    One cohort of the **cycle pipeline**: :mod:`~.Cancer_JP_S`'s triggers of the policy
    month ``lag`` months before the valuation date, carried to it on the diagnosed
    survival, over the count in force there, read from ``locked_pipeline_sec.csv``,
    ``Data.locked_pipeline_array``, at the point's row and the lag.  ``lag`` runs from 1 to
    ``C - 1``: the cohort ``C`` months back unlocked at the valuation instant and is open.
    A cohort is held only where a trigger could have fallen, after the waiting period, so
    the pipeline is sparse until ``duration_mth = C + W - 1``: lags 1 to ``min(C - 1,
    duration_mth - W)``, which :func:`proj_len` checks the companion holds exactly, before
    this reads it, so that the array's column ``lag`` is the cohort at that lag, and no
    read meets its padding.  0 at any other lag and on a point not yet in force, without a
    read.  :func:`pols_locked_frac` opens with the sum, and :func:`unlock_frac` releases the
    cohort at ``t = C - lag``.
    """
    if lag < 1 or lag > min(cycle_months() - 1, duration_mth_init() - wait_months()):
        return 0.0
    proj_len()
    return float(data.locked_pipeline_array()[idx, lag])             # noqa: F821


def insitu_avail_init():
    """Z at the valuation instant: the probability the once-only 上皮内新生物 tier is unused.

    :mod:`~.Cancer_JP_S`'s ``insitu_avail`` entering the month a point is valued at, per
    never-diagnosed policy, a probability ``Data`` holds from 0 to 1; 1 on a point not yet
    in force.  :func:`insitu_avail` carries it on, and :func:`insitu_used` opens at its
    complement.
    """
    return float(data.insitu_avail_init()[idx])                      # noqa: F821


def treat_months_init():
    """M at the valuation instant: the treatment months paid toward the cap K, per
    diagnosed life.

    :mod:`~.Cancer_JP_S`'s ``treat_months`` entering the month a point is valued at, the
    cohort average its first diagnoses have diluted; ``Data`` holds it to a number, zero
    or more, and to 0 on a point not yet in force, and :func:`proj_len` to the point's
    ``treat_cap`` within what :func:`check_treat_cap` allows.  History no Reference gives:
    point 4's cap of 12 months binds from policy month 275.
    """
    return float(data.treat_months_init()[idx])                      # noqa: F821


def adv_paid_init():
    """V at the valuation instant: the 先進医療 技術料 paid toward the lifetime cap, per
    diagnosed life.

    :mod:`~.Cancer_JP_S`'s ``adv_paid`` entering the month a point is valued at, the cohort
    average its first diagnoses have diluted, in yen; ``Data`` holds it to a number, zero
    or more, and to 0 without the rider or on a point not yet in force, and
    :func:`proj_len` to the cap it draws on, :func:`adv_cap_eff`, within what
    :func:`check_adv_cap` allows.
    """
    return float(data.adv_paid_init()[idx])                          # noqa: F821


def adv_capped_init():
    """Whether the 先進医療 rider was exhausted before the valuation date.

    True where :mod:`~.Cancer_JP_S`'s ledger had reached the cap at the valuation instant,
    ``adv_paid_init >= adv_cap`` under the cap then in force, where its draw is 0.  Read
    from the model point, 0 or 1, and 0 without the rider or on a point not yet in force,
    which ``Data`` requires.  The flag holds the room at the cap the ledger was drawn under
    (:func:`adv_cap_eff`), so that a cap raised at the valuation date does not reopen it.
    """
    return bool(data.adv_capped_init()[idx])                         # noqa: F821


def lapse_cum_init():
    """w_cum at the valuation instant: the share of the issued cohort lapsed while never
    diagnosed, before month 0.

    :mod:`~.Cancer_JP_S`'s ``lapse_cum`` entering the month a point is valued at, its
    never-diagnosed lapses since issue over its policies issued, net of the validity
    adjustment, which its selective-lapse loading compares with ``sel_lapse_ref``: what a
    point in force carries so that the loading reads the lapses of the *original* block,
    not of the block in force at the valuation date.  History, read from the model point;
    0 on a point not yet in force, which ``Data`` requires.
    """
    return float(data.lapse_cum_init()[idx])                         # noqa: F821


def cohort_frac_init():
    """The share of the issued cohort in force and never diagnosed at the valuation
    instant.

    :mod:`~.Cancer_JP_S`'s ``pols_healthy`` entering the month a point is valued at, over
    its policies issued, net of the validity adjustment, from which :func:`cohort_frac`
    carries the share on.  History, read from the model point; 1 on a point not yet in
    force, which ``Data`` requires, with ``lapse_cum_init`` no more than 1 less it.
    """
    return float(data.cohort_frac_init()[idx])                       # noqa: F821


def premium_factor_init():
    """The repricing factor in force before the valuation instant, on the 定期 flag.

    :mod:`~.Cancer_JP_S`'s ``premium_factor`` of the policy month before the valuation
    date: the product of the repricings the ten-year renewals so far have given.  A
    renewal falling at the valuation instant is month 0's, made at the valuation date's
    ``renew_reprice_rate`` (:func:`premium_factor`).  History no Reference gives, since
    :mod:`~.Cancer_JP_S` recomputes it from a flat rate; ``Data`` holds it above 0, and to
    1 on the 終身 chassis and on a point not yet in force.
    """
    return float(data.premium_factor_init()[idx])                    # noqa: F821


# ===== Cells: the projection frame =====


def pols_if_init():
    """Policies in force at the valuation date, before any month-0 event.

    ``policy_count()`` for a point already in force at ``t = 0``
    (``duration_mth_init() > 0``), and 0 for one issued at or after it, whose policies
    enter through :func:`pols_new_biz` in the issue month instead, as in
    ``basiclife.BasicTerm_SE``.  So on a point issued at ``t = 0`` this is 0, and
    ``pols_if(0)`` is the issued count, less the validity adjustment where it is on.
    """
    return policy_count() if duration_mth_init() > 0 else 0.0


def policy_count():
    """The number of policies the model point stands for, its ``policy_count`` column.

    A point in force at the valuation date counts the policies in force then, before any
    month-0 event; any other point counts the policies it issues.  Either way the count
    enters the projection once: every count is ``policy_count()`` times a share
    (:func:`pols_healthy_frac`, :func:`pols_locked_frac`, :func:`pols_open_frac`), and every
    opening-state column is a share or a per-life ledger.  From ``Data.policy_count``.
    """
    return float(data.policy_count()[idx])                           # noqa: F821


def duration_mth_init():
    """Completed policy months at the valuation date, the ``duration_mth`` column.

    The policy's age in months at ``t = 0``: 120 for the anchor cell in force ten years, 0
    for a point issued at the valuation date, and -13 for one to be issued 13 months after
    it, which ``Data`` admits up to ``future_horizon_mth`` months ahead.  It is read as
    ``basiclife.BasicTerm_SE`` reads it, and is the one fact the policy clock takes from
    the model point.  From ``Data.duration_mth``.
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
    ``k`` months later.  It is the base of every recursion: the three states, the in-situ
    tier, the two ledgers, the cohort's share and the lapse ratio open there, from the
    opening state, and none reads a month before it.
    """
    return max(0, -duration_mth_init())


def is_active(t):
    """Whether month t is inside cover: issued, and not yet ended.

    ``0 <= duration_mth(t) < end_mth()``.  False before issue and from the month cover has
    ended, ``t = proj_len()``.  Outside cover every flow is zero, and no cell evaluates a
    rate there: no table is read at a policy year or an attained age the policy does not
    have.
    """
    return 0 <= duration_mth(t) < end_mth()


def omega_age():
    """The terminal age of 第三分野標準生命表2018: 116 male, 118 female.

    ``omega_age_male`` or ``omega_age_female``, whole numbers of years, which
    :func:`proj_len` refuses when not whole, later than ``omega_age_max`` or than the
    mortality table's last age for the sex, or below the issue age.  Both terminal rates
    are sourced ``q = 1.00000`` rows, so the frame ends where the published table ends.
    The sex is ``Data``'s decode, :func:`sex_code`.  ``int`` of the float Reference is the
    one call into Python a compiled formula keeps (``model-sec.md``, *No Python call
    kept*): a Python int, converted back to a C ``long long``, exact at every whole value
    and raising as modelx raises at an infinity or a NaN, once a point, the cell being
    cached.
    """
    if sex_code() == 0:
        return int(omega_age_male)                                   # noqa: F821
    return int(omega_age_female)                                     # noqa: F821


def end_mth():
    """The policy month cover ends at: :mod:`~.Cancer_JP_S`'s frame from issue.

    ``12 (omega_age() - x + 1)``, the whole of life to the terminal age, the terminal
    age's own twelve months included: 924 on the anchor cell.  Nothing shortens it, the
    定期 flag's renewals included, which are automatic.  The last covered month is
    ``duration_mth(t) = end_mth() - 1``, and :func:`is_active` is false from ``end_mth()``
    on.
    """
    return 12 * (omega_age() - issue_age() + 1)


def proj_len():
    """The number of months from the valuation date to the end of cover.

    ``end_mth() - duration_mth_init()``: 924 for the anchor cell issued at ``t = 0``, 804
    for it in force 120 months, and the frame from issue plus ``k`` for a point issued
    ``k`` months after the valuation date.  The frame is ``t = 0, 1, ..., proj_len() - 1``;
    ``proj_len()`` is its exclusive end and the row count of :func:`result_cf`.

    It refuses, raising ``ValueError`` naming the point, each in this order:

    * on every point, first, a Reference outside the domain it has on every point, so
      that a value one point refuses every point refuses, whatever the point
      (JPLIB-SEC-PLAN.md §4, *Decided at the review of M5*): each Reference any point
      reads, every point or some, is refused there when it is not a finite number.  A
      bound of the contract that is not a whole number, ``issue_age_min``,
      ``issue_age_max``, ``omega_age_max`` or ``cycle_months_max``, which only refusals
      read: no comparison with NaN holds, so at NaN each would bound nothing, and at an
      infinity it bounds nothing, or its refusal's ``int()`` raises ``OverflowError`` in
      place of the message (§4, *Decided at the reviews of M10, M4 and Term's pool*); and
      a fraction would print as the whole number below it, which a lower bound does not
      hold.  ``omega_age_male`` or ``omega_age_female`` that is not a whole number of
      years, 0 or more.  A Reference every point reads outside its domain:
      ``mort_be_factor``, a finite number, zero or more; ``mort_age_offset``, from 0 to 1;
      ``net_of_cancer``, ``hosp_age_gradient`` and ``void_adjust``, each True or False, or
      0 or 1, since a switch reads any other value as on or off without a word;
      ``insitu_share``, ``hosp_rate``, ``surg_per_hosp``, ``surg_per_insitu`` and
      ``outp_days``, each a finite number, zero or more; ``rel_rate``, from 0 to 12, so
      that a month's relapse is a probability; ``treat_prob``, from 0 to 1, an indicator a
      month; ``sel_lapse_lambda``, a finite number, zero or more, and ``sel_lapse_ref``,
      from 0 to 1; ``adv_freq`` and ``adv_topup_rate``, each a finite number, since every
      point's ledger and claim read them times a draw of 0 without the rider;
      ``adv_topup_cap`` and ``adv_cap``, each a finite number, zero or more, since every
      point's claim and ledger residual read them; ``comm_renewal_start``, a whole number
      of months, zero or more; and ``roll_fwd_tol``, a finite number: at infinity every
      check would pass whatever it compares, and at NaN or minus infinity each would fail
      whatever it compares.  And each Reference some points read that is not a finite
      number: ``cancer_death_share``, whatever ``net_of_cancer``; ``adv_sev``;
      ``disch_mult`` and ``disch_qual_share``; ``lapse_canc_factor``; and
      ``renew_reprice_rate`` and ``renewal_months``, each range refused on the points that
      read it, as below;
    * a point the contract does not issue: an issue age below ``issue_age_min``, 20, or
      above ``issue_age_max``, 75, as :mod:`~.Cancer_JP_S` refuses; a terminal age of the
      point's sex above ``omega_age_max``, 118, above the last age ``mort_table.csv``
      holds for the sex, or below the issue age, where a frame would read a rate the table
      lacks or run no month; a cycle outside 1 to ``cycle_months_max``, 24, where
      :mod:`~.Cancer_JP_S`'s look-back recurses without end at 0; and a 65歳払済 point
      issued at 65 or later, which pays no premium.  So no frame runs past age
      ``omega_age_max``, at most 1,188 months from an issue age of ``issue_age_min``, the
      contract's longest cover;
    * one whose cover ended at or before the valuation date, which an in-force extract
      should not carry;
    * a cycle pipeline that does not hold exactly the lags the point reads: lags 1 to
      ``min(C - 1, duration_mth - W)`` on a point in force, one each, and none on any
      other point.  ``Data`` refuses a lag that is not whole, a lag twice and a lag
      outside 1 to the point's ``C - 1`` and ``duration_mth - W``, so the count of its
      lags, ``Data.locked_pipeline_count``, is the one thing left to hold;
    * a Reference outside its range on the points that read it: ``cancer_death_share``,
      from 0 to 1, where ``net_of_cancer`` is on; on a 先進医療 point, ``adv_freq``, from 0
      to 12, so that a month's frequency is at most 1 and the reimbursements it pays never
      pass the room left, and ``adv_topup_rate`` and ``adv_sev``, each zero or more; on a
      退院一時金 point, ``disch_mult``, zero or more, and ``disch_qual_share``, from 0 to 1;
      ``lapse_canc_factor``, zero or more, on a point whose waiver does not fire on
      diagnosis, the only one to read it; and on a 定期 point, ``renew_reprice_rate``,
      above -1, and ``renewal_months``, a whole number of months, 1 or more.  The
      repricing's domain is chosen: at -1 or below a renewal would leave a premium of 0 or
      of the wrong sign, which is no repricing;
    * a ledger opened past the cap it draws on by more than half what its check allows in
      the valuation month, where the draw is 0: ``treat_months_init`` above the point's
      ``treat_cap`` by more than ``roll_fwd_tol / 2``, and on a 先進医療 point
      ``adv_paid_init`` above :func:`adv_cap_eff` by more than ``roll_fwd_tol`` times
      ``adv_cap``, halved, half the excursions :func:`check_treat_cap` and
      :func:`check_adv_cap` allow.  The other half is the rounding's.  A ledger past its
      cap draws nothing, and moves only by its dilution, ``(M + 0) c / (c + d)``, whose two
      roundings, the ratio at most 1, carry it up by at most 2**-52 of itself a month: over
      a frame of at most 1,308 months, at most ``1308 * 2**-52`` of the ledger, 3.5e-12
      months on a 12-month cap and 1.7e-11 on a 60-month one, under half the shipped
      tolerance on a cap of 172 months or less, and 2.9e-13 of the 先進医療 cap, whatever
      the cap.  So a ledger the frame accepts closes its check in every month; every state
      :mod:`~.Cancer_JP_S` reaches is accepted, its ledger past its cap by that rounding
      alone; and a ledger flagged capped, which draws on itself, is not refused, a cap
      lowered below it leaving the rider closed;
    * a diagnosed lapse loading that could carry a month's lapse past 1, where the
      diagnosed lives would go below 0: ``lapse_canc_factor`` times
      ``Data.lapse_rate_mth_max``, the lapse table's largest monthly rate, must be 1 or
      less on a point that reads it;
    * a loading under which a month's incidence could pass 1, each path bounded in its
      cells' own order, so that the bound is the largest value the cell can take, float
      for float: ``Data.inc_rate_max``, the incidence table's largest annual rate on either
      sex limb, times the loading at a lapse ratio of 1, the most the ratio can be, ``1 +
      sel_lapse_lambda (1 - sel_lapse_ref)``, and a twelfth of that, as
      :func:`inc_rate_mth` takes it, must be 1 or less, where the never-diagnosed lives
      would go below 0; and ``insitu_share`` times the loaded rate, and a twelfth of that,
      as :func:`insitu_rate_mth` takes it, must be 1 or less, where the in-situ tier would
      go below 0.

    Expense and commission levels and expense inflation are not refused: a non-finite one
    reaches :func:`net_cf` and fails :func:`check_net_cf`.  Every report and check reads
    this cell first, so no point outside them is projected.  A refusal prints a Reference
    as the compiled model holds it, a rate, a share, a tolerance, a switch or a
    computation parameter as a float and a bound as an int.  The compiled model holds each
    bound as a C ``long long``, which a NaN or an infinity cannot be set on and a fraction
    is truncated on as it is set, so a bound's refusals here are modelx's alone (the Space
    docstring's *The contract's bounds*).  The point's sex, chassis, premium period and waiver
    trigger are ``Data``'s decodes, the sex named in a refusal by its code's letter.
    """
    if not issue_age_min % 1.0 == 0.0:                               # noqa: F821
        raise ValueError(f"point_id {point_id()}: issue_age_min must be a whole number of "
                         f"years, not {float(issue_age_min)}")  # noqa: F821
    if not issue_age_max % 1.0 == 0.0:                               # noqa: F821
        raise ValueError(f"point_id {point_id()}: issue_age_max must be a whole number of "
                         f"years, not {float(issue_age_max)}")  # noqa: F821
    if not omega_age_max % 1.0 == 0.0:                               # noqa: F821
        raise ValueError(f"point_id {point_id()}: omega_age_max must be a whole number of "
                         f"years, not {float(omega_age_max)}")  # noqa: F821
    if not cycle_months_max % 1.0 == 0.0:                            # noqa: F821
        raise ValueError(f"point_id {point_id()}: cycle_months_max must be a whole number of "
                         f"months, not {float(cycle_months_max)}")  # noqa: F821
    if not (omega_age_male >= 0.0 and omega_age_male % 1.0 == 0.0):  # noqa: F821
        raise ValueError(f"point_id {point_id()}: omega_age_male must be a whole number of "
                         f"years, 0 or more, not {float(omega_age_male)}")  # noqa: F821
    if not (omega_age_female >= 0.0 and omega_age_female % 1.0 == 0.0):  # noqa: F821
        raise ValueError(f"point_id {point_id()}: omega_age_female must be a whole number of "
                         f"years, 0 or more, not {float(omega_age_female)}")  # noqa: F821
    if not (mort_be_factor >= 0.0 and mort_be_factor - mort_be_factor == 0.0):  # noqa: F821
        raise ValueError(f"point_id {point_id()}: mort_be_factor must be a finite number, "
                         f"0 or more, not {float(mort_be_factor)}")  # noqa: F821
    if not (mort_age_offset >= 0.0 and mort_age_offset <= 1.0):      # noqa: F821
        raise ValueError(f"point_id {point_id()}: mort_age_offset must be a number from 0 "
                         f"to 1, not {float(mort_age_offset)}")      # noqa: F821
    if not (net_of_cancer == 0 or net_of_cancer == 1):               # noqa: F821
        raise ValueError(f"point_id {point_id()}: net_of_cancer must be True or False, or 0 "
                         f"or 1, not {float(net_of_cancer)}")        # noqa: F821
    if not (hosp_age_gradient == 0 or hosp_age_gradient == 1):       # noqa: F821
        raise ValueError(f"point_id {point_id()}: hosp_age_gradient must be True or False, "
                         f"or 0 or 1, not {float(hosp_age_gradient)}")  # noqa: F821
    if not (void_adjust == 0 or void_adjust == 1):                   # noqa: F821
        raise ValueError(f"point_id {point_id()}: void_adjust must be True or False, or 0 "
                         f"or 1, not {float(void_adjust)}")          # noqa: F821
    if not (insitu_share >= 0.0 and insitu_share - insitu_share == 0.0):  # noqa: F821
        raise ValueError(f"point_id {point_id()}: insitu_share must be a finite number, 0 "
                         f"or more, not {float(insitu_share)}")      # noqa: F821
    if not (rel_rate >= 0.0 and rel_rate <= 12.0):                   # noqa: F821
        raise ValueError(f"point_id {point_id()}: rel_rate must be a number from 0 to 12, "
                         f"not {float(rel_rate)}")                   # noqa: F821
    if not (treat_prob >= 0.0 and treat_prob <= 1.0):                # noqa: F821
        raise ValueError(f"point_id {point_id()}: treat_prob must be a number from 0 to 1, "
                         f"not {float(treat_prob)}")                 # noqa: F821
    if not (hosp_rate >= 0.0 and hosp_rate - hosp_rate == 0.0):      # noqa: F821
        raise ValueError(f"point_id {point_id()}: hosp_rate must be a finite number, 0 or "
                         f"more, not {float(hosp_rate)}")            # noqa: F821
    if not (surg_per_hosp >= 0.0 and surg_per_hosp - surg_per_hosp == 0.0):  # noqa: F821
        raise ValueError(f"point_id {point_id()}: surg_per_hosp must be a finite number, 0 "
                         f"or more, not {float(surg_per_hosp)}")     # noqa: F821
    if not (surg_per_insitu >= 0.0                                   # noqa: F821
            and surg_per_insitu - surg_per_insitu == 0.0):           # noqa: F821
        raise ValueError(f"point_id {point_id()}: surg_per_insitu must be a finite number, "
                         f"0 or more, not {float(surg_per_insitu)}")  # noqa: F821
    if not (outp_days >= 0.0 and outp_days - outp_days == 0.0):      # noqa: F821
        raise ValueError(f"point_id {point_id()}: outp_days must be a finite number, 0 or "
                         f"more, not {float(outp_days)}")            # noqa: F821
    if not (sel_lapse_lambda >= 0.0                                  # noqa: F821
            and sel_lapse_lambda - sel_lapse_lambda == 0.0):         # noqa: F821
        raise ValueError(f"point_id {point_id()}: sel_lapse_lambda must be a finite number, "
                         f"0 or more, not {float(sel_lapse_lambda)}")  # noqa: F821
    if not (sel_lapse_ref >= 0.0 and sel_lapse_ref <= 1.0):          # noqa: F821
        raise ValueError(f"point_id {point_id()}: sel_lapse_ref must be a number from 0 to "
                         f"1, not {float(sel_lapse_ref)}")           # noqa: F821
    if not adv_freq - adv_freq == 0.0:                               # noqa: F821
        raise ValueError(f"point_id {point_id()}: adv_freq must be a finite number, not "
                         f"{float(adv_freq)}")                       # noqa: F821
    if not adv_topup_rate - adv_topup_rate == 0.0:                   # noqa: F821
        raise ValueError(f"point_id {point_id()}: adv_topup_rate must be a finite number, "
                         f"not {float(adv_topup_rate)}")             # noqa: F821
    if not (adv_topup_cap >= 0.0 and adv_topup_cap - adv_topup_cap == 0.0):  # noqa: F821
        raise ValueError(f"point_id {point_id()}: adv_topup_cap must be a finite number, 0 "
                         f"or more, not {float(adv_topup_cap)}")     # noqa: F821
    if not (adv_cap >= 0.0 and adv_cap - adv_cap == 0.0):            # noqa: F821
        raise ValueError(f"point_id {point_id()}: adv_cap must be a finite number, 0 or "
                         f"more, not {float(adv_cap)}")              # noqa: F821
    if not (comm_renewal_start >= 0.0 and comm_renewal_start % 1.0 == 0.0):  # noqa: F821
        raise ValueError(f"point_id {point_id()}: comm_renewal_start must be a whole number "
                         f"of months, 0 or more, not {float(comm_renewal_start)}")  # noqa: F821
    if not roll_fwd_tol - roll_fwd_tol == 0.0:                       # noqa: F821
        raise ValueError(f"point_id {point_id()}: roll_fwd_tol must be a finite number, not "
                         f"{float(roll_fwd_tol)}")                   # noqa: F821
    if not cancer_death_share - cancer_death_share == 0.0:           # noqa: F821
        raise ValueError(f"point_id {point_id()}: cancer_death_share must be a finite "
                         f"number, not {float(cancer_death_share)}")  # noqa: F821
    if not adv_sev - adv_sev == 0.0:                                 # noqa: F821
        raise ValueError(f"point_id {point_id()}: adv_sev must be a finite number, not "
                         f"{float(adv_sev)}")                        # noqa: F821
    if not disch_mult - disch_mult == 0.0:                           # noqa: F821
        raise ValueError(f"point_id {point_id()}: disch_mult must be a finite number, not "
                         f"{float(disch_mult)}")                     # noqa: F821
    if not disch_qual_share - disch_qual_share == 0.0:               # noqa: F821
        raise ValueError(f"point_id {point_id()}: disch_qual_share must be a finite number, "
                         f"not {float(disch_qual_share)}")           # noqa: F821
    if not lapse_canc_factor - lapse_canc_factor == 0.0:             # noqa: F821
        raise ValueError(f"point_id {point_id()}: lapse_canc_factor must be a finite number, "
                         f"not {float(lapse_canc_factor)}")          # noqa: F821
    if not renew_reprice_rate - renew_reprice_rate == 0.0:           # noqa: F821
        raise ValueError(f"point_id {point_id()}: renew_reprice_rate must be a finite "
                         f"number, not {float(renew_reprice_rate)}")  # noqa: F821
    if not renewal_months - renewal_months == 0.0:                   # noqa: F821
        raise ValueError(f"point_id {point_id()}: renewal_months must be a finite number, "
                         f"not {float(renewal_months)}")             # noqa: F821
    x = issue_age()
    if x < issue_age_min or x > issue_age_max:                       # noqa: F821
        raise ValueError(
            f"point_id {point_id()}: the issue age, {x}, is outside issue_age_min to "
            f"issue_age_max, {int(issue_age_min)} to {int(issue_age_max)}")  # noqa: F821
    w = omega_age()
    if w > omega_age_max:                                            # noqa: F821
        raise ValueError(
            f"point_id {point_id()}: the terminal age for sex "
            f"{'M' if sex_code() == 0 else 'F'}, {w}, is above omega_age_max, "
            f"{int(omega_age_max)}")                                 # noqa: F821
    last = data.mort_age_last()[sex_code()]                          # noqa: F821
    if w > last:
        raise ValueError(
            f"point_id {point_id()}: the terminal age for sex "
            f"{'M' if sex_code() == 0 else 'F'}, {w}, is above mort_table.csv's last age "
            f"for the sex, {last}")
    if w < x:
        raise ValueError(
            f"point_id {point_id()}: the terminal age for sex "
            f"{'M' if sex_code() == 0 else 'F'}, {w}, is below the issue age, {x}")
    c = cycle_months()
    if c < 1 or c > cycle_months_max:                                # noqa: F821
        raise ValueError(
            f"point_id {point_id()}: the cycle, {c} months, is outside 1 to "
            f"cycle_months_max, {int(cycle_months_max)}")            # noqa: F821
    if is_short_pay() and x >= 65:
        raise ValueError(
            f"point_id {point_id()}: a to_65 point issued at {x} pays no premium before "
            f"age 65")
    n = end_mth() - duration_mth_init()
    if n <= 0:
        raise ValueError(
            f"point_id {point_id()}: duration_mth {duration_mth_init()} is at or past the "
            f"end of cover, policy month {end_mth()}")
    lags = min(c - 1, max(duration_mth_init() - wait_months(), 0))
    held = data.locked_pipeline_count()[idx]                         # noqa: F821
    if held != lags:
        raise ValueError(
            f"point_id {point_id()}: locked_pipeline_sec.csv holds {held} lags, where a "
            f"point in force {max(duration_mth_init(), 0)} months holds one for each of "
            f"its lags 1 to {lags}, min(cycle_months - 1, duration_mth - wait_months)")
    if net_of_cancer:                                                # noqa: F821
        if not (cancer_death_share >= 0.0 and cancer_death_share <= 1.0):  # noqa: F821
            raise ValueError(f"point_id {point_id()}: cancer_death_share must be a number "
                             f"from 0 to 1, not {float(cancer_death_share)}")  # noqa: F821
    if adv_rider():
        if not (adv_freq >= 0.0 and adv_freq <= 12.0):               # noqa: F821
            raise ValueError(f"point_id {point_id()}: adv_freq must be a number from 0 to "
                             f"12, not {float(adv_freq)}")           # noqa: F821
        if not adv_topup_rate >= 0.0:                                # noqa: F821
            raise ValueError(f"point_id {point_id()}: adv_topup_rate must be a finite "
                             f"number, 0 or more, not {float(adv_topup_rate)}")  # noqa: F821
        if not adv_sev >= 0.0:                                       # noqa: F821
            raise ValueError(f"point_id {point_id()}: adv_sev must be a finite number, 0 or "
                             f"more, not {float(adv_sev)}")          # noqa: F821
    if disch_rider():
        if not disch_mult >= 0.0:                                    # noqa: F821
            raise ValueError(f"point_id {point_id()}: disch_mult must be a finite number, 0 "
                             f"or more, not {float(disch_mult)}")    # noqa: F821
        if not (disch_qual_share >= 0.0 and disch_qual_share <= 1.0):  # noqa: F821
            raise ValueError(f"point_id {point_id()}: disch_qual_share must be a number from "
                             f"0 to 1, not {float(disch_qual_share)}")  # noqa: F821
    if not is_diag_waiver():
        if not lapse_canc_factor >= 0.0:                             # noqa: F821
            raise ValueError(f"point_id {point_id()}: lapse_canc_factor must be a finite "
                             f"number, 0 or more, not {float(lapse_canc_factor)}")  # noqa: F821
    if is_teiki():
        if not renew_reprice_rate > -1.0:                            # noqa: F821
            raise ValueError(f"point_id {point_id()}: renew_reprice_rate must be a finite "
                             f"number above -1, not {float(renew_reprice_rate)}")  # noqa: F821
        if not (renewal_months >= 1.0 and renewal_months % 1.0 == 0.0):  # noqa: F821
            raise ValueError(f"point_id {point_id()}: renewal_months must be a whole number "
                             f"of months, 1 or more, not {float(renewal_months)}")  # noqa: F821
    m = treat_months_init()
    k = treat_cap()
    if m > k and m - k > roll_fwd_tol / 2.0:                         # noqa: F821
        raise ValueError(
            f"point_id {point_id()}: treat_months_init, {m}, is above the point's "
            f"treat_cap, {k}, by more than roll_fwd_tol / 2, "
            f"{float(roll_fwd_tol / 2.0)}, half what check_treat_cap allows")  # noqa: F821
    v = adv_paid_init()
    cap = adv_cap_eff()
    if adv_rider() and v > cap and v - cap > roll_fwd_tol * adv_cap / 2.0:  # noqa: F821
        raise ValueError(
            f"point_id {point_id()}: adv_paid_init, {v}, is above adv_cap, "
            f"{float(adv_cap)}, by more than roll_fwd_tol times adv_cap / 2, "
            f"{float(roll_fwd_tol * adv_cap / 2.0)}, half what check_adv_cap "
            f"allows")                                               # noqa: F821
    if not is_diag_waiver():
        worst = lapse_canc_factor * data.lapse_rate_mth_max()        # noqa: F821
        if worst > 1.0:
            raise ValueError(
                f"point_id {point_id()}: lapse_canc_factor, {float(lapse_canc_factor)}, "
                f"takes the lapse table's largest monthly rate to {worst!r}, past 1, "
                f"where the diagnosed lives would go below 0")       # noqa: F821
    loaded = (data.inc_rate_max()                                    # noqa: F821
              * (1.0 + sel_lapse_lambda * (1.0 - sel_lapse_ref)))    # noqa: F821
    if loaded / 12.0 > 1.0:
        raise ValueError(
            f"point_id {point_id()}: sel_lapse_lambda, {float(sel_lapse_lambda)}, loads the "
            f"incidence table's largest rate, at a lapse ratio of 1, to "
            f"{loaded / 12.0!r} diagnoses a month, past 1, where the never-diagnosed lives "
            f"would go below 0")                                     # noqa: F821
    if insitu_share * loaded / 12.0 > 1.0:                           # noqa: F821
        raise ValueError(
            f"point_id {point_id()}: insitu_share, {float(insitu_share)}, and "
            f"sel_lapse_lambda, {float(sel_lapse_lambda)}, take the incidence table's "
            f"largest rate, loaded at a lapse ratio of 1, to "
            f"{insitu_share * loaded / 12.0!r} in-situ diagnoses a month, past 1, where "
            f"the in-situ tier would go below 0")                    # noqa: F821
    return n


def age(t):
    """age(t): the attained 満年齢 in month t, ``x + duration_mth(t) // 12``.

    On the policy clock: ``age(0)`` is the attained age at the valuation date, and the age
    steps at every 年単位の契約応当日, ``duration_mth(t) = 12, 24, ...``.  Below the issue
    age before issue, where nothing reads a table by it.
    """
    return issue_age() + duration_mth(t) // 12


def policy_year(t):
    """y(t): the **contractual, 1-based** policy year containing month t.

    ``duration_mth(t) // 12`` plus 1, on the policy clock: policy months 0 to 11 are policy
    year 1.  It exists because ``lapse_table.csv`` is keyed by the contractual policy year,
    which starts at 1.  0 or less before issue, where nothing reads a table by it.
    """
    return duration_mth(t) // 12 + 1


def cover(t):
    """cover(t): 1 from the がん責任開始日, 0 inside the 90-day waiting period and outside
    cover.

    ``duration_mth(t) >= W`` on the policy clock: a **hard zero** in the first three
    policy months, not a reduced rate.  It multiplies every cancer benefit, the incidence
    transition and the in-situ transition, so in those months the model pays nothing and
    transitions nobody — while still collecting the premium, because five of the six
    carriers that state it charge from inception.
    """
    return 1.0 if is_active(t) and duration_mth(t) >= wait_months() else 0.0


# ===== Cells: decrement and incidence bases =====


def mort_rate_at_age(a):
    """The shipped **[std]** mortality table rate at age ``a``, which may be fractional.

    A construction **graduated between the individual 第三分野標準生命表2018 rates the library
    quotes and attributes** — 男 q(40) = 0.00076 among them — and **not** a copy of that
    table; see the :mod:`~.Cancer_JP_SEC.Data` docstring.  A fractional age is linearly
    interpolated between the two bracketing rows, which is what ``mort_age_offset`` needs,
    and an age past the sex's last row reads that row, as :mod:`~.Cancer_JP_S` reads it.
    ``Data.mort_age_first`` checks the table first, and an age below its first is refused,
    naming the point and the age, where :mod:`~.Cancer_JP_S`'s lookup raised ``KeyError``;
    each row is read at its age less the first, the array's index.

    An engine cell (the Space docstring's *Reporting cells*): :mod:`~.Cancer_JP_S`'s
    formula on ``Data``'s arrays, its ``int`` of the age kept, for a reader who reads the
    table at a fractional age, and for the comparison with :mod:`~.Cancer_JP_S`.  No
    projection cell calls it, and a cell of a float parameter compiles with a Python dict
    for a cache, so :func:`mort_rate` reads the table inline, as this does.  The refusal
    prints the age as a float, as the compiled cell holds it.
    """
    first = data.mort_age_first()                                    # noqa: F821
    if a < first:
        raise ValueError(f"point_id {point_id()}: mort_table.csv has no rate at attained "
                         f"age {float(a)}")                          # noqa: F821
    top = int(data.mort_age_last()[sex_code()])                      # noqa: F821
    lo = min(int(a), top)
    q0 = float(data.mort_table_array()[sex_code(), lo - first])      # noqa: F821
    frac = a - lo
    if frac <= 0.0 or lo >= top:
        return q0
    q1 = float(data.mort_table_array()[sex_code(), lo + 1 - first])  # noqa: F821
    return q0 + frac * (q1 - q0)


def mort_rate(t):
    """The annual best-estimate mortality of a never-diagnosed life in month t.

    ``mort_be_factor x q_third_sector(age(t), sex)``, capped at 1 with the bound second,
    ``min(q, 1.0)``, so that a missing input, a NaN, stays NaN: :mod:`~.Cancer_JP_S`'s cap,
    and no departure.  ``mort_be_factor = 1.25`` **[std]** unwinds the valuation table's
    stated margin.  The cap binds at the terminal age, where the shipped table carries the
    sourced ``q = 1.00000``, and every life then in force dies in that age's first month.
    With ``net_of_cancer`` on, the rate is netted of the **[std]** cancer share of deaths
    after the cap.  0 outside cover, where :mod:`~.Cancer_JP_S`'s read at an age below
    the table raised.

    The table rate is :func:`mort_rate_at_age` at ``age(t) + mort_age_offset``, written
    inline, its operations :mod:`~.Cancer_JP_S`'s in its order: ``Data.mort_age_first``
    checks the table first, and an age below its first is refused, naming the point and
    the age; the age's row is read from ``Data.mort_table_array`` at the sex's row and the
    age less the first, and an age past the sex's terminal age, ``Data.mort_age_last``, at
    it.  The integral age below, :mod:`~.Cancer_JP_S`'s ``int(a)``, is counted up from
    ``age(t)`` while the next is no more than the age and below the terminal age, which is
    ``min(int(a), top)``, where ``int`` of a double would be a call into Python compiled:
    the offset is from 0 to 1, which :func:`proj_len` holds, so the count stops at
    ``age(t)`` or the age after it, and at the terminal age whatever the offset.
    """
    if not is_active(t):
        return 0.0
    a = age(t) + mort_age_offset                                     # noqa: F821
    first = data.mort_age_first()                                    # noqa: F821
    if a < first:
        raise ValueError(f"point_id {point_id()}: mort_table.csv has no rate at attained "
                         f"age {float(a)}")                          # noqa: F821
    top = data.mort_age_last()[sex_code()]                           # noqa: F821
    lo = age(t)
    while lo + 1 <= a and lo < top:
        lo = lo + 1
    if lo > top:
        lo = top
    rate = float(data.mort_table_array()[sex_code(), lo - first])    # noqa: F821
    frac = a - lo
    if not (frac <= 0.0 or lo >= top):
        q1 = float(data.mort_table_array()[sex_code(), lo + 1 - first])  # noqa: F821
        rate = rate + frac * (q1 - rate)
    q = min(mort_be_factor * rate, 1.0)                              # noqa: F821
    if net_of_cancer:                                                # noqa: F821
        q = q * (1.0 - cancer_death_share)                           # noqa: F821
    return q


def mort_rate_mth(t):
    """q(t): the monthly mortality of a never-diagnosed life, ``1 - (1 - q_ann)^(1/12)``."""
    return 1.0 - (1.0 - mort_rate(t)) ** (1.0 / 12.0)


def surv_5y():
    """S5: the 5年相対生存率 of the insured's sex, all sites, 2018 diagnoses.

    63.17% male and 66.84% female.  **Relative** survival, which already nets out
    background mortality; it converts into an excess hazard, which is what :func:`mu_ex`
    does.  ``Data.survival_rates`` checks the table first: each sex once, each rate above
    0 and no more than 1, where :func:`mu_ex` is a hazard, zero or more.  The element of
    the point's sex, :func:`sex_code`.
    """
    return float(data.survival_rates()[sex_code()])                  # noqa: F821


def mu_ex():
    """mu_ex: the annual excess hazard of a diagnosed life, ``-ln(S5) / 5`` **[std]**.

    0.0918681 per year for a male, held **flat for the whole diagnosed lifetime**
    **[std]**.  A duration-banded hazard would need cohort tracking by time since diagnosis
    that this three-state model does not carry, in force as from issue.  ``Data.mu_ex``
    computes it for each sex once, from :func:`surv_5y`'s ratio, with :mod:`~.Cancer_JP_S`'s
    ``math.log`` and its division, which a compiled cell could not call; this reads the
    element of the point's sex.
    """
    return float(data.mu_ex()[sex_code()])                           # noqa: F821


def mort_rate_canc_mth(t):
    """q_c(t): the monthly mortality of a diagnosed life.

    ``1 - (1 - q(t)) exp(-mu_ex / 12)`` — the baseline **plus** an excess hazard, not a
    replacement for it; 0.0077050451 at the anchor cell's first year.  A probability while
    S5 is no more than 1, which ``Data`` holds.  0 outside cover, where no rate is read.
    The factor ``exp(-mu_ex / 12)`` is ``Data.excess_surv_mth``'s element of the point's
    sex, :mod:`~.Cancer_JP_S`'s ``math.exp`` of its :func:`mu_ex`, computed there once per
    sex, in :mod:`~.Cancer_JP_S`'s order.
    """
    if not is_active(t):
        return 0.0
    return 1.0 - (1.0 - mort_rate_mth(t)) * float(                   # noqa: F821
        data.excess_surv_mth()[sex_code()])                          # noqa: F821


def lapse_rate(t):
    """The annual lapse rate applying in policy year ``y(t)`` **[std]**.

    9 / 7 / 6 / 5.5 / 5 percent then a 4.5% plateau and a 3% ultimate, shared unchanged
    with the medical chassis.  Read at :func:`policy_year` on the policy clock; policy
    years beyond the table take its last row, ``Data.lapse_last_year``, which checks the
    table first.  0 outside cover: before issue the policy year is 0 or less, where
    :mod:`~.Cancer_JP_S`'s lookup raised ``KeyError``.  From ``Data.lapse_table_array``, at
    the policy year, which is its index.
    """
    if not is_active(t):
        return 0.0
    y = min(policy_year(t), data.lapse_last_year())                  # noqa: F821
    return float(data.lapse_table_array()[y])                        # noqa: F821


def lapse_rate_mth(t):
    """w(t): the monthly lapse rate of a never-diagnosed life **[std]**.

    ``1 - (1 - lapse_rate)^(1/12)``, applied after mortality at the end of the month.
    ``Data`` holds the table's rates to 0 to 1, outside which this has no real value.
    """
    return 1.0 - (1.0 - lapse_rate(t)) ** (1.0 / 12.0)


def lapse_rate_canc_mth(t):
    """w_c(t): the monthly lapse rate of a **diagnosed** life; zero in the base run.

    The waiver fires on the first 悪性新生物 diagnosis, so a diagnosed life has no premium to
    miss and no surrender value to cash in.  On the disability-trigger and no-waiver
    designs the premium does not stop, and the rate becomes the healthy one scaled by
    ``lapse_canc_factor``, which :func:`proj_len` holds so that it stays a probability.
    0 outside cover.
    """
    if not is_active(t) or is_diag_waiver():
        return 0.0
    return lapse_rate_mth(t) * lapse_canc_factor                     # noqa: F821


def cohort_frac(t):
    """The share of the issued cohort in force and never diagnosed at the start of month
    t.

    :mod:`~.Cancer_JP_S`'s ``pols_healthy`` on its policies issued, here a chain of its own
    that holds no count: at :func:`t_entry` it is :func:`cohort_frac_init`, 1 on a point
    issued at or after the valuation date; then :mod:`~.Cancer_JP_S`'s recursion,
    ``(l(t) - l(t) i(t) cover(t)) (1 - q(t)) (1 - w(t))``, its products in its order.  Held
    so, and not as a count over a count, the share is the same floats whatever the count,
    so that a count scaled moves no incidence its lapses load.  Only :func:`lapse_cum`
    reads it.  0 before :func:`t_entry`.
    """
    if t < t_entry():
        return 0.0
    if t == t_entry():
        return cohort_frac_init()
    survivors = cohort_frac(t - 1) - cohort_frac(t - 1) * inc_rate_mth(t - 1) * cover(t - 1)
    return survivors * (1.0 - mort_rate_mth(t - 1)) * (1.0 - lapse_rate_mth(t - 1))


def lapse_cum(t):
    """w_cum(t): the cumulative never-diagnosed lapse share of the issued cohort before t.

    A proportion of the policies **issued**, not a running total of
    :func:`lapse_rate_mth`, and it drives a loading on **incidence** rather than on lapse.
    :func:`lapse_cum_init` at :func:`t_entry`, 0 on a point issued at or after the
    valuation date; then each month adds the never-diagnosed share's own lapses,
    ``(l(t) - l(t) i(t) cover(t)) (1 - q(t)) w(t)`` on :func:`cohort_frac`, where
    :mod:`~.Cancer_JP_S` divides the month's lapses by its count at issue: its products in
    its order, so that no count enters it.  0 before :func:`t_entry`.
    """
    if t < t_entry():
        return 0.0
    if t == t_entry():
        return lapse_cum_init()
    lapsed = (cohort_frac(t - 1) - cohort_frac(t - 1) * inc_rate_mth(t - 1) * cover(t - 1)
              ) * (1.0 - mort_rate_mth(t - 1)) * lapse_rate_mth(t - 1)
    return lapse_cum(t - 1) + lapsed


def sel_lapse_factor(t):
    """The anti-selective lapse loading on incidence in month t **[std]**; 1 in the base run.

    ``1 + lam max(w_cum(t) - w_ref, 0)``.  The ``max`` is written value first, so that a
    NaN stays NaN, where :mod:`~.Cancer_JP_S`'s ``max(0.0, ...)`` would read it as 0; the
    order changes no number.  Off in the base run (``sel_lapse_lambda = 0``).
    """
    return 1.0 + sel_lapse_lambda * max(                             # noqa: F821
        lapse_cum(t) - sel_lapse_ref, 0.0)                           # noqa: F821


def inc_band_at_age(x):
    """The five-year 全国がん登録 age band containing age ``x``, as its starting age.

    The registry publishes by five-year band, so the incidence **steps** and does not
    glide.  The last row is the 100+ open band.  ``Data.inc_band_first`` checks the table
    first: its bands run five years apart without a gap, so every age between its first and
    its last band is in one; an age outside them reads the nearer end, as in
    :mod:`~.Cancer_JP_S`.  ``x`` is an attained age, an int, which :mod:`~.Cancer_JP_S`
    passes through ``int``; here it is taken as it is, since ``int`` of a C integer held in
    a local is a Python object compiled.  Named ``x``, not :mod:`~.Cancer_JP_S`'s ``a``, as
    the compiled cache sizes a cell by its parameter's name, and ``a`` is the engine cells'
    float age.
    """
    b = 5 * (x // 5)
    return min(max(b, data.inc_band_first()), data.inc_band_last())  # noqa: F821


def inc_band_index(t):
    """The position in ``Data``'s incidence vectors of the band containing ``age(t)``.

    ``Data.inc_rate_per_100k`` and ``Data.inc_limb`` hold the bands from the first, five
    years apart, which ``Data.inc_band_first`` checks, so the band :func:`inc_band_at_age`
    finds is at ``(band - inc_band_first()) // 5``, inside the vectors, every age reading
    the nearer end outside the bands.  -1 outside cover, where the policy has no age, and
    no reader asks.
    """
    if not is_active(t):
        return -1
    return (inc_band_at_age(age(t)) - data.inc_band_first()) // 5   # noqa: F821


def inc_rate_both(t):
    """The both-sexes 罹患率 of the age band containing ``age(t)``, per policy per year.

    All sites C00-C96, crude rate, 2023 diagnoses, converted from the published per-100,000
    figure: 220.28 per 100,000 at the anchor cell's 40-44 band.  0 outside cover, where
    the policy has no age.  The band's rate is ``Data.inc_rate_per_100k``'s at
    :func:`inc_band_index`, read as a float, and divided as :mod:`~.Cancer_JP_S` divides
    it.
    """
    if not is_active(t):
        return 0.0
    return float(data.inc_rate_per_100k()[inc_band_index(t)]) / 100000.0  # noqa: F821


def sex_factor(a):
    """f_male(a): the male / both-sexes incidence factor at age ``a`` **[std]**.

    Linear in age between the two sourced ratios, 0.551547 at the 35-39 band midpoint 37.5
    and 1.377629 at the 70-74 band midpoint 72.5, read at the **band midpoint**.  The
    female limb is ``2 - f_male``.  Clamped to ``[0, 2]`` **[std]**, because outside it one
    limb goes negative; the clamp binds only on the 100+ band.  It is written value first,
    ``min(max(f, 0), 2)``, so that a NaN stays NaN, where :mod:`~.Cancer_JP_S`'s
    ``min(2, max(0, f))`` reads it as 0 and turns the male incidence off.
    ``Data.sex_factor_age_first`` checks the table first.

    An engine cell (the Space docstring's *Reporting cells*), :mod:`~.Cancer_JP_S`'s
    formula, kept for a reader who reads the factor at any age, and for the comparison with
    :mod:`~.Cancer_JP_S`: no projection cell calls it.  ``Data.inc_limb`` holds it at each
    band's midpoint, the one age the projection reads it at, for :func:`inc_rate`.
    """
    tbl = data.sex_factor_table()                                    # noqa: F821
    a0 = data.sex_factor_age_first()                                 # noqa: F821
    a1 = data.sex_factor_age_last()                                  # noqa: F821
    f0 = float(tbl.loc[a0, "f_male"])
    f1 = float(tbl.loc[a1, "f_male"])
    return min(max(f0 + (f1 - f0) * (a - a0) / (a1 - a0), 0.0), 2.0)


def inc_rate(t):
    """The annual first-diagnosis incidence per never-diagnosed policy in month t.

    The band rate times the sex limb, times the anti-selective lapse loading: 0.00147490
    per year on the anchor cell.  Not capped, as in :mod:`~.Cancer_JP_S`: :func:`proj_len`
    refuses a loading under which a month's rate could pass 1.  0 outside cover.  The limb
    is ``Data.inc_limb``'s at the sex's row and the band's position, :func:`sex_factor` at
    the band's midpoint for a male and 2 less it for a female, as :mod:`~.Cancer_JP_S`
    takes it, and the product is :mod:`~.Cancer_JP_S`'s, in its order.
    """
    if not is_active(t):
        return 0.0
    both = inc_rate_both(t)
    limb = float(data.inc_limb()[sex_code(), inc_band_index(t)])     # noqa: F821
    return both * limb * sel_lapse_factor(t)


def inc_rate_mth(t):
    """i(t): the monthly first-diagnosis incidence, ``inc_rate(t) / 12`` **[std]**.

    Uniform within the band year; 0.000122909 per month on the anchor cell.
    """
    return inc_rate(t) / 12.0


def insitu_rate(t):
    """The annual 上皮内新生物 incidence per never-diagnosed policy.

    ``insitu_share x inc_rate(t)``: 12.2% of the invasive count, sourced; its
    age-invariance is **[std]**.  0 outside cover.
    """
    return insitu_share * inc_rate(t)                                # noqa: F821


def insitu_rate_mth(t):
    """iz(t): the monthly 上皮内新生物 incidence, 0.0000149949 on the anchor cell."""
    return insitu_rate(t) / 12.0


def relapse_rate_mth(t):
    """r: the monthly relapse hazard once the cycle is open **[std]**.

    ``rel_rate / 12`` = 0.005, with the deeming rule — a continuing hospitalisation at cycle
    expiry is a fresh trigger — folded into it.  With ``repeat_conditioned`` the hazard is
    multiplied by ``treat_prob``.  :func:`proj_len` holds ``rel_rate`` to 12 or less, so
    that a month's relapse is a probability.  0 outside cover.
    """
    if not is_active(t):
        return 0.0
    r = rel_rate / 12.0                                              # noqa: F821
    return r * treat_prob if repeat_conditioned() else r             # noqa: F821


# ===== Cells: the three states =====


def void_prob():
    """The probability of a diagnosis inside the 90-day window, made at issue; zero in the
    base run.

    ``1 - (1 - i)^W`` at the issue month's incidence, :func:`t_entry` on a point issued at
    or after the valuation date: 0.000368681 at the anchor cell.  A diagnosis inside the
    window makes the contract **void**, a de-recognition at issue, so with ``void_adjust``
    on, new business enters at ``1 - void_prob()`` of its count.  A point in force at the
    valuation date has had it made already, in its count: 0 there.
    """
    if not void_adjust or duration_mth_init() > 0:                   # noqa: F821
        return 0.0
    return 1.0 - (1.0 - inc_rate_mth(t_entry())) ** wait_months()


def pols_new_biz(t):
    """The number of policies issued in month t: ``policy_count()`` in the issue month.

    The issue month is the one with ``duration_mth(t) == 0``: ``t = 0`` for a point issued
    at the valuation date, ``t = k`` for one issued ``k`` months later.  A point already in
    force at the valuation date has none.  The count issued, before the validity
    adjustment: acquisition and the initial commission are charged on it, the adjustment
    scaling neither, as in :mod:`~.Cancer_JP_S`.
    """
    return policy_count() if duration_mth(t) == 0 else 0.0


def pols_healthy_frac(t):
    """The never-diagnosed lives at the start of month t, per policy counted.

    At :func:`t_entry`, :func:`pols_healthy_init` times ``1 - void_prob()``: the share in
    force at the valuation date, or every policy issued, less the validity adjustment.
    Then :mod:`~.Cancer_JP_S`'s recursion, ``(h(t) - diag_first(t)) (1 - q(t)) (1 - w(t))``,
    on the shares, its products in its order.  A life diagnosed in month t leaves before
    the decrement; an in-situ diagnosis does *not* move the life out.  0 before
    :func:`t_entry`.
    """
    if t < t_entry():
        return 0.0
    if t == t_entry():
        return pols_healthy_init() * (1.0 - void_prob())
    survivors = pols_healthy_frac(t - 1) - diag_first_frac(t - 1)
    return survivors * (1.0 - mort_rate_mth(t - 1)) * (1.0 - lapse_rate_mth(t - 1))


def pols_healthy(t):
    """In force at the start of month t and **never diagnosed with an 悪性新生物**.

    ``policy_count()`` times :func:`pols_healthy_frac`.  The population the premium rides
    on, and the population lapse applies to.  On a point issued at ``t = 0`` it is
    :mod:`~.Cancer_JP_S`'s ``pols_healthy``.
    """
    return policy_count() * pols_healthy_frac(t)


def surv_canc(t):
    """sc(t): the survival factor of a diagnosed life over month t.

    ``(1 - q_c(t)) (1 - w_c(t))``, and in the base run ``w_c = 0``, so it is pure
    mortality.  1 outside cover, where no rate is read: :func:`check_cancer_roll_fwd_resid`
    asks it in every month of the frame, those before issue among them.
    """
    if not is_active(t):
        return 1.0
    return (1.0 - mort_rate_canc_mth(t)) * (1.0 - lapse_rate_canc_mth(t))


def unlock_frac(t):
    """The trigger cohort whose cycle expires at the start of month t, per policy counted.

    ``trig(t - C)`` carried forward on diagnosed decrements alone, the cycle a **delay**,
    not a rate: :mod:`~.Cancer_JP_S`'s look-back, its products in its order, where month
    ``s = t - C`` is on the books.  Where ``s`` falls before the valuation date, on a point
    in force, the cohort is the pipeline's at ``lag = C - t``, :func:`pols_locked_init`,
    already carried to the valuation instant, and is carried on from month 0: the cohort
    at ``lag`` unlocks at ``t = C - lag``.  At ``t = 0`` that is the cohort at lag ``C``,
    which unlocked at the valuation instant and is in :func:`pols_open_init`, so 0.  0
    where ``s`` is before issue.
    """
    s = t - cycle_months()
    if s < t_entry():
        if duration_mth_init() <= 0:
            return 0.0
        cohort = pols_locked_init(-s)
        if cohort == 0.0:
            return 0.0
        factor = 1.0
        for v in range(0, t):
            factor = factor * surv_canc(v)
        return cohort * factor
    cohort = trig_frac(s)
    if cohort == 0.0:
        return 0.0
    factor = 1.0
    for v in range(s, t):
        factor = factor * surv_canc(v)
    return cohort * factor


def unlock(t):
    """The trigger cohort whose two-year cycle expires at the start of month t.

    ``policy_count()`` times :func:`unlock_frac`.  Zero before policy month ``C + W``,
    since nothing can trigger inside the waiting period.
    """
    return policy_count() * unlock_frac(t)


def pols_locked_frac(t):
    """The diagnosed lives within C months of their last trigger, per policy counted.

    At :func:`t_entry` the pipeline's sum over its lags, 0 on a point not yet in force;
    then :mod:`~.Cancer_JP_S`'s recursion,
    ``(l(t) + trig(t)) sc(t) - unlock(t+1)``, on the shares.  0 before :func:`t_entry`.
    """
    if t < t_entry():
        return 0.0
    if t == t_entry():
        held = 0.0
        for lag in range(1, cycle_months()):
            held = held + pols_locked_init(lag)
        return held
    return ((pols_locked_frac(t - 1) + trig_frac(t - 1)) * surv_canc(t - 1)
            - unlock_frac(t))


def pols_locked(t):
    """In force, diagnosed, and **within C months of the last payment trigger**.

    ``policy_count()`` times :func:`pols_locked_frac`.  A life that has just been paid
    cannot be paid again for C months; this is where it waits.
    """
    return policy_count() * pols_locked_frac(t)


def pols_open_frac(t):
    """The diagnosed lives with the cycle expired, per policy counted.

    At :func:`t_entry`, :func:`pols_open_init`; then :mod:`~.Cancer_JP_S`'s recursion,
    ``(o(t) - diag_rep(t)) sc(t) + unlock(t+1)``, on the shares.  0 before
    :func:`t_entry`.
    """
    if t < t_entry():
        return 0.0
    if t == t_entry():
        return pols_open_init()
    return ((pols_open_frac(t - 1) - diag_rep_frac(t - 1)) * surv_canc(t - 1)
            + unlock_frac(t))


def pols_open(t):
    """In force, diagnosed, cycle expired, **eligible for a repeat payment**.

    ``policy_count()`` times :func:`pols_open_frac`.  Eligible, not in payment: a fresh
    再発 / 転移 / 新生 is what converts eligibility into a payment, at the relapse hazard,
    without limit and with no termination on payment.
    """
    return policy_count() * pols_open_frac(t)


def pols_cancer(t):
    """The diagnosed in-force population, ``pols_locked(t) + pols_open(t)``.

    The weight on all five care benefits.
    """
    return pols_locked(t) + pols_open(t)


def pols_if(t):
    """The total in force at the **start** of month t, healthy plus diagnosed.

    ``pols_if_at(t, BEF_DECR)``, the count that weights row t, and the weight on the
    maintenance expense — a waived policy is still serviced — but *not* on the premium,
    which rides on :func:`pols_healthy` alone.  0 before issue.
    """
    return pols_healthy(t) + pols_cancer(t)


def pols_if_at(t, timing):
    """The in-force count at a timing inside month t, one of four int codes.

    ``BEF_NB``
        the count carried in from month t - 1, before month t's new business:
        :func:`pols_if` less the policies issued in month t that enter it, the count
        issued less the validity adjustment, so 0 in a point's issue month and
        :func:`pols_if` in every other.

    ``BEF_DECR``
        the start-of-month count, :func:`pols_if` — the weight on the ``result_cf()`` row
        of the same ``t``.

    ``BEF_LAPSE``
        after mortality and before lapse, **summed over the two states**, each decremented
        on its own basis: the never-diagnosed survivors of :func:`mort_rate_mth` plus the
        diagnosed survivors of :func:`mort_rate_canc_mth`.

    ``AFT_DECR``
        after both decrements, the count carried into month t + 1, ``BEF_NB`` there, so
        that next month's new business is not counted in this month's survivors.

    The timings are decrement timings, and the first diagnosis is not a decrement:
    :func:`diag_first` moves a life from :func:`pols_healthy` to :func:`pols_cancer`
    **before** the decrement, leaving ``pols_if`` untouched at every one of the timings.
    With ``void_adjust`` on, an issue month's ``BEF_DECR`` is ``BEF_NB`` plus the count
    issued less the adjustment, not plus :func:`pols_new_biz`.  The last two are 0 outside
    cover, before any rate is read.  These are int References, 0 to 3, named as
    :mod:`~.Cancer_JP_S`'s strings (the Space docstring's *Codes*), and any other raises,
    ``invalid timing``, as :mod:`~.Cancer_JP_S` refuses a timing it does not know.
    """
    if timing == BEF_NB:                                             # noqa: F821
        return pols_if(t) - pols_new_biz(t) * (1.0 - void_prob())
    if timing == BEF_DECR:                                           # noqa: F821
        return pols_if(t)
    if timing == BEF_LAPSE:                                          # noqa: F821
        if not is_active(t):
            return 0.0
        return ((pols_healthy(t) - diag_first(t)) * (1.0 - mort_rate_mth(t))
                + (pols_cancer(t) + diag_first(t))
                * (1.0 - mort_rate_canc_mth(t)))
    if timing == AFT_DECR:                                           # noqa: F821
        if not is_active(t):
            return 0.0
        return pols_if_at(t + 1, BEF_NB)                             # noqa: F821
    raise ValueError("invalid timing")


def diag_first_frac(t):
    """First 悪性新生物 diagnoses in month t, per policy counted: ``h(t) i(t) cover(t)``.

    :mod:`~.Cancer_JP_S`'s ``diag_first`` on :func:`pols_healthy_frac`.  0 outside cover,
    before the rate is read.
    """
    if not is_active(t):
        return 0.0
    return pols_healthy_frac(t) * inc_rate_mth(t) * cover(t)


def diag_first(t):
    """First 悪性新生物 diagnoses in month t: ``policy_count()`` times
    :func:`diag_first_frac`.

    The event that starts every benefit stream and simultaneously stops the premium.
    """
    return policy_count() * diag_first_frac(t)


def diag_rep_frac(t):
    """Repeat diagnosis triggers in month t, per policy counted: ``o(t) r cover(t)``.

    :mod:`~.Cancer_JP_S`'s ``diag_rep`` on :func:`pols_open_frac`.  0 outside cover,
    before the rate is read.
    """
    if not is_active(t):
        return 0.0
    return pols_open_frac(t) * relapse_rate_mth(t) * cover(t)


def diag_rep(t):
    """Repeat diagnosis triggers in month t: ``policy_count()`` times
    :func:`diag_rep_frac`.

    A fresh 再発, 転移 or new primary on a life whose two-year cycle has expired.  There is
    no lifetime cap on the count.
    """
    return policy_count() * diag_rep_frac(t)


def trig_frac(t):
    """All diagnosis payment triggers in month t, per policy counted: first and repeat."""
    return diag_first_frac(t) + diag_rep_frac(t)


def trig(t):
    """All diagnosis payment triggers in month t: ``policy_count()`` times
    :func:`trig_frac`.

    The quantity the two-year clock restarts from, which is why :func:`unlock` reads the
    trigger history rather than the first-diagnosis history.
    """
    return policy_count() * trig_frac(t)


def insitu_avail(t):
    """Z(t): the probability the once-only 上皮内新生物 benefit is still unused.

    ``Z(t+1) = Z(t) (1 - iz(t) cover(t))``, from :func:`insitu_avail_init` at
    :func:`t_entry`, 1 on a point issued at or after the valuation date.  A **time-point**
    value: ``Z(t)`` is the opening value of month ``t``, which :func:`insitu_ev` draws
    against.  0 before :func:`t_entry`.
    """
    if t < t_entry():
        return 0.0
    if t == t_entry():
        return insitu_avail_init()
    return insitu_avail(t - 1) * (
        1.0 - insitu_rate_mth(t - 1) * cover(t - 1))


def insitu_used(t):
    """The once-only 上皮内新生物 tier consumed per never-diagnosed policy before month t.

    Accumulated straight off the claim line, ``insitu_ev / pols_healthy`` a month, here on
    the shares, :func:`insitu_ev_frac` over :func:`pols_healthy_frac`, so that no count
    enters it, with no reference to the :func:`insitu_avail` recursion.  At
    :func:`t_entry` it opens at ``1 - insitu_avail_init()``, the tier consumed before the
    valuation date, so that :func:`check_insitu_ledger` reads the identity from the
    valuation date on.  0 before :func:`t_entry`.
    """
    if t < t_entry():
        return 0.0
    if t == t_entry():
        return 1.0 - insitu_avail_init()
    healthy = pols_healthy_frac(t - 1)
    used = insitu_ev_frac(t - 1) / healthy if healthy > 0.0 else 0.0
    return insitu_used(t - 1) + used


def insitu_ev_frac(t):
    """上皮内新生物 diagnoses in month t, per policy counted: ``h(t) Z(t) iz(t) cover(t)``.

    :mod:`~.Cancer_JP_S`'s ``insitu_ev`` on :func:`pols_healthy_frac`.  0 outside cover,
    before the rate is read.
    """
    if not is_active(t):
        return 0.0
    return pols_healthy_frac(t) * insitu_avail(t) * insitu_rate_mth(t) * cover(t)


def insitu_ev(t):
    """上皮内新生物 diagnoses in month t: ``policy_count()`` times :func:`insitu_ev_frac`.

    Attaches to the never-diagnosed alone and generates the reduced lump sum and the
    surgery benefit and **nothing continuing** **[std]**.
    """
    return policy_count() * insitu_ev_frac(t)


def pols_death(t):
    """Deaths at the end of month t, from both states.

    Mortality is a pure liability-releasing decrement here: no death benefit.  A life
    diagnosed in month t is already in the diagnosed state for this purpose.  0 outside
    cover, before any rate is read.
    """
    if not is_active(t):
        return 0.0
    healthy = (pols_healthy(t) - diag_first(t)) * mort_rate_mth(t)
    cancer = (pols_cancer(t) + diag_first(t)) * mort_rate_canc_mth(t)
    return healthy + cancer


def pols_lapse(t):
    """Lapses at the end of month t, taken from the survivors of mortality.

    Zero out of the diagnosed state in the base run.  A lapse pays nothing, so this moves
    :func:`pols_if` and nothing else.  0 outside cover, before any rate is read.
    """
    if not is_active(t):
        return 0.0
    healthy = ((pols_healthy(t) - diag_first(t)) * (1.0 - mort_rate_mth(t))
               * lapse_rate_mth(t))
    cancer = ((pols_cancer(t) + diag_first(t)) * (1.0 - mort_rate_canc_mth(t))
              * lapse_rate_canc_mth(t))
    return healthy + cancer


# ===== Cells: the care-benefit bases and their ledgers =====


def hosp_stay_days(t):
    """L: the mean cancer hospitalisation in days.

    14.4 days for 悪性新生物 discharges, all ages, from 患者調査.  With
    ``hosp_age_gradient`` on, the sourced four-band gradient — 10.7 at 35-64, 15.5 at 65+,
    17.6 at 75+ — is read instead, the row of the basis with the highest ``age_from`` at
    or below the attained age, whatever the file's order, as :mod:`~.Cancer_JP_S` reads
    it.  ``Data.hosp_stay_rows`` checks the table first, and a basis with no row at or
    below the attained age is refused, naming the point and the age, where
    :mod:`~.Cancer_JP_S` raised ``IndexError``.  0 outside cover, where the policy has no
    age.  The basis's rows are ``Data``'s, row ``b`` of ``Data.hosp_stay_age_from`` and
    ``Data.hosp_stay_mean_days``, ``all_ages`` 0 and ``age_band`` 1, scanned to the
    basis's ``Data.hosp_stay_count`` for the highest ``age_from`` at or below the age: an
    ``age_from`` is a key the table gives, which no rule bounds, so the rows are held by
    their order and scanned, not tabled by age.
    """
    if not is_active(t):
        return 0.0
    b = 1 if hosp_age_gradient else 0                                # noqa: F821
    a = age(t)
    found = -1
    for j in range(data.hosp_stay_count()[b]):                       # noqa: F821
        edge = data.hosp_stay_age_from()[b, j]                       # noqa: F821
        if edge <= a and (found < 0 or edge > data.hosp_stay_age_from()[b, found]):  # noqa: F821
            found = j
    if found < 0:
        raise ValueError(f"point_id {point_id()}: hosp_stay_table.csv has no "
                         f"{'age_band' if b == 1 else 'all_ages'} row at attained age "
                         f"{a}")
    return float(data.hosp_stay_mean_days()[b, found])               # noqa: F821


def hosp_rate_mth(t):
    """h: monthly cancer admissions per diagnosed life, ``hosp_rate / 12`` **[std]**.

    The annual 0.25 is derived from two sourced counts on a trick that needs no population
    figure; at 14.4 days each it is **38.98 inpatient days per diagnosed person**.  The
    constant hazard makes the inpatient benefit **proportional to survival**.  0 outside
    cover, where no rate is read.
    """
    if not is_active(t):
        return 0.0
    return hosp_rate / 12.0                                          # noqa: F821


def treat_months(t):
    """M(t): the treatment-month ledger, **per diagnosed life**, against the cap K.

    ``M(t+1) = (M(t) + paid_months(t)) c(t) / (c(t) + diag_first(t))``, ``c`` the
    diagnosed lives — a cohort average diluted by new entrants, and only by first
    diagnoses, since a repeat trigger is an already-diagnosed life whose ledger continues.
    The ratio reads the shares, :func:`pols_locked_frac` and :func:`pols_open_frac` beside
    :func:`diag_first_frac`, where :mod:`~.Cancer_JP_S` reads its counts, so that no count
    enters it.  :func:`treat_months_init` at :func:`t_entry`, 0 on a point issued at or
    after the valuation date, and 0 thereafter while no life is diagnosed.  A
    **time-point** value: the opening value of month ``t``, which :func:`paid_months`
    draws against.  ``E[min(sum, K)] != min(E[sum], K)``, so a deterministic average
    **understates** the cap's bite.  0 before :func:`t_entry`.
    """
    if t < t_entry():
        return 0.0
    if t == t_entry():
        return treat_months_init()
    held = pols_locked_frac(t - 1) + pols_open_frac(t - 1)
    entering = held + diag_first_frac(t - 1)
    if entering <= 0.0:
        return 0.0
    return (treat_months(t - 1) + paid_months(t - 1)) * held / entering


def paid_months(t):
    """The qualifying treatment months paid in month t, ``min(p_tr, K - M(t))``.

    An indicator per month, not a count and not a duration; ``treat_prob = 0.10``
    **[std]**.  The room left is written value first, ``max(K - M, 0)``, where
    :mod:`~.Cancer_JP_S`'s ``max(0.0, ...)`` reads a NaN as 0, and a NaN room is the draw:
    ``min(p_tr, nan)`` is ``p_tr``, which would pay a NaN ledger in full.  Any other room
    is drawn in :mod:`~.Cancer_JP_S`'s order, ``min(p_tr, room)``, so that the draw is its
    float, a zero's sign among them.  0 outside cover.
    """
    if not is_active(t):
        return 0.0
    room = max(treat_cap() - treat_months(t), 0.0)
    return room if room != room else min(treat_prob, room)           # noqa: F821


def adv_freq_mth():
    """f_a: the monthly 先進医療 療養 frequency per diagnosed life, ``adv_freq / 12`` **[std]**.

    0.012 療養 per diagnosed life-year, with no observed range.  :func:`proj_len` holds
    ``adv_freq`` to 12 or less on a rider point, so that a month's frequency is at most 1
    and the ledger never passes its cap.
    """
    return adv_freq / 12.0                                           # noqa: F821


def adv_cap_eff():
    """The cap the 先進医療 ledger draws on: ``adv_cap``, or the cap it was exhausted under.

    ``adv_cap`` on a point whose rider was not exhausted before the valuation date; on one
    that was, :func:`adv_capped_init`, the ledger :func:`adv_paid_init` it was exhausted
    at, the cap then in force, so that a cap raised at the valuation date leaves the rider
    closed.  At the cap it was drawn under the two are equal, and the flag changes no
    number.
    """
    if adv_capped_init():
        return adv_paid_init()
    return adv_cap                                                   # noqa: F821


def adv_pay(t):
    """pay(t): the 技術料 reimbursable per 療養 in month t, ``min(S_a, LV - V(t))``.

    ``adv_sev`` = ¥600,000 **[std]**.  The draw falls to zero when the lifetime cap is
    reached, which is how the rider's termination on the cap is implemented, the cap
    :func:`adv_cap_eff`.  The room left is written value first, ``max(LV - V, 0)``, and a
    NaN room is the draw, as in :func:`paid_months`: ``min(S_a, nan)`` is ``S_a``, which
    would pay a NaN ledger in full.  Any other room is drawn in :mod:`~.Cancer_JP_S`'s
    order, ``min(S_a, room)``, its float, a zero's sign among them.  Zero without the
    rider and outside cover.
    """
    if not adv_rider() or not is_active(t):
        return 0.0
    room = max(adv_cap_eff() - adv_paid(t), 0.0)
    return room if room != room else min(adv_sev, room)              # noqa: F821


def adv_paid(t):
    """V(t): the 先進医療 技術料 ledger, **per diagnosed life**, against the ¥20,000,000 cap.

    Diluted by first diagnoses on the same cohort-average basis as :func:`treat_months`,
    on the shares, and accumulating the 技術料 only — the 10% cash top-up is a benefit, not
    a draw against the cap.  :func:`adv_paid_init` at :func:`t_entry`, 0 on a point issued
    at or after the valuation date.  A **time-point** value: the opening value of month
    ``t``, which :func:`adv_pay` draws against.  0 before :func:`t_entry`.
    """
    if t < t_entry():
        return 0.0
    if t == t_entry():
        return adv_paid_init()
    held = pols_locked_frac(t - 1) + pols_open_frac(t - 1)
    entering = held + diag_first_frac(t - 1)
    if entering <= 0.0:
        return 0.0
    return (adv_paid(t - 1) + adv_freq_mth() * adv_pay(t - 1)) * held / entering


# ===== Cells: cash flows =====


def pols_payer(t):
    """The in-force policies actually paying premium at the start of month t.

    :func:`pols_healthy` on the composite, because the waiver fires on the first invasive
    diagnosis; :func:`pols_if` on the disability-trigger and no-waiver designs, which
    ``Data``'s decode, :func:`is_diag_waiver`, reads alike.
    """
    if is_diag_waiver():
        return pols_healthy(t)
    return pols_if(t)


def premium_factor(t):
    """The repricing factor on the 10年更新 定期 chassis flag **[std]**; 1 in the base run.

    :func:`premium_factor_init`, the repricing the renewals before the valuation date have
    given, times ``(1 + renew_reprice_rate)`` for each renewal since: each policy month
    ``duration_mth`` a multiple of ``renewal_months``, 120, from the valuation instant on,
    so a renewal at the valuation instant is month 0's.  On a point issued at or after
    the valuation date the factor is :mod:`~.Cancer_JP_S`'s,
    ``(1 + rate) ** (duration_mth(t) // renewal_months)``, on the policy clock.  1 on the
    終身 chassis and outside cover.  The power is written so that, where it is infinite from
    a finite base, the cell calls Python's own, which raises ``OverflowError`` as modelx's
    power does first (USLIB-SEC-PLAN.md, *Record -- M22*).
    """
    if not is_active(t) or not is_teiki():
        return 1.0
    base = 1.0 + renew_reprice_rate                                  # noqa: F821
    n = (duration_mth(t) // renewal_months                           # noqa: F821
         - max(duration_mth_init() - 1, 0) // renewal_months)        # noqa: F821
    factor = base ** n
    if factor - factor != 0.0 and base - base == 0.0:
        raise float.__pow__(base, n)
    return premium_factor_init() * factor


def prem_payable(t):
    """Whether a premium falls due in month t: 1 during the premium-paying period, else 0.

    終身払 pays for life.  65歳払済 stops at the 年単位の契約応当日 on which the insured attains
    65, on the policy clock, after which the cover continues unpaid.  The period is
    ``Data``'s decode, :func:`is_short_pay`.
    """
    if is_short_pay() and age(t) >= 65:
        return 0.0
    return 1.0


def premiums(t):
    """Premium income at the start of month t, an inflow.

    ``P x premium_factor(t) x pols_payer(t) x prem_payable(t)``.  On the composite that is
    ``P x pols_healthy(t)``: the waiver fires on the first invasive diagnosis, so the
    diagnosed pay nothing.  Still charged throughout the waiting period.  0 outside cover.
    """
    if not is_active(t):
        return 0.0
    return premium_mth_pp() * premium_factor(t) * pols_payer(t) * prem_payable(t)


def claims(t, kind):
    """Benefit outgo in month t, by kind, and the nine kinds' total.

    ``DIAG``
        the がん診断一時金, ``DB x trig(t)`` — first diagnoses and repeats alike,
        with no lifetime cap and no termination on payment.

    ``INSITU``
        the 上皮内新生物 tier, ``u x DB x insitu_ev(t)``.

    ``HOSP``
        the がん入院給付金, ``D x L x h x pols_cancer(t)``, with **no
        per-hospitalization and no 通算 day limit**.

    ``SURGERY``
        the がん手術給付金, ``m_s x A`` times two limbs: ``s_h`` surgeries per admission
        on the diagnosed state, and ``s_z`` in the month of an in-situ diagnosis.

    ``TREAT``
        the がん治療給付金, ``B_tr x paid_months(t) x pols_cancer(t)``.

    ``OUTPATIENT``
        the がん通院給付金, ``A x o / 12 x pols_cancer(t)``.

    ``ADVANCED``
        the 先進医療給付金, ``f_a (pay + min(10% pay, 500,000)) x pols_cancer(t)``.

    ``DISCHARGE``
        the がん退院一時金, zero unless the rider is attached; a **[std]** construction.

    ``LAPSE``
        zero, always: no surrender value at any duration under 終身払.

    ``ALL``
        the nine kinds' total, :mod:`~.Cancer_JP_S`'s ``claims(t)``, whose ``kind=None``
        sums the nine with Python's ``sum``, which compiles to no C.  ``sum`` of floats is
        compensated since Python 3.12: it carries the rounding error of each addition,
        Neumaier's way, and adds it back once at the end, where it is finite and not 0.  Up
        to eight kinds are non-zero together, and a total written left to right differs
        from ``sum``'s in the last bit in 2,631 of the 6,744 months of
        :mod:`~.Cancer_JP_S`'s points (JPLIB-SEC-PLAN.md §6.7), so the total is the loop
        ``sum`` runs, written out, over the kinds in ``sum``'s order, from ``DIAG`` to
        ``LAPSE``: ``0.0 +`` the first kind is ``sum``'s start, the int 0, which turns a
        negative zero to ``0.0``, and the final test, ``abs(c) <=
        1.7976931348623157e308``, the largest double, is ``sum``'s test that the carried
        error is finite, false for an infinity or a NaN.  So the total is
        :mod:`~.Cancer_JP_S`'s float in every month, and each step is one IEEE operation in
        both engines, since nothing in the build lets the compiler reassociate or fuse a
        multiply and an add (``-ffp-contract=off``).

    :mod:`~.Cancer_JP_S`'s cell, every kind 0 outside cover.  These are int References,
    0 to 9, named as :mod:`~.Cancer_JP_S`'s strings (the Space docstring's *Codes*), and
    any other raises, ``invalid kind``, before cover is asked about, as
    :mod:`~.Cancer_JP_S` refuses a kind it does not know.
    """
    if kind == ALL:                                                  # noqa: F821
        total = 0.0
        c = 0.0
        for k in range(DIAG, LAPSE + 1):                             # noqa: F821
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
    if not (kind == DIAG or kind == INSITU or kind == HOSP           # noqa: F821
            or kind == SURGERY or kind == TREAT or kind == OUTPATIENT  # noqa: F821
            or kind == ADVANCED or kind == DISCHARGE or kind == LAPSE):  # noqa: F821
        raise ValueError("invalid kind")
    if not is_active(t):
        return 0.0
    if kind == DIAG:                                                 # noqa: F821
        return diag_benefit() * trig(t)
    if kind == INSITU:                                               # noqa: F821
        return insitu_pct() * diag_benefit() * insitu_ev(t)
    if kind == HOSP:                                                 # noqa: F821
        return (daily_amount() * hosp_stay_days(t) * hosp_rate_mth(t)
                * pols_cancer(t))
    if kind == SURGERY:                                              # noqa: F821
        return surg_mult() * base_amount() * (
            surg_per_hosp * hosp_rate_mth(t) * pols_cancer(t)        # noqa: F821
            + surg_per_insitu * insitu_ev(t))                        # noqa: F821
    if kind == TREAT:                                                # noqa: F821
        return treat_benefit() * paid_months(t) * pols_cancer(t)
    if kind == OUTPATIENT:                                           # noqa: F821
        return outp_daily() * (outp_days / 12.0) * pols_cancer(t)    # noqa: F821
    if kind == ADVANCED:                                             # noqa: F821
        pay = adv_pay(t)
        top_up = min(adv_topup_rate * pay, adv_topup_cap)            # noqa: F821
        return adv_freq_mth() * (pay + top_up) * pols_cancer(t)
    if kind == DISCHARGE:                                            # noqa: F821
        if not disch_rider():
            return 0.0
        return (disch_mult * base_amount() * disch_qual_share        # noqa: F821
                * hosp_rate_mth(t) * pols_cancer(t))
    return 0.0


def inflation_factor(t):
    """The expense inflation factor in month t, ``(1 + pi)`` to the power ``t // 12``
    **[std]**.

    1.0% p.a. flat, on the **valuation** clock: ``t`` counts months from the valuation
    date, so the charge is in valuation-date yen whatever the policy's age, stepping on
    each anniversary of the valuation date.  :mod:`~.Cancer_JP_S`'s expression, on its
    clock from issue; on a point issued at ``t = 0`` the two are the same.  The exponent is
    whole, so the power is real whatever the base; where it is infinite from a finite base
    the cell calls Python's own, which raises ``OverflowError`` as modelx's power does
    first (USLIB-SEC-PLAN.md, *Record -- M22*).
    """
    base = 1.0 + inflation_rate                                      # noqa: F821
    n = t // 12
    factor = base ** n
    if factor - factor != 0.0 and base - base == 0.0:
        raise float.__pow__(base, n)
    return factor


def maint_expenses(t):
    """e(t): the maintenance expense at the start of month t **[std]**.

    ¥250 per policy per month inflating at 1% p.a., on :func:`pols_if` — a waived policy is
    still serviced.  0 outside cover.
    """
    if not is_active(t):
        return 0.0
    return expense_maint * inflation_factor(t) * pols_if(t)          # noqa: F821


def claim_expenses(t):
    """The claim handling expense at the end of month t **[std]**.

    ¥5,000 per diagnosis trigger — invasive or in-situ — and ¥3,000 per cancer admission,
    uninflated, a column of its own in :func:`result_cf`, **not** inside :func:`expenses`.
    0 outside cover.
    """
    if not is_active(t):
        return 0.0
    return (expense_claim_diag * (trig(t) + insitu_ev(t))            # noqa: F821
            + expense_claim_hosp * hosp_rate_mth(t) * pols_cancer(t))  # noqa: F821


def expenses(t):
    """Acquisition and maintenance expense in month t **[std]**; **not** claim handling.

    The inflating maintenance expense, then ¥20,000 per policy issued,
    ``expense_acq * pols_new_biz(t)``: in the issue month, never for a point already in
    force at the valuation date, unscaled by the validity adjustment and not inflated, as
    in ``basiclife.BasicTerm_SE``.  :mod:`~.Cancer_JP_S` charges it once a point in its
    first month, whatever the point's count, which on a point issued then with one policy,
    the count every point of its table carries, is the same.  0 outside cover.
    """
    if not is_active(t):
        return 0.0
    return maint_expenses(t) + expense_acq * pols_new_biz(t)         # noqa: F821


def commissions(t):
    """Commission outgo in month t **[std]**.

    1.5 times the annualized premium per policy issued,
    ``comm_init_rate * 12 P * pols_new_biz(t)``, in the issue month alone, never clawed
    back, so a point in force needs no record of what it paid; then 3.0% of premium income
    from policy year 2, ``duration_mth(t)`` at ``comm_renewal_start``, 12, or more, on the
    policy clock.  :mod:`~.Cancer_JP_S` pays the first once a point at ``t = 0``, whatever
    the point's count, the same on a point issued then with one policy.  0 outside cover.
    """
    if not is_active(t):
        return 0.0
    init = comm_init_rate * 12.0 * premium_mth_pp() * pols_new_biz(t)   # noqa: F821
    renew = (comm_renewal_rate * premiums(t)                         # noqa: F821
             if duration_mth(t) >= comm_renewal_start else 0.0)      # noqa: F821
    return init + renew


def net_cf(t):
    """The net cash flow of month t, **income positive**.

    Premiums less every benefit line, ``claims(t, ALL)``, less :func:`expenses`, less
    :func:`claim_expenses`, less commission.  Premiums are weighted by :func:`pols_healthy`
    and claims by :func:`pols_cancer`, and the two are disjoint.
    """
    return (premiums(t) - claims(t, ALL) - expenses(t) - claim_expenses(t)  # noqa: F821
            - commissions(t))


# ===== Cells: roll-forward and ledger checks =====


def check_pols_roll_fwd_resid(t):
    """The in-force roll-forward residual in month t; zero everywhere.

    ``pols_if(t) - l'(t+1) - deaths - lapses``, where ``l'(t+1)`` is the count carried into
    month t + 1 before its new business, ``pols_if_at(t + 1, BEF_NB)``, which is no part
    of month t's movement.  A first diagnosis cancels out of this identity because it
    moves a life between states rather than out of the book.  On a point issued at the
    valuation date it is :mod:`~.Cancer_JP_S`'s residual.
    """
    return (pols_if(t) - pols_if_at(t + 1, BEF_NB) - pols_death(t)    # noqa: F821
            - pols_lapse(t))


def check_pols_roll_fwd():
    """True when the in-force roll-forward closes in every month of the frame.

    The tolerance is ``roll_fwd_tol`` times ``max(policy_count(), 1)``, since the residual
    accumulates rounding on that many policies; at one policy or fewer it is
    :mod:`~.Cancer_JP_S`'s.
    """
    n = proj_len()
    tol = roll_fwd_tol * max(policy_count(), 1.0)                    # noqa: F821
    return all(abs(check_pols_roll_fwd_resid(t)) <= tol for t in range(n))


def check_cancer_roll_fwd_resid(t):
    """The diagnosed-state roll-forward residual in month t; zero everywhere.

    ``pols_cancer(t+1) - (pols_cancer(t) + diag_first(t)) sc(t)``.  The ``locked`` and
    ``open`` recursions each carry an ``unlock`` term of opposite sign, the pipeline's
    among them, so their sum must collapse to this one line.
    """
    return pols_cancer(t + 1) - (
        pols_cancer(t) + diag_first(t)) * surv_canc(t)


def check_cancer_roll_fwd():
    """True when the diagnosed-state roll-forward closes in every month of the frame, to
    ``roll_fwd_tol`` times ``max(policy_count(), 1)``."""
    n = proj_len()
    tol = roll_fwd_tol * max(policy_count(), 1.0)                    # noqa: F821
    return all(abs(check_cancer_roll_fwd_resid(t)) <= tol for t in range(n))


def check_cycle_ledger_resid(t):
    """The two-year cycle ledger residual in month t; zero everywhere.

    :func:`pols_locked` less an independent rebuild of the same figure — the triggers of
    the previous ``C - 1`` months on the books, each carried forward on diagnosed
    decrements, and on a point in force the pipeline's cohorts still locked at month t,
    ``lag`` 1 to ``C - t - 1``, carried on from month 0 — summed with no reference to the
    :func:`unlock` recursion.  A cycle released a month early or late, or a pipeline read
    at the wrong lag, shows up here.
    """
    built = 0.0
    factor = 1.0
    for s in range(t - 1, max(t - cycle_months(), t_entry() - 1), -1):
        factor = factor * surv_canc(s)
        built = built + trig(s) * factor
    if duration_mth_init() > 0:
        for lag in range(1, cycle_months() - t):
            built = built + pols_if_init() * pols_locked_init(lag) * factor
    return pols_locked(t) - built


def check_cycle_ledger():
    """True when the two-year cycle ledger closes in every month of the frame, to
    ``roll_fwd_tol`` times ``max(policy_count(), 1)``."""
    n = proj_len()
    tol = roll_fwd_tol * max(policy_count(), 1.0)                    # noqa: F821
    return all(abs(check_cycle_ledger_resid(t)) <= tol for t in range(n))


def check_insitu_ledger_resid(t):
    """The once-only 上皮内新生物 ledger residual in month t; zero everywhere.

    ``insitu_avail(t) + insitu_used(t) - 1``.  :func:`insitu_used` is accumulated off the
    claim line rather than off the ledger recursion, so the identity fails if the benefit
    is paid at a rate the ledger is not decremented by.
    """
    return insitu_avail(t) + insitu_used(t) - 1.0


def check_insitu_ledger():
    """True when the once-only 上皮内新生物 ledger closes in every month it is observable in.

    The months where the never-diagnosed share, :func:`pols_healthy_frac`, is above 0: once
    it is exhausted no in-situ benefit is paid, while :func:`insitu_avail` keeps running
    against nobody.  Per never-diagnosed policy, so ``roll_fwd_tol`` unscaled, as in
    :mod:`~.Cancer_JP_S`.
    """
    n = proj_len()
    return all(abs(check_insitu_ledger_resid(t)) <= roll_fwd_tol     # noqa: F821
               for t in range(n) if pols_healthy_frac(t) > 0.0)


def check_treat_cap_resid(t):
    """The treatment-month ledger's excursion outside ``[0, K]`` in month t; zero
    everywhere.

    ``max(M + paid - K, 0) + min(M, 0)``: positive when the month's draw would carry the
    ledger past the cap, negative if the ledger ever went below zero.
    :mod:`~.Cancer_JP_S`'s residual, each ``max`` and ``min`` written value first, so that
    a NaN reaches the residual and fails the check.
    """
    ledger = treat_months(t)
    return (max(ledger + paid_months(t) - treat_cap(), 0.0)
            + min(ledger, 0.0))


def check_treat_cap():
    """True when the treatment-month ledger stays inside its cap in every month, per
    diagnosed life, to ``roll_fwd_tol`` unscaled."""
    n = proj_len()
    return all(abs(check_treat_cap_resid(t)) <= roll_fwd_tol         # noqa: F821
               for t in range(n))


def check_adv_cap_resid(t):
    """The 先進医療 ledger's excursion outside ``[0, LV]`` in month t; zero everywhere.

    ``max(V + f_a pay - LV, 0) + min(V, 0)``, ``LV`` the cap the ledger draws on,
    :func:`adv_cap_eff`.  :mod:`~.Cancer_JP_S`'s residual, written value first.
    """
    ledger = adv_paid(t)
    return (max(ledger + adv_freq_mth() * adv_pay(t) - adv_cap_eff(), 0.0)
            + min(ledger, 0.0))


def check_adv_cap():
    """True when the 先進医療 ledger stays inside its cap in every month, per diagnosed
    life, to ``roll_fwd_tol`` times ``adv_cap``, as in :mod:`~.Cancer_JP_S`."""
    n = proj_len()
    return all(abs(check_adv_cap_resid(t)) <= roll_fwd_tol * adv_cap  # noqa: F821
               for t in range(n))


def check_net_cf_resid(t):
    """The published cash-flow statement's residual in month t; zero everywhere.

    Rebuilds ``net_cf`` from the columns of :func:`result_cf` rather than from
    :func:`net_cf`: every column whose name begins ``claims_``, taken as a group, with no
    bare ``claims`` subtotal beside them.  :mod:`~.Cancer_JP_S`'s residual.  0 outside
    cover: before issue every column of the row is 0, and from ``t = proj_len()`` the
    frame has no row, where :mod:`~.Cancer_JP_S`'s read raised ``KeyError``.

    :mod:`~.Cancer_JP_S` reads the report's row; a compiled cell reads no report, so this
    reads the cells each column holds, ``premiums(t)``, the nine benefit lines
    ``claims(t, k)`` from ``DIAG`` to ``LAPSE``, ``expenses(t)``, ``claim_expenses(t)``,
    ``commissions(t)`` and ``net_cf(t)``, each the column's float.  The benefit lines are
    added as :mod:`~.Cancer_JP_S`'s ``sum`` adds the row's, which are numpy's floats, not
    Python's: ``sum`` compensates Python's floats alone, so it adds these left to right on
    any Python, from its start, the int 0, which turns a negative zero to ``0.0``.  So the
    loop here starts at ``0.0`` and adds the nine in the columns' order, compensating
    nothing, and the residual is :mod:`~.Cancer_JP_S`'s float, each step one IEEE
    operation, as numpy's are.

    A month before the valuation date on a point then in force has no row in
    :func:`result_cf`, whose rows start at the valuation month, and is refused, naming the
    point and the month, as the row's read raised there; no formula asks one (R1).
    """
    if not is_active(t):
        return 0.0
    if t < 0:
        raise ValueError(f"point_id {point_id()}: result_cf has no row at month {t}")
    outgo = 0.0
    for k in range(DIAG, LAPSE + 1):                                 # noqa: F821
        outgo = outgo + claims(t, k)
    return (premiums(t) - outgo - expenses(t) - claim_expenses(t) - commissions(t)
            - net_cf(t))


def check_net_cf():
    """True when the published cash-flow statement adds up in every month of the frame.

    To ``roll_fwd_tol`` times ``max(P, 1)``, yen amounts on one policy as in
    :mod:`~.Cancer_JP_S`, times ``max(policy_count(), 1)``, since every amount is on that
    many policies.
    """
    n = proj_len()
    tol = (roll_fwd_tol * max(premium_mth_pp(), 1.0)                 # noqa: F821
           * max(policy_count(), 1.0))
    return all(abs(check_net_cf_resid(t)) <= tol for t in range(n))


# ===== Cells: result tables =====


def result_cf():
    """Result table of cash flows, one row per month ``t = 0 .. proj_len() - 1``.

    Row 0 is the valuation month for every model point, so the frames of a block line up
    and sum row by row.  A point issued after the valuation date has zeros until its issue
    month.  The columns are :mod:`~.Cancer_JP_S`'s: ``pols_if`` is the start-of-month
    count and the weight on the maintenance expense, ``premiums`` rides on
    ``pols_healthy``, five benefit lines on ``pols_cancer``; ``net_cf`` carries the
    income-positive sign; the nine benefit lines are published as splits and no bare
    ``claims`` subtotal is published beside them, so the columns add to ``net_cf`` as they
    stand, which :func:`check_net_cf` asserts.
    """
    ts = list(range(proj_len()))
    return pd.DataFrame(                                             # noqa: F821
        {
            "pols_if": [pols_if(t) for t in ts],
            "pols_healthy": [pols_healthy(t) for t in ts],
            "pols_cancer": [pols_cancer(t) for t in ts],
            "premiums": [premiums(t) for t in ts],
            "claims_diag": [claims(t, DIAG) for t in ts],      # noqa: F821
            "claims_insitu": [claims(t, INSITU) for t in ts],      # noqa: F821
            "claims_hosp": [claims(t, HOSP) for t in ts],      # noqa: F821
            "claims_surgery": [claims(t, SURGERY) for t in ts],      # noqa: F821
            "claims_treat": [claims(t, TREAT) for t in ts],      # noqa: F821
            "claims_outpatient": [claims(t, OUTPATIENT) for t in ts],      # noqa: F821
            "claims_advanced": [claims(t, ADVANCED) for t in ts],      # noqa: F821
            "claims_discharge": [claims(t, DISCHARGE) for t in ts],      # noqa: F821
            "claims_lapse": [claims(t, LAPSE) for t in ts],      # noqa: F821
            "expenses": [expenses(t) for t in ts],
            "claim_expenses": [claim_expenses(t) for t in ts],
            "commissions": [commissions(t) for t in ts],
            "net_cf": [net_cf(t) for t in ts],
        },
        index=pd.Index(ts, name="t"),                                # noqa: F821
    )


def result_pols():
    """Result table of policy counts, decrement rates and ledgers, one row per month.

    The same rows as :func:`result_cf`.  :mod:`~.Cancer_JP_S`'s columns, with
    ``pols_new_biz``, the part of ``pols_if`` issued in month t, second, as
    ``basiclife.BasicTerm_SE``'s ``result_pols`` sets it.  The rates are 0 outside cover,
    where the model evaluates no rate.
    """
    ts = list(range(proj_len()))
    return pd.DataFrame(                                             # noqa: F821
        {
            "pols_if": [pols_if(t) for t in ts],
            "pols_new_biz": [pols_new_biz(t) for t in ts],
            "pols_healthy": [pols_healthy(t) for t in ts],
            "pols_locked": [pols_locked(t) for t in ts],
            "pols_open": [pols_open(t) for t in ts],
            "pols_cancer": [pols_cancer(t) for t in ts],
            "pols_death": [pols_death(t) for t in ts],
            "pols_lapse": [pols_lapse(t) for t in ts],
            "diag_first": [diag_first(t) for t in ts],
            "diag_rep": [diag_rep(t) for t in ts],
            "insitu_ev": [insitu_ev(t) for t in ts],
            "insitu_avail": [insitu_avail(t) for t in ts],
            "treat_months": [treat_months(t) for t in ts],
            "adv_paid": [adv_paid(t) for t in ts],
            "inc_rate": [inc_rate(t) if is_active(t) else 0.0 for t in ts],
            "mort_rate": [mort_rate(t) if is_active(t) else 0.0 for t in ts],
            "lapse_rate": [lapse_rate(t) if is_active(t) else 0.0 for t in ts],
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

DIAG = 0

INSITU = 1

HOSP = 2

SURGERY = 3

TREAT = 4

OUTPATIENT = 5

ADVANCED = 6

DISCHARGE = 7

LAPSE = 8

ALL = 9

issue_age_min = 20

issue_age_max = 75

omega_age_max = 118

cycle_months_max = 24

omega_age_male = 116.0

omega_age_female = 118.0

mort_be_factor = 1.25

mort_age_offset = 0.0

net_of_cancer = 0.0

cancer_death_share = 0.28

insitu_share = 0.122

rel_rate = 0.06

hosp_rate = 0.25

hosp_age_gradient = 0.0

surg_per_hosp = 0.35

surg_per_insitu = 0.80

treat_prob = 0.10

outp_days = 1.10

adv_freq = 0.012

adv_sev = 600000.0

adv_cap = 20000000.0

adv_topup_rate = 0.10

adv_topup_cap = 500000.0

disch_mult = 10.0

disch_qual_share = 0.60

expense_acq = 20000.0

expense_maint = 250.0

expense_claim_diag = 5000.0

expense_claim_hosp = 3000.0

inflation_rate = 0.01

comm_init_rate = 1.5

comm_renewal_rate = 0.03

comm_renewal_start = 12.0

sel_lapse_lambda = 0.0

sel_lapse_ref = 0.20

lapse_canc_factor = 1.0

void_adjust = 0.0

renew_reprice_rate = 0.0

renewal_months = 120.0

roll_fwd_tol = 1e-10

pd = ("Module", "pandas")
