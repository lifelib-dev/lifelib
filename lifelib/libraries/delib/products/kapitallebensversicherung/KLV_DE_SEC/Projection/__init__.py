# modelx: pseudo-python
# This file is part of a modelx model.
# It can be imported as a Python module, but functions defined herein
# are model formulas and may not be executable as standard Python.

"""The by-policy projection of the :mod:`~.KLV_DE_SEC` model; holds all formulas.

The Space is parameterized by ``idx``, the position of a model point in the table and in
every :mod:`~.KLV_DE_SEC.Data` vector, as ``basiclife.BasicTerm_SC`` is: ``Projection[9]``
is an ItemSpace projecting the table's tenth row, model point 10, fourteen years in force at
the valuation date, and :func:`point_id` is its label::

    >>> Projection[9].result_cf()          # one row per month from the valuation date
    >>> Projection[9].result_surplus()     # its reserves and surplus, by policy year
    >>> Projection[9].point_id()           # 10, the row's point_id

This is :mod:`~.KLV_DE_S` taught to run in force at a valuation date, as lifelib's
``basiclife.BasicTerm_SE`` extends ``basiclife.BasicTerm_S``, and then made to compile, as
``basiclife.BasicTerm_SC`` is made from ``basiclife.BasicTerm_S``. A formula of
:mod:`~.KLV_DE_S` is rewritten where it depends on where the projection starts, where it
must answer for a month outside cover, or where C cannot run what it holds; every other is
:mod:`~.KLV_DE_S`'s own. ``products/kapitallebensversicherung/model-sec.md`` lists the
rewritten cells with the reason for each, and :mod:`~.KLV_DE_S`'s docstrings argue the
product: the declared rate that is a total, the three reserves and the one the customer
gets, the paid-up conversion that can fail, the surrender value a suicide is paid, and the
three systems of *Überschussverwendung*.

.. rubric:: Input data

Inputs are **external files**: plain CSVs living in the model folder's parent directory,
``products/kapitallebensversicherung/``, read at run time rather than stored inside the
model. The model folder therefore holds nothing but formulas — no ``_data/``, no IOSpec, no
embedded values — so a diff of the model shows logic changes only, and an input can be
edited or swapped without rewriting the model. The consequence worth knowing: **the model is
not portable on its own.** Copying the ``KLV_DE_SEC`` folder without its parent's CSVs
produces a model that reads and then fails on first evaluation.

No cell here but :func:`model_point`, a reporting cell, reads a DataFrame, and the label
accessors read through it. Every other reads :mod:`~.KLV_DE_SEC.Data`'s vectors and arrays,
one element at a time: a model point's attribute at its position,
``data.issue_age()[idx]``, a table at the integers that key it. ``Data``'s docstring lists
the files, the vectors and what is checked.

.. rubric:: Naming

Cells names follow lifelib's ``basiclife.BasicTerm_S`` and :mod:`~.KLV_DE_S`. What running
in force adds is named as ``basiclife.BasicTerm_SE`` names it: ``policy_count``,
``pols_new_biz``, ``pols_if_at`` with its ``BEF_NB`` timing, and ``is_active``;
:func:`duration_mth_init`, :func:`t_entry` and :func:`end_mth` are this library's. An amount
carried into the valuation date ends ``_init``. The argument says which clock a cell is on:
``t`` is a month and ``k`` a policy year, and a cell that states for a year what another
states for a month ends ``_y``, as :mod:`~.KLV_DE_S`'s ``age_y`` does.

.. rubric:: The clocks

``t`` counts months from the **valuation date**, 0-based: ``t = 0`` is the valuation month
for every model point, however old the policy, period ``t`` runs from time ``t`` to time
``t + 1``, and the frame is ``t = 0 .. proj_len() - 1``. Row ``t`` is the same month for
every point, so the frames of a block line up and sum row by row.

``duration_mth(t)`` counts **policy months**, ``duration_mth_init() + t``, where
:func:`duration_mth_init` is the number of them begun before the valuation date, read from
the model point: 168 for a policy whose fourteenth anniversary is the valuation date, 1 for
one issued two weeks before it, 0 for one issued on it, and ``-k`` for one issued ``k``
months later. It is :mod:`~.KLV_DE_S`'s ``t``, and everything contractual reads it: the
policy year :func:`duration` and the attained age :func:`age`, and through them the § 161
window, the surrender rates and the *Stornoabzug* scale, the renewal commission; the month
that closes a policy year, :func:`is_anniv`; and the instalment cycle of the *Zahlweise*,
which starts at issue.

``k`` counts **policy years from issue**, 0-based, as in :mod:`~.KLV_DE_S`, and everything
the contract states once a year takes it: the first-order equivalence, the three reserves
and the § 169 value, the paid-up purchase, the surplus credited and its balances, the annual
*Beitrag*. ``duration(t)`` is the policy year of month t, :func:`k_start` the one under way
at the valuation date, and ``anniv_mth(k)`` the month that closes policy year k. The
interest, the credit, the § 169 value and the *Beitragsfreistellung* of an anniversary fall
at the end of the year it closes. So a policy that has begun a multiple of 12 months has
them behind it, and that anniversary's premium in month 0, whether the anniversary is the
valuation date or lies less than a month ahead; and one inside a policy year still has that
year's to come.

Two inputs read the valuation clock instead. Expense inflation, :func:`inflation_factor`, is
``(1 + expense_infl) ** (t // 12)``, so that the maintenance expense is in valuation-date
euros for every point alike. And the surplus declaration is the insurer's, made for a year
of the calendar and not for a policy's: :func:`decl_rate`, :func:`term_rate` and
:func:`ans_rate` are read at ``decl_year(k)``, the year, counted from the valuation date, in
which policy year k's credit falls. Two policies of different ages credited in one month are
credited one declaration. :mod:`~.KLV_DE_S` reads both from issue. On a point issued at
``t = 0`` the two are the same, and there every cell the two models share agrees in every
month and every policy year of the frame.

.. rubric:: Counts

``pols_if(t)`` is the count that weights row ``t``: ``pols_if_at(t, BEF_DECR)``, the count
carried in from ``t - 1`` (``BEF_NB``) plus the month's new business, :func:`pols_new_biz`,
before the month's decrements. A point in force at the valuation date opens with
:func:`pols_if_init`, its ``policy_count``; one issued at or after it opens with none, and
takes its ``policy_count`` as new business in its issue month. Nothing is counted outside
cover (:func:`is_active`): before issue, before the valuation date and after the *Ablauf*
every count, and so every cash flow, is zero.

.. rubric:: What a policy in force brings with it

A policy in force carries eight values into the valuation date, read from its model point.

Three were fixed by the contract, on the tariff of its day. :func:`prem_gross_pp` is the
guaranteed *Bruttobeitrag* and :func:`prem_freq_load` the *Ratenzahlungszuschlag* on it: a
new tariff prices new business and moves no premium already agreed. :func:`unisex_share_1st`
is the male weight in the first-order death rates, which every reserve is struck on. **The
reserves run on the contract's own basis**: that share, the premium, whose sum the
*Zillmersatz* is charged on, and the ``rechnungszins``, the ``rating_factor``, the
*Zillmerung* and the *Zillmersatz* the point carries itself, under the surrender floor of
its ``issue_year``. The first-order table is the one part no column carries: there is one,
*mort_table.csv*, for every policy, and a new one moves the reserves in force with it.

They are struck as though the sum, the premium and the terms of the point had stood since
issue. ``products/kapitallebensversicherung/model-sec.md`` says how a contract is stated
whose terms have changed.

Four are the surplus as the policy's opening anniversary left it, number :func:`k_start`, on
which the policy year under way in month 0 opens. Nothing at the valuation date can restate
it, the declarations behind it being history: the *Überschussguthaben* :func:`av_sur_pp`,
the *Bonussumme* :func:`bonus_si_pp`, the *Schlussüberschussanteil* :func:`term_bonus_pp`,
and that anniversary's credit itself, :func:`surplus_credit_pp`, which under
*Beitragsverrechnung* the bills of the policy year under way are net of. What that year
fixed when it began holds until it ends, and **today's declaration reaches a policy in force
at its next anniversary**, as § 153 VVG confers an entitlement to participate and not to a
level.

And :func:`bfz_si_pp` is the sum of a contract already paid up: today's
*Mindestversicherungsleistung* does not test it again.

.. rubric:: Codes

What :mod:`~.KLV_DE_S` spells as text, a timing, a kind, a sex or an *Überschussverwendung*,
is here an int Reference named as the text it replaces, so that every cell takes and returns
C numbers. A call site reads as it did, less the quotes: ``claims(t, DEATH)``.

===================  =====  ========================================================
Reference            Value  Meaning
===================  =====  ========================================================
BEF_NB               0      :func:`pols_if_at`: the count carried in from month t - 1
BEF_DECR             1      :func:`pols_if_at`: that count plus month t's new business
AFT_MORT             2      :func:`pols_if_at`: after the month's deaths
AFT_LAPSE            3      :func:`pols_if_at`: after deaths and surrenders
DEATH                0      :func:`claims`: the *Todesfallleistung*
MATURITY             1      :func:`claims`: the *Erlebensfallleistung*
LAPSE                2      :func:`claims`: the *Rückkaufswert*
ALL                  3      :func:`claims`: the three, ``KLV_DE_S``'s ``claims(t)``
BEF_PREM             0      :func:`res_pp_at`: before the policy year's premium
AFT_PREM             1      :func:`res_pp_at`: after it
BEF_INT              2      :func:`av_sur_pp_at`: the opening balance
AFT_INT              3      Both, after the policy year's interest
AFT_CREDIT           4      :func:`av_sur_pp_at`: after its surplus credit
M, F                 0, 1   :func:`mort_rate_1st`: the sex of the table row
ANSAMMLUNG           0      *Überschussverwendung*: the *verzinsliche Ansammlung*
BONUS                1      *Überschussverwendung*: the *Bonussystem*
BEITRAGSVERRECHNUNG  2      *Überschussverwendung*: the *Beitragsverrechnung*
===================  =====  ========================================================

.. rubric:: References that ship off

``term_surr_share``, the share of the *Schlussüberschussanteil* a surrender is paid, and
``bwr_rate``, the *Beteiligung an den Bewertungsreserven* at the *Ablauf*, ship at 0, as in
:mod:`~.KLV_DE_S`. ``beta_shock``, ``lapse_gap_a`` and ``ref_rate`` are the parameters of
the two dynamic lapse constructions :mod:`~.KLV_DE_S` describes, a premium-shock lapse and a
rate-gap lapse. **No cell of either model reads them**, so they move nothing at any value.
They are carried at :mod:`~.KLV_DE_S`'s values, and :func:`basis_ok` checks them with the
rest.

.. rubric:: Reporting cells

:func:`model_point`, the label accessors, which return the model point's text as the table
spells it, and the reports :func:`result_cf`, :func:`result_cf_annual` and
:func:`result_surplus` return Python values, for a reader and for the comparison with
:mod:`~.KLV_DE_S`. No cell but these calls them, so they stay Python when the model
compiles, and every other cell returns a C ``bint``, ``long long`` or ``double``.

.. rubric:: Symbols

==================  ==================================  ==============================
Notes symbol        Cells                               Meaning
==================  ==================================  ==============================
(none)              point_id()                          The model point's label
(none)              policy_count()                      Policies the point stands for
(none)              duration_mth_init()                 Policy months begun before the
                                                        valuation date
(none)              duration_mth(t)                     Policy months at time t
n                   policy_term()                       Versicherungsdauer, years
12 n                end_mth()                           Policy month cover ends at
(frame)             proj_len()                          Months from the valuation date
                                                        to the Ablauf
(none)              t_entry()                           First month on the books
(none)              is_active(t)                        Whether t is inside cover
(none)              basis_ok()                          Whether the References can be
                                                        run on
(none)              k_start()                           Policy year under way at t = 0
m                   prem_term()                         Beitragszahlungsdauer, years
k                   duration(t)                         Completed policy years
(none)              is_anniv(t), anniv_mth(k)           Whether month t closes a
                                                        policy year, and the month
                                                        that closes year k
(none)              decl_year(k)                        The declaration year k's
                                                        credit takes
x(t), x(k)          age(t), age_y(k)                    Attained age
y = k + 1           policy_year(t), policy_year_y(k)    Contractual policy year
SE                  sum_assured()                       Erlebensfallleistung
SD                  sum_death()                         Todesfallleistung
i1                  rechnungszins()                     First-order interest rate
v1^k                disc_factor_1st(k)                  First-order discount factor
kpx                 tpx_1st(k)                          First-order survival from
                                                        issue
(table)             mort_rate_1st(sex_code, x)          The table's rate, by sex
(blend)             unisex_share_1st(),                 Male weight of the tariff's
                    unisex_share_1st_init()             rates, and as fixed at issue
q1(x)               mort_rate_at_age(x)                 First-order tariff rate, the
                                                        blend, which prices and
                                                        reserves
(table)             mort_rate_base(t)                   The policy's own-sex rate
q(t), qm(t)         mort_rate(t), mort_rate_mth(t)      Best-estimate mortality,
                                                        annual and monthly
f                   rating_factor()                     Risikozuschlag, death leg
alpha, beta, gamma  alpha_rate(), beta_rate(),          Zillmersatz; premium loading;
                    gamma_rate()                        sum-insured loading
(second order)      acq_expense(), maint_expense(),     What the insurer expects to
                    expense_infl(), claim_expense(),    spend, from the tariff's row
                    comm_init_rate(),                   of the cost table
                    comm_renew_rate()
phi                 prem_freq_load(),                   Ratenzahlungszuschlag, and as
                    prem_freq_load_init()               agreed at issue
(none)              instalments(), prem_cycle()         Instalments a year, and the
                                                        months between them
(pricing)           pv_death_1st(), pv_maturity_1st(),  The equivalence's parts
                    pv_benefit_1st(),
                    ann_due_prem_1st(),
                    ann_due_term_1st()
B                   prem_gross_pp(),                    Annual Bruttobeitrag before
                    prem_gross_pp_init()                phi, and as struck at issue
BS                  beitragssumme()                     Beitragssumme, B m
A                   alpha_cost()                        Zillmered acquisition cost
P^n, P^Z            prem_net_level_pp(),                Net level premium, and the
                    prem_zill_pp()                      Zillmer premium
(prospective)       pv_benefit_fut(k),                  The reserve's parts
                    ann_due_prem_fut(k)
V^n, V^Z, V^min     res_net_pp(k), res_zill_pp(k),      The three constructions
                    res_min_pp(k)
V(k)                res_pp(k), res_pp_at(k, timing)     Deckungskapital, and inside
                                                        policy year k
G(k)                res_guar_pp(k),                     Section 169 value at the end
                    res_guar_close_pp(t)                of year k, and standing at
                                                        the end of month t
RK(t)               surr_value_pp(t)                    Rückkaufswert in month t
(unit paid-up)      pu_single_prem(k)                   Single premium for one unit
(none)              bfz_year()                          Policy year of the paid-up
                                                        election, 0 for never
(none)              bfz_si_pp(), bfz_si_pp_init()       Beitragsfreie
                                                        Versicherungssumme, and as
                                                        already bought
(none)              bfz_uplift_pp(k), is_paid_up(k),    The election's uplift, its
                    bfz_fails()                         success and its failure
d(k), z(k)          decl_rate(k),                       Laufende Verzinsung, and the
                    zins_ueberschuss_rate(k)            interest surplus in it
s(k), a(k)          term_rate(k), ans_rate(k)           Schlussüberschussanteilsatz;
                                                        Ansammlungszinssatz
(base)              surplus_base_pp(k)                  Deckungskapital at allocation
C(k)                surplus_credit_pp(k),               Surplus allocated for year k,
                    surplus_credit_pp_init()            and at the opening anniversary
S(k)                term_bonus_pp(k),                   Accrued
                    term_bonus_close_pp(t),             Schlussüberschussanteil
                    term_bonus_pp_init()
U(k)                av_sur_pp(k),                       Überschussguthaben per
                    av_sur_pp_at(k, timing),            policy, at the start of year
                    av_sur_close_pp(t),                 k, inside it, at the end of
                    av_sur_pp_init()                    month t and at t = 0
(aggregate)         av_sur(k), av_sur_at(k, timing),    The same on the policies in
                    pols_if_y(k)                        force when year k opens
Z(k)                bonus_si_pp(k),                     Bonus sum insured
                    bonus_si_close_pp(t),
                    bonus_si_init()
(offset)            prem_offset_pp(k)                   Beitragsverrechnung offset
B phi               prem_charged_pp(k),                 Annual Zahlbeitrag before the
                    prem_paid_pp(k)                     offset, and after it
(none)              prem_due(t),                        Whether an instalment is due,
                    prem_charged_inst_pp(t),            the one charged and the one
                    prem_inst_pp(t)                     collected
w(t), wm(t)         lapse_rate(t), lapse_rate_mth(t)    Surrender rate, annual and
                                                        monthly
sigma(k)            storno_rate(k)                      Stornoabzug
l(t)                pols_if(t), pols_if_at(t, timing)   In force weighting month t,
                                                        and at four instants
(none)              pols_if_init(), pols_new_biz(t)     In force at the valuation
                                                        date, and issued in month t
(exits)             pols_death(t), pols_lapse(t),       Expected exits in month t,
                    pols_maturity(t),                   and all of them so far
                    pols_exit_cum(t)
(none)              benefit_full_pp(t),                 The full death benefit, what
                    benefit_death_pp(t),                a death is paid, and what the
                    benefit_maturity_pp(t)              Ablauf pays
premiums(t)         premiums(t)                         Premium income
claims_*            claims(t, kind)                     Benefit outgo by kind
(1 + pi)^(t // 12)  inflation_factor(t)                 Expense inflation, on the
                                                        valuation clock
(none)              claim_expenses(t), expenses_pp(t)   Claim handling expense, and
                                                        the expense per policy
E(t)                expenses(t)                         Expense outgo, no commission
(none)              commissions(t)                      Commission outgo
net_cf(t)           net_cf(t)                           Net cash flow, income positive
liability_cf(t)     liability_cf(t)                     The same, outgo positive
==================  ==================================  ==============================

.. rubric:: Sign convention

:func:`net_cf` is **income positive** — *Beiträge* in, claims, expenses and commission out —
the library-wide sign, and :func:`liability_cf` publishes the same stream outgo-positive.
``expenses`` **excludes** ``commissions``, as in :mod:`~.KLV_DE_S`, so the six flow columns
of :func:`result_cf` sum to ``net_cf`` with no double count.
"""

from modelx.serialize.jsonvalues import *

_formula = lambda idx: None

_bases = []

_allow_none = None

_spaces = []

# ---------------------------------------------------------------------------
# Cells

def model_point():
    """The selected model point, its row of *model_point_table_sec.csv*, as a Series.

    Row ``idx`` of the table, for a reader who wants every column at once: a reporting cell
    (the Space docstring), which no projection cell reads.
    """
    return data.model_point_table().iloc[idx]                        # noqa: F821


def point_id():
    """The selected model point's label, its ``point_id``, which every refusal names."""
    return int(data.point_id()[idx])                                 # noqa: F821


def policy_id():
    """The policy identifier of the selected model point, as the table spells it."""
    return model_point()["policy_id"]


def sex():
    """The insured's sex, as the table spells it: **decrement only**, never pricing.

    A reporting cell: the projection reads ``Data.sex_code``.  German new business has been
    unisex since 21 December 2012, so :func:`prem_gross_pp` is the same for two policies
    issued today that differ only here, which is what model points 1 and 7 make visible.
    """
    return model_point()["sex"]


def smoker():
    """The insured's smoker status, as the table spells it: a reporting cell.

    No rate of this model is keyed by it, so none is refused.  What a smoker is charged
    reaches the projection as the point's :func:`rating_factor`: DAV 2008 T R / NR exist for
    smoker-differentiated pricing but are not public, and no German insurer publishes a
    loading scale.
    """
    return model_point()["smoker"]


def issue_year():
    """The calendar year of conclusion: the contract's **cohort identity**.

    It fixes the two DeckRV ceilings, :func:`hrz_max` and :func:`zillmer_max`, and the floor
    under the surrender value, :func:`res_min_pp`, all of which stay with the contract for
    its whole term.  It is on neither clock: a 4,00 % guarantee on a 2026 issue year is not
    a stress, it is a data error, which :func:`check_rechnungszins_cap` reports.
    """
    return int(data.issue_year()[idx])                               # noqa: F821


def issue_age():
    """The age last birthday at issue, stepping at the policy anniversary **[std]**.

    The age at issue, not at the valuation date: ``age(0)`` is the attained age then.  No
    located German endowment wording states an age basis, so the convention is a
    standardization.
    """
    return int(data.issue_age()[idx])                                # noqa: F821


def policy_term():
    """n: the *Versicherungsdauer* in years, counted from issue.

    The *Ablauf* falls at the end of the last policy year, ``k = n - 1``, and the
    *Erlebensfallleistung* is paid there to the survivors of that year's mortality.
    """
    return int(data.policy_term()[idx])                              # noqa: F821


def prem_term():
    """m: the *Beitragszahlungsdauer* in years from issue, at most :func:`policy_term`.

    ``m = 1`` is the *Einmalbeitrag*, the other premium form, and the case in which
    ``ann_due_prem_1st()`` collapses to 1, the *Beitragssumme* to the single premium itself
    and the 25 ‰ *Zillmersatz* to almost nothing.  ``m < n`` is the *abgekürzte
    Beitragszahlungsdauer*: premiums stop while cover runs on, and the reserve then rolls
    forward with no premium at all.
    """
    return int(data.prem_term()[idx])                                # noqa: F821


def sum_assured():
    """SE: the guaranteed *Erlebensfallleistung*, in euros, the *Versicherungssumme*.

    Paid at the *Ablauf* to a survivor, plus the accumulated *Überschussguthaben*, any bonus
    sum insured and the accrued *Schlussüberschussanteil*.  It is **not** what a paid-up
    contract receives; see :func:`bfz_si_pp`.
    """
    return float(data.sum_assured()[idx])                            # noqa: F821


def death_ratio():
    """The *Todesfallleistung* as a multiple of the *Erlebensfallleistung*.

    1.00 is the *gemischte Versicherung auf den Todes- und Erlebensfall* proper, where the
    two guaranteed sums are equal.  Below 1 the contract is the same chassis with an unequal
    death sum, subject to the *Mindesttodesfallschutz*, a constraint on how a model point is
    drawn up and not a formula here.
    """
    return float(data.death_ratio()[idx])                            # noqa: F821


def prem_freq():
    """The *Zahlweise*, as the table spells it.

    A reporting cell: the projection reads ``Data.instalments`` and ``Data.prem_freq_load``.
    """
    return model_point()["prem_freq"]


def unterjaehrig_form():
    """Whether a sub-annual premium is ``echt`` or ``unecht``, as the table spells it.

    ``unecht`` means the *Versicherungsperiode* remains the year and the sub-annual payment
    is an **instalment** of an annual premium, which is what the *Ratenzahlungszuschlag*
    compensates.  ``echt`` means the period is genuinely sub-annual, and then **no loading
    applies**.  Model points 4 and 5 are the same monthly contract under the two readings.
    A reporting cell: ``Data.prem_freq_load`` reads the column.
    """
    return model_point()["unterjaehrig_form"]


def rechnungszins():
    """i1: the contract's own guaranteed technical rate, fixed at conclusion.

    A **contract term, not a market rate**: it is set once and carried for the whole term,
    which is why a German in-force book is a stack of cohorts and why the in-force model
    point carries 1,75 % while new business carries 1,00 %.  It must not exceed the cohort's
    :func:`hrz_max`; :func:`check_rechnungszins_cap` asserts it.
    """
    return float(data.rechnungszins()[idx])                          # noqa: F821


def zillmer_on():
    """1 where the *Deckungskapital* is *gezillmert*, 0 where it is not.

    A **per-tariff design choice a German insurer makes and publishes**, and not an
    invariant of German practice.  It enters :func:`alpha_cost` and therefore the *reserve*;
    it does **not** enter the pricing equation, so the two editions of a tariff cost the
    same.
    """
    return int(data.zillmer_on()[idx])                               # noqa: F821


def cost_id():
    """The key into *cost_table.csv*, the policy's tariff, as the table spells it.

    A reporting cell: the projection reads ``Data.cost_no``.
    """
    return model_point()["cost_id"]


def surplus_use():
    """The *Überschussverwendung*, as the table spells it: ``ansammlung``, ``bonus`` or
    ``beitragsverrechnung``.

    *Verzinsliche Ansammlung* accumulates the credit in :func:`av_sur_pp` at
    :func:`ans_rate`; the *Bonussystem* buys paid-up sum insured in :func:`bonus_si_pp` at
    first-order rates; the *Beitragsverrechnung* takes the credit off the next policy year's
    premium.  A reporting cell: the projection reads ``Data.surplus_use_code``.
    """
    return model_point()["surplus_use"]


def scenario_id():
    """The key into *surplus_rate_table.csv*, the declared-rate path, as the table spells
    it.

    ``base``, ``low`` or ``nil`` as shipped.  The declared rate is insurer-discretionary,
    revisable annually and capable of being zero, so it is a scenario rather than an
    assumption.  A reporting cell: the projection reads ``Data.scenario_no``.
    """
    return model_point()["scenario_id"]


def rating_factor():
    """f: the *Risikozuschlag* multiplier; 1.00 at standard rates.

    It scales the **first-order mortality in the death leg** of :func:`pv_death_1st` and
    :func:`pv_benefit_fut`, so it raises :func:`prem_gross_pp`.  It must not reach the
    survivorship factors, the benefit or the best-estimate rate: :func:`benefit_death_pp`
    and :func:`mort_rate` are both invariant to it.  No German scale is public; model point
    14 carries 1.50 **[std]**.
    """
    return float(data.rating_factor()[idx])                          # noqa: F821


def bfz_year():
    """The **contractual, 1-based policy year** at whose end *Beitragsfreistellung* is
    elected; 0 means never.

    The election falls at the end of policy year ``bfz_year()``, which is the end of
    ``k = bfz_year() - 1`` and the start of ``k = bfz_year()``, so the contract is paid up
    from ``k = bfz_year()`` on.  A policy in force past it was made paid-up before the
    valuation date and brings :func:`bfz_si_pp_init`.

    A **deterministic model point column, not a decrement**.  The § 165 VVG right is
    sourced and its take-up is not, and the one market aggregate that would bear on it mixes
    the paid-up route in with surrenders, so the election is a schedule and a book shows
    that path only where a model point elects it.
    """
    return int(data.bfz_year()[idx])                                 # noqa: F821


def policy_count():
    """The number of policies the model point stands for, its ``policy_count`` column.

    A point in force at the valuation date counts the policies in force then, before any
    month-0 event; any other point counts the policies it issues.  Either way the count
    enters the projection once: as :func:`pols_if_init` for the first, as
    :func:`pols_new_biz` in the issue month for the second.
    """
    return float(data.policy_count()[idx])                           # noqa: F821


def pols_if_init():
    """Policies in force at the valuation date, before any month-0 event.

    ``policy_count()`` for a point already in force at ``t = 0``, and 0 for one issued at or
    after it, whose policies enter through :func:`pols_new_biz`, as in
    ``basiclife.BasicTerm_SE``.
    """
    return policy_count() if duration_mth_init() > 0 else 0.0


def prem_gross_pp_init():
    """The guaranteed annual *Bruttobeitrag* of a policy in force, struck at issue.

    Before the *Ratenzahlungszuschlag*, as :func:`prem_gross_pp` is; 0 on a policy not in
    force, and where the extract gives none because the premiums are over.  While they run,
    :func:`proj_len` holds it to :func:`prem_net_level_pp`.
    """
    return float(data.prem_gross_pp_init()[idx])                     # noqa: F821


def prem_freq_load_init():
    """The *Ratenzahlungszuschlag* multiplier agreed with a policy in force; 0 on any other,
    and where the extract gives none because the premiums are over."""
    return float(data.prem_freq_load_init()[idx])                    # noqa: F821


def unisex_share_1st_init():
    """The male weight of the first-order rates a policy in force was written on; 0 on any
    other."""
    return float(data.unisex_share_1st_init()[idx])                  # noqa: F821


def av_sur_pp_init():
    """The *Überschussguthaben* per policy that month 0 opens on, in euros.

    After the interest and the credit of the opening anniversary, number :func:`k_start`,
    be it behind the valuation date or less than a month ahead; 0 on a policy not in force.
    It is **not** part of the *Deckungsrückstellung*: § 341f HGB forms that provision
    *excluding verzinslich angesammelte Überschussanteile*, and the separation is the reason
    this balance is a cell of its own rather than part of :func:`res_pp`.
    """
    return float(data.av_sur_pp_init()[idx])                         # noqa: F821


def bonus_si_init():
    """The bonus sum insured bought up to the opening anniversary and at it, in euros; 0 on
    a policy not in force."""
    return float(data.bonus_si_init()[idx])                          # noqa: F821


def term_bonus_pp_init():
    """The *Schlussüberschussanteil* accrued up to the opening anniversary and at it, in
    euros; 0 on a policy not in force.

    ``KLV_DE_S`` opens its in-force point at 0.
    """
    return float(data.term_bonus_pp_init()[idx])                     # noqa: F821


def surplus_credit_pp_init():
    """The surplus credited at the opening anniversary, in euros; 0 on a policy not in
    force.

    ``C(k_start() - 1)``, the whole of it, which under *Beitragsverrechnung* the bills of
    the policy year under way are net of.  ``KLV_DE_S`` bills its in-force point's first
    year without it.
    """
    return float(data.surplus_credit_pp_init()[idx])                 # noqa: F821


def bfz_si_pp_init():
    """The *beitragsfreie Versicherungssumme* of a contract paid up at the opening
    anniversary or before, in euros; 0 on any other."""
    return float(data.bfz_si_pp_init()[idx])                         # noqa: F821


# ==========================================================================
# The clocks


def basis_ok():
    """True once every float Reference holds a number the formulas can run on.

    One that does not is refused by name, on every point alike, before anything is
    projected: :func:`proj_len` reads this first, and every report and check reads
    :func:`proj_len` first.  A NaN would otherwise read as an election that never succeeds,
    an infinity as certain death at a cap, and a share past 1 would pay more than the whole.
    ``beta_shock``, ``lapse_gap_a`` and ``ref_rate`` are read here alone.
    """
    if not (mort_be_factor >= 0.0                                    # noqa: F821
            and mort_be_factor - mort_be_factor == 0.0):             # noqa: F821
        raise ValueError(f"mort_be_factor must be a number, 0 or more, not "
                         f"{float(mort_be_factor)}")                 # noqa: F821
    if not (suicide_share >= 0.0 and suicide_share <= 1.0):          # noqa: F821
        raise ValueError(f"suicide_share must be a number from 0 to 1, not "
                         f"{float(suicide_share)}")                  # noqa: F821
    if not (bfz_min_si >= 0.0 and bfz_min_si - bfz_min_si == 0.0):   # noqa: F821
        raise ValueError(f"bfz_min_si must be a number, 0 or more, not "
                         f"{float(bfz_min_si)}")                     # noqa: F821
    if not (term_surr_share >= 0.0 and term_surr_share <= 1.0):      # noqa: F821
        raise ValueError(f"term_surr_share must be a number from 0 to 1, not "
                         f"{float(term_surr_share)}")                # noqa: F821
    if not (bwr_rate >= 0.0 and bwr_rate <= 1.0):                    # noqa: F821
        raise ValueError(f"bwr_rate must be a number from 0 to 1, not "
                         f"{float(bwr_rate)}")                       # noqa: F821
    if not (beta_shock >= 0.0 and beta_shock - beta_shock == 0.0):   # noqa: F821
        raise ValueError(f"beta_shock must be a number, 0 or more, not "
                         f"{float(beta_shock)}")                     # noqa: F821
    if not (lapse_gap_a >= 0.0 and lapse_gap_a - lapse_gap_a == 0.0):  # noqa: F821
        raise ValueError(f"lapse_gap_a must be a number, 0 or more, not "
                         f"{float(lapse_gap_a)}")                    # noqa: F821
    if not (ref_rate >= 0.0 and ref_rate <= 1.0):                    # noqa: F821
        raise ValueError(f"ref_rate must be a number from 0 to 1, not "
                         f"{float(ref_rate)}")                       # noqa: F821
    if not (unisex_share >= 0.0 and unisex_share <= 1.0):            # noqa: F821
        raise ValueError(f"unisex_share must be a number from 0 to 1, not "
                         f"{float(unisex_share)}")                   # noqa: F821
    if not (roll_fwd_tol >= 0.0 and roll_fwd_tol <= 1.0):            # noqa: F821
        raise ValueError(f"roll_fwd_tol must be a number from 0 to 1, not "
                         f"{float(roll_fwd_tol)}")                   # noqa: F821
    return True


def end_mth():
    """The policy month at which cover ends, ``12 * policy_term()``.

    ``KLV_DE_S``'s frame end, counted from issue; :func:`proj_len` counts from the valuation
    date instead.  The *Ablauf* falls at the end of the last covered month,
    ``end_mth() - 1``.
    """
    return 12 * policy_term()


def proj_len():
    """The number of months from the valuation date to the *Ablauf*.

    ``end_mth() - duration_mth_init()``: 300 for the anchor cell issued at ``t = 0``, 192
    for model point 10, fourteen years into thirty, and 303 for the anchor cell issued three
    months after the valuation date.  The frame is ``t = 0, 1, ..., proj_len() - 1``;
    ``proj_len()`` is its exclusive end and the row count of :func:`result_cf`.

    It refuses, raising ``ValueError``, a Reference the formulas cannot run on
    (:func:`basis_ok`) and, naming the point:

    * one every month of whose cover has begun: it ended at or before the valuation date,
      which an in-force extract should not carry, or it ends less than a month after it, and
      is given one month fewer, its last;
    * one the contract does not issue: a *Versicherungsdauer* above ``policy_term_max``, 40
      years, or an *Eintrittsalter* below ``issue_age_min``, 18, or above ``issue_age_max``,
      60;
    * one in force whose premium, while it runs, is no year's *Bruttobeitrag*: below
      :func:`prem_net_level_pp`, the net premium of its own basis, by more than a cent, as
      an instalment is, or above twice it, as the premiums of the whole term are.  A right
      one lies above it by its loadings, 1.06 to 1.29 times it on the tariff as shipped.

    ``product-spec.md`` issues the product from age 25, and an older book holds contracts
    written younger.  The three bounds and ``Data.future_horizon_mth`` are the contract the
    compiled model's caches are sized from (``spec_sec.py``).  Raising ``policy_term_max``,
    ``issue_age_max`` or the horizon needs the spec's sizes raised and the model rebuilt;
    lowering ``issue_age_min`` needs neither.
    """
    basis_ok()
    n = end_mth() - duration_mth_init()
    if n <= 0:
        raise ValueError(f"point_id {point_id()}: duration_mth {duration_mth_init()} is at "
                         f"or past the end of cover, policy month {end_mth()}")
    if policy_term() > policy_term_max:                              # noqa: F821
        raise ValueError(f"point_id {point_id()}: policy_term {policy_term()} is above "
                         f"policy_term_max, {policy_term_max}")      # noqa: F821
    if issue_age() < issue_age_min:                                  # noqa: F821
        raise ValueError(f"point_id {point_id()}: issue_age {issue_age()} is below "
                         f"issue_age_min, {issue_age_min}")          # noqa: F821
    if issue_age() > issue_age_max:                                  # noqa: F821
        raise ValueError(f"point_id {point_id()}: issue_age {issue_age()} is above "
                         f"issue_age_max, {issue_age_max}")          # noqa: F821
    if (duration_mth_init() > 0 and duration_mth_init() < 12 * prem_term()
            and (bfz_year() <= 0 or duration_mth_init() < 12 * bfz_year())):
        if prem_gross_pp_init() < prem_net_level_pp() - 0.01:
            raise ValueError(f"point_id {point_id()}: prem_gross_pp_init "
                             f"{prem_gross_pp_init()} is below the net premium of its "
                             f"basis, {prem_net_level_pp():.2f} a year")
        if prem_gross_pp_init() > 2.0 * prem_net_level_pp():
            raise ValueError(f"point_id {point_id()}: prem_gross_pp_init "
                             f"{prem_gross_pp_init()} is above twice the net premium of "
                             f"its basis, {prem_net_level_pp():.2f} a year")
    return n


def duration_mth_init():
    """The policy months begun before the valuation date, the ``duration_mth`` column.

    168 for a policy whose fourteenth anniversary is the valuation date, or two weeks after
    it, and whose fifteenth annual premium is month 0's; 169 for one whose fourteenth
    anniversary was two weeks before, which has paid it; 0 for one issued on the date; and
    -3 for one to be issued three months after it, which ``Data`` admits up to
    ``future_horizon_mth`` months ahead.
    """
    return int(data.duration_mth()[idx])                             # noqa: F821


def k_start():
    """The policy year under way at the valuation date, 0-based:
    ``max(duration_mth_init(), 0) // 12``.

    14 for model point 10, whose fifteenth policy year opens on the valuation date, and 0
    for a policy in its first year or not yet issued.  The first policy year the annual
    cells project: what closed before it is history, which the opening columns state.
    ``KLV_DE_S``'s is its ``duration_init``, a number of whole years.
    """
    return max(duration_mth_init(), 0) // 12


def duration_mth(t):
    """Policy months from issue to the start of month t, the **policy** clock.

    ``duration_mth_init() + t``.  Negative before issue.  Everything contractual reads this
    clock, through :func:`duration`, :func:`policy_year` and :func:`age`, and the instalment
    cycle reads it directly.
    """
    return duration_mth_init() + t


def t_entry():
    """The first month the policy is on the books: ``max(0, -duration_mth_init())``.

    0 for a point in force at the valuation date or issued at it, ``k`` for one issued ``k``
    months later: the base of the count's recursion and of :func:`pols_exit_cum`'s.
    """
    return max(0, -duration_mth_init())


def is_active(t):
    """Whether month t is inside cover, on the books: ``t >= t_entry()`` and
    ``duration_mth(t) < end_mth()``.

    False before issue, from the month cover has ended, and before the valuation date, which
    is no part of the projection.  Outside cover every count is zero, and so every cash
    flow, and no table is read at a policy year or an age the policy does not have.
    """
    return t >= t_entry() and duration_mth(t) < end_mth()


def duration(t):
    """k: the completed policy **years** at the start of month t, ``duration_mth(t) // 12``.

    Negative before issue.  It is the bridge between the two clocks: every annual cell takes
    a policy year ``k``, and this is what a month resolves to.
    """
    return duration_mth(t) // 12


def policy_year(t):
    """y(t): the **contractual, 1-based** policy year containing month t, ``duration(t) +
    1``.

    The key into *lapse_table.csv*.
    """
    return duration(t) + 1


def policy_year_y(k):
    """The contractual, 1-based label of **policy year** k: ``k + 1``."""
    return k + 1


def age(t):
    """x(t): the attained age in the policy year containing month t, ``issue_age() +
    duration(t)``.

    It steps on the **policy anniversary** and not monthly: the age basis is the attained
    age at the anniversary and the finer grid does not make it finer.
    """
    return issue_age() + duration(t)


def age_y(k):
    """x(k): the attained age at the start of **policy year** k, ``issue_age() + k``.

    The annual face of :func:`age`, and the one every pricing and reserving cell reads.
    """
    return issue_age() + k


def is_anniv(t):
    """Whether month t is the **last month of a policy year** in cover,
    ``duration_mth(t) % 12 == 11``.

    The policy anniversary falls at the end of it, and that is the instant the contract's
    annual machinery acts: the *Überschussdeklaration* is credited, the *Deckungskapital*
    rolls forward by Fackler, the § 169 value is struck, the *Beitragsfreistellung* election
    takes effect and the *Ablauf* falls.  A claim in any **other** month is paid the
    balances that were standing at the last anniversary; see :func:`av_sur_close_pp`.  False
    outside cover.
    """
    return is_active(t) and duration_mth(t) % 12 == 11


def anniv_mth(k):
    """The month that closes policy year k, on the valuation clock: ``12 k + 11 -
    duration_mth_init()``.

    The ``t`` at which ``duration_mth(t)`` is ``KLV_DE_S``'s ``12 k + 11``.  Negative for a
    year that closed before the valuation date.
    """
    return 12 * k + 11 - duration_mth_init()


def decl_year(k):
    """The declaration policy year k's credit takes: a year counted from the valuation date,
    1-based, ``anniv_mth(k) // 12 + 1``.

    1 for the policy year under way of every policy in force, since that year closes within
    twelve months, and ``k + 1`` on a policy issued at the valuation date, where
    ``KLV_DE_S`` reads it.  Below 1 for a year that closed before the valuation date, whose
    declaration no file here holds.
    """
    return anniv_mth(k) // 12 + 1


# ==========================================================================
# The bases


def mort_rate_1st(sex_code, x):
    """The first-order annual death rate of one sex at attained age x, from
    *mort_table.csv*.

    The one cell that reads the table; an age it does not give is refused, naming the point.
    Both bases are built from it: the tariff's blend, :func:`mort_rate_at_age`, and the
    policy's own rate, :func:`mort_rate_base`.
    """
    if x < data.mort_age_first() or x > data.mort_age_last():        # noqa: F821
        raise ValueError(f"point_id {point_id()}: mort_table.csv has no rate at age {x}")
    return float(data.mort_table_array()[sex_code, x])               # noqa: F821


def unisex_share_1st():
    """The male weight of the first-order rates this policy's tariff is struck on.

    ``unisex_share``, 0.5 **[std]**, for a policy issued at the valuation date or after it,
    and :func:`unisex_share_1st_init` for one in force: the blend belongs to the tariff the
    policy was written on, so another one today prices new business and moves no reserve
    already guaranteed.  A contract of the sex-distinct tariffs written before 21 December
    2012 has 1 for a man and 0 for a woman.
    """
    if duration_mth_init() > 0:
        return unisex_share_1st_init()
    return float(unisex_share)                                       # noqa: F821


def mort_rate_at_age(x):
    """q1(x): the **first-order tariff** death rate at attained age x, the unisex blend.

    :func:`unisex_share_1st` of the male table row plus the rest of the female one.  This is
    the *Rechnungsgrundlage erster Ordnung* of the tariff, and **every pricing and reserving
    formula in the model reads it**: :func:`tpx_1st`, :func:`pv_death_1st`,
    :func:`pv_benefit_fut`, :func:`ann_due_prem_fut` and the Fackler roll-forward in
    :func:`res_pp_at`.

    It is blended rather than read off the policy's own ``sex`` row because German new
    business has been unisex since 21 December 2012, and the first-order *table* is
    nevertheless sex-specific, because that is the raw material a unisex tariff blends.  So
    this cell and :func:`mort_rate_base` are two different quantities and **not two
    indexings of one**.  The blend is **[std]**: no German insurer publishes the mix behind
    its tariff.  A rate that reaches 1 is refused, naming the point: no reserve rolls
    forward over survivors there are none of.
    """
    u = unisex_share_1st()
    q = u * mort_rate_1st(M, x) + (1.0 - u) * mort_rate_1st(F, x)    # noqa: F821
    if q >= 1.0:
        raise ValueError(f"point_id {point_id()}: the first-order death rate at age {x}, "
                         f"{q}, is not below 1")
    return q


def mort_rate_base(t):
    """The **sex-specific annual** first-order table rate of month t's policy year.

    The policy's own ``sex`` row at :func:`age`, and the parent of the best-estimate
    decrement.  Flat across a policy year's twelve months, the attained age stepping on the
    anniversary.  Zero outside cover.

    It is **not** the rate the contract is priced or reserved on; that is
    :func:`mort_rate_at_age`, the blend.  A German tariff may not price on sex; a
    best-estimate projection of a particular life must.
    """
    if not is_active(t):
        return 0.0
    s = data.sex_code()[idx]                                         # noqa: F821
    return mort_rate_1st(s, age(t))


def mort_rate(t):
    """q(t): the **best-estimate annual** death rate of the policy year containing month t.

    ``mort_rate_base(t) * mort_be_factor`` with ``mort_be_factor = 0.75`` **[std]**, so the
    first-order table carries a 33 % safety loading, whose systematic release is the
    *Risikoüberschuss*.  Capped at 1, certain death.  Invariant to :func:`rating_factor`,
    which is a *first-order* loading and has no business in a best estimate.  It is the only
    place ``sex`` reaches a cash flow.
    """
    return min(mort_rate_base(t) * mort_be_factor, 1.0)              # noqa: F821


def mort_rate_mth(t):
    """qm(t): the **monthly** best-estimate death rate applied at the end of month t
    **[std]**.

    ``1 - (1 - q(t))^(1/12)``, the constant-force conversion of the policy year's annual
    rate, derived geometrically and **not** by dividing by twelve, so that twelve months of
    it compound back to exactly ``q(t)``.  That leaves the in-force at every policy
    anniversary, and with it every annual quantity, what an annual step would give.  No
    German instrument states a conversion convention for any decrement.
    """
    return 1.0 - (1.0 - mort_rate(t)) ** (1.0 / 12.0)


def disc_factor_1st(k):
    """v1^k: the first-order discount factor over k years, at :func:`rechnungszins`.

    Used **only** by the pricing and reserving formulas.  The published cash flows are
    undiscounted.
    """
    return (1.0 + rechnungszins()) ** -k


def tpx_1st(k):
    """kpx: first-order survival from the issue age to ``issue_age() + k``.

    ``tpx_1st(0) = 1`` and ``tpx_1st(k) = tpx_1st(k-1) * (1 - q1(issue_age + k - 1))``, on
    the **unrated** first-order rates: :func:`rating_factor` loads the death *claim* rate,
    not the survivorship, so a *Risikozuschlag* raises the price without shortening the life
    the survival benefit is priced on.
    """
    if k <= 0:
        return 1.0
    return tpx_1st(k - 1) * (1.0 - mort_rate_at_age(issue_age() + k - 1))


def hrz_max():
    """The § 2 DeckRV *Höchstrechnungszins* for this contract's ``issue_year``.

    A **cohort fact**: the ceiling in force at conclusion applies for the whole term.  The
    published history splits 1994 and 2000 mid-year and a year-keyed table cannot, so both
    carry the **higher** of the two rates **[std]**.
    """
    return float(data.hrz_max()[idx])                                # noqa: F821


def zillmer_max():
    """The § 4 DeckRV *Höchstzillmersatz* for this contract's ``issue_year``.

    40 ‰ of the *Beitragssumme* to 2014 and **25 ‰ from 1 January 2015**.  A cap on the
    **charge**, and not to be confused with § 169 Abs. 3 VVG's five-year spreading, which is
    a floor on the **value**: :func:`check_zillmer_cap` and :func:`check_surr_floor` assert
    the two separately.
    """
    return float(data.zillmer_max()[idx])                            # noqa: F821


def instalments():
    """The number of premium instalments a year for this policy's *Zahlweise*: 1, 2, 4 or
    12."""
    return int(data.instalments()[idx])                              # noqa: F821


def prem_freq_load():
    """phi: the *Ratenzahlungszuschlag* multiplier on the annual *Bruttobeitrag*.

    Part of the guaranteed premium: a policy in force keeps the one agreed with it,
    :func:`prem_freq_load_init`.  On a policy issued at the valuation date or after it,
    *freq_loading_table.csv*'s, 1.000 annual, 1.020 half-yearly, 1.030 quarterly and 1.050
    monthly **[std]**, and **exactly 1.000 where the form is ``echt``**, because a genuine
    sub-annual *Versicherungsperiode* is not an instalment of an annual one.
    """
    if duration_mth_init() > 0:
        return prem_freq_load_init()
    return float(data.prem_freq_load()[idx])                         # noqa: F821


def alpha_rate():
    """alpha: the *Zillmersatz* of the policy's tariff, a fraction of the *Beitragssumme*.

    25 ‰ as shipped, at the § 4 DeckRV ceiling for a contract written from 2015, the ceiling
    cited and the level **[std]**.  It is charged in the premium whether or not the contract
    is zillmered; only :func:`alpha_cost` carries ``zillmer_on``.  The contract's own, on a
    policy in force too: its ``cost_id`` names the tariff it was written on.
    """
    c = data.cost_no()[idx]                                          # noqa: F821
    return float(data.alpha_rate()[c])                               # noqa: F821


def beta_rate():
    """beta: the collection loading, a fraction of the *Bruttobeitrag* over ``prem_term``.

    3,0 % **[std]**.  The *form*, a percentage of the gross premium over the premium-paying
    period, is what the corpus establishes; the level is not.
    """
    c = data.cost_no()[idx]                                          # noqa: F821
    return float(data.beta_rate()[c])                                # noqa: F821


def gamma_rate():
    """gamma: the administration loading, a fraction of the *Versicherungssumme* p.a.

    1,5 ‰ over the whole *Versicherungsdauer* **[std]**.  Neither the form nor the level is
    established anywhere in the corpus, which is why the reserve carries no separate
    *Verwaltungskostenrückstellung* for the years after the *Beitragszahlungsdauer*.
    """
    c = data.cost_no()[idx]                                          # noqa: F821
    return float(data.gamma_rate()[c])                               # noqa: F821


def acq_expense():
    """The acquisition expense of a policy, incurred when it is issued, in euros **[std]**.
    """
    c = data.cost_no()[idx]                                          # noqa: F821
    return float(data.acq_expense()[c])                              # noqa: F821


def maint_expense():
    """The maintenance expense of a policy a year, in valuation-date euros **[std]**."""
    c = data.cost_no()[idx]                                          # noqa: F821
    return float(data.maint_expense()[c])                            # noqa: F821


def expense_infl():
    """The annual inflation of the maintenance expense **[std]**."""
    c = data.cost_no()[idx]                                          # noqa: F821
    return float(data.expense_infl()[c])                             # noqa: F821


def claim_expense():
    """The settlement expense of a death, a surrender or a maturity, in euros **[std]**."""
    c = data.cost_no()[idx]                                          # noqa: F821
    return float(data.claim_expense()[c])                            # noqa: F821


def comm_init_rate():
    """The initial commission, a fraction of the *Beitragssumme* **[std]**."""
    c = data.cost_no()[idx]                                          # noqa: F821
    return float(data.comm_init_rate()[c])                           # noqa: F821


def comm_renew_rate():
    """The renewal commission, a fraction of each *Beitrag* instalment charged **[std]**."""
    c = data.cost_no()[idx]                                          # noqa: F821
    return float(data.comm_renew_rate()[c])                          # noqa: F821


# ==========================================================================
# Pricing on the first-order basis


def sum_death():
    """SD: the guaranteed *Todesfallleistung*, ``sum_assured() * death_ratio()``.

    The **tariff** death sum, which is what the pricing and the reserve are struck on.  What
    a death claim actually pays is :func:`benefit_death_pp`, and a paid-up contract's
    guaranteed death sum is ``bfz_si_pp() * death_ratio()`` instead.
    """
    return sum_assured() * death_ratio()


def pv_death_1st():
    """The first-order present value at issue of the death benefit, per policy.

    ``SD * sum over k of v1^(k+1) * kpx * f * q1(x0 + k)`` over the whole
    *Versicherungsdauer*, with the *Risikozuschlag* ``f`` on the **claim rate in this leg
    only**.  Claims fall at the end of the policy year of death, which is why the discount
    exponent is ``k + 1``.
    """
    total = 0.0
    for k in range(policy_term()):
        total += (disc_factor_1st(k + 1) * tpx_1st(k) * rating_factor()
                  * mort_rate_at_age(issue_age() + k))
    return sum_death() * total


def pv_maturity_1st():
    """The first-order present value at issue of the *Erlebensfallleistung*, per policy.

    ``SE * v1^n * npx``.  No *Risikozuschlag*: an extra-mortality loading may not make the
    survival benefit cheaper, so it stays out of both the discount and the survivorship.
    """
    return sum_assured() * disc_factor_1st(policy_term()) * tpx_1st(policy_term())


def pv_benefit_1st():
    """The first-order present value at issue of both guaranteed benefits, per policy."""
    return pv_death_1st() + pv_maturity_1st()


def ann_due_prem_1st():
    """The first-order annuity-due factor over the *Beitragszahlungsdauer*, per policy.

    ``sum over k = 0 .. m-1 of v1^k * kpx``.  Exactly 1.0 on an *Einmalbeitrag*, which is
    why the single-premium branch needs no special case anywhere.
    """
    total = 0.0
    for k in range(prem_term()):
        total += disc_factor_1st(k) * tpx_1st(k)
    return total


def ann_due_term_1st():
    """The first-order annuity-due factor over the *Versicherungsdauer*, per policy.

    ``sum over k = 0 .. n-1 of v1^k * kpx``.  It is the base of the ``gamma`` administration
    loading, which runs for the whole term rather than for the premium-paying period.
    """
    total = 0.0
    for k in range(policy_term()):
        total += disc_factor_1st(k) * tpx_1st(k)
    return total


def prem_gross_pp():
    """B: the annual *Bruttobeitrag* per policy before the *Ratenzahlungszuschlag*.

    **The guaranteed premium.**  On a policy in force it is what the policy was written at,
    :func:`prem_gross_pp_init`.  On a policy issued at the valuation date or after it, it is
    struck by the first-order equivalence principle on the tariff's loadings, which is
    linear in ``B`` because the *Beitragssumme* is ``B * m``::

        B (1 - beta) a_m - alpha B m = pv_benefit_1st + gamma SE a_n

    so ``B = (pv_benefit_1st + gamma SE a_n) / ((1 - beta) a_m - alpha m)``.
    :func:`check_equivalence` asserts that the identity closes.  A tariff whose loadings
    exceed the annuity is refused, naming the point.

    No German endowment premium rate table is public for any carrier, so the premium of new
    business is derived, and it rises with :func:`rating_factor` while being identical for
    two points differing only in :func:`sex`.
    """
    if duration_mth_init() > 0:
        return prem_gross_pp_init()
    denom = (1.0 - beta_rate()) * ann_due_prem_1st() - alpha_rate() * prem_term()
    if denom <= 0.0:
        raise ValueError(f"point_id {point_id()}: degenerate premium equivalence: loadings "
                         f"exceed the annuity")
    return (pv_benefit_1st() + gamma_rate() * sum_assured() * ann_due_term_1st()) / denom


def beitragssumme():
    """BS: the *Beitragssumme*, ``prem_gross_pp() * prem_term()``.

    The total of all premiums payable over the agreed term, **before** the
    *Ratenzahlungszuschlag*, and the reference base for the § 4 DeckRV acquisition-cost cap
    and for the initial commission.
    """
    return prem_gross_pp() * prem_term()


def alpha_cost():
    """A: the zillmered acquisition cost written into the reserve, in euros.

    ``zillmer_on() * alpha_rate() * beitragssumme()``.  **Zero on a non-gezillmert tariff**,
    where the three reserve constructions then coincide; but the cost is charged in the
    premium either way, because ``zillmer_on`` decides where it sits in the *reserve* and
    not whether it is charged.  It is capped by :func:`zillmer_max` times the
    *Beitragssumme*; :func:`check_zillmer_cap` asserts it.
    """
    return zillmer_on() * alpha_rate() * beitragssumme()


def prem_net_level_pp():
    """P^n: the net level premium, ``pv_benefit_1st() / ann_due_prem_1st()``.

    The pure benefit premium with no loading of any kind, and the premium the net reserve
    :func:`res_net_pp` is struck on.  It is a **pricing quantity that never becomes a cash
    flow**: what is collected is :func:`prem_paid_pp`.  A policy in force brings no column
    for it, because everything it is struck on is the contract's own.
    """
    return pv_benefit_1st() / ann_due_prem_1st()


def prem_zill_pp():
    """P^Z: the Zillmer premium, ``prem_net_level_pp() + alpha_cost() /
    ann_due_prem_1st()``.

    The net premium plus the level annual charge that amortises the zillmered acquisition
    cost over the *Beitragszahlungsdauer*.  It is the premium the Zillmer reserve rolls
    forward on, which is why :func:`check_res_roll_fwd` reads it and not
    :func:`prem_charged_pp`: one is a first-order reserving quantity and the other is a cash
    flow.
    """
    return prem_net_level_pp() + alpha_cost() / ann_due_prem_1st()


# ==========================================================================
# The Deckungskapital


def pv_benefit_fut(k):
    """The first-order present value of the remaining guaranteed benefits at the start of
    policy year k.

    Prospective, over the remaining term ``n - k``, on the attained age ``age_y(k)``, with
    the *Risikozuschlag* on the death leg only.  At ``k = n`` the remaining term is zero and
    the value is ``SE``, the maturity payment then due; beyond that it is zero.

    The argument is a policy year and not a month, like every pricing and reserving cell
    here: a first-order reserve is struck on the tariff's annual bases against an annual
    *Rechnungszins*, so it stays on the annual clock whatever the projection grid is.
    """
    rem = policy_term() - k
    if rem < 0:
        return 0.0
    if rem == 0:
        return sum_assured()
    x = age_y(k)
    death = 0.0
    p = 1.0
    for j in range(rem):
        q = mort_rate_at_age(x + j)
        death += disc_factor_1st(j + 1) * p * rating_factor() * q
        p *= (1.0 - q)
    return sum_death() * death + sum_assured() * disc_factor_1st(rem) * p


def ann_due_prem_fut(k):
    """The first-order annuity-due factor over the **remaining** premium-paying period.

    ``sum over j = 0 .. max(0, m - k) - 1 of v1^j * jp(x(k))`` for the 0-based **policy
    year** ``k``.  Zero once the *Beitragszahlungsdauer* has run out, which is what makes
    the reserve of an *abgekürzte Beitragszahlungsdauer* roll forward on interest and
    mortality alone.
    """
    rem = prem_term() - k
    if rem <= 0:
        return 0.0
    x = age_y(k)
    s = 0.0
    p = 1.0
    for j in range(rem):
        s += disc_factor_1st(j) * p
        p *= (1.0 - mort_rate_at_age(x + j))
    return s


def res_net_pp(k):
    """V^n: the **net** prospective reserve at the start of policy year k, per policy.

    ``pv_benefit_fut(k) - prem_net_level_pp() * ann_due_prem_fut(k)``, and therefore zero at
    ``k = 0``, which is the equivalence principle stated as a reserve.  It carries no
    acquisition cost at all, so it is neither what the insurer holds nor what the customer
    gets; it is the construction the other two are built from.

    This and the two below are the **premium-paying constructions**, computed on the full
    :func:`sum_assured` for the whole remaining term, whether or not the contract has been
    made paid-up.  What the contract actually holds is :func:`res_pp`.
    """
    return pv_benefit_fut(k) - prem_net_level_pp() * ann_due_prem_fut(k)


def res_zill_pp(k):
    """V^Z: the *gezillmerte Deckungskapital* at the start of policy year k, per policy.

    ``res_net_pp(k) - alpha_cost() * ann_due_prem_fut(k) / ann_due_prem_1st()``: the net
    reserve less the part of the acquisition cost the future premiums have yet to repay.

    **It is ``-alpha_cost()`` at ``k = 0``**, -1 252,53 € on the anchor cell, which is the
    arithmetic of *Zillmerung* and the reason § 169 Abs. 3 VVG needs a floor at all.  How
    long it stays negative is a parameter question: at the 25 ‰ ceiling over twenty-five
    premiums it is positive from the first anniversary, and at the pre-2015 40 ‰ ceiling, or
    over a long term with a short premium period, it is negative for longer.  With
    ``zillmer_on = 0`` it coincides with :func:`res_net_pp`.
    """
    return (res_net_pp(k)
            - alpha_cost() * ann_due_prem_fut(k) / ann_due_prem_1st())


def res_min_pp(k):
    """V^min: the reserve the § 169 value may not fall below at the start of policy year k,
    per policy, by the year the contract was concluded in.

    **From 2008 on** the § 169 Abs. 3 VVG floor, ``res_net_pp(k) - alpha_cost() * max(1 -
    k/5, 0)`` for the 0-based **policy year** ``k``: the same net reserve with the
    *angesetzte Abschluss- und Vertriebskosten* spread **evenly over the first five contract
    years** rather than over the whole premium term.  The straight-line reading is
    **[std]**.  On a long *gezillmert* contract this floor **normally binds**, with equality
    to :func:`res_zill_pp` only at durations 0 and ``m``.  A model publishing only the
    Zillmer reserve as the surrender value understates it at essentially every duration.

    **Before 2008** half the net reserve, ``res_net_pp(k) / 2``.  § 169 came with the VVG of
    2008 and is not the law of an older contract, whose floor is the one the courts have
    read into its terms, half of the *ungezillmerte Deckungskapital* **[unverified]**.  It
    binds in the first years alone, so an older contract is surrendered at its
    :func:`res_zill_pp`.  ``KLV_DE_S``, whose contracts are of 2012 and later, gives every
    ``issue_year`` the first.
    """
    if issue_year() < 2008:
        return 0.5 * res_net_pp(k)
    return res_net_pp(k) - alpha_cost() * max(1.0 - k / 5.0, 0.0)


def is_paid_up(k):
    """Whether the contract is *beitragsfrei* at the start of policy year k.

    True only where a *Beitragsfreistellung* was elected (``bfz_year > 0``), the election
    year has passed **and the election succeeded**: the *beitragsfreie Versicherungssumme*
    it bought reached the agreed *Mindestversicherungsleistung* ``bfz_min_si``.  Where it
    did not, § 165 VVG obliges the insurer to pay the § 169 value instead and the election
    **becomes a surrender**; see :func:`lapse_rate`.

    On a policy in force past ``bfz_year`` the test is behind it: it is paid up where it
    brings a paid-up sum, :func:`bfz_si_pp_init`, and one that failed was surrendered then.

    The clause order matters: testing the year **before** calling :func:`bfz_si_pp` is what
    keeps the election year itself off the paid-up basis, so that :func:`res_guar_pp` can
    price the purchase without depending on its own result.
    """
    if bfz_year() <= 0 or k < bfz_year():
        return False
    if duration_mth_init() >= 12 * bfz_year():
        return bfz_si_pp_init() > 0.0
    return bfz_si_pp() >= bfz_min_si                                 # noqa: F821


def res_pp(k):
    """V(k): the guaranteed *Deckungskapital* per policy at the **start** of policy year k.

    The *gezillmerte* construction :func:`res_zill_pp` while the contract is premium-paying,
    and ``bfz_si_pp() * pu_single_prem(k)`` once it is *beitragsfrei*, the reserve of the
    reduced paid-up endowment the § 169 value bought.

    Defined at ``k = n``, where it is :func:`sum_assured` (or the paid-up sum): the closing
    reserve of the last policy year is the maturity payment itself.  That value weights no
    cash flow and exists for :func:`check_res_roll_fwd`.

    This is the model's contribution to the § 341f HGB *Deckungsrückstellung* line and is
    **not** floored at zero as the balance sheet would floor it, so the negative early
    *gezillmert* values stay visible.  ``av_sur_pp(k)`` is explicitly not part of it.
    """
    if is_paid_up(k):
        return bfz_si_pp() * pu_single_prem(k)
    return res_zill_pp(k)


def res_pp_at(k, timing):
    """The guaranteed *Deckungskapital* per policy at a point inside policy year k.

    ``BEF_PREM``
        ``res_pp(k)``, the opening reserve before the year's *Beitrag*.

    ``AFT_PREM``
        after the first-order Zillmer premium has been credited, and after any
        :func:`bfz_uplift_pp`.  The premium credited here is ``prem_zill_pp()``, a
        **first-order reserving quantity** and not the *Zahlbeitrag* of
        :func:`prem_charged_pp`, and it is credited only while the contract is
        premium-paying.

    ``AFT_INT``
        the **closing** guaranteed reserve of policy year k: the Fackler roll-forward of
        ``AFT_PREM`` at :func:`rechnungszins` with the first-order mortality released over
        the survivors,

            (V + P^Z) (1 + i1) = f q1 SD + (1 - q1) V(k+1)

        This is the ***Deckungskapital* at the allocation date** that the declared surplus
        rate multiplies, and it is computed **retrospectively** here while :func:`res_pp`
        computes the same quantity prospectively, which is what gives
        :func:`check_res_roll_fwd` its teeth.
    """
    if timing == BEF_PREM:                                           # noqa: F821
        return res_pp(k)
    if timing == AFT_PREM:                                           # noqa: F821
        prem = prem_zill_pp() if k < prem_term() and not is_paid_up(k) else 0.0
        return res_pp(k) + prem + bfz_uplift_pp(k)
    if timing == AFT_INT:                                            # noqa: F821
        q = mort_rate_at_age(age_y(k))
        si = bfz_si_pp() if is_paid_up(k) else sum_assured()
        return ((res_pp_at(k, AFT_PREM) * (1.0 + rechnungszins())    # noqa: F821
                 - rating_factor() * q * si * death_ratio()) / (1.0 - q))
    raise ValueError("invalid timing")


def pu_single_prem(k):
    """The first-order single premium at the start of year k for **one unit** of paid-up
    cover.

    ``pv_benefit_fut(k) / sum_assured()``: the present value of one euro of
    *Erlebensfallleistung* with ``death_ratio`` euros of *Todesfallleistung* over the
    remaining term, on the contract's own *Rechnungsgrundlagen der Prämienkalkulation*
    including the *Risikozuschlag*.

    It is the price at which the § 169 value buys the *beitragsfreie Versicherungssumme*
    (:func:`bfz_si_pp`), and the price at which the *Bonussystem* buys bonus sum insured
    (:func:`bonus_si_pp`).  At ``k = n`` it is exactly 1.
    """
    return pv_benefit_fut(k) / sum_assured()


def bfz_si_pp():
    """The *beitragsfreie Versicherungssumme* the § 169 value buys, in euros; 0 if never.

    ``res_guar_pp(e) / pu_single_prem(e + 1)`` with ``e = bfz_year() - 1``, the 0-based
    election year, which is what § 165 VVG prescribes: the paid-up benefit calculated by
    recognised actuarial rules on the *Rechnungsgrundlagen der Prämienkalkulation* **on the
    basis of the *Rückkaufswert* under § 169 Abs. 3 bis 5**.  So the paid-up sum inherits
    the floor, :func:`res_min_pp`, and where that exceeds the Zillmer reserve, as § 169's
    generally does, the sum bought is worth more than the reserve released, the difference
    being :func:`bfz_uplift_pp`.

    A policy in force past ``bfz_year`` has made the purchase, and this is the sum it
    bought, :func:`bfz_si_pp_init`.  Where the result falls below ``bfz_min_si``, 2 500 €
    **[std]**, the election is **not** a *Beitragsfreistellung* at all; see
    :func:`is_paid_up`.
    """
    if bfz_year() <= 0:
        return 0.0
    if duration_mth_init() >= 12 * bfz_year():
        return bfz_si_pp_init()
    e = bfz_year() - 1
    return res_guar_pp(e) / pu_single_prem(e + 1)


def bfz_uplift_pp(k):
    """The § 169 uplift credited to the reserve in the *Beitragsfreistellung* year; else 0.

    ``(res_guar_pp(k) - res_zill_pp(k+1)) * (1 - q1(k)) / (1 + i1)`` at ``k = bfz_year() -
    1``, the election year, where the election succeeds, and zero everywhere else.  It is
    the amount by which the value the paid-up sum is bought with exceeds the Zillmer reserve
    released, discounted back to the start of the election year so that it can enter
    :func:`res_pp_at` as a credit.

    It exists so that :func:`check_res_roll_fwd` **still closes in the election year**, and
    the identity it then asserts is a real one: that ``bfz_si_pp() *
    pu_single_prem(bfz_year())`` really is ``res_guar_pp(bfz_year() - 1)``, that is, that
    the paid-up purchase was made at the right price.
    """
    if bfz_year() <= 0 or k != bfz_year() - 1 or not is_paid_up(k + 1):
        return 0.0
    return ((res_guar_pp(k) - res_zill_pp(k + 1))
            * (1.0 - mort_rate_at_age(age_y(k))) / (1.0 + rechnungszins()))


def res_guar_pp(k):
    """G(k): the § 169 VVG guaranteed value at the **end** of policy year k, per policy.

    ``max(res_zill_pp(k+1), res_min_pp(k+1), 0)`` while the contract is premium-paying, and
    ``max(res_pp(k+1), 0)`` once it is *beitragsfrei*, where the floor is already inside the
    paid-up sum that was bought.  The second is also the value at the end of the election
    year of a policy already paid up at the valuation date: what its sum was bought with.

    It reads the reserves at ``k + 1`` because § 169 Abs. 3 VVG strikes the value **zum
    Schluss der laufenden Versicherungsperiode** and not at the cancellation date, and it
    takes the maximum because the *Mindestrückkaufswert* is a **floor on the value**: the
    customer gets whichever construction is higher.  It is the base of the *Stornoabzug*,
    the base of the paid-up purchase and the base of the *Bewertungsreserven* share.
    """
    if is_paid_up(k) or (bfz_si_pp_init() > 0.0 and k == bfz_year() - 1):
        return max(res_pp(k + 1), 0.0)
    return max(max(res_zill_pp(k + 1), res_min_pp(k + 1)), 0.0)


# ==========================================================================
# The Ueberschussbeteiligung


def decl_rate(k):
    """d(k): the declared *laufende Verzinsung* credited for policy year k.

    The **total** declared rate, the *Garantieverzinsung* plus the *laufende
    Zinsüberschussbeteiligung*, and not an increment over the guarantee.  2,70 % on the
    ``base`` path, one carrier's 2026 rate for its classic endowment book held level for the
    whole projection **[std]**; 1,20 % on ``low``; 0 on ``nil``.  It is
    insurer-discretionary, revisable annually and **may be zero euros**, which is why it is
    a scenario rather than an assumption.

    **On the valuation clock**: read from *surplus_rate_table.csv* at :func:`decl_year`, the
    year, counted from the valuation date, in which the policy year's credit falls, held at
    the path's last year past its end.  ``KLV_DE_S`` reads the policy year itself.  Zero for
    a year that closed before the valuation date.
    """
    if k < k_start():
        return 0.0
    s = data.scenario_no()[idx]                                      # noqa: F821
    y = min(decl_year(k), data.surplus_last_year()[s])               # noqa: F821
    return float(data.decl_rate_array()[s, y])                       # noqa: F821


def zins_ueberschuss_rate(k):
    """z(k): the interest-surplus rate in policy year k, ``max(d(k) - i1, 0)``.

    **Derived and never an input.**  A declared 2,70 % on a 1,00 % guarantee is a 1,70 pp
    credit, not 2,70 pp on top of 1,00 pp, which is the single most common way to get this
    product wrong.  The ``max`` matters on the ``nil`` scenario, where the declared rate
    falls below the guarantee: the reserve still rolls forward at the full
    :func:`rechnungszins`, so the surplus is zero and never negative.
    """
    return max(decl_rate(k) - rechnungszins(), 0.0)


def term_rate(k):
    """s(k): the *Schlussüberschussanteilsatz* credited for policy year k.

    0,40 % p.a. of the *Deckungskapital* on the ``base`` path **[std]**: **nothing in the
    corpus fixes a terminal-bonus level, for any insurer, in any year**.  It accrues on the
    same base as the interest surplus and is paid at the *Ablauf* and on death, and not on
    surrender unless ``term_surr_share`` is raised.  Read on the valuation clock, as
    :func:`decl_rate` is.
    """
    if k < k_start():
        return 0.0
    s = data.scenario_no()[idx]                                      # noqa: F821
    y = min(decl_year(k), data.surplus_last_year()[s])               # noqa: F821
    return float(data.term_rate_array()[s, y])                       # noqa: F821


def ans_rate(k):
    """a(k): the *Ansammlungszinssatz* the *Überschussguthaben* earns in policy year k.

    2,70 % on the ``base`` path, set equal to the declared rate **[std]**.  Because
    ``ans_rate > rechnungszins``, the *verzinsliche Ansammlung* out-accumulates the
    *Bonussystem* at maturity while the *Bonussystem* pays more on an early death.  Setting
    it equal to the guarantee would destroy that asymmetry.  Read on the valuation clock, as
    :func:`decl_rate` is.
    """
    if k < k_start():
        return 0.0
    s = data.scenario_no()[idx]                                      # noqa: F821
    y = min(decl_year(k), data.surplus_last_year()[s])               # noqa: F821
    return float(data.ans_rate_array()[s, y])                        # noqa: F821


def surplus_base_pp(k):
    """The *Deckungskapital* the year-k surplus rates are applied to, per policy.

    ``max(res_pp_at(k, AFT_INT), 0)``: the **closing** guaranteed reserve of the year, after
    that year's interest and mortality and before this year's surplus, the reserve
    "calculated at the allocation date", which the sources put at the *Bilanzstichtag*.

    The ``max`` is load-bearing wherever the base is negative: a positive rate on a negative
    base credits a **negative** surplus.  So a contract whose *Zillmerung* is not yet
    recovered earns no interest surplus at all, even though the § 153 VVG entitlement runs
    from inception, because there is no fund to earn on.  On the shipped tariff the guard is
    **inert**, the closing reserve being positive in the first policy year already; it is
    not at the pre-2015 40 ‰ ceiling.
    """
    return max(res_pp_at(k, AFT_INT), 0.0)                           # noqa: F821


def surplus_credit_pp(k):
    """C(k): the surplus allocated to the contract for policy year k, per policy.

    ``zins_ueberschuss_rate(k) * surplus_base_pp(k)`` from the policy year under way at the
    valuation date on.  For the year before it, whose credit the opening anniversary made,
    it is the opening column :func:`surplus_credit_pp_init`, and zero for an earlier one.

    What it is applied *to* is decided by the *Überschussverwendung*, not here: this cell is
    the amount declared, and the three systems differ in what they do with it.
    """
    if k < k_start():
        return surplus_credit_pp_init() if k == k_start() - 1 else 0.0
    return zins_ueberschuss_rate(k) * surplus_base_pp(k)


def term_bonus_pp(k):
    """S(k): the accrued *Schlussüberschussanteil* at the start of policy year k, per
    policy.

    ``S(k+1) = S(k) + term_rate(k) * surplus_base_pp(k)``, opening at
    :func:`term_bonus_pp_init`.  It is paid at the *Ablauf* and on death and **not** on
    surrender in the base run, ``term_surr_share`` being zero, the choice that does not
    invent an entitlement the sources do not describe.  It accrues but never compounds: no
    source describes interest on an accrued terminal share.
    """
    if k <= k_start():
        return term_bonus_pp_init()
    return term_bonus_pp(k - 1) + term_rate(k - 1) * surplus_base_pp(k - 1)


def av_sur_pp(k):
    """U(k): the *Überschussguthaben* per policy at the start of policy year k, in euros.

    The *verzinsliche Ansammlung* balance, opening at :func:`av_sur_pp_init`: it receives
    declared surplus and **never premium**.  There is no unit fund and no policyholder
    account fed by contributions in this product.

    **Named ``av_sur_*`` and not ``av_*``**, which across delib is the *principal* account
    balance.  This product's principal balance is a **reserve** rather than an account and
    is published as :func:`res_pp` and :func:`res_zill_pp`.  The *Überschussguthaben* is
    explicitly **not** part of the *Deckungsrückstellung*: § 341f HGB forms that provision
    *excluding verzinslich angesammelte Überschussanteile*.
    """
    if k <= k_start():
        return av_sur_pp_init()
    return av_sur_pp_at(k - 1, AFT_CREDIT)                           # noqa: F821


def av_sur_pp_at(k, timing):
    """The *Überschussguthaben* per policy at a point inside policy year k.

    ``BEF_INT``
        the opening balance, ``av_sur_pp(k)``.

    ``AFT_INT``
        after the year's *Ansammlungszins*, ``av_sur_pp(k) * (1 + ans_rate(k))``.  The
        balance earns its own interest whatever the current *Überschussverwendung* is.

    ``AFT_CREDIT``
        after this year's declared surplus has been added, which happens **only** under
        ``ansammlung``.  This is the closing balance ``av_sur_pp(k + 1)``, and it is what a
        death, maturity or surrender at the end of year k is paid on top of the guaranteed
        benefit.
    """
    if timing == BEF_INT:                                            # noqa: F821
        return av_sur_pp(k)
    if timing == AFT_INT:                                            # noqa: F821
        return av_sur_pp(k) * (1.0 + ans_rate(k))
    if timing == AFT_CREDIT:                                         # noqa: F821
        credit = (surplus_credit_pp(k)
                  if data.surplus_use_code()[idx] == ANSAMMLUNG else 0.0)  # noqa: F821
        return av_sur_pp_at(k, AFT_INT) + credit                     # noqa: F821
    raise ValueError("invalid timing")


def pols_if_y(k):
    """The policies in force when policy year k opens, or at the valuation date where that
    year is under way then.

    ``pols_if`` at ``12 k`` policy months: the weight of an annual balance, which is
    constant through the year.  Zero for a year that closed before the valuation date.
    """
    if k < k_start():
        return 0.0
    return pols_if(max(12 * k - duration_mth_init(), 0))


def av_sur(k):
    """The *Überschussguthaben* of the whole model point at the start of year k, in euros.

    ``av_sur_pp(k) * pols_if_y(k)``: the per-policy balance weighted by the in-force count
    **at the anniversary opening policy year k**, which is the quantity a portfolio roll-up
    consumes.  The balance is an annual one and so is the weight; a mid-year in-force count
    would pair a start-of-year balance with a population that has already decremented.  The
    year under way at the valuation date is weighted by the policies in force then.
    """
    return av_sur_pp(k) * pols_if_y(k)


def av_sur_at(k, timing):
    """The aggregate *Überschussguthaben* at a point inside policy year k.

    ``av_sur_pp_at(k, timing) * pols_if_y(k)``, on :func:`av_sur`'s weight.  The timings are
    :func:`av_sur_pp_at`'s.
    """
    return av_sur_pp_at(k, timing) * pols_if_y(k)


def bonus_si_pp(k):
    """Z(k): the bonus sum insured bought out of surplus, per policy, at the start of year
    k.

    ``Z(k+1) = Z(k) + surplus_credit_pp(k) / pu_single_prem(k+1)`` under the *Bonussystem*,
    opening at :func:`bonus_si_init`, and frozen there under the other two systems.

    The bonus sum is **paid-up insurance**: it raises the death benefit immediately by its
    full face amount, which is why the *Bonussystem* pays more on an early death, but it
    accumulates only at :func:`rechnungszins`, which is why the *verzinsliche Ansammlung*
    pays more at the *Ablauf*.
    """
    if k <= k_start():
        return bonus_si_init()
    add = (surplus_credit_pp(k - 1) / pu_single_prem(k)
           if data.surplus_use_code()[idx] == BONUS else 0.0)        # noqa: F821
    return bonus_si_pp(k - 1) + add


def prem_offset_pp(k):
    """The *Beitragsverrechnung* offset applied to the year-k *Zahlbeitrag*, per policy.

    ``min(surplus_credit_pp(k - 1), prem_charged_pp(k))`` under ``beitragsverrechnung`` and
    zero otherwise: **last** year's declared surplus reduces **this** year's premium, capped
    at the premium so that a larger surplus never becomes a payment to the policyholder.  In
    the policy year under way at the valuation date the credit is the one made at the
    opening anniversary, :func:`surplus_credit_pp_init`, so the bills of that year stand as
    they were struck when it began.  The first policy year has no year before it.

    **A credit that finds no bill is paid nowhere**, as in ``KLV_DE_S``: what exceeds the
    year's premium, every credit once the premiums are over, and the credit of the last
    policy year.

    What it reduces is a *Zahlbeitrag*, not a *Bruttobeitrag*: the tariff premium is
    unchanged and the offset is a **discretionary** rebate the insurer may withdraw without
    invoking § 163 VVG at all.  That is why the renewal commission is charged on
    :func:`prem_charged_pp` and not on :func:`prem_paid_pp`.
    """
    if data.surplus_use_code()[idx] != BEITRAGSVERRECHNUNG or k < 1:  # noqa: F821
        return 0.0
    return min(surplus_credit_pp(k - 1), prem_charged_pp(k))


# ==========================================================================
# The premium


def prem_charged_pp(k):
    """The **annual** *Zahlbeitrag* charged per policy in policy year k, before any offset.

    ``prem_gross_pp() * prem_freq_load()`` while ``k < prem_term()`` **and** the contract is
    not *beitragsfrei*; zero otherwise.  ``m`` premiums fall in years ``k = 0 .. m - 1``,
    which is the 0-based reading of "payable over the *Beitragszahlungsdauer*".  An annual
    amount: ``phi`` loads the year's *Bruttobeitrag* once, and what is collected in a month
    is :func:`prem_charged_inst_pp`.
    """
    if k < prem_term() and not is_paid_up(k):
        return prem_gross_pp() * prem_freq_load()
    return 0.0


def prem_paid_pp(k):
    """The **annual** *Zahlbeitrag* actually paid per policy in year k, after the offset.

    ``prem_charged_pp(k) - prem_offset_pp(k)``.  It differs from :func:`prem_charged_pp`
    only under ``beitragsverrechnung``, and the difference is a policyholder rebate rather
    than a price change, which is why the two are separate cells and why the commission
    reads the first of them.
    """
    return prem_charged_pp(k) - prem_offset_pp(k)


def prem_cycle():
    """Months between premium instalments: 12 annual, 6 half-yearly, 3 quarterly, 1 monthly.

    ``12 // instalments()``, arithmetic of the elected *Zahlweise* rather than an
    assumption.
    """
    return 12 // instalments()


def prem_due(t):
    """Whether a premium instalment falls due at the **beginning** of month t.

    ``duration_mth(t) % prem_cycle() == 0`` inside cover: the instalment cycle starts at
    issue.  An annual payer is due in the first month of every policy year and nowhere else;
    a *monthly* payer is due in every month.

    **This is what the ``echt`` / ``unecht`` distinction is about.**  Under ``unecht`` the
    *Versicherungsperiode* remains the year and the twelve payments are instalments of an
    annual premium, which is exactly what the *Ratenzahlungszuschlag* compensates; under
    ``echt`` the period is genuinely monthly and no loading applies.  Model points 4 and 5
    are the same monthly contract, and only the *Ratenzahlungszuschlag* separates them.
    """
    return is_active(t) and duration_mth(t) % prem_cycle() == 0


def prem_charged_inst_pp(t):
    """The *Zahlbeitrag* instalment **charged** in month t before any offset, or zero.

    ``prem_charged_pp(duration(t)) / instalments()`` where :func:`prem_due` makes one due.
    The instalments of a policy year therefore sum to exactly that year's annual charge, the
    loading included: ``phi`` multiplies the annual amount once and the division into
    instalments is what it pays for.  Loading each instalment again charges it twice.

    This, and not :func:`prem_inst_pp`, is the base of the renewal commission: under
    *Beitragsverrechnung* the intermediary is paid on the tariff premium, the surplus offset
    being a policyholder rebate.
    """
    return prem_charged_pp(duration(t)) / instalments() if prem_due(t) else 0.0


def prem_inst_pp(t):
    """The *Zahlbeitrag* instalment actually **collected** in month t, or zero.

    ``prem_paid_pp(duration(t)) / instalments()`` where :func:`prem_due` makes one due: the
    year's premium net of the *Beitragsverrechnung* offset, divided into the elected number
    of instalments.  Formed from the annual amount so that the offset is spread over the
    year's instalments exactly as the charge is, and the two cannot fall on different
    cycles.
    """
    return prem_paid_pp(duration(t)) / instalments() if prem_due(t) else 0.0


def premiums(t):
    """*Beitrag* income at the **beginning** of month t, an inflow.

    ``prem_inst_pp(t) * pols_if(t)``: the instalment the elected *Zahlweise* makes due this
    month, weighted by the in-force entering it.  An annual payer contributes the whole
    year's *Beitrag* in the first month of the policy year and nothing in the other eleven;
    a monthly payer contributes a twelfth each month on a block that has already lost lives,
    which is where the premium-cessation rule bites.

    **Not** further multiplied by ``(1 - qm)``: decrements fall at the end of the month, so
    a life that dies or surrenders in it has already paid that month's instalment, and
    applying the premium-cessation rule again here charges it twice.
    """
    return prem_inst_pp(t) * pols_if(t)


# ==========================================================================
# The decrements


def lapse_rate(t):
    """w(t): the **annual** surrender rate of the policy year containing month t.

    From *lapse_table.csv* by the contractual, 1-based :func:`policy_year`, held at the
    table's last row past its end, and **[std]** throughout: 5,0 % in policy years 1 and 2,
    3,5 % in 3 to 8, 2,0 % in 9 to 11, **6,0 % in policy year 12** and 2,5 % from 13.  The
    *shape* is the one thing the evidence supports: the income-tax half-income rule needs
    twelve years and age 60 or 62, so surrenders are suppressed approaching duration 12 and
    spike at it.  The **levels are not sourced**: the only German data are market aggregates
    that are neither endowment-specific nor by duration, and the headline one counts
    conversions to *beitragsfrei* as well as surrenders, so calibrating a surrender
    decrement to it double-counts.

    Two overrides.  **Zero through the whole final policy year**: its end is the *Ablauf*,
    so the survivors leave as a maturity, and unlike a term cover this is a real payment
    decision, a surrender paying the § 169 value while a maturity pays the sum insured plus
    surplus.  **1.0 in the year a *Beitragsfreistellung* election fails the
    *Mindestversicherungsleistung* test**, where § 165 VVG turns the election into a
    surrender and the whole cohort leaves; that override is a statutory consequence and not
    a behavioural rate, and it is the only place the table is departed from.

    :func:`lapse_rate_mth` is what the recursion applies, and it is where the election
    year's 1.0 is placed on the anniversary rather than spread.  Zero outside cover.
    """
    if not is_active(t) or duration(t) >= policy_term() - 1:
        return 0.0
    if bfz_fails() and duration(t) == bfz_year() - 1:
        return 1.0
    y = min(policy_year(t), data.lapse_last_year())                  # noqa: F821
    return float(data.lapse_rate_array()[y])                         # noqa: F821


def bfz_fails():
    """Whether a *Beitragsfreistellung* was elected and **failed** the minimum-sum test.

    ``bfz_year() > 0 and not is_paid_up(bfz_year())``: the election was made and the
    *beitragsfreie Versicherungssumme* it bought fell short of ``bfz_min_si``, so § 165 VVG
    obliges the insurer to pay the § 169 value instead and the election **becomes a
    surrender**.  Named because two cells need the same test and read it at different
    arguments: :func:`lapse_rate` at a month, :func:`is_paid_up` at a policy year.  Model
    point 12 is the failing cell.
    """
    return bfz_year() > 0 and not is_paid_up(bfz_year())


def lapse_rate_mth(t):
    """wm(t): the surrender rate applied at the **end** of month t, after the mortality one.

    ``1 - (1 - w(t))^(1/12)`` on the policy year's annual rate **[std]**, derived
    geometrically and not by dividing by twelve, so that twelve months of it compound back
    to exactly that rate.

    **One month is excepted, and it is a statutory event rather than a rate.**  Where a
    *Beitragsfreistellung* election fails the *Mindestversicherungsleistung* test, § 165 VVG
    turns it into a surrender, and the election falls at the **end** of the election policy
    year, not spread across it.  So the whole cohort leaves in that year's last month and
    nowhere else.  Spreading an annual rate of 1.0 geometrically would put the entire cohort
    out in the year's **first** month, eleven months before the election it models.

    A failed election at the *Ablauf* itself, ``bfz_year()`` equal to :func:`policy_term`,
    meets the final year's zero in :func:`lapse_rate` and not here, as in ``KLV_DE_S``: the
    cohort then leaves twice, as a surrender and as a maturity, and
    :func:`check_pols_roll_fwd` and :func:`check_decrement_closure` are False.
    """
    if is_active(t) and bfz_fails() and duration(t) == bfz_year() - 1:
        return 1.0 if is_anniv(t) else 0.0
    return 1.0 - (1.0 - lapse_rate(t)) ** (1.0 / 12.0)


def storno_rate(k):
    """sigma(k): the *Stornoabzug* rate on a surrender in policy year k.

    10 % of the guaranteed value in policy years 1 to 5, 7,5 % in 6 to 10, 5 % in 11 to 15
    and 2,5 % from 16 **[std]**, by the contractual, 1-based policy year
    :func:`policy_year_y`, against an observed range of 5 % to 20 % of the *Deckungskapital*
    from **one carrier**, under collective action and a BGH remittal.

    § 169 Abs. 5 VVG permits a deduction only where it is *vereinbart*, *beziffert* and
    *angemessen*, and a deduction for *noch nicht getilgte Abschluss- und Vertriebskosten*
    is unwirksam, which is what stops an insurer recovering through the deduction what the
    five-year spreading denies it.  It bites on the **guaranteed value only**; see
    :func:`surr_value_pp`.
    """
    y = min(policy_year_y(k), data.lapse_last_year())                # noqa: F821
    return float(data.storno_rate_array()[y])                        # noqa: F821


def pols_if(t):
    """l(t): the number of policies in force at time t, the count that weights row t.

    ``pols_if_at(t, BEF_DECR)``: the count carried in from month t - 1 plus month t's new
    business, before month t's decrements.  On a point issued at ``t = 0`` that is exactly
    ``KLV_DE_S``'s ``pols_if``, the count at the start of the month.  Zero outside cover:
    the cohort that reaches the *Ablauf* leaves through :func:`pols_maturity`.

    Both monthly rates compound back to their policy year's annual rate, so twelve months of
    the recursion collapse to ``l(t + 12) = l(t) (1 - q) (1 - w)``.  A contract made
    *beitragsfrei* stays here: § 165 VVG keeps it in force with a reduced sum insured, and
    only a *Kündigung* removes it.
    """
    return pols_if_at(t, BEF_DECR)                                   # noqa: F821


def pols_if_at(t, timing):
    """The number of policies in force in month t, at the instant ``timing`` names.

    ``BEF_NB``
        The count carried in from month t - 1, before month t's new business.  At
        :func:`t_entry`, the first month on the books, it is :func:`pols_if_init`, the count
        in force at the valuation date.  Zero outside cover, so the survivors of the last
        covered month leave as :func:`pols_maturity`.

    ``BEF_DECR``
        That count plus :func:`pols_new_biz`: what weights month t, :func:`pols_if`.

    ``AFT_MORT``
        After the mortality decrement, ``l(t) (1 - qm(t))``.  This is the population the
        surrender rate is taken from **and** the population that matures in the last covered
        month, which is why the two exits cannot both be applied to it there.

    ``AFT_LAPSE``
        After the surrenders, the count month t + 1 opens with.  Through the final policy
        year :func:`lapse_rate` is zero, so in the last covered month this equals
        :func:`pols_maturity`.

    ``BEF_NB`` takes month t - 1's two decrements off itself, in ``KLV_DE_S``'s order, so
    that the chain of calls from month t back to :func:`t_entry` is one cell a month: a
    compiled model runs that chain on the C stack.
    """
    if timing == BEF_NB:                                             # noqa: F821
        if not is_active(t):
            return 0.0
        if t == t_entry():
            return pols_if_init()
        n = pols_if_at(t - 1, BEF_NB) + pols_new_biz(t - 1)          # noqa: F821
        return n * (1.0 - mort_rate_mth(t - 1)) * (1.0 - lapse_rate_mth(t - 1))
    if timing == BEF_DECR:                                           # noqa: F821
        return pols_if_at(t, BEF_NB) + pols_new_biz(t)               # noqa: F821
    if timing == AFT_MORT:                                           # noqa: F821
        return pols_if(t) * (1.0 - mort_rate_mth(t))
    if timing == AFT_LAPSE:                                          # noqa: F821
        return pols_if_at(t, AFT_MORT) * (1.0 - lapse_rate_mth(t))   # noqa: F821
    raise ValueError("invalid timing")


def pols_new_biz(t):
    """Number of policies issued in month t: ``policy_count()`` where ``duration_mth(t)`` is
    0.

    ``t = 0`` for a point issued at the valuation date, ``t = k`` for one issued ``k``
    months later.  A point already in force at the valuation date has none.
    """
    return policy_count() if is_active(t) and duration_mth(t) == 0 else 0.0


def pols_death(t):
    """l(t) qm(t): expected deaths in month t, claimed at the **end** of the month.

    On the **best-estimate monthly** mortality, not the first-order one.  The decedent has
    already paid whatever instalment fell due in advance at the start of that month, which
    is what "premiums cease on death" means on a grid with premiums in advance.
    """
    return pols_if(t) * mort_rate_mth(t)


def pols_lapse(t):
    """Expected surrenders at the end of month t, from the survivors of that month's
    mortality.

    ``pols_if_at(t, AFT_MORT) * lapse_rate_mth(t)``.  They are paid :func:`surr_value_pp`,
    which on this product is a real and often large amount, unlike a term cover, where a
    lapse pays nothing.  Zero through the final policy year, where the survivors leave as a
    maturity instead.
    """
    return pols_if_at(t, AFT_MORT) * lapse_rate_mth(t)               # noqa: F821


def pols_maturity(t):
    """Policies reaching the *Ablauf* at the end of the last covered month,
    ``duration_mth(t)`` one below :func:`end_mth`; zero in every other.

    The survivors of that month's mortality, all of them, because :func:`lapse_rate` is zero
    through the whole final policy year.  They take the *Erlebensfallleistung*.
    """
    if duration_mth(t) != end_mth() - 1:
        return 0.0
    return pols_if_at(t, AFT_MORT)                                   # noqa: F821


def pols_exit_cum(t):
    """The policies that have left by the end of month t: deaths, surrenders and maturities
    since :func:`t_entry`.

    The running sum behind :func:`check_decrement_closure_resid`; ``KLV_DE_S`` sums the
    exits afresh in every month.  Zero outside cover.
    """
    if not is_active(t):
        return 0.0
    before = pols_exit_cum(t - 1) if t > t_entry() else 0.0
    return before + (pols_death(t) + pols_lapse(t) + pols_maturity(t))


# ==========================================================================
# The benefits


def av_sur_close_pp(t):
    """The *Überschussguthaben* per policy **standing at the end of month t**, in euros.

    ``av_sur_pp(duration(t) + 1)`` in an anniversary month and ``av_sur_pp(duration(t))`` in
    every other: the balance a claim leaving at the end of that month is actually paid.
    Zero outside cover.

    **This is the rule for every time-varying benefit leg of this model.**  The
    *Überschussdeklaration* is an annual act: § 153 VVG's entitlement is settled once a
    year, the rates are declared for a *Versicherungsjahr* and the credit lands at the
    anniversary.  A death or surrender in March is therefore paid the balance that was
    standing at the last anniversary, not the one the coming anniversary will produce.

    The documented alternative, a *pro rata temporis* accrual that credits a twelfth of the
    year's declared surplus in each month, is a **variant and not the base**: no retrieved
    German wording describes one, and adopting it would put an unsourced accrual rule inside
    the benefit.  It would reconcile at the anniversary just as exactly, so only the sources
    decide between them.
    """
    if not is_active(t):
        return 0.0
    k = duration(t)
    return av_sur_pp(k + 1) if is_anniv(t) else av_sur_pp(k)


def bonus_si_close_pp(t):
    """The bonus sum insured per policy standing at the end of month t, in euros.

    ``bonus_si_pp(duration(t) + 1)`` in an anniversary month and
    ``bonus_si_pp(duration(t))`` otherwise, on :func:`av_sur_close_pp`'s rule: the
    *Bonussystem* buys its paid-up cover out of the year's declared surplus, so the purchase
    falls at the anniversary too.
    """
    if not is_active(t):
        return 0.0
    k = duration(t)
    return bonus_si_pp(k + 1) if is_anniv(t) else bonus_si_pp(k)


def term_bonus_close_pp(t):
    """The accrued *Schlussüberschussanteil* per policy at the end of month t, in euros.

    ``term_bonus_pp(duration(t) + 1)`` in an anniversary month and
    ``term_bonus_pp(duration(t))`` otherwise.  The *Schlussüberschussanteilsatz* is declared
    for a *Versicherungsjahr* and accrues on that year's closing *Deckungskapital*, so it
    lands at the anniversary like the rest.
    """
    if not is_active(t):
        return 0.0
    k = duration(t)
    return term_bonus_pp(k + 1) if is_anniv(t) else term_bonus_pp(k)


def res_guar_close_pp(t):
    """G(t): the § 169 VVG guaranteed value **standing at the end of month t**, per policy.

    ``res_guar_pp(duration(t))`` in an anniversary month and
    ``res_guar_pp(duration(t) - 1)`` in every other: the value struck at the **last**
    anniversary, which is what an administration system holds and what a mid-year surrender
    is quoted.  Zero outside cover.

    § 169 Abs. 3 VVG strikes the value "zum Schluss der laufenden Versicherungsperiode", and
    § 12 VVG makes that period follow the *Zahlweise*, so on a monthly-paying contract the
    statute would strike it monthly.  **The model does not, and says so rather than
    interpolating**: a monthly § 169 value needs a monthly *Deckungskapital*, and the tariff
    defines the *Rechnungsgrundlagen der Prämienkalkulation* on an annual *Rechnungszins*
    and an annual first-order table.

    In the first eleven months of the contract the value is the one at issue, the larger of
    the two constructions at ``k = 0`` floored at zero, which on a *gezillmert* contract is
    exactly zero: a surrender inside the first policy year is paid the accumulated
    *Überschussguthaben* and nothing guaranteed, which is the consumer fact this product is
    best known for.  ``KLV_DE_S`` reads it as ``res_guar_pp(-1)``; a compiled cell takes no
    negative policy year.
    """
    if not is_active(t):
        return 0.0
    k = duration(t)
    if is_anniv(t):
        return res_guar_pp(k)
    if k > 0:
        return res_guar_pp(k - 1)
    return max(max(res_zill_pp(0), res_min_pp(0)), 0.0)


def benefit_full_pp(t):
    """The full death benefit per claim in month t, before the § 161 VVG substitution.

    The guaranteed *Todesfallleistung* plus **the three surplus balances standing at the end
    of the month**: the *Überschussguthaben*, the bonus sum insured and the accrued
    *Schlussüberschussanteil*, each through the closing rule of :func:`av_sur_close_pp`.
    The surplus is added to the death benefit whole: the two benefits of a *gemischte
    Versicherung* differ only in their guaranteed leg.  Zero outside cover.

    The guaranteed leg carries no timing question at all: it is a **sum**, not a balance.  A
    *beitragsfrei* contract's is ``bfz_si_pp() * death_ratio()`` instead of ``sum_death()``.
    """
    if not is_active(t):
        return 0.0
    si = bfz_si_pp() if is_paid_up(duration(t)) else sum_assured()
    return (si * death_ratio() + av_sur_close_pp(t)
            + bonus_si_close_pp(t) + term_bonus_close_pp(t))


def benefit_death_pp(t):
    """What a death claim in month t actually pays, per claim, in euros.

    :func:`benefit_full_pp` from policy year 4 (``duration(t) >= 3``) onwards.  In policy
    years 1 to 3, the **first thirty-six months from issue**, the § 161 VVG *Selbsttötung*
    rule applies to a share ``suicide_share`` of deaths: the insurer is *leistungsfrei*
    **and must nevertheless pay the *Rückkaufswert* including *Überschussanteile* under
    § 169**.  The German rule is a benefit **substitution**, not a forfeiture, materially
    unlike art. L. 132-7 of the French code, where the cover is of no effect in the first
    year and there is no surrender value to fall back on.

    The window is measured in whole years from conclusion, on the policy clock, so a policy
    past it at the valuation date never re-enters it and one inside it serves out the rest.

    ``suicide_share = 0.02`` **[std]** stands for "about one death in fifty inside the
    window is an excluded suicide"; no source gives a suicide share of deaths at any age.
    Setting it to zero is a defensible variant.  Paying **nil** on the excluded share is
    not.
    """
    if is_active(t) and duration(t) < 3:
        return ((1.0 - suicide_share) * benefit_full_pp(t)           # noqa: F821
                + suicide_share * surr_value_pp(t))                  # noqa: F821
    return benefit_full_pp(t)


def benefit_maturity_pp(t):
    """What the *Ablauf* pays per surviving policy at the end of the last covered month,
    ``duration_mth(t)`` one below :func:`end_mth`; zero in every other.

    The guaranteed *Erlebensfallleistung* plus the three surplus balances, plus the
    *Beteiligung an den Bewertungsreserven* at ``bwr_rate`` on the guaranteed value.  The
    last covered month **is** an anniversary month, so every closing balance here is the
    year's closing one.

    ``bwr_rate = 0`` in the base run **[std]**: § 153 Abs. 3 VVG allocates half the
    *Bewertungsreserven* determined on termination, but § 139 VAG permits participation only
    to the extent they exceed the *Sicherungsbedarf* arising from contracts with an interest
    guarantee, and that need has routinely exhausted them.  The parameter exists so the
    reasoning is visible and reversible.

    A *beitragsfrei* contract matures on ``bfz_si_pp()`` in place of :func:`sum_assured`.
    """
    if duration_mth(t) != end_mth() - 1:
        return 0.0
    si = bfz_si_pp() if is_paid_up(duration(t)) else sum_assured()
    return (si + av_sur_close_pp(t) + bonus_si_close_pp(t)
            + term_bonus_close_pp(t)
            + bwr_rate * res_guar_close_pp(t))                       # noqa: F821


def surr_value_pp(t):
    """RK(t): the *Rückkaufswert* payable per policy on a surrender at the end of month t.

    ``res_guar_close_pp(t) * (1 - storno_rate(duration(t))) + av_sur_close_pp(t) +
    term_surr_share * term_bonus_close_pp(t)``: every leg struck on the balance standing at
    the end of the month of exit, which is the rule :func:`av_sur_close_pp` states.  Zero
    outside cover.

    The ***Stornoabzug* bites on the guaranteed value alone**: the published deduction is a
    percentage of the *Deckungskapital*, so the accumulated *Überschussguthaben* passes
    through undeducted.  Its band is a **policy-year** band and steps on the anniversary.
    ``term_surr_share = 0`` in the base run, the accrued *Schlussüberschussanteil* being
    payable at the *Ablauf* and on death and not on surrender; the parameter is exposed
    rather than hard-coded because that choice would move surrender values most.

    This is also what a § 161 VVG suicide inside three years is paid, and what a failed
    *Beitragsfreistellung* election is paid under § 165 VVG, the latter falling in the
    election year's last month, where the closing rule makes it the year's own § 169 value.
    """
    if not is_active(t):
        return 0.0
    return (res_guar_close_pp(t) * (1.0 - storno_rate(duration(t)))
            + av_sur_close_pp(t)
            + term_surr_share * term_bonus_close_pp(t))              # noqa: F821


# ==========================================================================
# The cash flows


def claims(t, kind):
    """Benefit outgo in month t, by kind.

    ``DEATH``
        ``pols_death(t) * benefit_death_pp(t)``: the guaranteed *Todesfallleistung* plus the
        surplus balances standing at the end of the month, with the § 161 VVG substitution
        of the *Rückkaufswert* on the suicide share in the first thirty-six policy months.

    ``MATURITY``
        ``pols_maturity(t) * benefit_maturity_pp(t)``, nil except in the last covered month:
        the *Erlebensfallleistung* plus the surplus balances.

    ``LAPSE``
        ``pols_lapse(t) * surr_value_pp(t)``: the *Rückkaufswert*.  Unlike a
        *Risikolebensversicherung*, where a lapse pays nothing, this is a real and often
        large outflow, and in the last month the distinction between it and a maturity
        decides a payment rather than only a label.

    ``ALL``
        the three together, ``KLV_DE_S``'s ``claims(t)``.
    """
    if kind == ALL:                                                  # noqa: F821
        return claims(t, DEATH) + claims(t, MATURITY) + claims(t, LAPSE)  # noqa: F821
    if kind == DEATH:                                                # noqa: F821
        return pols_death(t) * benefit_death_pp(t)
    if kind == MATURITY:                                             # noqa: F821
        return pols_maturity(t) * benefit_maturity_pp(t)
    if kind == LAPSE:                                                # noqa: F821
        return pols_lapse(t) * surr_value_pp(t)
    raise ValueError("invalid kind")


def claim_expenses(t):
    """The claim handling expense on the month's exits **[std]**.

    120 € per death, maturity or surrender claim, uninflated.  Named separately because it
    is the only expense line that scales with **claims** rather than with policies, and it
    is inside :func:`expenses`.
    """
    return claim_expense() * (pols_death(t) + pols_lapse(t) + pols_maturity(t))


def inflation_factor(t):
    """The expense inflation factor of month t: ``(1 + expense_infl) ** (t // 12)``
    **[std]**.

    On the **valuation** clock: ``t`` counts months from the valuation date, so the
    maintenance expense is in valuation-date euros whatever the policy's age, and every
    point of a block inflates alike, stepping each year after the valuation date.
    ``KLV_DE_S`` takes a policy year and inflates from issue; on a point issued at ``t = 0``
    the two are the same.  1,8 % p.a. is a placeholder.
    """
    return (1.0 + expense_infl()) ** (t // 12)


def expenses_pp(t):
    """The per-policy expense in **month** t, in euros, excluding claim handling **[std]**.

    The 300 € acquisition expense in the month of issue, ``duration_mth(t) == 0``, a single
    amount rather than a twelfth of one, plus **one twelfth** of the 45 € annual maintenance
    expense, inflated to the year the month falls in, borne by the in-force of **each
    month**.  A policy in force incurred its acquisition expense long ago.  Zero outside
    cover.

    All levels are placeholders: **no charge level of any kind was established for any
    German carrier**, and the levels shipped are sized so that the first-year acquisition
    outgo modestly exceeds what the *Zillmerung* recovers, so that the anchor cell carries
    the new-business strain a real German endowment carries.
    """
    if not is_active(t):
        return 0.0
    acq = acq_expense() if duration_mth(t) == 0 else 0.0
    return acq + maint_expense() / 12.0 * inflation_factor(t)


def expenses(t):
    """Total insurer expense outgo in month t, **excluding commission** **[std]**.

    ``expenses_pp(t) * pols_if(t) + claim_expenses(t)``.  :func:`commissions` is a separate
    line, so the six flow columns of :func:`result_cf` sum to :func:`net_cf` rather than
    double-counting the commission.  Whichever convention a model takes, taking both at once
    is the error.
    """
    return expenses_pp(t) * pols_if(t) + claim_expenses(t)


def commissions(t):
    """Commission outgo in month t **[std]**, excluded from :func:`expenses`.

    2,5 % of the *Beitragssumme* on the policies issued in the month, :func:`pols_new_biz`,
    a single amount anchored to the 25 ‰ § 4 DeckRV ceiling and to one carrier's reported
    25 ‰; plus a 1,5 % *Bestandsprovision* on each *Bruttobeitrag* **instalment** from the
    second **policy** year on.  So a policy in force past its first anniversary pays it from
    ``t = 0``.  ``KLV_DE_S`` counts the years of its frame instead, and leaves its in-force
    point's first projected year without one.

    The **rate** is a policy-year rate and steps on the anniversary; the **base** is the
    instalment actually charged, so a fractionated payer earns the renewal commission in
    instalments too.  It is charged on :func:`prem_charged_inst_pp` and **not** on
    :func:`prem_inst_pp`: under *Beitragsverrechnung* the intermediary is paid on the tariff
    premium, the surplus offset being a policyholder rebate rather than a price reduction.
    """
    init = comm_init_rate() * beitragssumme() * pols_new_biz(t)
    renew = (comm_renew_rate() * prem_charged_inst_pp(t) * pols_if(t)
             if duration(t) >= 1 else 0.0)
    return init + renew


def net_cf(t):
    """The net liability cash flow of month t, **income positive** and undiscounted.

    *Beiträge* less death, maturity and surrender claims, less expenses, less commission,
    each subtracted exactly once, :func:`expenses` excluding commission by construction.

    The shape to expect on the anchor cell is a **first year that very nearly washes**,
    +320,89 €, the year's *Beitrag* of 2 004,04 € almost exactly meeting the 1 252,53 €
    initial commission plus the 300 € acquisition expense; then margins of the order of a
    thousand euros a year that decay as the cohort lapses; then a single very large negative
    year at the *Ablauf*, -28 172,76 €.  The new-business strain of this product sits in the
    **reserve**, which opens at -1 252,53 €, and not in the cash flow.
    """
    return (premiums(t) - claims(t, DEATH) - claims(t, MATURITY)     # noqa: F821
            - claims(t, LAPSE) - expenses(t) - commissions(t))       # noqa: F821


def liability_cf(t):
    """The same stream as :func:`net_cf`, outgo positive: ``-net_cf(t)`` exactly.

    The orientation a valuation layer consumes: a Solvency II best estimate is
    ``sum v(t) * liability_cf(t)`` over the relevant risk-free term structure, plus a risk
    margin.  Published as a column of :func:`result_cf` so the sign convention is verifiable
    in the frame rather than only in prose.
    """
    return -net_cf(t)


# ==========================================================================
# The published check_* identities


def check_net_cf_resid(t):
    """The cash flow statement residual in month t; zero everywhere.

    :func:`net_cf`, which takes the claims kind by kind, less the statement rebuilt from
    their total: a kind that is in the cash flow and not in the total, or the other way
    round, shows here.  ``KLV_DE_S`` rebuilds it from :func:`result_cf`'s row; a compiled
    cell cannot read a report, so this reads the cells the report prints, and a test holds
    the two together.

    The commission is subtracted **once**: :func:`expenses` excludes it.
    """
    return net_cf(t) - (premiums(t) - claims(t, ALL) - expenses(t)   # noqa: F821
                        - commissions(t))


def check_net_cf():
    """True when the cash flow statement reconciles in every projected month.

    Within ``roll_fwd_tol`` of the sum insured, for each policy the point stands for;
    :func:`check_net_cf_resid` gives the signed residual of the month that failed.
    """
    n = proj_len()
    tol = roll_fwd_tol * max(sum_assured(), 1.0) * max(policy_count(), 1.0)  # noqa: F821
    for t in range(n):
        if not abs(check_net_cf_resid(t)) <= tol:
            return False
    return True


def check_pols_roll_fwd_resid(t):
    """The in-force roll-forward residual in month t; zero everywhere.

    ``pols_if(t)`` less the count carried into month t + 1, ``pols_if_at(t + 1, BEF_NB)``,
    less the month's deaths, surrenders and maturities.  The recursion multiplies
    ``(1 - q)(1 - w)`` while the exits are formed separately, so the two agree by algebra
    when, and only when, every one of them is read at the same ``t``.  What it catches is a
    **misindexed recursion**, and in the last month a maturity count that is not exactly the
    cohort that survived to it.
    """
    return (pols_if(t) - pols_if_at(t + 1, BEF_NB)                   # noqa: F821
            - pols_death(t) - pols_lapse(t) - pols_maturity(t))


def check_pols_roll_fwd():
    """True when the in-force roll-forward closes in every projected month.

    Within ``roll_fwd_tol`` of the point's count; :func:`check_pols_roll_fwd_resid` gives
    the signed residual of the month that failed.
    """
    n = proj_len()
    tol = roll_fwd_tol * max(policy_count(), 1.0)                    # noqa: F821
    for t in range(n):
        if not abs(check_pols_roll_fwd_resid(t)) <= tol:
            return False
    return True


def check_decrement_closure_resid(t):
    """The cumulative decrement-closure residual at the end of month t; zero.

    Deaths plus surrenders plus maturities up to ``t``, :func:`pols_exit_cum`, plus the
    survivors carried into ``t + 1``, less the policies that have entered: all of them from
    :func:`t_entry` on.  It is built by **direct summation over the exit cells**, which is
    what makes it more than the telescope of :func:`check_pols_roll_fwd`: it catches a wrong
    starting cohort, an exit counted in two places, and a maturity that double-counts the
    final year's surrenders.
    """
    entered = policy_count() if is_active(t) else 0.0
    return pols_exit_cum(t) + pols_if_at(t + 1, BEF_NB) - entered    # noqa: F821


def check_decrement_closure():
    """True when deaths, surrenders, maturities and survivors account for the whole cohort.

    In every projected month, within ``roll_fwd_tol`` of the point's count.  In the last one
    it is the closure identity: the three exit streams sum to :func:`policy_count` exactly.
    """
    n = proj_len()
    tol = roll_fwd_tol * max(policy_count(), 1.0)                    # noqa: F821
    for t in range(n):
        if not abs(check_decrement_closure_resid(t)) <= tol:
            return False
    return True


def check_res_roll_fwd_resid(k):
    """The *Deckungskapital* roll-forward residual in **policy year** k; zero everywhere.

    ``res_pp_at(k, AFT_INT) - res_pp(k + 1)``: the Fackler recursion

        (V(k) + P^Z + uplift) (1 + i1) = f q1(k) SD + (1 - q1(k)) V(k+1)

    computed **retrospectively** on the left and **prospectively** on the right.  This is
    the strongest single check in the model: it proves that the premium, the first-order
    mortality, the interest rate and the prospective reserve formula are mutually
    consistent, and it fails on a *Risikozuschlag* applied to the survivorship, a Zillmer
    premium amortised over the wrong annuity, a reserve read at the wrong duration, and an
    *abgekürzte Beitragszahlungsdauer* that keeps crediting a premium after it has stopped.

    In the *Beitragsfreistellung* year the identity it asserts is a different one, which
    :func:`bfz_uplift_pp` is defined to close, and there it says that the paid-up sum was
    bought at exactly the § 169 value.
    """
    return res_pp_at(k, AFT_INT) - res_pp(k + 1)                     # noqa: F821


def check_res_roll_fwd():
    """True when the guaranteed reserve rolls forward in every projected policy year.

    From the one under way at the valuation date on, within ``roll_fwd_tol`` of the sum
    insured.
    """
    proj_len()
    tol = roll_fwd_tol * max(sum_assured(), 1.0)                     # noqa: F821
    for k in range(k_start(), policy_term()):
        if not abs(check_res_roll_fwd_resid(k)) <= tol:
            return False
    return True


def check_surplus_roll_fwd_resid(k):
    """The active *Überschussverwendung* ledger's residual in **policy year** k; zero.

    Under ``ansammlung``, ``av_sur_pp(k+1) - [av_sur_pp(k) (1 + a(k)) + C(k)]``; under
    ``bonus``, ``bonus_si_pp(k+1) - [bonus_si_pp(k) + C(k) / pu_single_prem(k+1)]``; under
    ``beitragsverrechnung``, ``prem_offset_pp(k) - min(C(k-1), prem_charged_pp(k))``.

    One check for three ledgers, because exactly one of them is live on any model point, and
    a model that credits the same surplus to two of them fails here rather than quietly
    paying it twice.
    """
    if data.surplus_use_code()[idx] == ANSAMMLUNG:                   # noqa: F821
        return (av_sur_pp(k + 1)
                - (av_sur_pp(k) * (1.0 + ans_rate(k)) + surplus_credit_pp(k)))
    if data.surplus_use_code()[idx] == BONUS:                        # noqa: F821
        return (bonus_si_pp(k + 1)
                - (bonus_si_pp(k) + surplus_credit_pp(k) / pu_single_prem(k + 1)))
    credit = surplus_credit_pp(k - 1) if k >= 1 else 0.0
    return prem_offset_pp(k) - min(credit, prem_charged_pp(k))


def check_surplus_roll_fwd():
    """True when the live surplus ledger closes in every projected policy year.

    From the one under way at the valuation date on, within ``roll_fwd_tol`` of the sum
    insured.
    """
    proj_len()
    tol = roll_fwd_tol * max(sum_assured(), 1.0)                     # noqa: F821
    for k in range(k_start(), policy_term()):
        if not abs(check_surplus_roll_fwd_resid(k)) <= tol:
            return False
    return True


def check_surr_floor_resid(k):
    """The surrender floor's residual in **policy year** k; zero everywhere.

    The sum of four one-sided violations, each of which can only be negative:
    ``res_guar_pp(k)`` below :func:`res_zill_pp` at ``k + 1``, below :func:`res_min_pp` at
    ``k + 1``, below zero, and the *Rückkaufswert* payable at that year's anniversary,
    ``surr_value_pp(anniv_mth(k))``, below zero.  The two reserve comparisons are made only
    while the contract is premium-paying: once it is *beitragsfrei* the premium-paying
    constructions describe a contract that no longer exists, and the floor is already inside
    the paid-up sum that was bought.

    Near-trivial by construction, since :func:`res_guar_pp` is that maximum, and published
    because the rule is then written twice, so the two disagree if either is edited.  What
    it guards against is the specific and tempting error of publishing the Zillmer reserve
    alone as the surrender value, which understates it at essentially every duration on a
    *gezillmert* contract.
    """
    r = min(res_guar_pp(k), 0.0) + min(surr_value_pp(anniv_mth(k)), 0.0)
    if not is_paid_up(k):
        r += min(res_guar_pp(k) - res_zill_pp(k + 1), 0.0)
        r += min(res_guar_pp(k) - res_min_pp(k + 1), 0.0)
    return r


def check_surr_floor():
    """True when the floor under the surrender value holds in every projected policy year.

    From the one under way at the valuation date on, within ``roll_fwd_tol`` of the sum
    insured.  The *Rückkaufswert* is also checked non-negative in **every month** by
    :func:`check_surr_nonneg`.
    """
    proj_len()
    tol = roll_fwd_tol * max(sum_assured(), 1.0)                     # noqa: F821
    for k in range(k_start(), policy_term()):
        if not abs(check_surr_floor_resid(k)) <= tol:
            return False
    return True


def check_surr_nonneg_resid(t):
    """``min(surr_value_pp(t), 0)``: the *Rückkaufswert* payable in month t, one-sided.

    Zero everywhere.  The eleven months between two anniversaries are paid on the **last**
    anniversary's § 169 value (:func:`res_guar_close_pp`), and in the first eleven months of
    a *gezillmert* contract that is exactly zero.  A model that subtracted a *Stornoabzug*
    from a zero guaranteed value and forgot the *Überschussguthaben* could go negative.
    This says it does not.
    """
    return min(surr_value_pp(t), 0.0)


def check_surr_nonneg():
    """True when the *Rückkaufswert* is non-negative in every projected month."""
    n = proj_len()
    tol = roll_fwd_tol * max(sum_assured(), 1.0)                     # noqa: F821
    for t in range(n):
        if not abs(check_surr_nonneg_resid(t)) <= tol:
            return False
    return True


def check_equivalence_resid(t):
    """The first-order pricing equivalence residual; the same value at every month t.

    ``B (1 - beta) a_m - alpha BS - pv_benefit_1st - gamma SE a_n``.  It does not depend on
    ``t``, the equivalence being struck once, at issue, and it carries the argument only so
    that every ``check_*`` in this library has the same shape.

    Note that it charges ``alpha_rate() * beitragssumme()`` and **not** :func:`alpha_cost`:
    the acquisition cost is in the premium whether or not the contract is zillmered, which
    is why a *gezillmerte* and a non-*gezillmerte* edition of one tariff cost the same.

    On a policy in force it is the distance, in present value at issue, of the premium the
    extract gives from the one the contract's own basis strikes: the rounding to the cent, a
    policy fee, or a loading *cost_table.csv* does not hold.
    """
    return (prem_gross_pp() * (1.0 - beta_rate()) * ann_due_prem_1st()
            - alpha_rate() * beitragssumme()
            - pv_benefit_1st()
            - gamma_rate() * sum_assured() * ann_due_term_1st())


def check_equivalence():
    """True when the first-order pricing equivalence closes.

    Within ``roll_fwd_tol`` of the sum insured, on a point whose premium this model strikes.
    It is what makes :func:`prem_gross_pp` a derived quantity rather than an asserted one,
    and it is the only check that would fail if the *Beitragssumme* were formed on the
    loaded *Zahlbeitrag* instead of on the *Bruttobeitrag*.

    True on a policy in force, whose premium is given and not derived, and so carries at
    least its rounding to the cent; :func:`check_equivalence_resid` says how far it lies.
    """
    n = proj_len()
    if duration_mth_init() > 0:
        return True
    tol = roll_fwd_tol * max(sum_assured(), 1.0)                     # noqa: F821
    for t in range(n):
        if not abs(check_equivalence_resid(t)) <= tol:
            return False
    return True


def check_rechnungszins_cap_resid(t):
    """The § 2 DeckRV ceiling residual; zero unless the guarantee exceeds the cohort's cap.

    ``min(hrz_max() - rechnungszins(), 0)``, the same value at every ``t``.  A **parameter
    invariant rather than a roll-forward identity**, and it lives in the model rather than
    in a build script because a German model point's cohort *is* an assumption: a 4,00 %
    guarantee on a 2026 issue year is not a stress, it is a data error.
    """
    return min(hrz_max() - rechnungszins(), 0.0)


def check_rechnungszins_cap():
    """True when the contract's *Rechnungszins* is within its cohort's
    *Höchstrechnungszins*; :func:`check_rechnungszins_cap_resid` gives the signed shortfall.
    """
    n = proj_len()
    for t in range(n):
        if not abs(check_rechnungszins_cap_resid(t)) <= roll_fwd_tol:  # noqa: F821
            return False
    return True


def check_zillmer_cap_resid(t):
    """The § 4 DeckRV ceiling residual; zero unless the *Zillmersatz* exceeds the cohort's
    cap.

    ``min(zillmer_max() - alpha_rate(), 0) + min(zillmer_max() * beitragssumme() -
    alpha_cost(), 0)``, the same value at every ``t``: the rate against the ceiling and the
    zillmered amount against the ceiling applied to the *Beitragssumme*.

    It is asserted **separately** from :func:`check_surr_floor` on purpose.  § 4 DeckRV caps
    **how much** may be zillmered at all, a cap on the *charge*, while § 169 Abs. 3 VVG
    fixes **how** the acquisition cost is spread for the surrender floor, a floor on the
    *value*.  Conflating the two is a documented failure mode.
    """
    return (min(zillmer_max() - alpha_rate(), 0.0)
            + min(zillmer_max() * beitragssumme() - alpha_cost(), 0.0))


def check_zillmer_cap():
    """True when the *Zillmersatz* is within its cohort's *Höchstzillmersatz*;
    :func:`check_zillmer_cap_resid` gives the signed shortfall."""
    n = proj_len()
    tol = roll_fwd_tol * max(sum_assured(), 1.0)                     # noqa: F821
    for t in range(n):
        if not abs(check_zillmer_cap_resid(t)) <= tol:
            return False
    return True


# ==========================================================================
# Result frames


def result_cf():
    """Result table of cash flows, one row per month ``t = 0 .. proj_len() - 1``.

    Row 0 is the valuation month for every model point, so the frames of a block line up and
    sum row by row.  A point issued after the valuation date has zeros until its issue
    month.  ``pols_if`` is the count that weights every cash flow on the same row.
    ``expenses`` **excludes** commission, so the six flow columns

        premiums, claims_death, claims_maturity, claims_lapse, expenses, commissions

    sum to ``net_cf`` with no double count, which is what :func:`check_net_cf` asserts.
    ``liability_cf`` is ``net_cf`` outgo-positive.

    ``premiums`` is the instalment **collected in the month**, so on an annual *Zahlweise*
    eleven rows in twelve carry a zero there; :func:`result_cf_annual` sums the frame into
    policy years.  The *Ablauf* falls at the end of the last month and **there is no
    ``t = proj_len()`` row**.
    """
    ts = list(range(proj_len()))
    return pd.DataFrame(                                             # noqa: F821
        {
            "pols_if": [pols_if(t) for t in ts],
            "premiums": [premiums(t) for t in ts],
            "claims_death": [claims(t, DEATH) for t in ts],          # noqa: F821
            "claims_maturity": [claims(t, MATURITY) for t in ts],    # noqa: F821
            "claims_lapse": [claims(t, LAPSE) for t in ts],          # noqa: F821
            "expenses": [expenses(t) for t in ts],
            "commissions": [commissions(t) for t in ts],
            "net_cf": [net_cf(t) for t in ts],
            "liability_cf": [liability_cf(t) for t in ts],
        },
        index=pd.Index(ts, name="t"),                                # noqa: F821
    )


def result_cf_annual():
    """:func:`result_cf` summed into policy years, indexed by the 1-based ``policy_year``.

    Every cash flow column is the total of the year's months in the frame, and ``pols_if``
    is the count in its first month in the frame.  The months before issue belong to no
    policy year and are left out.  On a point issued at ``t = 0`` every year is whole and
    the table is ``KLV_DE_S``'s; a point in force may open part-way through a policy year,
    and its first row then holds the rest of that year only.
    """
    df = result_cf()
    df = df.loc[[t for t in df.index if is_active(t)]]
    years = pd.Index([policy_year(t) for t in df.index], name="policy_year")  # noqa: F821
    out = df.drop(columns="pols_if").groupby(years).sum()
    out.insert(0, "pols_if", df["pols_if"].groupby(years).first())
    return out


def result_surplus():
    """Result table of the surplus machinery and the reserves, indexed by ``policy_year``.

    One row per policy year, from the one under way at the valuation date to the *Ablauf*.
    ``decl_rate``, ``zins_ueberschuss_rate``, ``surplus_base_pp``, ``surplus_credit_pp``,
    ``res_pp``, ``av_sur_pp`` and ``term_bonus_pp`` are annual **state** and move once a
    year; publishing them monthly would repeat each value twelve times and invite a reader
    to think a *Deckungskapital* accrues through the year.  ``surr_value_pp`` is the
    *Rückkaufswert* payable at that policy year's **anniversary**,
    ``surr_value_pp(anniv_mth(k))``; what a mid-year surrender is paid is in
    :func:`result_cf` through :func:`res_guar_close_pp`, and is smaller.

    They are state, not cash flow, which is why they are published here rather than in
    :func:`result_cf`: a cash flow statement whose columns do not all sum to its bottom line
    is a statement a reader has to know which columns to skip.

    Read the first rows of this frame beside the first rows of :func:`result_cf_annual` and
    the product is visible in two numbers.  On new business ``res_pp`` opens at
    ``-alpha_cost()``, the whole of the *Zillmerung*, unrecovered, while
    ``surplus_credit_pp`` is struck on the year's *closing* reserve and is therefore small
    but positive from the first year.  The gap between the two columns in the early
    durations is the entire economics of a German endowment's first years.
    """
    proj_len()
    ks = list(range(k_start(), policy_term()))
    return pd.DataFrame(                                             # noqa: F821
        {
            "decl_rate": [decl_rate(k) for k in ks],
            "zins_ueberschuss_rate": [zins_ueberschuss_rate(k) for k in ks],
            "surplus_base_pp": [surplus_base_pp(k) for k in ks],
            "surplus_credit_pp": [surplus_credit_pp(k) for k in ks],
            "res_pp": [res_pp(k) for k in ks],
            "av_sur_pp": [av_sur_pp(k) for k in ks],
            "term_bonus_pp": [term_bonus_pp(k) for k in ks],
            "surr_value_pp": [surr_value_pp(anniv_mth(k)) for k in ks],
        },
        index=pd.Index([policy_year_y(k) for k in ks], name="policy_year"),  # noqa: F821
    )


# ---------------------------------------------------------------------------
# References

data = ("Interface", ("..", "Data"), "auto")

idx = 0

BEF_NB = 0

BEF_DECR = 1

AFT_MORT = 2

AFT_LAPSE = 3

DEATH = 0

MATURITY = 1

LAPSE = 2

ALL = 3

BEF_PREM = 0

AFT_PREM = 1

BEF_INT = 2

AFT_INT = 3

AFT_CREDIT = 4

M = 0

F = 1

ANSAMMLUNG = 0

BONUS = 1

BEITRAGSVERRECHNUNG = 2

issue_age_min = 18

issue_age_max = 60

policy_term_max = 40

mort_be_factor = 0.75

suicide_share = 0.02

bfz_min_si = 2500.0

term_surr_share = 0.0

bwr_rate = 0.0

beta_shock = 0.0

lapse_gap_a = 0.0

ref_rate = 0.03

unisex_share = 0.5

roll_fwd_tol = 1e-10

pd = ("Module", "pandas")
