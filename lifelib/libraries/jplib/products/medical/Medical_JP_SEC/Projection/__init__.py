# modelx: pseudo-python
# This file is part of a modelx model.
# It can be imported as a Python module, but functions defined herein
# are model formulas and may not be executable as standard Python.

"""The by-policy projection of the :mod:`~.Medical_JP_SEC` model.

The Space is parameterized by ``idx``, the position of a model point in the table and in
every :mod:`~.Medical_JP_SEC.Data` vector, as ``basiclife.BasicTerm_SC`` is:
``Projection[9]`` is an ItemSpace projecting the table's tenth row, model point 10,
:mod:`~.Medical_JP_S`'s anchor cell restated in force 60 months, and :func:`point_id` is
its label::

    >>> Projection[9].result_cf()          # one row per month from the valuation date
    >>> Projection[9].result_days()        # the ledgers behind it, per surviving policy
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

This is :mod:`~.Medical_JP_S` taught to run in force at a valuation date, as lifelib's
``basiclife.BasicTerm_SE`` extends ``basiclife.BasicTerm_S`` (JPLIB-SEC-PLAN.md §6.6), and
then made to compile, as ``basiclife.BasicTerm_SC`` is made from ``basiclife.BasicTerm_S``.
A formula of :mod:`~.Medical_JP_S` is rewritten where it depends on where the projection
starts, where it must answer for a month outside cover, or where it read a policy month as
``t``; every other formula is :mod:`~.Medical_JP_S`'s own, the cap on mortality, with its
bound second, among them. ``products/medical/model-sec.md`` lists the rewritten cells
with the reason for each. Making it compile changed how each cell reads its inputs and
spells its codes, and no number: every model point attribute a projection cell uses is
read as a number from a ``Data`` vector, every table as an array indexed by integers,
every timing and kind is an int code (*Codes*, below), every text column is decoded into
the number a formula branches on, and every sum Python's ``sum`` took is written out as
the loop ``sum`` runs.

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
``age(t) = issue_age() + duration_mth(t) // 12``, which the mortality, incidence and
length-of-stay tables and the waiver's incidence are read at, the contractual 1-based
``policy_year(t) = duration_mth(t) // 12 + 1``, which the lapse table is read at, the end
of the premium-paying period, the surrender value of the 65歳払済 variant after it,
renewal commission from the second policy year and the scheduled end of a 定期 point's
cover. :func:`end_mth` is :mod:`~.Medical_JP_S`'s frame from issue on that clock, the
policy month cover ends at.

One input reads the valuation clock instead: expense inflation,
``(1 + inflation_rate) ** (t // 12)`` in :func:`expense_maint_pp`, stepping on each
anniversary of the valuation date, so that the maintenance charge is in valuation-date
yen for every point alike, :mod:`~.Medical_JP_S`'s own expression. Acquisition and the
initial commission are charged per policy issued, in the issue month, and not inflated,
as in ``basiclife.BasicTerm_SE``.

On a point issued at ``t = 0`` the two clocks coincide and this model computes what
:mod:`~.Medical_JP_S` computes: every cell the two share agrees at every argument
:mod:`~.Medical_JP_S` evaluates in its sweep, but ``pols_if_init``, now the count already
in force at the valuation date, ``model_point``, a row of another table, and
:func:`result_pols`, which gains the month's new business beside the count.
``tests/test_model_conventions_jp.py`` asserts it cell by cell.

.. rubric:: Counts

``pols_if(t)`` is the count that weights row ``t``: ``pols_if_at(t, BEF_DECR)``, the
count carried in from ``t - 1`` (``BEF_NB``) plus the month's new business,
:func:`pols_new_biz`, before the month's decrements. A point in force at the valuation
date opens with :func:`pols_if_init`, its ``policy_count``; one issued at or after the
valuation date opens with none, and takes its ``policy_count`` as new business in its
issue month. The recursion's base is :func:`t_entry`, the first month on the books, and
nothing is counted before issue: there every count, and so every cash flow, is zero.
:mod:`~.Medical_JP_S`'s three timings are kept, ``BEF_DECR``, ``BEF_LAPSE`` and
``AFT_DECR``, and ``BEF_NB`` is the one running in force adds. The count carried into
``t = proj_len()``, the month after the frame, is 0, as :mod:`~.Medical_JP_S`'s
``pols_if(proj_len())`` is: the survivors of the last covered month leave by
:func:`pols_maturity` on the 定期 chassis, and on the 終身 chassis the terminal age's rate
of 1 has taken them all before it.

.. rubric:: The opening state

A point in force carries, beside its count, what :mod:`~.Medical_JP_S` carries into the
month a point is valued at, measured at the valuation instant, the start of month 0,
before any month-0 event. Every column is a scalar: no stay straddles the valuation date,
since :mod:`~.Medical_JP_S` resolves a hospitalization in the month it starts, so no
companion is needed.

* :func:`lapse_cum_init` and :func:`cohort_frac_init`, the issued cohort's lapsed share
  and its share in force, from which :func:`lapse_cum`, which the selective-lapse loading
  on incidence reads, and :func:`cohort_frac`, a chain that holds no count, carry on;
* :func:`agg_days_dis_init` and :func:`agg_days_acc_init`, the 疾病 and 災害 limbs' 通算
  ledgers, days per surviving policy, every spell begun before month 0 counted in full;
* :func:`adv_paid_init`, the 先進医療 reimbursements paid toward the lifetime cap, and
  :func:`adv_exhausted_init`, whether the rider was exhausted, terminated at the cap;
* :func:`lump_count_init`, the 入院一時金 payments made toward the 通算 count, and
  :func:`lump_exhausted_init`, whether that count was used up;
* :func:`waived_init`, the share of the policies in force on 保険料払込免除.

Each is read from the model point, never recomputed from a Reference, which is an
assumption from the valuation date on. A rider exhausted before the valuation date stays
exhausted: the flag beside each rider's ledger holds it closed, where a cap raised at the
valuation date would otherwise reopen it in :mod:`~.Medical_JP_S`'s formula. An event
that falls at the valuation date itself is month 0's, the projection's first, made at the
References of the valuation date, as on a point issued then; no column is annual, so an
anniversary at the valuation date reaches only the clock's reads.

.. rubric:: Input data

Inputs are **external files**: plain CSVs living in the model folder's parent directory,
``products/medical/``, read at run time rather than stored inside the model. The model
folder therefore holds nothing but formulas — no ``_data/``, no IOSpec, no embedded
values — so a diff of the model shows logic changes only, and an input can be edited or
swapped without rewriting the model. This follows ``annuallife.TradLife_A``; contrast
``basiclife.BasicTerm_S``, which keeps its inputs *inside* the model through modelx's
IOSpec machinery.

The consequence worth knowing: **the model is not portable on its own.** Copying the
``Medical_JP_SEC`` folder without its parent's CSVs produces a model that reads and then
fails on first evaluation.

The four assumption tables are the files :mod:`~.Medical_JP_S` reads, read in place; the
model point table is this model's own. Each table has a filename Reference and a reader
Cells, both on :mod:`~.Medical_JP_SEC.Data`, reached here through the ``data`` Reference:

=====================  ================================  ==========================
Reference              Cells                             File
=====================  ================================  ==========================
model_point_file       data.model_point_table()          model_point_table_sec.csv
mort_table_file        data.mort_table()                 mort_table.csv
lapse_table_file       data.lapse_table()                lapse_table.csv
incidence_table_file   data.incidence_table()            incidence_table.csv
los_table_file         data.los_table()                  los_table.csv
=====================  ================================  ==========================

No cell here but :func:`model_point`, a reporting cell, reads the readers' DataFrames, and
the label accessors read through it. Every other reads :mod:`~.Medical_JP_SEC.Data`'s
vectors and arrays, one element at a time: a model point's attribute at its position,
``data.issue_age()[idx]``, decoded already into the number the formula needs; the mortality
table at the sex's row and the attained age less the table's first,
``data.mort_table_array()[sex_code(), a - data.mort_age_first()]``; the lapse table at the
policy year; the incidence table at the band's position, :func:`inc_band_index`; and the
length-of-stay table at its band's position, :func:`los_band_index`, stay by stay.
``Data``'s docstring lists them.

.. rubric:: Codes

What :mod:`~.Medical_JP_S` spells as text, a timing or a kind, is here an int Reference
named as the text it replaces, so that every cell takes and returns C numbers. A call site
reads as it did, less the quotes: ``pols_if_at(t, BEF_DECR)``, ``claims(t, HOSP)``.

=============  =====  ===========================================================
Reference      Value  Meaning
=============  =====  ===========================================================
BEF_NB         0      :func:`pols_if_at`: the count carried in from month t - 1
BEF_DECR       1      :func:`pols_if_at`: that count plus month t's new business
BEF_LAPSE      2      :func:`pols_if_at`: after the month's deaths, before its lapses
AFT_DECR       3      :func:`pols_if_at`: the end of the month, after its decrements
HOSP           0      :func:`claims`: the 入院給付金
SURGERY        1      :func:`claims`: the 手術給付金
ADVANCED       2      :func:`claims`: the 先進医療給付金
LUMP           3      :func:`claims`: the 入院一時金
LAPSE          4      :func:`claims`: the surrender value, nil under 終身払
ALL            5      :func:`claims`: the five kinds' total
=============  =====  ===========================================================

A code a cell takes indexes that cell's cache, a C array of six codes a month for
:func:`claims` and as wide for :func:`pols_if_at`, whose four timings share the width, so
codes are numbered densely from 0. Timings are numbered in the order of their instants
within the month, ``BEF_NB`` before ``BEF_DECR``, as in every SEC model, then
:mod:`~.Medical_JP_S`'s two others in its processing order; kinds in :func:`result_cf`'s
order, the order :mod:`~.Medical_JP_S` adds them in its total, and then ``ALL``, which is
:mod:`~.Medical_JP_S`'s ``kind=None``. A code a cell does not take raises, ``invalid
timing`` or ``invalid kind``. They are References, not cells, so the symbol map below does
not list them.

.. rubric:: Reporting cells

:func:`model_point`, the label accessors :func:`chassis`, :func:`sex`,
:func:`prem_period_type` and :func:`prem_mode`, and the reports :func:`result_cf`,
:func:`result_pols` and :func:`result_days` return Python values, a table row, text and
DataFrames, for a reader and for the comparison with :mod:`~.Medical_JP_S`, which has every
one of them but :func:`result_pols`'s new column. No cell but these calls a label accessor
or a report: every other reads the number ``Data`` decoded from the same column instead,
the sex's row, the chassis's and the premium period's flags. So they stay Python when the
model compiles, and every other cell returns a C ``bint``, ``long long`` or ``double``.
Each label validates its column, as :mod:`~.Medical_JP_S`'s do, so each returns text or
raises. The seven checks, :func:`check_pols_roll_fwd`, :func:`check_agg_days`,
:func:`check_day_limits`, :func:`check_adv_ledger`, :func:`check_lump_ledger`,
:func:`check_waiver_roll_fwd` and :func:`check_net_cf`, are reporting cells too, which no
cell calls, and each compiles to a ``bint``, a verdict over residual cells that compile.

.. rubric:: Naming

Cells names follow lifelib's ``basiclife.BasicTerm_S`` wherever that model has an
analogue — ``pols_*`` for policy counts, plural nouns for cash flows, ``*_rate`` for
annual rates with ``*_rate_mth`` for their monthly companions, ``*_pp`` for per-policy
amounts, ``claims(t, kind)`` with a ``kind`` code, ``pols_if_at(t, timing)`` for the
within-month in-force reads. What running in force adds is named as
``basiclife.BasicTerm_SE`` names it: ``duration_mth`` read from the model point,
``policy_count``, ``pols_new_biz``, ``pols_if_at``'s ``BEF_NB`` timing, ``is_active``
and ``result_pols``'s new column. ``duration_mth_init``, the policy months completed at
the valuation date, takes ``UL_US_S``'s name; ``t_entry``, ``end_mth`` and
``cohort_frac`` are uslib's and uklib's; and each opening-state cell is the cell it opens
with ``_init`` added, the flag beside a rider's ledger named for the state it records.
What compiling adds is named as ``basiclife.BasicTerm_SC`` names it: ``idx``, ``point_id``
and the ``Data`` vectors under their columns' names; a decoded text column is the number it
selects, ``sex_code`` the sex's row of the tables, ``is_teiki`` and ``is_short_pay`` the
chassis's and the premium period's flags; and ``inc_band_index`` and ``los_band_index``
are the positions of a band in ``Data``'s vectors, where :func:`inc_band` and
:func:`los_band` are its lower edge. The technical notes use compact symbols instead. The
mapping is:

=========================  ==============================  ===========================
Notes symbol               Cells                           Meaning
=========================  ==============================  ===========================
(model point row)          model_point()                   The selected model point
(none)                     point_id()                      The model point's label
t                          (the index of result_cf)        Month from valuation, 0-based
(none)                     duration_mth_init()             Policy months at t = 0
(none)                     duration_mth(t)                 Policy months at month t
(none)                     t_entry()                       First month on the books
(none)                     is_active(t)                    Whether month t is in cover
(none)                     end_mth()                       Policy month cover ends at
chassis                    chassis()                       shushin (終身) or teiki (定期)
(chassis decoded)          is_teiki()                      The 定期 chassis's flag
x                          issue_age()                     契約年齢, 満年齢 at 契約日
age(t)                     age(t)                          Attained 満年齢 in month t
y(t)                       policy_year(t)                  Contractual policy year
(none)                     sex()                           M or F
(sex decoded)              sex_code()                      The sex's row of the tables
D                          daily_amount()                  入院給付金日額, JPY per day
L1                         limit_per_hosp()                Per-hospitalization day limit
LA                         limit_agg()                     通算 day limit, per limb
F                          min_days_floor()                Five-day minimum, 5 or 0
P                          premium_mth_pp()                Monthly office premium
(none)                     prem_period_type()              whole_life or to_65
(period decoded)           is_short_pay()                  The 65歳払済 period's flag
(none)                     prem_end_month()                First policy month unpaid
(terminal age)             omega_age()                     Terminal age of the table
(final expiry)             expiry_age()                    Age at which cover ends
proj_len                   proj_len()                      Months to the end of cover
(table)                    mort_rate_at_age(x)             第三分野 proxy rate at age x
(table)                    mort_rate_base(t)               第三分野 proxy rate at age(t)
mort_be_factor             mort_be_factor                  1.25 [std] best-estimate scale
q(age)                     mort_rate(t)                    Annual best-estimate mortality
q(t)                       mort_rate_mth(t)                Monthly mortality in month t
(table)                    lapse_rate(t)                   Annual lapse rate, policy year
w(t)                       lapse_rate_mth(t)               Monthly lapse in month t
w_cum(t)                   lapse_cum(t)                    Cumulative lapse proportion
(w_cum at t = 0)           lapse_cum_init()                The proportion at t = 0
l(t) per policy issued     cohort_frac(t)                  Share of cohort in force
(l at t = 0)               cohort_frac_init()              The share at t = 0
lam                        sel_lapse_lambda                Anti-selective lapse loading
w_ref                      sel_lapse_ref                   Its cumulative-lapse threshold
(none)                     sel_lapse_factor(t)             Loading on *morbidity*
(table)                    inc_band(t)                     受療率 band edge at age(t)
(none)                     inc_band_index(t)               Its position in Data
juryoritsu, alos           inc_rate_base(t)                受療率 -> incidence [std]
inc_rate(age)              inc_rate(t)                     Annual incidence, effective
i(t)                       inc_rate_mth(t)                 Monthly incidence
(table)                    los_band(t)                     Stay band edge at age(t)
(none)                     los_band_index(t)               Its position in Data
g_j                        (data.los_stay_days)            Stay-length band day values
pi_j                       (data.los_prob)                 Stay-length band probabilities
Sum pi_j g_j               d_raw(t)                        Uncapped mean stay
Sum pi_j min(g_j, L1)      d_pay_capped(t)                 Paid days after L1
(the floor)                d_ben_capped(t)                 Benefit days after L1
(no L1)                    d_ben_raw(t)                    Benefit days, L1 removed
(特則 share)               share_free()                    Share outside both limits
d_pay                      d_pay(t)                        Days that consume the ledger
d_ben                      d_ben(t)                        Benefit days, floor included
(none)                     d_ben_free(t)                   Days outside the 通算 count
(none)                     d_ben_ltd(t)                    Days inside the 通算 count
room_dis, room_acc         room_dis(t), room_acc(t)        Days left on each limb
d_pay_dis, d_pay_acc       d_pay_dis(t), d_pay_acc(t)      Paid days after the 通算 cap
d_ben_dis, d_ben_acc       d_ben_dis(t), d_ben_acc(t)      Benefit days after the cap
A_dis(t)                   agg_days_dis(t)                 疾病 ledger, days, start of t
A_acc(t)                   agg_days_acc(t)                 災害 ledger, days, start of t
(A_dis at t = 0)           agg_days_dis_init()             The 疾病 ledger at t = 0
(A_acc at t = 0)           agg_days_acc_init()             The 災害 ledger at t = 0
s_dis, s_acc               s_dis, s_acc                    Limb split of incidence [std]
term(t)                    term_rate(t)                    Benefit-driven termination
s_ih                       surg_ih_per_hosp                In-hospital surgeries per stay
s_op                       surg_op_per_hosp                Outpatient surgeries per stay
(switch)                   surg_ih_eff(t)                  In-hospital surgeries payable
m_ih, m_op                 surg_mult_ih(), surg_mult_op()  Surgery multiples of D
f_adv                      adv_freq_mth()                  Monthly 先進医療 frequency
S_adv                      adv_sev                         Mean 技術料 per 療養
pay(t)                     adv_pay_pp(t)                   Reimbursement before top-up
adv_claim(t)               adv_claim_pp(t)                 先進医療 claim per policy
V(t), LV                   adv_paid(t), adv_cap            先進医療 ledger and its cap
(V at t = 0)               adv_paid_init()                 The ledger at t = 0
(none)                     adv_exhausted_init()            Rider exhausted before t = 0
(rider)                    lump_claims_pp(t)               入院一時金 payments per policy
(rider)                    lump_count(t)                   入院一時金 count ledger
(count at t = 0)           lump_count_init()               The count at t = 0
(none)                     lump_exhausted_init()           Count used up before t = 0
waived(t)                  waived(t)                       Fraction on 保険料払込免除
(waived at t = 0)          waived_init()                   The fraction at t = 0
waiver_inc                 waiver_inc_mth(t)               Waiver incidence, 0 in base
(none)                     policy_count()                  Policies the point stands for
l(t)                       pols_if(t)                      Count weighting month t
(l(0))                     pols_if_init()                  Count in force at t = 0
(none)                     pols_new_biz(t)                 Policies issued in month t
l(t)(1-q), l(t+1)          pols_if_at(t, timing)           BEF_NB / BEF_DECR / ...
(none)                     pols_death(t)                   Deaths in month t
(none)                     pols_lapse(t)                   Lapses in month t
(none)                     pols_term(t)                    Benefit-driven terminations
(none)                     pols_maturity(t)                Cover ending at the scheduled end
(none)                     pols_payer(t)                   Policies actually paying
(none)                     cv_pp(t)                        解約返戻金, zero under 終身払
P l(t)(1 - waived)         premiums(t)                     Premium income
claims_hosp(t)             claims(t, HOSP)                 入院給付金 outgo
claims_surgery(t)          claims(t, SURGERY)              手術給付金 outgo
claims_advanced(t)         claims(t, ADVANCED)             先進医療給付金 outgo
(rider)                    claims(t, LUMP)                 入院一時金 outgo
(zero)                     claims(t, LAPSE)                Surrender outgo, zero on 終身払
claims(t)                  claims(t, ALL)                  All benefit outgo
e(t)                       expense_maint_pp(t)             Maintenance expense per policy
ec i(t)                    claim_expenses(t)               Claim handling expense, separate
E0, e(t)                   expenses(t)                     Acquisition + maintenance only
commissions(t)             commissions(t)                  Commission outgo
net_cf(t)                  net_cf(t)                       Net cash flow, income positive
(none)                     result_pols()                   The counts, month by month
=========================  ==============================  ===========================

Four names needed care in :mod:`~.Medical_JP_S`, and keep their reasons here.

The notes write ``i(t)`` for the *monthly* incidence and ``inc_rate(age)`` for the annual
one. The library convention is that a bare ``*_rate`` is annual and ``*_rate_mth`` its
monthly companion, as ``mort_rate`` / ``mort_rate_mth`` already are, so the two become
:func:`inc_rate` and :func:`inc_rate_mth` and neither can be mistaken for the other.

``d_pay`` and ``d_ben`` are **not** the same quantity and the difference is the
five-day minimum. The carriers express the floor as an *amount*, 日額 x 5, not as a
credit of five days, so it enters :func:`d_ben` and never :func:`d_pay` — and therefore
never the 通算 ledger. :func:`check_day_limits` asserts ``d_ben >= d_pay`` in every
month.

``term(t)`` in the notes is a 0/1 indicator, and a decrement count is a different thing
from a decrement rate. It is spelled :func:`term_rate` here, alongside
:func:`mort_rate_mth` and :func:`lapse_rate_mth`, with the count it produces at
:func:`pols_term`.

``pols_maturity`` has no symbol in the notes at all. Library-wide it is the count whose
cover ends at the **scheduled end of the contract**, whether or not anything is paid for
it; on this product nothing is. The 終身 chassis has no scheduled end, and the cell is
zero even in the final month; the 定期 chassis's final renewal is one, and
:func:`check_pols_roll_fwd` asserts

    pols_if(t) - pols_if_at(t+1, BEF_NB) = pols_death(t) + pols_lapse(t)
                                             + pols_term(t) + pols_maturity(t)

in every projected month.

.. rubric:: The day-limit machinery

As in :mod:`~.Medical_JP_S`: three limits act in a fixed order. The per-hospitalization
limit ``L1`` is applied inside the stay expectation, spell by spell; the five-day minimum
is an amount and enters :func:`d_ben` only; and the 通算 limit ``LA`` runs per limb, with
memory, in two ledgers carried **per surviving policy** and never weighted by ``pols_if``.
Cover ceases when both limbs are exhausted (:func:`term_rate`).

In force the memory is history. The days a policy has already spent against each limb,
the 先進医療 reimbursements already paid against the lifetime cap and the 入院一時金
payments already made against the 通算 count are facts of the contract that no Reference
can give back, so each is an opening column, read where the ledger opens. On every
shipped point's expectation no ledger binds, so a ledger lost at the valuation date would
move no cash flow at the shipped inputs; ``tests/test_medical_jp_sec.py`` binds each of
them, and holds every column to what it departs from.

.. rubric:: Modules that are off in the base run

The five optional constructions of :mod:`~.Medical_JP_S` are kept, and off on the anchor
cell: anti-selective lapse (``sel_lapse_lambda = 0``), the 保険料払込免除 module with its
特定三疾病 特則 (``waiver_3dis``), the 三大疾病無制限 特則 (``tokusoku_3dis``), the
入院一時金特約 (``lump_rider``) and the age-basis offset (``age_basis_offset = 0``); and
``surg_after_limit``, on in the base. Each carries its state in force, so a point valued
at any month continues as it would have from issue, and a module a Reference switches on
at the valuation date reads the state the model point carries: the lapse ratio and the
cohort's share are carried on every point in force, the loading on or off.

.. rubric:: The contract's bounds

:mod:`~.Medical_JP_S` enforces only ``L1 > 0``, its text codes, a 定期 issue age that
leaves a complete renewal term and a 65歳払済 issue age below 65. :func:`proj_len` holds a
point to the rest, through lower-case References: an issue age from ``issue_age_min``,
20, to ``issue_age_max``, 80; a terminal age of the mortality table no later than
``omega_age_max``, 118, and a 定期 expiry no later than ``omega_age_max + 1``, so that no
frame on either chassis runs past that age, at most 1,188 months from an issue age of 20,
the contract's longest cover, from which the compiled model's caches are sized; and an
aggregate limit that is ``limit_agg_short``, 1,000 days, or ``limit_agg_long``, 1,095,
the contract's menu, which a test variant moves, each of the two refused by name unless it
is a whole number of days, 1 or more. ``Data`` holds the per-hospitalization limit and the
daily amount to the contract's menus, as it holds each code to its set
(``product-spec.md``).

Each bound is an int, which the compiled model holds as a C ``long long``: a float set on
one is truncated as it is set, 1094.5 to 1094, and a NaN or an infinity cannot be set at
all, which changes which points are refused, never a number of a point both engines
accept, since no formula but :func:`proj_len`'s refusals reads a bound. So each is set as a
whole number, and each refusal prints a bound as the int the compiled model holds. The
three References the projection computes with, ``prem_period_end_age``,
``teiki_expiry_age`` and ``teiki_renewal_term``, are floats instead, refused by
:func:`proj_len` where read when not a whole number of years, as a non-whole value would
change the premium-paying period or the 定期 cover without a word, and held as set in
both engines.

.. rubric:: Sign convention

The notes' ``net_cf(t)`` is already **income positive** — premiums less benefits, less
acquisition and maintenance expense, less claim expense, less commission — which is the
library-wide sign of :func:`net_cf`, so there is no ``liability_cf`` companion to
publish: one stream, one sign, one name.

.. rubric:: Three absences that are product facts

As in :mod:`~.Medical_JP_S`: there is **no death benefit**, so mortality is a pure
liability-releasing decrement and no ``claims_death`` exists; there is **no
自動振替貸付 and no 契約者貸付**, so nothing carries a policy through a missed premium; and
there is **no surrender value** under 終身払, at any duration, so ``claims(t, LAPSE)``
is identically zero but on the 65歳払済 variant after its premium-paying period, model
point 4, whose :func:`cv_pp` is 10 x 日額.
"""

from modelx.serialize.jsonvalues import *

_formula = lambda idx: None

_bases = []

_allow_none = None

_spaces = []

# ---------------------------------------------------------------------------
# Cells
# --- Model point attributes ------------------------------------------------

def model_point():
    """The selected model point, its row of ``model_point_table_sec.csv``, as a Series.

    Row ``idx`` of this model's own table, which carries the in-force interface beside
    :mod:`~.Medical_JP_S`'s columns, checked as :mod:`~.Medical_JP_SEC.Data` reads it, for a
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


def chassis():
    """``shushin`` (終身, whole of life) or ``teiki`` (定期, ten-year renewable).

    Three of the five carriers write 終身 only, one writes 終身 and 定期 as separate
    products and one writes only a 医療保険（定期型）renewable to age 80 [S1][S4][S6]
    [S7][S9][S10].  The composite takes 終身 — the majority design, and the one that
    exercises the lifetime aggregate limit, which a ten-year term does not.  A reporting
    cell (the Space docstring), :mod:`~.Medical_JP_S`'s, which returns the column as read,
    refusing any other value: each projection cell branches on ``Data``'s decode of the
    same column instead, :func:`is_teiki`.
    """
    v = model_point()["chassis"]
    if v not in ("shushin", "teiki"):
        raise ValueError("invalid chassis")
    return v


def is_teiki():
    """Whether the chassis is 定期, ``teiki``, the ten-year renewable one, from
    ``Data.is_teiki``.

    ``Data`` decodes the ``chassis`` column as :mod:`~.Medical_JP_S`'s ``chassis() ==
    "teiki"`` compares it, and refuses a chassis other than ``shushin`` and ``teiki``.
    """
    return bool(data.is_teiki()[idx])                                # noqa: F821


def issue_age():
    """x: the 契約年齢 on a 満年齢 basis, 20 to 80 [S3][S6][S10].

    The age at issue, not at the valuation date: ``age(0)`` is the attained age then.
    満年齢 is the attained age at the 契約日 with the fraction discarded, incremented at
    each 年単位の契約応当日 [S4][S10].  :func:`proj_len` refuses an issue age outside
    ``issue_age_min`` to ``issue_age_max``, 20 to 80.  From ``Data.issue_age``, ``int`` of
    the column as :mod:`~.Medical_JP_S` reads it.
    """
    return int(data.issue_age()[idx])                                # noqa: F821


def sex():
    """The sex, M or F.  A rating factor at every carrier [S6].

    The published premium scales cross over between ages 30 and 40 — female above male
    at 20 and 30, below from 40 on [S3][S8] — which is a morbidity feature, not a
    pricing artefact, and is what the **[std]** sex factors on incidence reproduce.  A
    reporting cell (the Space docstring), :mod:`~.Medical_JP_S`'s, which returns the column
    as read, refusing any other value: no projection cell reads it here, and each reads
    ``Data``'s decode of the same column instead, :func:`sex_code`.
    """
    v = model_point()["sex"]
    if v not in ("M", "F"):
        raise ValueError("invalid sex")
    return v


def sex_code():
    """The row of the mortality table and of the incidence's sex factors the sex selects,
    from ``Data.sex_code``: 0 for M, 1 for F.

    ``Data`` decodes the ``sex`` column into the row ``Data.mort_table_array``,
    ``Data.mort_age_last`` and ``Data.inc_factor`` number the sexes by, and refuses a sex
    other than the two.
    """
    return int(data.sex_code()[idx])                                 # noqa: F821


def daily_amount():
    """D: the 入院給付金日額, JPY per day; menu ¥3,000-¥15,000 [S6].

    The unit of account of the whole product, a frequency x severity x limit structure,
    so ``D`` multiplies *days* and never a benefit amount.  ``Data`` holds it to the
    contract's menu, 3,000, 5,000, 8,000, 10,000, 12,000 or 15,000 yen.  From
    ``Data.daily_amount``.
    """
    return float(data.daily_amount()[idx])                           # noqa: F821


def limit_per_hosp():
    """L1: the 1入院の支払限度日数, 60 or 120 days [S1][S4][S9].

    Elected at issue and **never changeable** [S4][S9], which is why it is a model point
    attribute and not a state variable.  ``Data`` holds it to the contract's two, 60 and
    120, so it is always positive.  From ``Data.limit_per_hosp``, ``int`` of the column as
    :mod:`~.Medical_JP_S` reads it.
    """
    v = data.limit_per_hosp()[idx]                                   # noqa: F821
    if v <= 0:
        raise ValueError("limit_per_hosp must be positive")
    return int(v)


def limit_agg():
    """LA: the 通算支払限度日数, 1,095 or 1,000 days, applied **per limb** [S4][S1].

    Four carriers write 1,095 and three write 1,000 [S1][S2][S4][S6][S7][S9][S10]; the
    composite takes the majority with 1,000 as a switch.  Elected at issue, a model point
    attribute: :func:`proj_len` holds it to ``limit_agg_short`` or ``limit_agg_long``,
    the contract's menu.  The ledgers :func:`agg_days_dis` and :func:`agg_days_acc` run
    against it.  From ``Data.limit_agg``.
    """
    return float(data.limit_agg()[idx])                              # noqa: F821


def prem_period_type():
    """The 保険料払込期間: ``whole_life`` (終身払) or ``to_65`` (65歳払済) [S1][S6].

    終身払 is the default because it is offered everywhere and is the design under which
    no surrender value ever arises; the 短期払 variant is the only route by which this
    chassis acquires one at all.  A reporting cell (the Space docstring),
    :mod:`~.Medical_JP_S`'s, which returns the ``prem_period`` column as read, refusing any
    other value: each projection cell branches on ``Data``'s decode of the same column
    instead, :func:`is_short_pay`.
    """
    v = model_point()["prem_period"]
    if v not in ("whole_life", "to_65"):
        raise ValueError("invalid prem_period")
    return v


def is_short_pay():
    """Whether the premium-paying period is 65歳払済, ``to_65``, from ``Data.is_short_pay``.

    ``Data`` decodes the ``prem_period`` column as :mod:`~.Medical_JP_S`'s
    ``prem_period_type() == "to_65"`` compares it, and refuses a period other than
    ``whole_life`` and ``to_65``.
    """
    return bool(data.is_short_pay()[idx])                            # noqa: F821


def premium_mth_pp():
    """P: the level monthly office premium per policy **[std]**.

    An **input, not a computed quantity**: no carrier publishes a rate table by age and
    duration [REG-R2].  Level and 無配当 with no insurer repricing right on the 終身
    chassis [S3][S6][S8], fixed at issue for the life of the policy, so a point in force
    carries it as the premium column it was issued with; on the 定期 flag the base run
    holds a renewal flat **[std]**, so the column is the premium of the term under way.
    ``Data`` holds it above 0.  From ``Data.premium``.
    """
    return float(data.premium()[idx])                                # noqa: F821


def prem_mode():
    """月払 / 半年払 / 年払.

    Inert on this grid, which is monthly because the product is: 月払 is the dominant
    retail mode and one net-direct product is 月払 only [S10].  6- or 12-month 前納 at a
    company-set discount [S4] is an immaterial modal refinement and is not modelled
    **[std scope]**.  ``Data`` holds it to the three.  A reporting cell (the Space
    docstring), which returns the column as read, refusing any other value: no formula
    reads the mode, so it has no decode, and the label validates its column, as the other
    three do, so that it returns text or raises in either engine.
    """
    v = model_point()["prem_mode"]
    if v not in ("monthly", "semiannual", "annual"):
        raise ValueError("invalid prem_mode")
    return v


def surg_mult_ih():
    """m_ih: the 手術給付金 multiple of D for surgery **in hospital**, 20 or 10 [S1][S3].

    From ``Data.surg_mult_ih``.
    """
    return float(data.surg_mult_ih()[idx])                           # noqa: F821


def surg_mult_op():
    """m_op: the 手術給付金 multiple of D for **outpatient** surgery, 5 or 0 [S1][S3].

    Zero is a real market design, not a missing value: one carrier pays a flat 10倍 in
    hospital and does not cover outpatient surgery at all [S10].  From
    ``Data.surg_mult_op``.
    """
    return float(data.surg_mult_op()[idx])                           # noqa: F821


def min_days_5():
    """Whether the five-day minimum payment applies; **off** in the composite base.

    ``bool`` of ``Data.min_days_5``, the column :mod:`~.Medical_JP_SEC.Data` holds to True
    or False, or 0 or 1, as an int: ``bool`` of a blank is True, which would switch the
    floor on without a word.
    Two of the five carriers guarantee 「入院日数が5日以内の場合は、入院給付金日額×5」
    [S4][S6][S7] and three pay actual days [S1][S2][S9][S10].
    """
    return bool(data.min_days_5()[idx])           # noqa: F821


def adv_rider():
    """Whether the 先進医療特約 is attached [S1][S3][S5][S6][S7][S9].

    ``bool`` of the column, which ``Data`` holds to True or False, or 0 or 1.
    """
    return bool(data.adv_rider()[idx])            # noqa: F821


def lump_rider():
    """Whether the 入院一時金特約 is attached [S1]; off in the base run.

    ``bool`` of the column, which ``Data`` holds to True or False, or 0 or 1.  It matters
    economically because it is the market's answer to falling stay lengths: as the mean
    stay falls a per-day benefit shrinks and a per-admission benefit does not.
    """
    return bool(data.lump_rider()[idx])           # noqa: F821


def tokusoku_3dis():
    """Whether the 三大疾病無制限 特則 is elected [S1][S2]; off in the base run.

    ``bool`` of the column, which ``Data`` holds to True or False, or 0 or 1.  Elected at
    issue and never cancellable.  For がん, 心疾患 and 脳血管疾患 the per-hospitalization
    limit is 無制限 and those days sit **outside** the 通算 count, which defers the
    benefit-driven termination.
    """
    return bool(data.tokusoku_3dis()[idx])        # noqa: F821


def waiver_3dis():
    """Whether the 特定三疾病保険料払込免除特則 is elected [S1]; off in the base run.

    ``bool`` of the column, which ``Data`` holds to True or False, or 0 or 1.  When
    elected, premiums are waived **for life** on a first がん diagnosis, on 急性心筋梗塞 or
    on 脳卒中 [S1] — which is why :func:`waived` is an absorbing state.
    """
    return bool(data.waiver_3dis()[idx])          # noqa: F821


def surg_after_limit():
    """Whether in-hospital surgery is paid once ``L1`` is exhausted; **true** in the base.

    ``bool`` of the column, which ``Data`` holds to True or False, or 0 or 1.  A genuine
    contradiction between carriers, not a gap: one carrier pays at the in-hospital
    multiple [S4] and another pays nothing at all [S10].  The composite pays [S4].  See
    :func:`surg_ih_eff`.
    """
    return bool(data.surg_after_limit()[idx])     # noqa: F821


def pols_if_init():
    """Policies in force at the valuation date, before any month-0 event.

    ``policy_count()`` for a point already in force at ``t = 0``
    (``duration_mth_init() > 0``), and 0 for one issued at or after it, whose policies
    enter through :func:`pols_new_biz` in the issue month instead, as in
    ``basiclife.BasicTerm_SE``.  So on a point issued at ``t = 0`` this is 0, and
    ``pols_if(0)`` is the issued count.
    """
    return policy_count() if duration_mth_init() > 0 else 0.0


# --- The two clocks ---------------------------------------------------------

def policy_count():
    """The number of policies the model point stands for, its ``policy_count`` column.

    A point in force at the valuation date counts the policies in force then, before any
    month-0 event; any other point counts the policies it issues.  Either way the count
    enters the projection once: as :func:`pols_if_init` for the first, as
    :func:`pols_new_biz` in the issue month for the second.  It is the one weight on every
    flow: every opening-state column is per surviving policy, or a share.
    """
    return float(data.policy_count()[idx])                           # noqa: F821


def duration_mth_init():
    """Completed policy months at the valuation date, the ``duration_mth`` column.

    The policy's age in months at ``t = 0``: 60 for the anchor cell in force five years,
    0 for a point issued at the valuation date, and -13 for one to be issued 13 months
    after it, which ``Data`` admits up to ``future_horizon_mth`` months ahead.  It is read
    as ``basiclife.BasicTerm_SE`` reads it, and is the one fact the policy clock takes
    from the model point.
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
    ``k`` months later.  It is the base of every recursion: the count, the cohort's share,
    the lapse ratio, the two day ledgers, the riders' ledgers and the waived share open
    there, from the opening state, and none reads a month before it.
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


def age(t):
    """The attained 満年齢 in month t: ``x + duration_mth(t) // 12`` [S4][S10].

    On the policy clock: ``age(0)`` is the attained age at the valuation date, and the age
    steps at every policy anniversary, ``duration_mth(t) = 12, 24, ...``, as the tables
    are graduated by 整数年齢.  Below the issue age before issue, where nothing reads a
    table by it.
    """
    return issue_age() + duration_mth(t) // 12


def policy_year(t):
    """y(t): the contractual policy year containing month t, ``duration_mth(t) // 12 + 1``.

    The **1-based** label on the policy clock, and the key into ``lapse_table.csv``, whose
    ``policy_year`` column runs from 1 for the same reason.  0 or less before issue, where
    nothing reads a table by it.
    """
    return duration_mth(t) // 12 + 1


# --- Structure and the projection horizon ----------------------------------

def omega_age():
    """The terminal age of the mortality basis: 116 male, 118 female [REG-R18][REG-R20].

    ``Data.mort_age_last()`` at the point's sex, :func:`sex_code`, which checks the table
    first: read off ``mort_table.csv`` rather than hard-coded, so that replacing the table
    replaces the horizon with it.  :func:`proj_len` refuses one later than
    ``omega_age_max``, 118.
    """
    return int(data.mort_age_last()[sex_code()])                     # noqa: F821


def expiry_age():
    """The attained age at which cover ends, a float.

    On the 定期 flag its final expiry age: the last ten-year renewal completing by 80,
    ``x + n T`` with ``n = (teiki_expiry_age - x) // T`` the whole renewal terms of
    ``T = teiki_renewal_term`` years that complete by ``teiki_expiry_age``.  Cover renews
    automatically at the renewal-date age and rate scale, and the 通算 aggregate limit and
    the 先進医療 cap run **across** renewals [S7][S10]; the reading of 「renewable to age
    80」 as *the last renewal whose term completes at or before 80* is **[std]**.  On the
    終身 chassis, where :mod:`~.Medical_JP_S` raises, it is ``omega_age() + 1``, cover
    running through the terminal age's twelve months.  :func:`proj_len` refuses a 定期
    point that leaves no complete renewal term, and either References when not a whole
    number of years, before this is read.
    """
    if not is_teiki():
        return float(omega_age() + 1)
    n = (teiki_expiry_age - issue_age()) // teiki_renewal_term       # noqa: F821
    return issue_age() + n * teiki_renewal_term                      # noqa: F821


def end_mth():
    """The policy month cover ends at: :mod:`~.Medical_JP_S`'s frame from issue.

    終身: ``12 (omega_age() - x + 1)``, the whole of life to the terminal age of the
    mortality basis, 924 on the anchor cell.  定期: ``12 (expiry_age() - x)``, the years
    to the final expiry counted one by one up to :func:`expiry_age`, a float the 定期
    References make, so that the months are the integer :mod:`~.Medical_JP_S`'s frame is
    without an ``int`` of it.  The last covered month is ``duration_mth(t) = end_mth() -
    1``, and :func:`is_active` is false from ``end_mth()`` on.
    """
    if not is_teiki():
        return 12 * (omega_age() - issue_age() + 1)
    years = 0
    while issue_age() + years < expiry_age():
        years = years + 1
    return 12 * years


def proj_len():
    """The number of months from the valuation date to the end of cover.

    ``end_mth() - duration_mth_init()``: 924 for the anchor cell issued at ``t = 0``, 864
    for it in force 60 months, and the frame from issue plus ``k`` for a point issued
    ``k`` months after the valuation date.  The frame is ``t = 0, 1, ..., proj_len() - 1``;
    ``proj_len()`` is its exclusive end and the row count of :func:`result_cf`.

    It refuses, raising ``ValueError`` naming the point, each in this order:

    * on every point, a bound of the contract that is not a finite number,
      ``issue_age_min``, ``issue_age_max`` or ``omega_age_max``, which only refusals read:
      no comparison with NaN holds, so at NaN each would bound nothing, and at an infinity
      it bounds nothing, or its refusal's ``int()`` raises ``OverflowError`` in place of
      the message (JPLIB-SEC-PLAN.md §4, *Decided at the reviews of M10, M4 and Term's
      pool*).  The compiled model holds each as an int, and raises as either is set;
    * a point the contract does not issue: an issue age below ``issue_age_min``, 20, or
      above ``issue_age_max``, 80; a terminal age of the point's sex later than
      ``omega_age_max``, 118; ``limit_agg_short`` or ``limit_agg_long`` that is not a whole
      number of days, 1 or more, and then an aggregate limit other than the two, 1,000 or
      1,095 days; on a 定期 point, ``teiki_expiry_age`` or ``teiki_renewal_term`` that is
      not a whole number of years, the second above 0, a ``teiki_expiry_age`` above
      ``omega_age_max + 1``, 119, and an issue age that leaves no complete renewal term
      before ``teiki_expiry_age``, above 70 as shipped, as :mod:`~.Medical_JP_S` refuses;
      and on a 65歳払済 point, ``prem_period_end_age`` that is not a whole number of years,
      and an issue age at or above it, which pays no premium, as :mod:`~.Medical_JP_S`
      refuses.  So no frame on either chassis runs past age ``omega_age_max + 1``, the 終身
      point's to its terminal age and the 定期 point's to its final expiry, from an issue
      age of ``issue_age_min`` or more: at most 1,188 months from issue, the contract's
      longest cover;
    * one whose cover ended at or before the valuation date, which an in-force extract
      should not carry;
    * a Reference outside its domain, on the points that read it: ``mort_be_factor``, a
      number, zero or more; ``age_basis_offset``, from 0 to 1; ``s_dis`` and ``s_acc``,
      each from 0 to 1, summing to 1 within ``limb_split_tol``; ``sel_lapse_lambda``, zero
      or more, and ``sel_lapse_ref``, from 0 to 1; ``surg_ih_per_hosp`` and
      ``surg_op_per_hosp``, zero or more; ``share_3dis`` on a 特則 point, from 0 to 1;
      ``adv_freq`` on a 先進医療 point, from 0 to 12, so that a month's frequency is at most
      1 and the reimbursements it pays never pass the room left; ``adv_sev``,
      ``adv_topup_rate``, ``adv_topup_cap`` and ``adv_cap`` there, each zero or more, the
      point's ``adv_paid_init`` no more than ``adv_cap``; ``lump_amount`` and
      ``lump_max_count`` on a 入院一時金 point, each zero or more, its ``lump_count_init`` no
      more than ``lump_max_count``; ``waiver_inc_mult`` on a waiver point, from 0 to 12,
      so that the monthly incidence ``mult q / 12`` is a probability; and
      ``cv_mult_short_pay`` on a 65歳払済 point, zero or more; and on every point the three
      tolerances, ``limb_split_tol``, ``roll_fwd_tol`` and ``cash_tol``, each a finite
      number: at infinity the limbs' sum test and every check would pass whatever they
      compare, and at NaN or minus infinity each would fail whatever they compare.  Each
      Reference with a range refuses NaN and infinity with it: ``adv_topup_cap``,
      ``adv_cap`` and ``lump_max_count`` bound a ``min`` second, where a NaN would be lost
      without a word, ``min(x, nan)`` being ``x``, and an infinity would bound nothing.
      Six of them every point reads, and on every point each must be a finite number,
      checked before the ranges (JPLIB-SEC-PLAN.md §4, *Settled by WholeLife's E step*):
      ``adv_sev``, ``adv_topup_rate``, ``adv_topup_cap`` and ``adv_cap``, which a point
      without the 先進医療 rider reads in its reimbursement and its ledger's residual, the
      reimbursement times a frequency of 0; and ``lump_amount`` and ``lump_max_count``,
      which a point without the 入院一時金 rider reads in its claim and its count's residual, the
      claim times a count of 0.  NaN or an infinity times 0 is NaN, and a cap of NaN or of
      minus infinity fails the ledger's check, on a point the frame would otherwise accept;
    * a loading under which a month's incidence on a limb could pass 1, where a day ledger
      would outrun its limit: the table's largest rate, ``Data.inc_rate_max``, loaded at a
      lapse ratio of 1, ``1 + sel_lapse_lambda (1 - sel_lapse_ref)``, a twelfth of it a
      month, times the larger of ``s_dis`` and ``s_acc``, must be 1 or less.  A ledger
      steps by ``i s min(d_pay, room)``, which stays within its room while ``i s`` is 1 or
      less; ``sel_lapse_lambda`` above about 24 passes it at the shipped tables.

    Every report reads this cell first, so no point outside them is projected, in modelx
    as compiled.  They are the contract the compiled model's caches are sized from
    (``spec_sec.py``): a cover of at most 1,188 months from issue, 99 years from
    ``issue_age_min``, 20, to ``omega_age_max + 1``, 119, on either chassis, and
    ``Data.future_horizon_mth``, 120 months, so a frame of 1,308 months; and attained ages
    to ``omega_age_max``, the age-basis offset reading the next.  Raising ``omega_age_max``
    or the horizon, or lowering ``issue_age_min``, needs the spec's sizes raised and the
    model rebuilt, or a report runs past the caches in the compiled model alone, raising
    ``IndexError`` where modelx projects.  A point without a module reads none of its
    other References, and projects whatever they are.  A refusal prints a Reference as
    the compiled model holds it, a rate, a share, a tolerance or a computation parameter as
    a float and a bound as an int, so that the message is the same in both.
    """
    if not issue_age_min - issue_age_min == 0.0:                     # noqa: F821
        raise ValueError(f"point_id {point_id()}: issue_age_min must be a finite number, "
                         f"not {float(issue_age_min)}")              # noqa: F821
    if not issue_age_max - issue_age_max == 0.0:                     # noqa: F821
        raise ValueError(f"point_id {point_id()}: issue_age_max must be a finite number, "
                         f"not {float(issue_age_max)}")              # noqa: F821
    if not omega_age_max - omega_age_max == 0.0:                     # noqa: F821
        raise ValueError(f"point_id {point_id()}: omega_age_max must be a finite number, "
                         f"not {float(omega_age_max)}")              # noqa: F821
    x = issue_age()
    if x < issue_age_min or x > issue_age_max:                       # noqa: F821
        raise ValueError(
            f"point_id {point_id()}: the issue age, {x}, is outside issue_age_min to "
            f"issue_age_max, {int(issue_age_min)} to {int(issue_age_max)}")  # noqa: F821
    if omega_age() > omega_age_max:                                  # noqa: F821
        raise ValueError(
            f"point_id {point_id()}: mort_table.csv's terminal age for sex "
            f"{'M' if sex_code() == 0 else 'F'}, "
            f"{omega_age()}, is above omega_age_max, {int(omega_age_max)}")  # noqa: F821
    if not (limit_agg_short >= 1.0 and limit_agg_short % 1.0 == 0.0):  # noqa: F821
        raise ValueError(f"point_id {point_id()}: limit_agg_short must be a whole number "
                         f"of days, 1 or more, not {float(limit_agg_short)}")  # noqa: F821
    if not (limit_agg_long >= 1.0 and limit_agg_long % 1.0 == 0.0):  # noqa: F821
        raise ValueError(f"point_id {point_id()}: limit_agg_long must be a whole number of "
                         f"days, 1 or more, not {float(limit_agg_long)}")  # noqa: F821
    la = limit_agg()
    if not (la == limit_agg_short or la == limit_agg_long):          # noqa: F821
        raise ValueError(
            f"point_id {point_id()}: the aggregate limit, {la} days, is neither "
            f"limit_agg_short nor limit_agg_long, {int(limit_agg_short)} or "
            f"{int(limit_agg_long)}")                                # noqa: F821
    if is_teiki():
        if not (teiki_expiry_age >= 0.0 and teiki_expiry_age % 1.0 == 0.0):  # noqa: F821
            raise ValueError(
                f"point_id {point_id()}: teiki_expiry_age must be a whole number of years, "
                f"0 or more, not {float(teiki_expiry_age)}")              # noqa: F821
        if teiki_expiry_age > omega_age_max + 1:                     # noqa: F821
            raise ValueError(
                f"point_id {point_id()}: teiki_expiry_age, {float(teiki_expiry_age)}, is "
                f"above omega_age_max + 1, {int(omega_age_max) + 1}: a teiki frame would "
                f"outrun the contract's longest cover")              # noqa: F821
        if not (teiki_renewal_term >= 1.0                            # noqa: F821
                and teiki_renewal_term % 1.0 == 0.0):                # noqa: F821
            raise ValueError(
                f"point_id {point_id()}: teiki_renewal_term must be a whole number of "
                f"years, 1 or more, not {float(teiki_renewal_term)}")         # noqa: F821
        if x + teiki_renewal_term > teiki_expiry_age:                # noqa: F821
            raise ValueError(
                f"point_id {point_id()}: a teiki point issued at {x} leaves no complete "
                f"renewal term of {float(teiki_renewal_term)} years before "
                f"teiki_expiry_age, {float(teiki_expiry_age)}")                 # noqa: F821
    if is_short_pay():
        if not (prem_period_end_age >= 0.0                           # noqa: F821
                and prem_period_end_age % 1.0 == 0.0):               # noqa: F821
            raise ValueError(
                f"point_id {point_id()}: prem_period_end_age must be a whole number of "
                f"years, 0 or more, not {float(prem_period_end_age)}")      # noqa: F821
        if x >= prem_period_end_age:                                 # noqa: F821
            raise ValueError(
                f"point_id {point_id()}: a to_65 point issued at {x} pays no premium "
                f"before prem_period_end_age, {float(prem_period_end_age)}")  # noqa: F821
    n = end_mth() - duration_mth_init()
    if n <= 0:
        raise ValueError(
            f"point_id {point_id()}: duration_mth {duration_mth_init()} is at or past the "
            f"end of cover, policy month {end_mth()}")
    if not (mort_be_factor >= 0.0 and mort_be_factor - mort_be_factor == 0.0):  # noqa: F821
        raise ValueError(f"point_id {point_id()}: mort_be_factor must be a finite number, "
                         f"0 or more, not {float(mort_be_factor)}")    # noqa: F821
    if not (age_basis_offset >= 0.0 and age_basis_offset <= 1.0):    # noqa: F821
        raise ValueError(f"point_id {point_id()}: age_basis_offset must be a number from 0 "
                         f"to 1, not {float(age_basis_offset)}")        # noqa: F821
    if not (s_dis >= 0.0 and s_dis <= 1.0):                          # noqa: F821
        raise ValueError(f"point_id {point_id()}: s_dis must be a number from 0 to "
                         f"1, not {float(s_dis)}")                   # noqa: F821
    if not (s_acc >= 0.0 and s_acc <= 1.0):                          # noqa: F821
        raise ValueError(f"point_id {point_id()}: s_acc must be a number from 0 to "
                         f"1, not {float(s_acc)}")                   # noqa: F821
    if not (sel_lapse_lambda >= 0.0                                  # noqa: F821
            and sel_lapse_lambda - sel_lapse_lambda == 0.0):         # noqa: F821
        raise ValueError(f"point_id {point_id()}: sel_lapse_lambda must be a finite "
                         f"number, 0 or more, not {float(sel_lapse_lambda)}")  # noqa: F821
    if not (sel_lapse_ref >= 0.0 and sel_lapse_ref <= 1.0):          # noqa: F821
        raise ValueError(f"point_id {point_id()}: sel_lapse_ref must be a number from 0 to "
                         f"1, not {float(sel_lapse_ref)}")           # noqa: F821
    if not (surg_ih_per_hosp >= 0.0                                  # noqa: F821
            and surg_ih_per_hosp - surg_ih_per_hosp == 0.0):         # noqa: F821
        raise ValueError(f"point_id {point_id()}: surg_ih_per_hosp must be a finite "
                         f"number, 0 or more, not {float(surg_ih_per_hosp)}")  # noqa: F821
    if not (surg_op_per_hosp >= 0.0                                  # noqa: F821
            and surg_op_per_hosp - surg_op_per_hosp == 0.0):         # noqa: F821
        raise ValueError(f"point_id {point_id()}: surg_op_per_hosp must be a finite "
                         f"number, 0 or more, not {float(surg_op_per_hosp)}")  # noqa: F821
    if not adv_sev - adv_sev == 0.0:                                 # noqa: F821
        raise ValueError(f"point_id {point_id()}: adv_sev must be a finite number, not "
                         f"{float(adv_sev)}")                        # noqa: F821
    if not adv_topup_rate - adv_topup_rate == 0.0:                   # noqa: F821
        raise ValueError(f"point_id {point_id()}: adv_topup_rate must be a finite number, "
                         f"not {float(adv_topup_rate)}")             # noqa: F821
    if not adv_topup_cap - adv_topup_cap == 0.0:                     # noqa: F821
        raise ValueError(f"point_id {point_id()}: adv_topup_cap must be a finite number, "
                         f"not {float(adv_topup_cap)}")              # noqa: F821
    if not adv_cap - adv_cap == 0.0:                                 # noqa: F821
        raise ValueError(f"point_id {point_id()}: adv_cap must be a finite number, not "
                         f"{float(adv_cap)}")                        # noqa: F821
    if not lump_amount - lump_amount == 0.0:                         # noqa: F821
        raise ValueError(f"point_id {point_id()}: lump_amount must be a finite number, "
                         f"not {float(lump_amount)}")                # noqa: F821
    if not lump_max_count - lump_max_count == 0.0:                   # noqa: F821
        raise ValueError(f"point_id {point_id()}: lump_max_count must be a finite number, "
                         f"not {float(lump_max_count)}")             # noqa: F821
    if tokusoku_3dis():
        if not (share_3dis >= 0.0 and share_3dis <= 1.0):            # noqa: F821
            raise ValueError(f"point_id {point_id()}: share_3dis must be a number from 0 "
                             f"to 1, not {float(share_3dis)}")          # noqa: F821
    if adv_rider():
        if not (adv_freq >= 0.0 and adv_freq <= 12.0):               # noqa: F821
            raise ValueError(f"point_id {point_id()}: adv_freq must be a number from 0 to "
                             f"12, not {float(adv_freq)}")               # noqa: F821
        if not (adv_sev >= 0.0 and adv_sev - adv_sev == 0.0):        # noqa: F821
            raise ValueError(f"point_id {point_id()}: adv_sev must be a finite number, 0 "
                             f"or more, not {float(adv_sev)}")       # noqa: F821
        if not (adv_topup_rate >= 0.0                                # noqa: F821
                and adv_topup_rate - adv_topup_rate == 0.0):         # noqa: F821
            raise ValueError(f"point_id {point_id()}: adv_topup_rate must be a finite "
                             f"number, 0 or more, not "
                             f"{float(adv_topup_rate)}")  # noqa: F821
        if not (adv_topup_cap >= 0.0                                 # noqa: F821
                and adv_topup_cap - adv_topup_cap == 0.0):           # noqa: F821
            raise ValueError(f"point_id {point_id()}: adv_topup_cap must be a finite "
                             f"number, 0 or more, not {float(adv_topup_cap)}")  # noqa: F821
        if not (adv_cap >= 0.0 and adv_cap - adv_cap == 0.0):        # noqa: F821
            raise ValueError(f"point_id {point_id()}: adv_cap must be a finite number, 0 "
                             f"or more, not {float(adv_cap)}")       # noqa: F821
    if lump_rider():
        if not (lump_amount >= 0.0 and lump_amount - lump_amount == 0.0):  # noqa: F821
            raise ValueError(f"point_id {point_id()}: lump_amount must be a finite number, "
                             f"0 or more, not {float(lump_amount)}")   # noqa: F821
        if not (lump_max_count >= 0.0                                # noqa: F821
                and lump_max_count - lump_max_count == 0.0):         # noqa: F821
            raise ValueError(f"point_id {point_id()}: lump_max_count must be a finite "
                             f"number, 0 or more, not "
                             f"{float(lump_max_count)}")  # noqa: F821
    if waiver_3dis():
        if not (waiver_inc_mult >= 0.0 and waiver_inc_mult <= 12.0):  # noqa: F821
            raise ValueError(f"point_id {point_id()}: waiver_inc_mult must be a number "
                             f"from 0 to 12, not {float(waiver_inc_mult)}")  # noqa: F821
    if is_short_pay():
        if not (cv_mult_short_pay >= 0.0                             # noqa: F821
                and cv_mult_short_pay - cv_mult_short_pay == 0.0):   # noqa: F821
            raise ValueError(f"point_id {point_id()}: cv_mult_short_pay must be a finite "
                             f"number, 0 or more, not "
                             f"{float(cv_mult_short_pay)}")  # noqa: F821
    if not limb_split_tol - limb_split_tol == 0.0:                   # noqa: F821
        raise ValueError(f"point_id {point_id()}: limb_split_tol must be a finite number, "
                         f"not {float(limb_split_tol)}")             # noqa: F821
    if not roll_fwd_tol - roll_fwd_tol == 0.0:                       # noqa: F821
        raise ValueError(f"point_id {point_id()}: roll_fwd_tol must be a finite number, "
                         f"not {float(roll_fwd_tol)}")               # noqa: F821
    if not cash_tol - cash_tol == 0.0:                               # noqa: F821
        raise ValueError(f"point_id {point_id()}: cash_tol must be a finite number, not "
                         f"{float(cash_tol)}")                       # noqa: F821
    if not abs(s_dis + s_acc - 1.0) <= limb_split_tol:               # noqa: F821
        raise ValueError(
            f"point_id {point_id()}: s_dis and s_acc must sum to 1, within "
            f"{float(limb_split_tol)!r}; they sum to {float(s_dis + s_acc)!r}")  # noqa: F821
    peak = (data.inc_rate_max()                                      # noqa: F821
            * (1.0 + sel_lapse_lambda * (1.0 - sel_lapse_ref)) / 12.0  # noqa: F821
            * max(s_dis, s_acc))                                     # noqa: F821
    if peak > 1.0:
        raise ValueError(
            f"point_id {point_id()}: sel_lapse_lambda, {float(sel_lapse_lambda)}, loads "
            f"the incidence table's largest rate, at a lapse ratio of 1, to {peak!r} "
            f"hospitalizations a month on the larger limb, past 1, where a day ledger "
            f"would outrun its limit")                               # noqa: F821
    if adv_rider() and adv_paid_init() > adv_cap:                    # noqa: F821
        raise ValueError(
            f"point_id {point_id()}: adv_paid_init, {adv_paid_init()}, is above adv_cap, "
            f"{float(adv_cap)}")                                     # noqa: F821
    if lump_rider() and lump_count_init() > lump_max_count:          # noqa: F821
        raise ValueError(
            f"point_id {point_id()}: lump_count_init, {lump_count_init()}, is above "
            f"lump_max_count, {float(lump_max_count)}")              # noqa: F821
    return n


def prem_end_month():
    """The first policy month in which no premium is payable, a float.

    The end of cover from issue, :func:`end_mth`, under 終身払, so a premium falls in every
    covered month; under the 65歳払済 variant the month of the 契約応当日 at age 65,
    ``12 (prem_period_end_age - x)``, on the policy clock, where cover runs on.  It is a
    float, since ``prem_period_end_age`` is, which :func:`proj_len` holds to a whole number
    of years on such a point.  :func:`premiums`, :func:`cv_pp` and :func:`waiver_inc_mth`
    compare ``duration_mth(t)`` with it.
    """
    if is_short_pay():
        return min(12.0 * (prem_period_end_age - issue_age()),       # noqa: F821
                   float(end_mth()))
    return float(end_mth())


# --- Mortality --------------------------------------------------------------

def mort_rate_at_age(x):
    """The **[std]** table rate at integral age ``x`` for this model point's sex.

    ``mort_table.csv`` is a documented proxy for 第三分野標準生命表2018, not a copy of it
    [REG-R21]: the library-wide canonical construction, log-linear between the sourced
    anchors and exact at every one of them, so male ``q40`` is exactly the 0.00076 the
    technical notes quote [R4][REG-R18].  Ages above the terminal age take the terminal
    rate, as in :mod:`~.Medical_JP_S`.  The one cell that reads ``Data.mort_table_array``,
    at its row :func:`sex_code` and the age less the table's first, the array's index;
    ``Data.mort_age_first`` checks the table first, and an age below its first is refused,
    naming the point and the age, where :mod:`~.Medical_JP_S`'s lookup raised
    ``KeyError``, rather than reading a negative index, which reads from the array's end;
    and an age past the sex's terminal age is read at it, so that no read meets the
    padding past it.  ``x`` is an attained age, an int, which
    :mod:`~.Medical_JP_S` passes through ``int``; here it is taken as it is, since ``int``
    of a C integer held in a local is a Python object compiled.
    """
    a = min(x, omega_age())
    first = data.mort_age_first()                                    # noqa: F821
    if a < first:
        raise ValueError(f"point_id {point_id()}: mort_table.csv has no rate at attained "
                         f"age {a}")
    return float(data.mort_table_array()[sex_code(), a - first])     # noqa: F821


def mort_rate_base(t):
    """The **valuation** table rate at the age read in month t.

    At :func:`age` ``(t)``, on the policy clock, plus ``age_basis_offset``, 0 in the base
    run: the table is read at the contract's own 満年齢 [S4][S10] though
    第三分野標準生命表2018 is built for a 保険年齢方式 basis [R5][REG-R20], an
    understatement of about half a year accepted and marked **[std]**.  Set to 0.5, the
    table is read at ``age(t) + 0.5`` by linear interpolation between integral ages.  0
    outside cover, where ``age(t)`` is not an age the policy reaches in force.  The
    integral age below, :mod:`~.Medical_JP_S`'s ``int(a // 1)``, is counted up from
    ``age(t)`` while the next is no more than ``a``, where ``int`` of a double would be a
    call into Python compiled: the offset is from 0 to 1, which :func:`proj_len` holds, so
    the count stops at ``age(t)`` or the age after it, the floor of ``a`` either way.
    """
    if not is_active(t):
        return 0.0
    a = age(t) + age_basis_offset                                    # noqa: F821
    lo = age(t)
    while lo + 1 <= a:
        lo = lo + 1
    frac = a - lo
    if frac == 0.0:
        return mort_rate_at_age(lo)
    return (1.0 - frac) * mort_rate_at_age(lo) + frac * mort_rate_at_age(lo + 1)


def mort_rate(t):
    """The **annual best-estimate** mortality rate applying in month t.

    ``mort_be_factor x`` the table rate, capped at 1 with the bound second,
    ``min(q, 1.0)``, so that a missing input, a NaN, stays NaN where ``min(1.0, q)`` would
    read it as certain death: :mod:`~.Medical_JP_S`'s cap, and no departure.  The table's
    margin runs the *wrong way* for a best estimate on a morbidity product, so
    ``mort_be_factor = 1.25`` **[std]** scales it up [R5][REG-R20].  The cap binds on every
    終身 point in the first month of the terminal age, where the table's rate is 1, and
    every policy then in force dies in that month.
    """
    return min(mort_be_factor * mort_rate_base(t), 1.0)              # noqa: F821


def mort_rate_mth(t):
    """q(t): the monthly mortality rate, ``1 - (1 - mort_rate(t))^(1/12)`` **[std]**."""
    return 1.0 - (1.0 - mort_rate(t)) ** (1.0 / 12.0)


# --- Lapse ------------------------------------------------------------------

def lapse_rate(t):
    """The **annual** lapse rate in the policy year containing month t **[std]**.

    From ``lapse_table.csv``, keyed by the contractual, **1-based** policy year and so read
    at :func:`policy_year` on the policy clock; policy years beyond the table take its last
    row, ``Data.lapse_last_year``, which checks the table first.  9.0 / 7.0 / 6.0 / 5.5 /
    5.0 percent, 4.5% in years 6-20 and 3.0% from year 21, anchored by construction to the
    5.6% 解約・失効率 on 個人保険 [REG-R31].  0 outside cover, where the month has no policy
    year: before issue :func:`policy_year` is 0 or less, where :mod:`~.Medical_JP_S`'s
    lookup raised ``KeyError``.  Inside it, this is the one cell that reads
    ``Data.lapse_table_array``, indexed by the policy year, which is 1 or more in cover and
    at most the table's last, since every later year is read at it: so both ends of the
    table hold the key, and no read meets the array's padding at index 0.
    """
    if not is_active(t):
        return 0.0
    y = min(policy_year(t), data.lapse_last_year())                  # noqa: F821
    return float(data.lapse_table_array()[y])                        # noqa: F821


def lapse_rate_mth(t):
    """w(t): the monthly lapse rate, ``1 - (1 - lapse_rate(t))^(1/12)`` **[std]**.

    Applied at the end of month t, **after** mortality [std order].  A lapse pays nothing
    on the 終身払 anchor, and nothing carries a policy through a missed premium
    [S1][S6][S9].  ``Data`` holds the table's rates to 0 to 1, outside which this has no
    real value.
    """
    return 1.0 - (1.0 - lapse_rate(t)) ** (1.0 / 12.0)


def lapse_cum_init():
    """w_cum at the valuation instant: the share of the issued cohort lapsed before month 0.

    :mod:`~.Medical_JP_S`'s ``lapse_cum`` entering the month a point is valued at, its
    lapses since issue over its one policy issued, which its selective-lapse loading
    compares with ``sel_lapse_ref``: what a point in force carries so that the loading
    reads the lapses of the *original* block, not of the block in force at the valuation
    date.  History, read from the model point; 0 on a point not yet in force, which
    ``Data`` requires.
    """
    return float(data.lapse_cum_init()[idx])                         # noqa: F821


def cohort_frac_init():
    """l at the valuation instant: the share of the issued cohort still in force.

    :mod:`~.Medical_JP_S`'s ``pols_if`` entering the month a point is valued at, on its
    one policy issued, from which :func:`cohort_frac` carries the share on.  History, read
    from the model point; 1 on a point not yet in force, which ``Data`` requires.
    """
    return float(data.cohort_frac_init()[idx])                       # noqa: F821


def cohort_frac(t):
    """The share of the issued cohort in force at the start of month t: l(t) per policy
    issued.

    :mod:`~.Medical_JP_S`'s count ``l(t)`` on its one policy issued, here a chain of its
    own that holds no count: at :func:`t_entry` it is :func:`cohort_frac_init`, the share in
    force at the valuation date, 1 on a point issued at or after it; then the notes'
    roll-forward, ``l(t+1) = l(t)(1 - q(t))(1 - w(t))(1 - term(t))``,
    :mod:`~.Medical_JP_S`'s own products in its own order, so that on a point issued at the
    valuation date it is :mod:`~.Medical_JP_S`'s ``pols_if`` to the last bit.  Held so, and
    not as the count over ``policy_count()``, the share is the same floats whatever the
    count, so that a count scaled moves no per-policy value, the incidence its lapses load
    among them, and a point that counts no policy loads its incidence as one that counts
    one.  One cell a month, beside the count's chain.  Only :func:`lapse_cum` reads it.  0
    before :func:`t_entry` and from ``proj_len()``, as :mod:`~.Medical_JP_S`'s
    ``pols_if`` is past its frame.
    """
    if t < t_entry() or duration_mth(t) >= end_mth():
        return 0.0
    if t == t_entry():
        return cohort_frac_init()
    return (cohort_frac(t - 1) * (1.0 - mort_rate_mth(t - 1))
            * (1.0 - lapse_rate_mth(t - 1)) * (1.0 - term_rate(t - 1)))


def lapse_cum(t):
    """w_cum(t): the cumulative lapse proportion of the original cohort before month t.

    A proportion of the policies **issued**, not a running total of :func:`lapse_rate`,
    and it drives a loading on **morbidity** rather than on lapse.  :func:`lapse_cum_init`
    at :func:`t_entry`, 0 on a point issued at or after the valuation date; then each
    month adds the share's own lapses, ``l(t) (1 - q(t)) w(t)`` on :func:`cohort_frac`,
    Term_UK_SEC's form, where :mod:`~.Medical_JP_S` divides the month's lapses by its
    count at issue: :mod:`~.Medical_JP_S`'s products in its order, so on a point issued at
    the valuation date this is its ``lapse_cum`` to the last bit, and no count enters it.
    0 before :func:`t_entry`.
    """
    if t < t_entry():
        return 0.0
    if t == t_entry():
        return lapse_cum_init()
    return (lapse_cum(t - 1)
            + cohort_frac(t - 1) * (1.0 - mort_rate_mth(t - 1)) * lapse_rate_mth(t - 1))


def sel_lapse_factor(t):
    """The anti-selective lapse loading on **morbidity** in month t **[std]**.

    ``1 + lam max(w_cum(t) - w_ref, 0)``, with ``sel_lapse_lambda = 0`` in the base run,
    where it returns 1 in every month.  Healthy lives lapse first, so the persisting block
    is progressively impaired on the *morbidity* basis.  The ``max`` is written value
    first, ``max(w_cum - w_ref, 0.0)``, so that a NaN stays NaN, where
    :mod:`~.Medical_JP_S`'s ``max(0.0, ...)`` would read it as 0.  The order changes no
    value: where the two differ, it is in the sign of a zero, ``-0.0`` from a lapsed share
    written ``-0.0`` against a reference of 0, equal in value, and the loading of either is
    1.
    """
    return 1.0 + sel_lapse_lambda * max(                             # noqa: F821
        lapse_cum(t) - sel_lapse_ref, 0.0)                           # noqa: F821


# --- Morbidity: incidence ---------------------------------------------------

def inc_band_index(t):
    """The position in ``Data``'s incidence vectors of the five-year 入院受療率 band
    containing ``age(t)``: the row of ``incidence_table.csv`` whose edge is the highest at
    or below the attained age.

    The band :mod:`~.Medical_JP_S` reads with ``max(b for b in idx if b <= a)``, found by
    scanning the bands' edges, ``Data.inc_age_start``, the last band running on to every
    older age; ``Data.inc_band_count``, which the scan reads first, and
    ``Data.inc_age_first`` check the table first, and an age below its lowest edge is
    refused, naming the point and the age, where :mod:`~.Medical_JP_S`'s ``max`` raised on
    an empty sequence.  The edges are the table's keys, which no rule of the contract
    bounds, so they are scanned rather than held in an array indexed by age or edge.  -1
    outside cover, where the policy has no age, and no reader asks.
    """
    if not is_active(t):
        return -1
    a = age(t)
    if a < data.inc_age_first():                                     # noqa: F821
        raise ValueError(f"point_id {point_id()}: incidence_table.csv has no band at "
                         f"attained age {a}")
    found = -1
    for i in range(data.inc_band_count()):                           # noqa: F821
        edge = data.inc_age_start()[i]                               # noqa: F821
        if edge <= a and (found < 0 or edge > data.inc_age_start()[found]):  # noqa: F821
            found = i
    return found


def inc_band(t):
    """The five-year 入院受療率 band containing ``age(t)``, keyed by its lower edge.

    The highest edge of ``incidence_table.csv`` at or below the attained age, the last
    band running on to every older age, as :mod:`~.Medical_JP_S` reads it: the edge
    ``Data.inc_age_start`` holds at :func:`inc_band_index`, which refuses an age below the
    table.  0 outside cover, where the policy has no age, and no reader asks.
    """
    if not is_active(t):
        return 0
    return int(data.inc_age_start()[inc_band_index(t)])              # noqa: F821


def inc_rate_base(t):
    """The **annual** hospitalization incidence per life at ``age(t)`` **[std]**.

    ``(juryoritsu / 100,000) x 365 / alos x f_sex``: 入院受療率 is a point-in-time
    **prevalence** per 100,000 population [R6][REG-R26], and in a stationary population
    person-days in hospital per year equal admissions x mean stay, so dividing by the
    退院患者平均在院日数 [R6][REG-R27] turns it into an incidence, an explicit **[std]**
    step.  At age 40 that is ``0.00258 x 365 / 20.2 = 0.046619`` per year; at 90 and over
    0.6452.  The sex factor is **[std]**.  0 outside cover.  The band's columns are read
    from ``Data``'s incidence vectors at :func:`inc_band_index`, the sex factor at the
    sex's row, :func:`sex_code`, each as :mod:`~.Medical_JP_S` reads it as a float, in
    :mod:`~.Medical_JP_S`'s order of operations.
    """
    if not is_active(t):
        return 0.0
    b = inc_band_index(t)
    f = float(data.inc_factor()[sex_code(), b])                      # noqa: F821
    return (float(data.inc_juryoritsu_per_100k()[b]) / 100000.0      # noqa: F821
            * 365.0 / float(data.inc_alos_days()[b]) * f)            # noqa: F821


def inc_rate(t):
    """The **annual** effective incidence in month t: the table rate, loaded.

    Equal to :func:`inc_rate_base` in the base run, where the anti-selective lapse module
    is off.  0 outside cover, where the loading is not read.
    """
    if not is_active(t):
        return 0.0
    return inc_rate_base(t) * sel_lapse_factor(t)


def inc_rate_mth(t):
    """i(t): the monthly hospitalization incidence per in-force policy.

    ``inc_rate(t) / 12`` **[std]** — uniform within the policy year, not a compounded
    twelfth, because an incidence is a count per unit time and not a probability of
    survival.
    """
    return inc_rate(t) / 12.0


# --- Morbidity: length of stay and the day limits ---------------------------

def los_band_index(t):
    """The position in ``Data``'s length-of-stay tables of the broad 平均在院日数 band
    containing ``age(t)``: the band of ``los_table.csv`` whose edge is the highest at or
    below the attained age.

    The band :mod:`~.Medical_JP_S` reads with ``max(b for b, _ in idx if b <= a)``, found
    by scanning the bands' edges, ``Data.los_band_start``; ``Data.los_band_count``, which
    the scan reads first, and ``Data.los_age_first`` check the table first, and an age
    below its lowest edge is refused, naming the point and the age.  -1 outside cover,
    where the policy has no age, and no reader asks.
    """
    if not is_active(t):
        return -1
    a = age(t)
    if a < data.los_age_first():                                     # noqa: F821
        raise ValueError(f"point_id {point_id()}: los_table.csv has no band at attained "
                         f"age {a}")
    found = -1
    for i in range(data.los_band_count()):                           # noqa: F821
        edge = data.los_band_start()[i]                              # noqa: F821
        if edge <= a and (found < 0 or edge > data.los_band_start()[found]):  # noqa: F821
            found = i
    return found


def los_band(t):
    """The broad 平均在院日数 band containing ``age(t)``, keyed by its lower edge.

    Four bands, the granularity 退院患者平均在院日数 is published at, against the five-year
    bands of 受療率; the band mapping is itself **[std]** [REG-R26][REG-R27].  The highest
    edge of ``los_table.csv`` at or below the attained age, as :mod:`~.Medical_JP_S` reads
    it: the edge ``Data.los_band_start`` holds at :func:`los_band_index`, which refuses an
    age below the table.  0 outside cover, where the policy has no age, and no reader asks.
    """
    if not is_active(t):
        return 0
    return int(data.los_band_start()[los_band_index(t)])             # noqa: F821


def min_days_floor():
    """F: the five-day minimum floor in days, 5 when elected and 0 otherwise.

    It is a floor on the **amount** — 「入院給付金日額×5」 [S4][S6][S7] — so it enters
    :func:`d_ben` and never :func:`d_pay`, and therefore never the 通算 ledger.
    """
    return 5.0 if min_days_5() else 0.0


def d_raw(t):
    """Sum_j pi_j g_j: the **uncapped** mean stay in days at ``age(t)``.

    20.2 days on the anchor cell's 35-64 row, 35.5 on the 65+ row — the sourced 平均在院日数
    that the probabilities are calibrated to [REG-R27].  0 outside cover.  The stay
    lengths and their probabilities are ``Data.los_stay_days`` and ``Data.los_prob`` at
    the band's position, :func:`los_band_index`, read to the band's own count of stays,
    ``Data.los_stay_count``, so that no read meets the padding past them, in the file's
    order, as :mod:`~.Medical_JP_S`'s ``los_days`` and ``los_probs`` give them.
    :mod:`~.Medical_JP_S` sums the terms with Python's ``sum``, which compensates from
    Python 3.12, Neumaier's improvement of Kahan's summation; here the loop is written
    out, the error of each addition carried and added back at the end where it is a
    finite number other than zero, ``abs(c) <= 1.7976931348623157e308``, the largest
    double, so the sum is ``sum``'s, bit for bit, and compiled it is C on doubles, added
    in the order written.  Each stay length, an int, is passed through ``float``, the
    conversion :mod:`~.Medical_JP_S`'s product of a float and an int makes, exactly:
    left an int, a memory view's integer read in the loop makes Cython keep the sum's
    locals Python objects.
    """
    if not is_active(t):
        return 0.0
    b = los_band_index(t)
    total = 0.0
    c = 0.0
    for j in range(data.los_stay_count()[b]):                        # noqa: F821
        x = float(data.los_prob()[b, j]) * float(data.los_stay_days()[b, j])  # noqa: F821
        u = total + x
        if abs(total) >= abs(x):
            c = c + ((total - u) + x)
        else:
            c = c + ((x - u) + total)
        total = u
    if c != 0.0 and abs(c) <= 1.7976931348623157e308:
        total = total + c
    return total


def d_pay_capped(t):
    """Sum_j pi_j min(g_j, L1): expected paid days per hospitalization after ``L1``.

    The per-hospitalization limit is applied **inside** the stay expectation, spell by
    spell, before anything else: 15.20 days on the anchor cell against an uncapped
    20.20.  Capping the *mean* instead would give ``min(20.20, 60) = 20.20`` and remove
    the limit silently.  0 outside cover.  The stay lengths and their probabilities are
    ``Data.los_stay_days`` and ``Data.los_prob`` at the band's position,
    :func:`los_band_index`, read to the band's own count of stays,
    ``Data.los_stay_count``, so that no read meets the padding past them, in the file's
    order, as :mod:`~.Medical_JP_S`'s ``los_days`` and ``los_probs`` give them.
    :mod:`~.Medical_JP_S` sums the terms with Python's ``sum``, which compensates from
    Python 3.12, Neumaier's improvement of Kahan's summation; here the loop is written
    out, the error of each addition carried and added back at the end where it is a
    finite number other than zero, ``abs(c) <= 1.7976931348623157e308``, the largest
    double, so the sum is ``sum``'s, bit for bit, and compiled it is C on doubles, added
    in the order written.  Each stay length, an int, is passed through ``float``, the
    conversion :mod:`~.Medical_JP_S`'s product of a float and an int makes, exactly:
    left an int, a memory view's integer read in the loop makes Cython keep the sum's
    locals Python objects.
    """
    if not is_active(t):
        return 0.0
    b = los_band_index(t)
    total = 0.0
    c = 0.0
    for j in range(data.los_stay_count()[b]):                        # noqa: F821
        x = (float(data.los_prob()[b, j])                            # noqa: F821
             * float(min(data.los_stay_days()[b, j], limit_per_hosp())))  # noqa: F821
        u = total + x
        if abs(total) >= abs(x):
            c = c + ((total - u) + x)
        else:
            c = c + ((x - u) + total)
        total = u
    if c != 0.0 and abs(c) <= 1.7976931348623157e308:
        total = total + c
    return total


def d_ben_capped(t):
    """Sum_j pi_j max(F, min(g_j, L1)): expected **benefit** days after ``L1``.

    The five-day floor enters here and nowhere else.  With ``F = 5`` the anchor's 35-64
    row gives 16.10 benefit days against 15.20 paid days.  0 outside cover.  The stay
    lengths and their probabilities are ``Data.los_stay_days`` and ``Data.los_prob`` at
    the band's position, :func:`los_band_index`, read to the band's own count of stays,
    ``Data.los_stay_count``, so that no read meets the padding past them, in the file's
    order, as :mod:`~.Medical_JP_S`'s ``los_days`` and ``los_probs`` give them.
    :mod:`~.Medical_JP_S` sums the terms with Python's ``sum``, which compensates from
    Python 3.12, Neumaier's improvement of Kahan's summation; here the loop is written
    out, the error of each addition carried and added back at the end where it is a
    finite number other than zero, ``abs(c) <= 1.7976931348623157e308``, the largest
    double, so the sum is ``sum``'s, bit for bit, and compiled it is C on doubles, added
    in the order written.  Each stay length, an int, is passed through ``float``, the
    conversion :mod:`~.Medical_JP_S`'s product of a float and an int makes, exactly:
    left an int, a memory view's integer read in the loop makes Cython keep the sum's
    locals Python objects.  A plain sum of the same terms rounds otherwise: on the 15-34
    band under the floor it gives 10.479999999999999, where ``sum`` gives 10.48.
    """
    if not is_active(t):
        return 0.0
    b = los_band_index(t)
    f = min_days_floor()
    total = 0.0
    c = 0.0
    for j in range(data.los_stay_count()[b]):                        # noqa: F821
        g = min(data.los_stay_days()[b, j], limit_per_hosp())        # noqa: F821
        x = float(data.los_prob()[b, j]) * float(max(f, g))          # noqa: F821
        u = total + x
        if abs(total) >= abs(x):
            c = c + ((total - u) + x)
        else:
            c = c + ((x - u) + total)
        total = u
    if c != 0.0 and abs(c) <= 1.7976931348623157e308:
        total = total + c
    return total


def d_ben_raw(t):
    """Sum_j pi_j max(F, g_j): expected benefit days with **no** ``L1`` at all.

    Used only by the 三大疾病無制限 特則, for which the per-hospitalization limit is removed
    [S1][S2].  0 outside cover.  The stay lengths and their probabilities are
    ``Data.los_stay_days`` and ``Data.los_prob`` at the band's position,
    :func:`los_band_index`, read to the band's own count of stays,
    ``Data.los_stay_count``, so that no read meets the padding past them, in the file's
    order, as :mod:`~.Medical_JP_S`'s ``los_days`` and ``los_probs`` give them.
    :mod:`~.Medical_JP_S` sums the terms with Python's ``sum``, which compensates from
    Python 3.12, Neumaier's improvement of Kahan's summation; here the loop is written
    out, the error of each addition carried and added back at the end where it is a
    finite number other than zero, ``abs(c) <= 1.7976931348623157e308``, the largest
    double, so the sum is ``sum``'s, bit for bit, and compiled it is C on doubles, added
    in the order written.  Each stay length, an int, is passed through ``float``, the
    conversion :mod:`~.Medical_JP_S`'s product of a float and an int makes, exactly:
    left an int, a memory view's integer read in the loop makes Cython keep the sum's
    locals Python objects.
    """
    if not is_active(t):
        return 0.0
    b = los_band_index(t)
    f = min_days_floor()
    total = 0.0
    c = 0.0
    for j in range(data.los_stay_count()[b]):                        # noqa: F821
        x = (float(data.los_prob()[b, j])                            # noqa: F821
             * float(max(f, data.los_stay_days()[b, j])))            # noqa: F821
        u = total + x
        if abs(total) >= abs(x):
            c = c + ((total - u) + x)
        else:
            c = c + ((x - u) + total)
        total = u
    if c != 0.0 and abs(c) <= 1.7976931348623157e308:
        total = total + c
    return total


def share_free():
    """The share of hospitalizations exempt from both day limits **[std]**; 0 in the base.

    Zero unless the 三大疾病無制限 特則 is elected, in which case ``share_3dis`` of
    hospitalizations — がん, 心疾患 and 脳血管疾患 — carry no ``L1`` and consume no 通算
    days [S1][S2].  A share of *spells*, not of days; :func:`proj_len` holds it to 0 to 1
    on a 特則 point.
    """
    return share_3dis if tokusoku_3dis() else 0.0                    # noqa: F821


def d_pay(t):
    """d_pay: the expected days per hospitalization that **consume the 通算 ledger**.

    :func:`d_pay_capped` on the anchor cell.  Under the 三大疾病無制限 特則 the exempt
    share is removed, because those days sit outside the 通算 count entirely.
    """
    return (1.0 - share_free()) * d_pay_capped(t)


def d_ben_free(t):
    """The expected benefit days per hospitalization outside the 通算 count; 0 in the base."""
    return share_free() * d_ben_raw(t)


def d_ben_ltd(t):
    """The expected benefit days per hospitalization inside the 通算 count.

    :func:`d_ben_capped` on the anchor cell, where nothing is exempt.
    """
    return (1.0 - share_free()) * d_ben_capped(t)


def d_ben(t):
    """d_ben: the expected **benefit** days per hospitalization, before the 通算 cap.

    ``d_ben_free(t) + d_ben_ltd(t)``, which collapses to :func:`d_ben_capped` whenever
    the 三大疾病無制限 特則 is not elected.  Always at least :func:`d_pay`, which
    :func:`check_day_limits` asserts.
    """
    return d_ben_free(t) + d_ben_ltd(t)


def room_dis(t):
    """The days left on the 疾病 limb's 通算 ledger at the start of month t:
    ``max(LA - A_dis, 0)``.

    Written value first, ``max(LA - A_dis(t), 0.0)``, so that a NaN ledger stays NaN,
    where :mod:`~.Medical_JP_S`'s ``max(0.0, ...)`` would read it as no room left; the
    value is a float, never ``-0.0`` from a ledger no larger than ``LA``, so the order
    changes no number.
    """
    return max(limit_agg() - agg_days_dis(t), 0.0)


def room_acc(t):
    """The days left on the 災害 limb's 通算 ledger at the start of month t:
    ``max(LA - A_acc, 0)``, written value first as :func:`room_dis` is."""
    return max(limit_agg() - agg_days_acc(t), 0.0)


def d_pay_dis(t):
    """d_pay_dis(t) = min(d_pay(t), room_dis(t)): ledger-capped paid days, 疾病 limb.

    The room is the bound, written second; it is not a literal, so a NaN room would be
    lost here, ``min(x, nan)`` being ``x``: ``Data`` and :func:`proj_len` hold every input
    the ledger is made of to a finite number in its range.
    """
    return min(d_pay(t), room_dis(t))


def d_pay_acc(t):
    """d_pay_acc(t) = min(d_pay(t), room_acc(t)): ledger-capped paid days, 災害 limb,
    the room written second as in :func:`d_pay_dis`."""
    return min(d_pay(t), room_acc(t))


def d_ben_dis(t):
    """The 疾病 limb's benefit days after the 通算 cap **[std proportional scaling]**.

    ``d_ben x d_pay_dis / d_pay`` on the anchor cell, exactly as the notes write it.  The
    exempt share of the 三大疾病無制限 特則 is added back unscaled, because those days do
    not depend on the ledger at all; where no day consumes the ledger, ``d_pay = 0`` as
    under ``share_3dis = 1``, the exempt days alone.
    """
    dp = d_pay(t)
    if dp <= 0.0:
        return d_ben_free(t)
    return d_ben_free(t) + d_ben_ltd(t) * d_pay_dis(t) / dp


def d_ben_acc(t):
    """The 災害 limb's benefit days after the 通算 cap **[std proportional scaling]**.

    The 災害 limb pays the **same** daily amount on the same length-of-stay distribution
    [S1][S4][S9][S10]; admission must begin within 180 days of the accident.
    """
    dp = d_pay(t)
    if dp <= 0.0:
        return d_ben_free(t)
    return d_ben_free(t) + d_ben_ltd(t) * d_pay_acc(t) / dp


def agg_days_dis_init():
    """A_dis at the valuation instant: the 疾病 limb's ledger, days per surviving policy.

    :mod:`~.Medical_JP_S`'s ``agg_days_dis`` entering the month a point is valued at: the
    expected days already spent against the limb's 通算 limit by a policy still in force,
    every spell begun before month 0 counted in full, as :mod:`~.Medical_JP_S`'s spell
    convention resolves a stay in the month it starts **[std]**, a stay in progress
    included; an extract adds that stay's remaining days.  History, read from the model
    point, never recomputed from today's incidence and stay tables.  From 0 to the point's
    ``limit_agg``, and 0 on a point not yet in force, which ``Data`` requires.
    """
    return float(data.agg_days_dis_init()[idx])                      # noqa: F821


def agg_days_acc_init():
    """A_acc at the valuation instant: the 災害 limb's ledger, days per surviving policy,
    measured as :func:`agg_days_dis_init` is."""
    return float(data.agg_days_acc_init()[idx])                      # noqa: F821


def agg_days_dis(t):
    """A_dis(t): the 疾病 limb's 通算 ledger in days at the start of month t, **per surviving
    policy**.

    ``A_dis(t+1) = A_dis(t) + i(t) s_dis d_pay_dis(t)``, unweighted by ``pols_if``, from
    :func:`agg_days_dis_init` at :func:`t_entry`, 0 on a point issued at or after the
    valuation date.  Weighting it by the in-force probability would measure the block's
    consumption rather than the policyholder's and defer the limit forever.  Once the room
    binds it approaches ``LA`` geometrically, and reaches it only in a month where
    ``i(t) s_dis`` is 1, the most :func:`proj_len` allows; it never passes it.  0 before
    :func:`t_entry`.
    """
    if t < t_entry():
        return 0.0
    if t == t_entry():
        return agg_days_dis_init()
    return (agg_days_dis(t - 1)
            + inc_rate_mth(t - 1) * s_dis * d_pay_dis(t - 1))        # noqa: F821


def agg_days_acc(t):
    """A_acc(t): the 災害 limb's 通算 ledger in days at the start of month t, **per surviving
    policy**.

    A separate ledger, because the 通算 limit is applied separately to the two limbs
    [S4][S1], from :func:`agg_days_acc_init` at :func:`t_entry`.  The 疾病/災害 split of
    incidence is **[std]** at 0.92 / 0.08 [REG-R26].  0 before :func:`t_entry`.
    """
    if t < t_entry():
        return 0.0
    if t == t_entry():
        return agg_days_acc_init()
    return (agg_days_acc(t - 1)
            + inc_rate_mth(t - 1) * s_acc * d_pay_acc(t - 1))        # noqa: F821


def term_rate(t):
    """term(t): the benefit-driven termination indicator, 0 or 1.

    Cover ceases when **both** the 疾病 and 災害 aggregate limits are exhausted [S9]; one
    limb at its limit ends nothing.  An expected-value ledger reaches ``LA`` only in a
    month whose incidence times its limb's share is exactly 1, the most :func:`proj_len`
    allows, and otherwise approaches it and never reaches it; so the indicator is reached
    from an opening state that holds both limbs at ``LA``, or where both reach it at that
    bound.  The month it is 1 is :mod:`~.Medical_JP_S`'s last month of cover, and the
    policies leave at its close: from such an opening state, month 0.  0 outside cover.
    """
    if not is_active(t):
        return 0.0
    la = limit_agg()
    return 1.0 if (agg_days_dis(t) >= la and agg_days_acc(t) >= la) else 0.0


# --- 先進医療 ---------------------------------------------------------------

def adv_freq_mth():
    """f_adv: the monthly 先進医療 frequency per life **[std]**, flat across ages.

    0.00040 per life-year.  No public exposure denominator was retrieved, so it carries
    no observed range.  Zero when the rider is not attached.
    """
    return (adv_freq / 12.0) if adv_rider() else 0.0                 # noqa: F821


def adv_paid_init():
    """V at the valuation instant: the 先進医療 reimbursements paid toward the lifetime
    cap, yen per surviving policy.

    :mod:`~.Medical_JP_S`'s ``adv_paid`` entering the month a point is valued at.  History,
    read from the model point, never recomputed from today's ``adv_freq`` and ``adv_sev``.
    0 without the rider and on a point not yet in force, which ``Data`` requires; no more
    than ``adv_cap``, which :func:`proj_len` requires.
    """
    return float(data.adv_paid_init()[idx])                          # noqa: F821


def adv_exhausted_init():
    """Whether the 先進医療特約 was exhausted before the valuation date: True once its
    reimbursements reached the cap.

    The rider terminates on reaching the ¥20,000,000 cap [S1][S5], and a value standing
    for that event is carried with a flag beside it (UKLIB-SEC-PLAN.md §6.2, *Record —
    M3*): read off :func:`adv_paid_init` alone, an exhausted rider would reopen under a
    cap raised at the valuation date, where :mod:`~.Medical_JP_S`'s ``max(0, cap - V)``
    reads room again.  ``bool`` of the column, which ``Data`` holds to 0 or 1, and to 0
    without the rider and on a point not yet in force.  An expected-value ledger reaches
    the cap only where a month's frequency is 1, ``adv_freq`` at the 12 a year
    :func:`proj_len` allows, its reimbursement then the whole room; below that it
    approaches the cap and never reaches it.  So :mod:`~.Medical_JP_S`'s state sets the
    flag at that frequency alone, and an extract may set it at any.
    """
    return bool(data.adv_exhausted_init()[idx])                      # noqa: F821


def adv_pay_pp(t):
    """pay(t) = min(S_adv, LV - V(t)): the 技術料 reimbursed per 療養, before the top-up.

    The 先進医療特約 reimburses the 技術料 in full, up to a lifetime aggregate of
    ¥20,000,000 [S1][S3][S5][S6][S7][S9], and the rider terminates on reaching it
    [S1][S5].  ``adv_sev`` = ¥150,000 is **[std]** [R9].  The room ``max(LV - V(t), 0)``
    is written value first, the severity first in the ``min`` and the room, its bound,
    second: a NaN cap would be lost there, ``min(x, nan)`` being ``x``, so :func:`proj_len`
    refuses one that is not a finite number.  Nothing once the rider was exhausted before
    the valuation date (:func:`adv_exhausted_init`), whatever today's cap; 0 outside cover.
    """
    if not is_active(t) or adv_exhausted_init():
        return 0.0
    return min(adv_sev, max(adv_cap - adv_paid(t), 0.0))             # noqa: F821


def adv_claim_pp(t):
    """adv_claim(t): the 先進医療 claim per in-force policy in month t.

    ``f_adv x [pay(t) + min(0.10 pay(t), 500,000)]``.  The 10% / ¥500,000 cash top-up is
    the middle of three market shapes and is **[std]** composite [S1]; its cap is the
    bound, written second, which :func:`proj_len` holds to a finite number.
    """
    pay = adv_pay_pp(t)
    return adv_freq_mth() * (
        pay + min(adv_topup_rate * pay, adv_topup_cap))              # noqa: F821


def adv_paid(t):
    """V(t): the 先進医療 ledger in JPY at the start of month t, **per surviving policy**,
    against ``LV``.

    ``V(t+1) = V(t) + f_adv pay(t)``, from :func:`adv_paid_init` at :func:`t_entry`, 0 on a
    point issued at or after the valuation date.  Only the reimbursed 技術料 counts against
    the lifetime cap; the cash top-up does not.  0 before :func:`t_entry`.
    """
    if t < t_entry():
        return 0.0
    if t == t_entry():
        return adv_paid_init()
    return adv_paid(t - 1) + adv_freq_mth() * adv_pay_pp(t - 1)


# --- 入院一時金特約 ---------------------------------------------------------

def lump_count_init():
    """The 入院一時金 payments made toward the 通算 count at the valuation instant, per
    surviving policy.

    :mod:`~.Medical_JP_S`'s ``lump_count`` entering the month a point is valued at.
    History, read from the model point.  0 without the rider and on a point not yet in
    force, which ``Data`` requires; no more than ``lump_max_count``, which :func:`proj_len`
    requires.
    """
    return float(data.lump_count_init()[idx])                        # noqa: F821


def lump_exhausted_init():
    """Whether the 入院一時金特約's 通算 count was used up before the valuation date.

    A value standing for an event, carried with a flag beside it as
    :func:`adv_exhausted_init` is: read off :func:`lump_count_init` alone, a count used up
    would reopen under a count limit raised at the valuation date.  ``bool`` of the
    column, which ``Data`` holds to 0 or 1, and to 0 without the rider and on a point not
    yet in force.  The count reaches its limit exactly once the room is less than a
    month's incidence, so :mod:`~.Medical_JP_S` reaches the state.
    """
    return bool(data.lump_exhausted_init()[idx])                     # noqa: F821


def lump_claims_pp(t):
    """The number of 入院一時金 payments per in-force policy in month t.

    One payment per hospitalization, cause-blind, subject to a 通算 count limit of 50 [S1]
    **[std]**: ``min(i(t), max(M - count(t), 0))``, the room written value first and second
    in the ``min``, where a NaN limit would be lost, so :func:`proj_len` refuses one that is
    not a finite number.  Zero unless the rider is attached, once its count was used up
    before the valuation date (:func:`lump_exhausted_init`), and outside cover.
    """
    if not lump_rider() or not is_active(t) or lump_exhausted_init():
        return 0.0
    return min(inc_rate_mth(t), max(lump_max_count - lump_count(t), 0.0))  # noqa: F821


def lump_count(t):
    """The 入院一時金 通算 count ledger at the start of month t, **per surviving policy**,
    against 50 payments.

    From :func:`lump_count_init` at :func:`t_entry`, 0 on a point issued at or after the
    valuation date; carried on the same basis as the day ledgers and for the same reason.
    0 before :func:`t_entry`.
    """
    if t < t_entry():
        return 0.0
    if t == t_entry():
        return lump_count_init()
    return lump_count(t - 1) + lump_claims_pp(t - 1)


# --- 保険料払込免除 ---------------------------------------------------------

def waiver_inc_mth(t):
    """The monthly 保険料払込免除 incidence **[std]**; **zero in the base run**.

    The base contractual waiver is disability-triggered and its incidence is zero in
    **every** run, since 第三分野標準生命表2018 **excludes 高度障害** [R5][REG-R20].  Where
    the 特定三疾病保険料払込免除特則 is elected the module switches on at the notes'
    placeholder, ``waiver_inc_mult x mort_rate(t)`` a year, a twelfth of it a month.  Zero
    from the end of the premium-paying period on, ``duration_mth(t) >=
    prem_end_month()`` on the policy clock, when there is nothing left to waive, and
    outside cover.
    """
    if not waiver_3dis() or not is_active(t) or duration_mth(t) >= prem_end_month():
        return 0.0
    return waiver_inc_mult * mort_rate(t) / 12.0                     # noqa: F821


def waived_init():
    """u at the valuation instant: the share of the policies in force on 保険料払込免除.

    :func:`waived`'s value entering month 0, read from the model point, from 0 to 1.  It
    needs no 特則: the base contract's disability waiver can put a policy on waiver, though
    :mod:`~.Medical_JP_S` gives that waiver no incidence.  0 on a point not yet in force,
    which ``Data`` requires.
    """
    return float(data.waived_init()[idx])                            # noqa: F821


def waived(t):
    """The probability the policy is on 保険料払込免除 at the start of month t.

    An **absorbing** state, ``u(t+1) = u(t) + (1 - u(t)) inc(t)``, from
    :func:`waived_init` at :func:`t_entry`, 0 on a point issued at or after the valuation
    date: the 特則 waives premiums for life once triggered [S1].  Mortality and lapse are
    assumed independent of the waiver state **[std]**.  0 before :func:`t_entry`.
    """
    if t < t_entry():
        return 0.0
    if t == t_entry():
        return waived_init()
    u = waived(t - 1)
    return u + (1.0 - u) * waiver_inc_mth(t - 1)


# --- In force ---------------------------------------------------------------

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
    exactly :mod:`~.Medical_JP_S`'s ``pols_if``.  0 before issue and from ``proj_len()``.
    """
    return pols_if_at(t, BEF_DECR)                                   # noqa: F821


def pols_if_at(t, timing):
    """The number of policies in force at a point inside month t.

    ``BEF_NB``
        The count carried in from month t - 1, before month t's new business: the
        survivors of month t - 1's deaths, lapses and benefit-driven terminations, out of
        month t - 1's ``BEF_DECR`` count.  At :func:`t_entry`, the first month on the
        books, it is :func:`pols_if_init` (0 for a point issued at or after the valuation
        date), and the recursion reads no earlier month.  0 before ``t_entry()`` and from
        ``t = proj_len()``, as :mod:`~.Medical_JP_S`'s ``pols_if(proj_len())`` is: the
        survivors of the last covered month leave by :func:`pols_maturity`.

    ``BEF_DECR``
        ``BEF_NB`` plus :func:`pols_new_biz`: l(t), the count that weights month t,
        which :func:`pols_if` returns.

    ``BEF_LAPSE``
        after deaths, before lapses — mortality then lapse **[std order]**.

    ``AFT_DECR``
        l(t+1) on the books, the end-of-month count once the month's deaths, lapses and
        benefit-driven termination are taken, and zero in the last covered month, where
        the cover ends.

    These are int References, 0 to 3, named as :mod:`~.Medical_JP_S`'s strings (the Space
    docstring's *Codes*).  The last two are 0 outside cover, before any rate is read.
    ``BEF_NB`` forms month t - 1's ``BEF_DECR`` count itself, as ``BEF_NB`` plus
    :func:`pols_new_biz` at t - 1, and takes it through the three decrements in one
    product, in :mod:`~.Medical_JP_S`'s order, rather than calling for them: the same
    products in the same order, so the same numbers, and the chain of calls from month t
    back to :func:`t_entry` is one cell a month, where :mod:`~.Medical_JP_S`'s ``pols_if``
    chain runs three: a compiled model runs that chain on the C stack.  Any other timing
    raises.
    """
    if timing == BEF_NB:                                             # noqa: F821
        if t < t_entry() or duration_mth(t) >= end_mth():
            return 0.0
        if t == t_entry():
            return pols_if_init()
        return ((pols_if_at(t - 1, BEF_NB) + pols_new_biz(t - 1))  # noqa: F821
                * (1.0 - mort_rate_mth(t - 1)) * (1.0 - lapse_rate_mth(t - 1))
                * (1.0 - term_rate(t - 1)))
    if timing == BEF_DECR:                                           # noqa: F821
        return pols_if_at(t, BEF_NB) + pols_new_biz(t)               # noqa: F821
    if timing == BEF_LAPSE:                                          # noqa: F821
        if not is_active(t):
            return 0.0
        return pols_if(t) * (1.0 - mort_rate_mth(t))
    if timing == AFT_DECR:                                           # noqa: F821
        if not is_active(t) or duration_mth(t) >= end_mth() - 1:
            return 0.0
        return (pols_if_at(t, BEF_LAPSE) * (1.0 - lapse_rate_mth(t))  # noqa: F821
                * (1.0 - term_rate(t)))
    raise ValueError("invalid timing")


def pols_death(t):
    """Expected deaths at the end of month t.

    A pure liability release: the main contract pays **nothing** on death [S1][S4][S6]
    [S9][S10].  Zero outside cover, before any rate is read.
    """
    if not is_active(t):
        return 0.0
    return pols_if(t) * mort_rate_mth(t)


def pols_lapse(t):
    """Expected lapses at the end of month t, taken from the survivors of mortality.

    Pays nothing but on the 65歳払済 point after its premium-paying period (:func:`cv_pp`).
    Zero outside cover, before any rate is read.
    """
    if not is_active(t):
        return 0.0
    return pols_if_at(t, BEF_LAPSE) * lapse_rate_mth(t)


def pols_term(t):
    """Expected benefit-driven terminations at the end of month t.

    Cover ceases when **both** 通算 limbs are exhausted [S9]; see :func:`term_rate`.  Zero
    outside cover.
    """
    if not is_active(t):
        return 0.0
    return (pols_if_at(t, BEF_LAPSE) * (1.0 - lapse_rate_mth(t))
            * term_rate(t))


def pols_maturity(t):
    """Policies whose cover ends at the scheduled end of the contract.

    The survivors of the last covered month, ``duration_mth(t) = end_mth() - 1`` on the
    policy clock, whose cover runs out there: the 定期 flag's final renewal, with no
    maturity value [S7][S10].  On the 終身 chassis the terminal age's rate of 1 has taken
    every policy before that month, so this is zero there too.  Zero in every other month
    and outside cover.
    """
    if not is_active(t) or duration_mth(t) != end_mth() - 1:
        return 0.0
    return (pols_if_at(t, BEF_LAPSE) * (1.0 - lapse_rate_mth(t))
            * (1.0 - term_rate(t)))


def pols_payer(t):
    """The policies actually paying premium in month t.

    ``l(t) (1 - waived(t))``.  Equal to :func:`pols_if` wherever the waived share is 0.
    Zero outside cover.
    """
    if not is_active(t):
        return 0.0
    return pols_if(t) * (1.0 - waived(t))


# --- Cash flows -------------------------------------------------------------

def premiums(t):
    """Premium income at the **start** of month t, an inflow.

    ``P l(t) (1 - waived(t))``, and zero from the end of the premium-paying period on,
    ``duration_mth(t) >= prem_end_month()`` on the policy clock, and outside cover.  Level
    and 無配当 with no repricing right on the 終身 chassis [S3][S6][S8]; on the 定期 flag
    the ten-year renewal reprices and the base run holds the issue rate flat **[std]**.
    """
    if not is_active(t) or duration_mth(t) >= prem_end_month():
        return 0.0
    return premium_mth_pp() * pols_payer(t)


def cv_pp(t):
    """The 解約返戻金 per policy at the **start** of month t; **zero under 終身払**
    [S1][S6][S9].

    Under the 65歳払済 variant a value of **10 x 入院給付金日額** appears once the
    premium-paying period completes, ``duration_mth(t) >= prem_end_month()`` on the policy
    clock [S1][S6]: model point 4, the single route by which this chassis acquires one.
    ``claims(t, LAPSE)`` pays month ``t``'s end-of-month lapses at it.  Zero outside
    cover.
    """
    if not is_active(t):
        return 0.0
    if is_short_pay() and duration_mth(t) >= prem_end_month():
        return cv_mult_short_pay * daily_amount()                    # noqa: F821
    return 0.0


def surg_ih_eff(t):
    """The in-hospital surgeries per hospitalization actually payable **[std]**.

    ``s_ih`` when ``surg_after_limit`` is true — the composite's position [S4].  With the
    switch reversed [S10], and surgeries assumed uniform over stay-days **[std]**, the
    truncated day fraction ``1 - d_pay_capped / d_raw`` of in-hospital surgeries falls
    outside cover.  ``s_ih = 0.35`` and ``s_op = 0.15`` are **[std]** [R7][REG-R33].  Zero
    outside cover.
    """
    if not is_active(t):
        return 0.0
    if surg_after_limit():
        return surg_ih_per_hosp                                      # noqa: F821
    raw = d_raw(t)
    if raw <= 0.0:
        return 0.0
    return surg_ih_per_hosp * d_pay_capped(t) / raw                  # noqa: F821


def claims(t, kind):
    """Benefit outgo at the **end** of month t, by kind, and the five kinds' total.

    ``HOSP``
        入院給付金: ``l(t) D i(t) [s_dis d_ben_dis(t) + s_acc d_ben_acc(t)]``.  A
        hospitalization *starting* in month t is resolved in full in month t **[std]**.

    ``SURGERY``
        手術給付金: ``l(t) i(t) D [surg_ih_eff(t) m_ih + s_op m_op]``, unlimited in count
        [S1][S3].

    ``ADVANCED``
        先進医療給付金: ``l(t) adv_claim(t)``, reimbursement plus the [std] cash top-up.

    ``LUMP``
        入院一時金: ¥100,000 per hospitalization while the 通算 count lasts.

    ``LAPSE``
        the surrender value paid on lapse — **identically zero** under 終身払.

    ``ALL``
        the five kinds' total, :mod:`~.Medical_JP_S`'s ``claims(t)``, whose ``kind=None``
        sums the five with Python's ``sum``, which compiles to no C.  ``sum`` of floats is
        compensated since Python 3.12: it carries the rounding error of each addition,
        Neumaier's way, and adds it back once at the end, where it is finite and not 0.
        Up to four kinds are non-zero together, the hospital, surgery, 先進医療 and
        入院一時金 claims, and there a total written left to right differs from ``sum``'s
        in the last bit, so the total is the loop ``sum`` runs, written out as
        :func:`d_raw` writes it, over the kinds in ``sum``'s order, from ``HOSP`` to
        ``LAPSE``: ``0.0 +`` the first kind is ``sum``'s start, the int 0, which turns a
        negative zero to ``0.0``, and the final test, ``abs(c) <=
        1.7976931348623157e308``, the largest double, is ``sum``'s test that the carried
        error is finite, false for an infinity or a NaN.  So the total is
        :mod:`~.Medical_JP_S`'s float in every month, and each step is one IEEE operation
        in both engines, since nothing in the build lets the compiler reassociate or fuse a
        multiply and an add (``-ffp-contract=off``).

    :mod:`~.Medical_JP_S`'s cell, every kind 0 outside cover.  These are int References,
    0 to 5, named as :mod:`~.Medical_JP_S`'s strings (the Space docstring's *Codes*), and
    any other raises, ``invalid kind``, before cover is asked about, as
    :mod:`~.Medical_JP_S` refuses a kind it does not know.
    """
    if kind == ALL:                                                  # noqa: F821
        total = 0.0
        c = 0.0
        for k in range(HOSP, LAPSE + 1):                             # noqa: F821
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
    if not (kind == HOSP or kind == SURGERY or kind == ADVANCED      # noqa: F821
            or kind == LUMP or kind == LAPSE):                       # noqa: F821
        raise ValueError("invalid kind")
    if not is_active(t):
        return 0.0
    if kind == HOSP:                                                 # noqa: F821
        return (pols_if(t) * daily_amount() * inc_rate_mth(t)
                * (s_dis * d_ben_dis(t) + s_acc * d_ben_acc(t)))     # noqa: F821
    if kind == SURGERY:                                              # noqa: F821
        return (pols_if(t) * inc_rate_mth(t) * daily_amount()
                * (surg_ih_eff(t) * surg_mult_ih()
                   + surg_op_per_hosp * surg_mult_op()))             # noqa: F821
    if kind == ADVANCED:                                             # noqa: F821
        return pols_if(t) * adv_claim_pp(t)
    if kind == LUMP:                                                 # noqa: F821
        return pols_if(t) * lump_amount * lump_claims_pp(t)          # noqa: F821
    return pols_lapse(t) * cv_pp(t)


def expense_maint_pp(t):
    """e(t): the maintenance expense per policy in month t **[std]**.

    ¥250 a month inflating at 1.0% p.a., ``(1 + inflation_rate) ** (t // 12)``, on the
    **valuation** clock: ``t`` counts months from the valuation date, so the charge is in
    valuation-date yen, whatever the policy's age, and every point of a block inflates
    alike, stepping on each anniversary of the valuation date.  :mod:`~.Medical_JP_S`'s
    expression, on its clock from issue; on a point issued at ``t = 0`` the two are the
    same.

    The exponent is a whole number of years, so the power is real whatever the base.  It
    passes the largest float within the longest frame only where ``inflation_rate`` is
    above about 670 a year in size; Python's float power raises ``OverflowError`` past the
    largest float, where C's ``pow`` gives an infinity, so where the power is infinite from
    a finite base the cell calls Python's own, which raises the platform's message in the
    compiled model as in modelx (USLIB-SEC-PLAN.md, *Record -- M22*); modelx never reaches
    the call, its own power raising first.
    """
    base = 1.0 + inflation_rate                                      # noqa: F821
    n = t // 12
    factor = base ** n
    if factor - factor != 0.0 and base - base == 0.0:
        raise float.__pow__(base, n)
    return expense_maint * factor                                    # noqa: F821


def claim_expenses(t):
    """ec i(t) l(t): the claim handling expense on the month's hospitalizations **[std]**.

    ¥3,000 per hospitalization event, uninflated, deducted on its own line in
    :func:`net_cf`.  Zero outside cover.
    """
    if not is_active(t):
        return 0.0
    return expense_claim * inc_rate_mth(t) * pols_if(t)              # noqa: F821


def expenses(t):
    """Acquisition and maintenance expense outgo in month t **[std]**.

    ¥20,000 per policy issued, ``expense_acq * pols_new_biz(t)``: in the issue month, never
    for a point already in force at the valuation date, and not inflated, as in
    ``basiclife.BasicTerm_SE``; :mod:`~.Medical_JP_S` charges it on the count at ``t = 0``,
    which on a point issued then is the count issued.  Then the inflating maintenance
    expense per policy at the start of every month.  The claim handling expense is
    :func:`claim_expenses`.  Zero outside cover.
    """
    if not is_active(t):
        return 0.0
    return (expense_acq * pols_new_biz(t)                            # noqa: F821
            + expense_maint_pp(t) * pols_if(t))


def commissions(t):
    """Commission outgo in month t **[std]**.

    1.5 x the annualized premium per policy issued, ``comm_init_rate * 12 P *
    pols_new_biz(t)``, in the issue month alone, never clawed back, so a point in force
    needs no record of what it paid; then 3.0% of premium income from policy year 2,
    ``duration_mth(t) >= 12`` on the policy clock.  Zero outside cover.
    """
    if not is_active(t):
        return 0.0
    init = (comm_init_rate * 12.0 * premium_mth_pp()                 # noqa: F821
            * pols_new_biz(t))
    renew = comm_renewal_rate * premiums(t) if duration_mth(t) >= 12 else 0.0  # noqa: F821
    return init + renew


def net_cf(t):
    """net_cf(t): the net cash flow of month t, **income positive**.

    Premiums less every benefit limb, less :func:`expenses`, less :func:`claim_expenses`,
    less commission.  The shape to expect on new business is a deep issue-month strain —
    ¥57,800 of acquisition expense and initial commission against one month's premium —
    and then thin positive margins that thin further with age; a point in force bears no
    strain.
    """
    return (premiums(t)
            - claims(t, HOSP) - claims(t, SURGERY)                   # noqa: F821
            - claims(t, ADVANCED) - claims(t, LUMP) - claims(t, LAPSE)  # noqa: F821
            - expenses(t) - claim_expenses(t) - commissions(t))


# --- Checks -----------------------------------------------------------------

def check_pols_roll_fwd_resid(t):
    """The in-force roll-forward residual in month t; zero everywhere.

    ``l(t) - l'(t+1) - deaths - lapses - terminations - maturities``, where ``l'(t+1)`` is
    the count carried into month t + 1 before its new business, ``pols_if_at(t + 1,
    BEF_NB)``, which is no part of month t's movement: a point issued in month t + 1
    would otherwise appear to gain lives in month t from nowhere.  On a point issued at the
    valuation date it is :mod:`~.Medical_JP_S`'s residual.
    """
    return (pols_if(t) - pols_if_at(t + 1, BEF_NB)                     # noqa: F821
            - pols_death(t) - pols_lapse(t) - pols_term(t) - pols_maturity(t))


def check_pols_roll_fwd():
    """True when the in-force roll-forward closes in every month of the frame.

    No argument, one bool over all t.  The tolerance is ``roll_fwd_tol`` times
    ``max(policy_count(), 1)``, since the residual accumulates rounding on that many
    policies; at one policy or fewer it is :mod:`~.Medical_JP_S`'s.
    """
    tol = roll_fwd_tol * max(policy_count(), 1.0)                    # noqa: F821
    return all(abs(check_pols_roll_fwd_resid(t)) <= tol for t in range(proj_len()))


def check_agg_days_resid(t):
    """The 通算 day-ledger residual in month t; zero everywhere.

    Two terms per limb: the recursion restated — each ledger advances by exactly the
    month's ledger-consuming paid days, **unweighted by** ``pols_if`` — and
    ``max(A(t+1) - LA, 0)``, the overflow above the aggregate limit.
    :mod:`~.Medical_JP_S`'s residual, per surviving policy, each ``max`` written value
    first, so that a NaN reaches the residual and fails the check; 0 outside cover, where
    no ledger moves and no incidence is read.
    """
    if not is_active(t):
        return 0.0
    la = limit_agg()
    dis = (agg_days_dis(t + 1) - agg_days_dis(t)
           - inc_rate_mth(t) * s_dis * d_pay_dis(t))                 # noqa: F821
    acc = (agg_days_acc(t + 1) - agg_days_acc(t)
           - inc_rate_mth(t) * s_acc * d_pay_acc(t))                 # noqa: F821
    return (dis + acc
            + max(agg_days_dis(t + 1) - la, 0.0)
            + max(agg_days_acc(t + 1) - la, 0.0))


def check_agg_days():
    """True when both 通算 day ledgers roll forward and stay inside their limit.

    Per surviving policy, so ``roll_fwd_tol`` unscaled, as in :mod:`~.Medical_JP_S`.
    """
    return all(abs(check_agg_days_resid(t)) <= roll_fwd_tol          # noqa: F821
               for t in range(proj_len()))


def check_day_limits_resid(t):
    """The day-limit ordering residual in month t; zero everywhere.

    Three non-negative violations summed: ``max(d_pay_capped(t) - L1, 0)``,
    ``max(d_pay(t) - d_ben(t), 0)``, and ``max(d_pay_dis(t) - room_dis(t), 0)`` with the
    same on the 災害 limb.  :mod:`~.Medical_JP_S`'s residual, each ``max`` written value
    first, so that a NaN in the days reaches the residual and fails the check, where
    :mod:`~.Medical_JP_S`'s ``max(0.0, ...)`` reads it as no violation; 0 outside cover,
    where no stay is read.
    """
    if not is_active(t):
        return 0.0
    return (max(d_pay_capped(t) - limit_per_hosp(), 0.0)
            + max(d_pay(t) - d_ben(t), 0.0)
            + max(d_pay_dis(t) - room_dis(t), 0.0)
            + max(d_pay_acc(t) - room_acc(t), 0.0))


def check_day_limits():
    """True when the three day limits act in the notes' order in every month of the
    frame."""
    return all(abs(check_day_limits_resid(t)) <= roll_fwd_tol        # noqa: F821
               for t in range(proj_len()))


def check_adv_ledger_resid(t):
    """The 先進医療 ledger residual in month t; zero everywhere.

    ``V(t+1) - V(t) - f_adv pay(t)`` plus ``max(V(t+1) - LV, 0)``, the overflow above the
    lifetime cap.  :mod:`~.Medical_JP_S`'s residual, the ``max`` written value first.
    """
    return (adv_paid(t + 1) - adv_paid(t) - adv_freq_mth() * adv_pay_pp(t)
            + max(adv_paid(t + 1) - adv_cap, 0.0))                   # noqa: F821


def check_adv_ledger():
    """True when the 先進医療 ledger rolls forward and stays inside its cap, per surviving
    policy, to ``roll_fwd_tol`` times the cap, as in :mod:`~.Medical_JP_S`."""
    return all(abs(check_adv_ledger_resid(t)) <= roll_fwd_tol * adv_cap  # noqa: F821
               for t in range(proj_len()))


def check_lump_ledger_resid(t):
    """The 入院一時金 count-ledger residual in month t; zero everywhere.

    ``count(t+1) - count(t) - claims_pp(t)`` plus the overflow above the 通算 count
    limit.  :mod:`~.Medical_JP_S`'s residual, the ``max`` written value first.
    """
    return (lump_count(t + 1) - lump_count(t) - lump_claims_pp(t)
            + max(lump_count(t + 1) - lump_max_count, 0.0))          # noqa: F821


def check_lump_ledger():
    """True when the 入院一時金 count ledger rolls forward and stays inside its limit."""
    return all(abs(check_lump_ledger_resid(t)) <= roll_fwd_tol       # noqa: F821
               for t in range(proj_len()))


def check_waiver_roll_fwd_resid(t):
    """The 保険料払込免除 state residual in month t; zero everywhere.

    ``u(t+1) - u(t) - (1 - u(t)) inc(t)`` plus ``max(u(t+1) - 1, 0)``.
    :mod:`~.Medical_JP_S`'s residual, the ``max`` written value first.
    """
    u = waived(t)
    return (waived(t + 1) - u - (1.0 - u) * waiver_inc_mth(t)
            + max(waived(t + 1) - 1.0, 0.0))


def check_waiver_roll_fwd():
    """True when the premium waiver state rolls forward in every month of the frame."""
    return all(abs(check_waiver_roll_fwd_resid(t)) <= roll_fwd_tol   # noqa: F821
               for t in range(proj_len()))


def check_net_cf_resid(t):
    """The cash flow statement residual in month t; zero everywhere.

    :func:`net_cf`, which adds the benefit limbs one by one exactly as ``result_cf()``
    prints them, less ``premiums - claims - expenses - claim_expenses - commissions``
    with :func:`claims` summing over its own kinds, ``claims(t, ALL)``, which
    :mod:`~.Medical_JP_S` spells ``claims(t)``.  :mod:`~.Medical_JP_S`'s residual.
    """
    return net_cf(t) - (premiums(t) - claims(t, ALL) - expenses(t)      # noqa: F821
                        - claim_expenses(t) - commissions(t))


def check_net_cf():
    """True when the printed cash flow statement adds to ``net_cf`` in every month.

    Tested against ``cash_tol`` times ``max(policy_count(), 1)``: yen amounts on that many
    policies; at one policy or fewer it is :mod:`~.Medical_JP_S`'s tolerance.
    """
    tol = cash_tol * max(policy_count(), 1.0)                        # noqa: F821
    return all(abs(check_net_cf_resid(t)) <= tol for t in range(proj_len()))


# --- Result tables ----------------------------------------------------------

def result_cf():
    """Result table of cash flows, one row per month ``t = 0 .. proj_len() - 1``.

    Row 0 is the valuation month for every model point, so the frames of a block line up
    and sum row by row.  A point issued after the valuation date has zeros until its issue
    month.  The columns are :mod:`~.Medical_JP_S`'s: ``pols_if`` is the count that weights
    every cash flow on the same row, ``net_cf`` carries the notes' income-positive sign,
    ``expenses`` is acquisition + maintenance only with ``claim_expenses`` beside it, and
    ``claims_lapse`` is a column of zeros by product design on every 終身払 point.
    """
    ts = list(range(proj_len()))
    return pd.DataFrame(                                             # noqa: F821
        {
            "pols_if": [pols_if(t) for t in ts],
            "premiums": [premiums(t) for t in ts],
            "claims_hosp": [claims(t, HOSP) for t in ts],
            "claims_surgery": [claims(t, SURGERY) for t in ts],
            "claims_advanced": [claims(t, ADVANCED) for t in ts],
            "claims_lump": [claims(t, LUMP) for t in ts],
            "claims_lapse": [claims(t, LAPSE) for t in ts],
            "expenses": [expenses(t) for t in ts],
            "claim_expenses": [claim_expenses(t) for t in ts],
            "commissions": [commissions(t) for t in ts],
            "net_cf": [net_cf(t) for t in ts],
        },
        index=pd.Index(ts, name="t"),                                # noqa: F821
    )


def result_pols():
    """In-force movements and decrement rates, one row per month.

    The same rows as :func:`result_cf`.  :mod:`~.Medical_JP_S`'s columns, with
    ``pols_new_biz``, the part of ``pols_if`` issued in month t, second, as
    ``basiclife.BasicTerm_SE``'s ``result_pols`` sets it.  The rates are 0 outside cover,
    where the model evaluates no rate.
    """
    ts = list(range(proj_len()))
    return pd.DataFrame(                                             # noqa: F821
        {
            "pols_if": [pols_if(t) for t in ts],
            "pols_new_biz": [pols_new_biz(t) for t in ts],
            "pols_death": [pols_death(t) for t in ts],
            "pols_lapse": [pols_lapse(t) for t in ts],
            "pols_term": [pols_term(t) for t in ts],
            "pols_maturity": [pols_maturity(t) for t in ts],
            "pols_payer": [pols_payer(t) for t in ts],
            "mort_rate": [mort_rate(t) if is_active(t) else 0.0 for t in ts],
            "lapse_rate": [lapse_rate(t) if is_active(t) else 0.0 for t in ts],
            "inc_rate": [inc_rate(t) if is_active(t) else 0.0 for t in ts],
            "waived": [waived(t) for t in ts],
        },
        index=pd.Index(ts, name="t"),                                # noqa: F821
    )


def result_days():
    """The benefit-day and rider ledgers, one row per month, per surviving policy.

    Same frame as :func:`result_cf`.  Each ledger is read at the **start** of month ``t``,
    so a point in force opens with its own: the days, reimbursements and payments it
    carries from before the valuation date, where a point issued at the valuation date
    opens on zeros.  The ledgers carry no ``pols_if`` weighting, so this table reads as one
    policyholder's consumption of the 通算 limits and not as the block's.  The days per
    hospitalization are 0 outside cover, where the model reads no stay.
    """
    ts = list(range(proj_len()))
    return pd.DataFrame(                                             # noqa: F821
        {
            "pols_if": [pols_if(t) for t in ts],
            "d_pay": [d_pay(t) if is_active(t) else 0.0 for t in ts],
            "d_ben": [d_ben(t) if is_active(t) else 0.0 for t in ts],
            "agg_days_dis": [agg_days_dis(t) for t in ts],
            "agg_days_acc": [agg_days_acc(t) for t in ts],
            "adv_paid": [adv_paid(t) for t in ts],
            "lump_count": [lump_count(t) for t in ts],
            "term_rate": [term_rate(t) for t in ts],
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

HOSP = 0

SURGERY = 1

ADVANCED = 2

LUMP = 3

LAPSE = 4

ALL = 5

issue_age_min = 20

issue_age_max = 80

omega_age_max = 118

limit_agg_short = 1000

limit_agg_long = 1095

mort_be_factor = 1.25

age_basis_offset = 0.0

s_dis = 0.92

s_acc = 0.08

limb_split_tol = 1e-12

surg_ih_per_hosp = 0.35

surg_op_per_hosp = 0.15

adv_freq = 0.0004

adv_sev = 150000.0

adv_topup_rate = 0.1

adv_topup_cap = 500000.0

adv_cap = 20000000.0

lump_amount = 100000.0

lump_max_count = 50.0

share_3dis = 0.3

sel_lapse_lambda = 0.0

sel_lapse_ref = 0.2

waiver_inc_mult = 0.25

cv_mult_short_pay = 10.0

prem_period_end_age = 65.0

teiki_expiry_age = 80.0

teiki_renewal_term = 10.0

expense_acq = 20000.0

expense_maint = 250.0

expense_claim = 3000.0

inflation_rate = 0.01

comm_init_rate = 1.5

comm_renewal_rate = 0.03

roll_fwd_tol = 1e-10

cash_tol = 1e-06

pd = ("Module", "pandas")
