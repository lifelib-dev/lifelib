# modelx: pseudo-python
# This file is part of a modelx model.
# It can be imported as a Python module, but functions defined herein
# are model formulas and may not be executable as standard Python.

"""The by-policy projection of the :mod:`~.FRV_DE_SEC` model; holds all formulas.

The Space is parameterized by ``idx``, the position of a model point in the table and in
every :mod:`~.FRV_DE_SEC.Data` vector, as ``basiclife.BasicTerm_SC`` is: ``Projection[5]``
is an ItemSpace projecting the table's sixth row, model point 6, ninety-six months in force
at the valuation date, and :func:`point_id` is its label::

    >>> Projection[5].result_cf()          # one row per month from the valuation date
    >>> Projection[5].result_fund()        # the unit fund and the rates behind it
    >>> Projection[5].point_id()           # 6, the row's point_id

This is :mod:`~.FRV_DE_S` taught to run in force at a valuation date, as lifelib's
``basiclife.BasicTerm_SE`` extends ``basiclife.BasicTerm_S``, and then made to compile, as
``basiclife.BasicTerm_SC`` is made from ``basiclife.BasicTerm_S``. A formula of
:mod:`~.FRV_DE_S` is rewritten where it depends on where the projection starts, where it
must answer for a month outside cover, or where C cannot run what it holds; every other is
:mod:`~.FRV_DE_S`'s own. ``products/fondsgebundene_rentenversicherung/model-sec.md`` lists
the rewritten cells with the reason for each, and :mod:`~.FRV_DE_S`'s docstrings argue the
product: the units the insurer guarantees and their value it does not, what is withheld from
a premium and what is cancelled out of the fund, the two mortality bases and the wedge
between them, the *Beitragsrückgewähr* and the *Rückkaufswert* that is the *Fondsguthaben*.

.. rubric:: Input data

Inputs are **external files**: plain CSVs living in the model folder's parent directory,
``products/fondsgebundene_rentenversicherung/``, read at run time rather than stored inside
the model. The model folder therefore holds nothing but formulas — no ``_data/``, no IOSpec,
no embedded values — so a diff of the model shows logic changes only, and an input can be
edited or swapped without rewriting the model. The consequence worth knowing: **the model is
not portable on its own.** Copying the ``FRV_DE_SEC`` folder without its parent's CSVs
produces a model that reads and then fails on first evaluation.

No cell here but :func:`model_point`, a reporting cell, reads a DataFrame, and the label
accessors read through it. Every other reads :mod:`~.FRV_DE_SEC.Data`'s vectors and arrays,
one element at a time: a model point's attribute at its position,
``data.entry_age()[idx]``, a table at the integers that key it. ``Data``'s docstring lists
the files, the vectors and what is checked.

.. rubric:: Naming

Cells names follow lifelib's ``basiclife.BasicTerm_S`` and ``savings.CashValue_SE``, and
:mod:`~.FRV_DE_S`. What running in force adds is named as ``basiclife.BasicTerm_SE`` names
it: ``policy_count``, ``pols_new_biz``, ``pols_if_at`` with its ``BEF_NB`` timing, and
``is_active``; :func:`duration_mth_init`, :func:`t_entry` and :func:`end_mth` are this
library's. An amount carried into the valuation date ends ``_init``.

.. rubric:: Two clocks

``t`` counts months from the **valuation date**, 0-based: ``t = 0`` is the valuation month
for every model point, however old the policy, period ``t`` runs from time ``t`` to time
``t + 1``, and the frame is ``t = 0 .. proj_len() - 1``. Row ``t`` is the same month for
every point, so the frames of a block line up and sum row by row.

``duration_mth(t)`` counts **policy months** from issue: ``duration_mth_init() + t``, where
:func:`duration_mth_init`, read from the model point, is the policy months **begun before
the valuation date**, so that month 0 is the first to begin on it or after it. It is 120 for
a policy whose tenth anniversary is the valuation date, and that anniversary's premium is
month 0's; 121 for one whose tenth anniversary was two weeks before it, and an annual
payer's next premium falls at ``t = 11``; 1 for one issued two weeks before it, its first
premium and its acquisition cost behind it; 0 for one issued on it and ``-k`` for one issued
``k`` months later. The clock is :mod:`~.FRV_DE_S`'s ``t``, and everything contractual reads
it: :func:`policy_year` and :func:`age`, and through them the mortality, the lapse table
with its tax step and the *Beitragsdynamik*; the cycle, the term and the
*Beitragsfreistellung* of the premium; the *Zuzahlung* and the *Teilentnahme*; the months
the acquisition charge is spread over; the *Ablaufmanagement* glide; the issue expense and
the *Abschlussprovision*; and the last month, in which nobody surrenders.

Two inputs read the valuation clock instead. The **fund's return** does, at
:func:`scenario_year`, ``t // 12 + 1``: *fund_scenario_table.csv* holds paths of the market,
and the market's next year is the same year for every policy of a block. And **expense
inflation** does, in :func:`expense_maint_pp`, so that the maintenance expense is in
valuation-date euros for every point alike. :mod:`~.FRV_DE_S` reads the first at the
contract's own policy year and inflates the second from issue. On a point issued at
``t = 0`` the two clocks are one, and there every cell the two models share agrees in every
month of the frame.

.. rubric:: Counts

``pols_if(t)`` is the count that weights row ``t``: ``pols_if_at(t, BEF_DECR)``, the count
carried in from ``t - 1`` (``BEF_NB``) plus the month's new business, :func:`pols_new_biz`,
before the month's decrements. A point in force at the valuation date opens with
:func:`pols_if_init`, its ``policy_count``; one issued at or after it opens with none, and
takes its ``policy_count`` as new business in its issue month. Nothing is counted outside
cover (:func:`is_active`): before issue, and before the valuation date on a policy in force,
every count, and so every cash flow, is zero.

.. rubric:: What a policy in force brings with it

Three amounts a policy in force carries into month 0 are read from its model point in
:mod:`~.FRV_DE_S`'s own columns. :func:`unit_price_init` and :func:`units_init` are its
*Fondsguthaben*, the price of a unit and the units held. :func:`cum_prem_init` is the
premiums it has paid, which the *Beitragsrückgewähr* returns and the dynamic lapse compares
the fund with.

Two more are terms the contract was concluded on, which today's inputs cannot give back.
:func:`charge_acq_pp_init` is the instalment of the acquisition charge, struck at issue on
the premiums payable then: a premium cut since, or a step of the *Beitragsdynamik* declined,
leaves it where it was. :func:`lapse_tax_age_init` is the year of life the tax law of its
day asks it to have completed, on which the lapse rate steps up: 62 today, 60 for a contract
of 2005 to 2011, and none for an older one.

What it has paid of the acquisition charge is not among them, because no cash flow reads it:
the instalments still due follow from the policy month. :func:`cum_charge_acq_pp` counts the
charge from the valuation date on, as :mod:`~.FRV_DE_S` counts it on its own point in force.

Its tariff comes with it by name. ``charge_id`` and ``rentenfaktor_id`` point at the charge
scale and the *Rentenfaktoren* the contract was written on, so a tariff added to those files
for new business moves no policy in force. The *Abschlussprovision* and the issue expense of
a policy in force are spent, and fall on :func:`pols_new_biz` alone.

A column no cash flow of a policy reads need not be filled for it: the *Beitrag* and its
frequency once the premiums are over, the terms of a death benefit it does not have, a
*Zuzahlung* it has made, the premiums paid where nothing returns them, the instalment once
the last is paid. ``Data`` says which.

.. rubric:: The unit fund, one cell a month

:mod:`~.FRV_DE_S` carries the fund from one month to the next through five cells: the units
held, and the four balances inside the month they came from. A compiled model runs such a
chain on the C stack, so here :func:`units_pp` takes the month before's charges off itself,
in :mod:`~.FRV_DE_S`'s order and to its last bit, and the chain is one cell a month.
:func:`av_pp_at` reads the four balances of a month from the units that open it.

Within the month nothing is circular. The guaranteed minimum and the *riskiertes Kapital*
are measured on the fund **before** the month's *Risikobeitrag*, and the *Risikobeitrag* is
then priced on them.

.. rubric:: net_cf is the non-unit stream

Every benefit this contract pays before *Rentenbeginn* is funded by cancelling the
policyholder's **own** units, so a gross presentation would count the same money twice::

    net_cf(t) = charge_acq(t) + charge_admin_prem(t) + charge_admin_fund(t)
                + charge_policy_fee(t) + charge_risk(t) + stornoabzug(t)
                - expenses(t) - commissions(t) - death_strain(t)

Charges in, expenses, commission and the death strain out. What moves through the unit fund
is published beside it in :func:`result_cf` and excluded from it, and
:func:`check_benefit_funding` asserts that those columns net exactly. :mod:`~.FRV_DE_S`
argues the convention.

.. rubric:: Codes

What :mod:`~.FRV_DE_S` spells as text, a timing, a kind or the shape of the death benefit,
is here an int Reference named as the text it replaces, so that every cell takes and returns
C numbers. A call site reads as it did, less the quotes: ``claims(t, DEATH)``.

===========  =====  ================================================================
Reference    Value  Meaning
===========  =====  ================================================================
BEF_NB       0      :func:`pols_if_at`: the count carried in from month t - 1
BEF_DECR     1      :func:`pols_if_at`: that count plus month t's new business;
                    :func:`av_pp_at`: the closing balance, less the *Risikobeitrag*
AFT_DEATH    2      :func:`pols_if_at`: after the month's deaths, before its lapses
AFT_DECR     3      :func:`pols_if_at`: after deaths and lapses
BEF_CHARGE   4      :func:`av_pp_at`: after the premium and the month's return
AFT_CHARGE   5      :func:`av_pp_at`: less the fund-based charge and *Stückkosten*
AFT_WD       6      :func:`av_pp_at`: less any *Teilentnahme*
DEATH        0      :func:`claims`: the *Todesfallleistung*
LAPSE        1      :func:`claims`: the *Rückkaufswert*
MATURITY     2      :func:`claims`: the *Fondsguthaben* at *Rentenbeginn*
ALL          3      :func:`claims`: the three together
FUND         0      ``Data.db_form_code``: the *Fondsguthaben* itself
PREM_RETURN  1      ``Data.db_form_code``: the *Beitragsrückgewähr*
PCT_FUND     2      ``Data.db_form_code``: a multiple of the *Fondsguthaben*
SUM_ASSURED  3      ``Data.db_form_code``: a fixed minimum
===========  =====  ================================================================

.. rubric:: Reporting cells

:func:`model_point`, the label accessors, which return the model point's text as the table
spells it, and the reports :func:`result_cf` and :func:`result_fund` return Python values,
for a reader and for the comparison with :mod:`~.FRV_DE_S`. No cell but these calls them, so
they stay Python when the model compiles, and every other cell returns a C ``bint``,
``long long`` or ``double``.

.. rubric:: Symbols

=========================  ===============================  ==============================
Notes symbol               Cells                            Meaning
=========================  ===============================  ==============================
(none)                     point_id()                       The model point's label
(none)                     policy_count()                   Policies the point stands for
t                          duration_mth(t)                  The notes' month index
t0                         duration_mth_init()              Policy months begun before the
                                                            valuation date
n                          end_mth()                        Policy months to Rentenbeginn
(frame)                    proj_len()                       Months from the valuation date
                                                            to Rentenbeginn
(none)                     t_entry()                        First month on the books
(none)                     is_active(t)                     Whether t is inside cover
(none)                     basis_ok()                       Whether the References can be
                                                            run on
(none)                     prem_charges_ok()                Whether each Beitrag covers the
                                                            charges taken from it
y(t)                       policy_year(t)                   1-based contractual label
x(t)                       age(t)                           Attained age in month t
(none)                     scenario_year(t)                 1-based year of the market
                                                            path, from the valuation date
(none)                     is_einmal()                      Whether one Einmalbeitrag pays
S                          beitragssumme()                  Sum of premiums payable
B(t)                       prem_pp(t)                       Gross Beitrag due in month t
Z(t)                       topup_pp(t)                      Zuzahlung in month t
d(t)                       dynamik_factor(t)                Beitragsdynamik factor
alpha(t)                   charge_acq_pp(t)                 Acquisition charge in month t
(instalment)               acq_instalment_pp(),             One instalment of it, struck at
                           charge_acq_pp_init()             issue
(ledger)                   cum_charge_acq_pp(t)             Acquisition charge since the
                                                            valuation date
beta B(t)                  charge_admin_prem_pp(t)          Premium-based admin charge
A(t)                       prem_to_av_pp(t)                 Anlagebeitrag, what buys units
C(t)                       cum_prem_pp(t),                  Cumulative gross premiums paid,
                           cum_prem_init()                  and before the valuation date
p(t)                       unit_price(t)                    Anteilspreis at the END of t
p_open(t)                  unit_price_open(t),              Anteilspreis at the START of t,
                           unit_price_init()                and of the first month
i(t)                       fund_return_net_mth(t)           Monthly return net of the TER
(scenario)                 fund_return_gross_ann(t)         Gross annual return
(scenario)                 fund_ter_ann(t)                  Fund TER, netted off the return
u(t)                       units_pp(t), units_init()        Units at the START of t, and of
                                                            the first month
du(t)                      units_bought_pp(t)               Units bought with A(t)
(cancellations)            units_cancelled_pp(t)            Units cancelled for charges
F(t)                       av_pp(t)                         Fondsguthaben, u(t) p_open(t)
F_tau(t)                   av_pp_at(t, timing)              BEF_CHARGE / AFT_CHARGE /
                                                            AFT_WD / BEF_DECR
(in force)                 av_at(t, timing)                 av_pp_at(t, timing) pols_if(t)
gamma_m                    gamma_rate_mth()                 gamma_rate_ann() / 12
gamma_m F(t)               charge_admin_fund_pp(t)          Fund-based admin charge
SK                         charge_policy_fee_pp(t)          Stueckkosten
W(t)                       withdrawals_pp(t)                Teilentnahme
D(t)                       db_floor_pp(t)                   Guaranteed minimum benefit
K(t)                       nar_pp(t)                        Riskiertes Kapital
(none)                     db_pp(t)                         What a death claim pays
q_I(t)                     mort_rate_tariff_mth(t)          First-order monthly death rate
q(t)                       mort_rate_mth(t)                 Second-order monthly death rate
f                          mort_be_factor                   0.75; q(t) = f q_I(t)
(table)                    lapse_rate_base(t)               Table lapse rate
(tax)                      lapse_tax_step(t)                x 2.5 in the threshold year
(tax age)                  lapse_tax_age(),                 Year of life the tax law asks
                           lapse_tax_age_init()             to be completed; 62 at issue
w(t)                       lapse_rate_mth(t)                Monthly lapse rate; w(n-1) = 0
l(t)                       pols_if(t)                       In force weighting month t
l(t)(1-q), l(t+1)          pols_if_at(t, timing)            BEF_NB / BEF_DECR / AFT_DEATH /
                                                            AFT_DECR
l(t0)                      pols_if_init()                   In force at the valuation date
(none)                     pols_new_biz(t)                  Policies issued in month t
sigma                      stornoabzug_rate()               Stornoabzug rate
R_g, R_c, R                rentenfaktor_guar(),             Euro of monthly annuity per
                           rentenfaktor_curr(),             10 000 EUR of Fondsguthaben
                           rentenfaktor_applied()
(none)                     av_maturity_pp()                 Fondsguthaben at Rentenbeginn
(none)                     annuity_mth_pp()                 The monthly annuity it buys
net_cf(t)                  net_cf(t)                        Non-unit flow, income positive
liability_cf(t)            liability_cf(t)                  The same, outgo positive
=========================  ===============================  ==============================

.. rubric:: Sign convention

:func:`net_cf` is **income positive**, the library-wide sign, and :func:`liability_cf`
publishes the same stream outgo-positive, ``liability_cf(t) = -net_cf(t)`` exactly.
``expenses`` **excludes** ``commissions``, as in :mod:`~.FRV_DE_S`.
"""

from modelx.serialize.jsonvalues import *

_formula = lambda idx: None

_bases = []

_allow_none = None

_spaces = []

# ---------------------------------------------------------------------------
# Cells

# ----------------------------------------  the model point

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
    """The insured's sex, M or F.  **Reporting only — it must not enter pricing.**

    German life tariffs are unisex for contracts written from 21 December 2012, so
    neither :func:`mort_rate_tariff_at_age` nor :func:`rentenfaktor_guar` reads this
    cells: both are indexed by age alone.  It is carried because a *Standmitteilung*
    reports it and because a reserving basis may still be sex-specific even where the
    tariff may not be.  No formula reads it, so the refusal of any other text is this
    cell's own.
    """
    v = model_point()["sex"]
    if v not in ("M", "F"):
        raise ValueError(f"point_id {point_id()}: sex must be M or F, not {v}")
    return v


def entry_age():
    """Age last birthday at inception.

    The age at issue, not at the valuation date: ``age(0)`` is the attained age then.  It
    steps at each policy anniversary, so the attained age in the last projected month is
    ``annuity_age() - 1``.
    """
    return int(data.entry_age()[idx])                                # noqa: F821


def annuity_age():
    """Age at *Rentenbeginn*.

    It fixes :func:`end_mth` and it is the row read from ``rentenfaktor_table.csv`` —
    **not** ``age(proj_len() - 1)``, which is one lower because the annuity begins at the
    end of the last projected month.
    """
    return int(data.annuity_age()[idx])                              # noqa: F821


def prem_form():
    """The premium form, ``laufend`` (recurring) or ``einmal`` (single), as the table spells
    it.

    A reporting cell: the projection reads :func:`is_einmal`, and ``Data.is_einmal`` checks
    it.
    """
    return model_point()["prem_form"]


def is_einmal():
    """Whether the contract is paid by one *Einmalbeitrag*, ``prem_form`` ``einmal``.

    The two forms differ in more than the number of instalments.  An *Einmalbeitrag* has no
    *Beitragssumme* to zillmer against and no five-year spreading to obey, so its
    acquisition charge is the *Zuzahlungskosten* rate levied once on receipt, which is
    what :func:`charge_acq_total` returns for it.
    """
    return bool(data.is_einmal()[idx] == 1)                          # noqa: F821


def prem_pp_base():
    """The *Beitrag* the policy states, per instalment, at the level of policy year 1.

    It **already contains** whatever *Ratenzahlungszuschlag* the tariff applied for paying
    more often than annually, so nothing in this model loads it again — re-applying the
    fractionation loading is a listed pitfall.  :func:`prem_pp` is what is actually due in
    a given month, after the frequency, the premium term, any *Beitragsfreistellung* and
    any *Beitragsdynamik*.

    On a policy in force it has only to give the premiums still to come.  One that has
    declined a step of its *Beitragsdynamik*, or had its *Beitrag* cut, states its present
    *Beitrag* over ``dynamik_factor(0)``; the instalment of its acquisition charge does not
    follow, being :func:`charge_acq_pp_init`.  A policy with no premium left to pay need not
    state one: a blank is NaN here, and no cash flow reads it.
    """
    return float(data.prem_pp()[idx])                                # noqa: F821


def prem_mode_months():
    """Payment frequency in months: 1, 3, 6 or 12.

    It decides both which policy months carry a premium and how many acquisition
    instalments the sixty-month window holds — 60 monthly, 20 quarterly, 10 half-yearly, 5
    annual.  0 where the table leaves it blank, on a policy with no premium left to pay.
    """
    return int(data.prem_mode_months()[idx])                         # noqa: F821


def prem_term_y():
    """Premium-paying term in years from issue, on a recurring premium.

    It caps both the premium stream and the acquisition window: a two-year premium term
    spreads the acquisition charge over 24 months, not 60.
    """
    return int(data.prem_term_y()[idx])                              # noqa: F821


def dynamik_rate():
    """*Beitragsdynamik*: the contractual annual premium increase; 0 when off.

    **[std]** at 3 % on the one policy that carries it — no carrier's dynamic step was
    established.  It raises the premium and therefore the *Anlagebeitrag*, but it does
    **not** raise :func:`beitragssumme`, because a real tariff re-zillmers each accepted
    increment over its own sixty months and an increment cannot be assumed at inception.
    """
    return float(data.dynamik_rate()[idx])                           # noqa: F821


def pup_month():
    """The 0-based policy month from which the contract is *beitragsfrei*; 0 = never.

    On the policy clock: model point 7 goes paid-up in its 121st month, and model point 18,
    the same policy 150 months in force, is paid-up when its projection opens.  **Zero is
    the "never" sentinel**, not the inception month — a contract *beitragsfrei* from
    inception is not a contract, so nothing is lost by spending the value that way.

    *Beitragsfreistellung* is a **model point election** on this chassis, not a cohort
    decrement.  From ``pup_month`` the premium and the charges withheld from it stop, while
    the fund-based charges, the *Stückkosten* and the *Risikobeitrag* continue by unit
    cancellation — which is why a paid-up unit-linked contract decays.
    """
    return int(data.pup_month()[idx])                                # noqa: F821


def db_form():
    """The *Todesfallleistung* shape, ``fund``, ``prem_return``, ``pct_fund`` or
    ``sum_assured``, as the table spells it.

    The four shapes German insurers use, in ascending order of the risk they impose:
    the fund itself (no net amount at risk, no *Risikobeitrag* at all), *Beitragsrückgewähr*
    (the composite, and the only shape with any corroboration in this library's corpus), a
    percentage of the fund, and a fixed *garantierte Mindesttodesfallleistung*.  A
    reporting cell: the projection reads ``Data.db_form_code``.
    """
    return model_point()["db_form"]


def db_pct():
    """The multiple of the *Fondsguthaben* used by the ``pct_fund`` death benefit.

    **[std]** at 1.10 on the policies that carry it, chosen to give a positive net amount
    at risk that grows with the fund rather than vanishing as the *Beitragsrückgewähr* one
    does.  Commonly quoted market values are 100 %, 105 % and 110 %; none was established.
    Read on that benefit alone.
    """
    return float(data.db_pct()[idx])                                 # noqa: F821


def sum_assured():
    """The *garantierte Mindesttodesfallleistung* used by the ``sum_assured`` death benefit.

    **[std]** at 40 000 EUR on the one policy that carries it, chosen large enough that the
    net amount at risk stays positive over a decaying paid-up fund.  This is the shape that
    turns the contract into a savings-plus-term-cover package and the one whose risk charge
    grows without limit as the fund falls.  Read on that benefit alone.
    """
    return float(data.sum_assured()[idx])                            # noqa: F821


def charge_id():
    """The key into *charge_table.csv* naming this policy's charge scale, as the table
    spells it: a reporting cell."""
    return model_point()["charge_id"]


def scenario_id():
    """The key into *fund_scenario_table.csv* naming this policy's return path, as the table
    spells it: a reporting cell."""
    return model_point()["scenario_id"]


def rentenfaktor_id():
    """The key into *rentenfaktor_table.csv* naming this policy's conversion factors, as the
    table spells it: a reporting cell."""
    return model_point()["rentenfaktor_id"]


def unit_price_init():
    """The *Anteilspreis* the point opens at, ``unit_price_open(t_entry())``.

    That of month 0 on a policy in force, the price a *Standmitteilung* would report; that
    of its issue on any other, where 100.00 EUR on every shipped policy makes the unit
    counts readable.
    """
    return float(data.unit_price_init()[idx])                        # noqa: F821


def units_init():
    """*Anteileinheiten* that open month 0; 0 on a policy not in force.

    On model point 6, 190.0 units at 118.40 EUR — a *Fondsguthaben* of 22 496,00 EUR
    against 24 000,00 EUR of premiums paid, so the policy opens with a positive net amount
    at risk and a live *Risikobeitrag*.  A policy valued inside a policy month brings them
    net of the charges the end of that month still takes, which no month of the frame does.
    0 on a policy in force is a fund its charges have used up.
    """
    return float(data.units_init()[idx])                             # noqa: F821


def cum_prem_init():
    """Gross premiums paid before the valuation date — the *Beitragsrückgewähr* base.

    Seeds :func:`cum_prem_pp`; 0 on a policy not in force.  Getting it wrong would silently
    mis-state the death benefit for the whole remaining term, so ``Data`` refuses a policy
    in force without it where the benefit returns the premiums, and :func:`proj_len` where
    the dynamic lapse is on.  A policy whose cash flows do not read it may leave it blank,
    which is NaN here.
    """
    return float(data.cum_prem_init()[idx])                          # noqa: F821


def charge_acq_pp_init():
    """What each premium still inside the acquisition window gives up to the acquisition
    charge, as struck at issue: the instalment of a policy in force,
    :func:`acq_instalment_pp`.

    30,00 EUR on model point 14, a sixtieth of its 1 800,00, and 630,00 EUR on point 17, a
    fifth of its 3 150,00.  A column, because the premiums it was struck on may have changed
    since; 0 on a *Nettotarif*, which takes none.  A policy with no instalment left to pay
    may leave it blank, which is NaN here.
    """
    return float(data.charge_acq_pp_init()[idx])                     # noqa: F821


def lapse_tax_age_init():
    """The year of life the tax law asks a policy in force to have completed: 62, 60 or 0,
    :func:`lapse_tax_age`.

    A column, because it is the law of the day the contract was concluded.  A policy whose
    tax step can no longer come may leave it blank, which is 0 here.
    """
    return int(data.lapse_tax_age_init()[idx])                       # noqa: F821


def topup_month():
    """The 0-based policy month of a *Zuzahlung*; 0 = none.

    On the policy clock: model point 9 tops up in its 121st month, and model point 20, the
    same policy 130 months in force, has done so.  **Zero is the "none" sentinel** rather
    than the inception month, a *Zuzahlung* at inception being indistinguishable from a
    larger first *Beitrag*.
    """
    return int(data.topup_month()[idx])                              # noqa: F821


def topup_amount():
    """The *Zuzahlung* — an additional single premium into an existing contract.

    It buys units like a premium, pays its own *Zuzahlungskosten* and no
    *beitragsbezogene* charge, and raises the *Beitragsrückgewähr* base.  It does **not**
    raise :func:`beitragssumme`, for the same reason a *Beitragsdynamik* increment does
    not.
    """
    return float(data.topup_amount()[idx])                           # noqa: F821


def wd_month():
    """The 0-based policy month of a *Teilentnahme*; 0 = none.

    On the policy clock: model point 9 withdraws in its 241st month, and model point 20,
    the same policy 130 months in force, 110 months after the valuation date.  **Zero is
    the "none" sentinel** rather than the inception month.
    """
    return int(data.wd_month()[idx])                                 # noqa: F821


def wd_amount():
    """The *Teilentnahme* — a partial withdrawal during the *Aufschubzeit*.

    An owner election, not a claim, so it is published as :func:`withdrawals` and never as
    ``claims_wd``.  It is a partial surrender with a partial surrender's tax consequences,
    and it is settled by cancelling units at the closing *Anteilspreis*.
    """
    return float(data.wd_amount()[idx])                              # noqa: F821


def ablauf_flag():
    """Whether *Ablaufmanagement* — the de-risking glide before *Rentenbeginn* — is on.

    Represented as a linear ramp of the **gross** return down to ``mmkt_return_ann`` over
    the last ``glide_months`` months.  With one fund and a deterministic return that is
    arithmetically the same thing as a reallocation, and it is the honest representation
    of what is known: no ramp length, destination or opt-in rule was established.
    """
    return bool(data.ablauf_flag()[idx] == 1)                        # noqa: F821


def kapitalwahl():
    """Whether the *Kapitalwahlrecht* is elected at *Rentenbeginn*.

    A **reporting** split only, and deliberately so.  Both routes release the same
    *Fondsguthaben* from this model — the annuity is published, not projected — so the
    flag changes no cash flow.  It is carried because the two tax regimes genuinely
    differ and because take-up is the largest behavioural unknown in the product; **no
    take-up rate was established**, so the base run annuitises and this is an election
    rather than an assumption.  Since no formula reads it, the refusal of a value that is
    neither ``True`` nor ``False`` is this cell's own.
    """
    v = data.kapitalwahl()[idx]                                      # noqa: F821
    if v < 0:
        raise ValueError(f"point_id {point_id()}: kapitalwahl must be True or False")
    return bool(v == 1)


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
    ``basiclife.BasicTerm_SE``.  ``FRV_DE_S``'s ``pols_if_init`` is its opening count on
    either, which is :func:`policy_count` here.
    """
    return policy_count() if duration_mth_init() > 0 else 0.0


# ----------------------------------------  the two clocks

def basis_ok():
    """True once every float Reference holds a number the formulas can run on.

    One that does not is refused by name, on every point alike, before anything is
    projected: :func:`proj_len` reads this first, and every report and check reads
    :func:`proj_len` first.  A NaN would otherwise read as a glide that never opens or as a
    dynamic lapse that is on; a cap on the lapse rate past 1 would give
    :func:`lapse_rate_mth` no real value; and a money-market return at or near -1 would give
    :func:`gross_return_ref` none.
    """
    if not (mort_be_factor >= 0.0                                    # noqa: F821
            and mort_be_factor - mort_be_factor == 0.0):             # noqa: F821
        raise ValueError(f"mort_be_factor must be a number, 0 or more, not "
                         f"{float(mort_be_factor)}")                 # noqa: F821
    if not (lapse_cap >= 0.0 and lapse_cap <= 1.0):                  # noqa: F821
        raise ValueError(f"lapse_cap must be a number from 0 to 1, not "
                         f"{float(lapse_cap)}")                      # noqa: F821
    if not (lapse_dyn_beta >= 0.0                                    # noqa: F821
            and lapse_dyn_beta - lapse_dyn_beta == 0.0):             # noqa: F821
        raise ValueError(f"lapse_dyn_beta must be a number, 0 or more, not "
                         f"{float(lapse_dyn_beta)}")                 # noqa: F821
    if not (mmkt_return_ann >= -0.9 and mmkt_return_ann <= 1.0):     # noqa: F821
        raise ValueError(f"mmkt_return_ann must be a number from -0.9 to 1, not "
                         f"{float(mmkt_return_ann)}")                # noqa: F821
    if not (glide_months >= 0.0 and glide_months - glide_months == 0.0):  # noqa: F821
        raise ValueError(f"glide_months must be a number, 0 or more, not "
                         f"{float(glide_months)}")                   # noqa: F821
    if not (comm_acq_rate >= 0.0 and comm_acq_rate <= 1.0):          # noqa: F821
        raise ValueError(f"comm_acq_rate must be a number from 0 to 1, not "
                         f"{float(comm_acq_rate)}")                  # noqa: F821
    if not (expense_issue >= 0.0 and expense_issue - expense_issue == 0.0):  # noqa: F821
        raise ValueError(f"expense_issue must be a number, 0 or more, not "
                         f"{float(expense_issue)}")                  # noqa: F821
    if not (expense_maint_mth >= 0.0                                 # noqa: F821
            and expense_maint_mth - expense_maint_mth == 0.0):       # noqa: F821
        raise ValueError(f"expense_maint_mth must be a number, 0 or more, not "
                         f"{float(expense_maint_mth)}")              # noqa: F821
    if not (expense_infl >= -1.0 and expense_infl <= 1.0):           # noqa: F821
        raise ValueError(f"expense_infl must be a number from -1 to 1, not "
                         f"{float(expense_infl)}")                   # noqa: F821
    if not (comm_renew_rate >= 0.0 and comm_renew_rate <= 1.0):      # noqa: F821
        raise ValueError(f"comm_renew_rate must be a number from 0 to 1, not "
                         f"{float(comm_renew_rate)}")                # noqa: F821
    if not (expense_claim >= 0.0 and expense_claim - expense_claim == 0.0):  # noqa: F821
        raise ValueError(f"expense_claim must be a number, 0 or more, not "
                         f"{float(expense_claim)}")                  # noqa: F821
    if not (expense_surr >= 0.0 and expense_surr - expense_surr == 0.0):  # noqa: F821
        raise ValueError(f"expense_surr must be a number, 0 or more, not "
                         f"{float(expense_surr)}")                   # noqa: F821
    if not (expense_annuitisation >= 0.0                             # noqa: F821
            and expense_annuitisation - expense_annuitisation == 0.0):  # noqa: F821
        raise ValueError(f"expense_annuitisation must be a number, 0 or more, not "
                         f"{float(expense_annuitisation)}")          # noqa: F821
    if not (roll_fwd_tol >= 0.0 and roll_fwd_tol <= 1.0):            # noqa: F821
        raise ValueError(f"roll_fwd_tol must be a number from 0 to 1, not "
                         f"{float(roll_fwd_tol)}")                   # noqa: F821
    if not (val_tol >= 0.0 and val_tol <= 1.0):                      # noqa: F821
        raise ValueError(f"val_tol must be a number from 0 to 1, not "
                         f"{float(val_tol)}")                        # noqa: F821
    return True


def end_mth():
    """The policy month at which cover ends, ``12 x (annuity_age() - entry_age())``.

    ``FRV_DE_S``'s ``proj_len()``, counted from issue; :func:`proj_len` counts from the
    valuation date instead.  The end of policy month ``end_mth() - 1`` is *Rentenbeginn*:
    the units are cancelled, the *Fondsguthaben* is converted at the *Rentenfaktor* and the
    contract leaves this model.
    """
    return 12 * (annuity_age() - entry_age())


def proj_len():
    """The number of months from the valuation date to *Rentenbeginn*.

    ``end_mth() - duration_mth_init()``: 360 for the anchor cell issued at ``t = 0``, 348
    for model point 6, eight years into thirty-seven, and 387 for model point 23, issued
    three months after the valuation date for thirty-two years.  The frame is ``t = 0, 1,
    ..., proj_len() - 1``; ``proj_len()`` is its exclusive end and the row count of
    :func:`result_cf`.

    It refuses, raising ``ValueError``, a Reference the formulas cannot run on
    (:func:`basis_ok`) and, naming the point:

    * one that reached *Rentenbeginn* at or before the valuation date, which an in-force
      extract of this product should not carry;
    * one whose ages the contract does not admit: an *Eintrittsalter* below
      ``entry_age_min``, 18, or a *Rentenbeginn* above ``annuity_age_max``, 85
      (``product-spec.md``);
    * one in force without the premiums it has paid, :func:`cum_prem_init`, where the
      dynamic lapse is on and compares the fund with them;
    * one whose *Beitrag* does not cover the charges taken from it
      (:func:`prem_charges_ok`).

    The two bounds and ``Data.future_horizon_mth`` are the contract the compiled model's
    caches are sized from (``spec_sec.py``).  Raising any of the three needs the spec's
    sizes raised and the model rebuilt.
    """
    basis_ok()
    n = end_mth() - duration_mth_init()
    if n <= 0:
        raise ValueError(f"point_id {point_id()}: duration_mth {duration_mth_init()} is at "
                         f"or past Rentenbeginn, policy month {end_mth()}")
    if entry_age() < entry_age_min:                                  # noqa: F821
        raise ValueError(f"point_id {point_id()}: entry_age {entry_age()} is below "
                         f"entry_age_min, {entry_age_min}")          # noqa: F821
    if annuity_age() > annuity_age_max:                              # noqa: F821
        raise ValueError(f"point_id {point_id()}: annuity_age {annuity_age()} is above "
                         f"annuity_age_max, {annuity_age_max}")      # noqa: F821
    if (lapse_dyn_beta > 0.0 and duration_mth_init() > 0             # noqa: F821
            and not cum_prem_init() > 0.0):
        raise ValueError(f"point_id {point_id()}: cum_prem_init must be above 0 on a "
                         f"policy in force where lapse_dyn_beta is, not {cum_prem_init()}")
    prem_charges_ok()
    return n


def duration_mth_init():
    """The policy months begun before the valuation date, the ``duration_mth`` column.

    96 for a policy issued eight years to the day before the valuation date, whose
    ninety-seventh monthly premium is month 0's, and 97 for one issued two weeks earlier,
    which has paid it; 0 for one issued on it; and -3 for one to be issued three months
    after it, which ``Data`` admits up to ``future_horizon_mth`` months ahead.
    """
    return int(data.duration_mth()[idx])                             # noqa: F821


def duration_mth(t):
    """Policy months from issue to the start of month t, the **policy** clock.

    ``duration_mth_init() + t``.  Negative before issue.  Everything contractual reads this
    clock: ``duration_mth(t) = 60`` means the same thing on every model point, the first
    month after the acquisition-charge instalments end.
    """
    return duration_mth_init() + t


def t_entry():
    """The first month the policy is on the books: ``max(0, -duration_mth_init())``.

    0 for a point in force at the valuation date or issued on it, ``k`` for one issued ``k``
    months later: the base of the count's recursion, of the unit fund's and of the two
    ledgers'.
    """
    return max(0, -duration_mth_init())


def is_active(t):
    """Whether month t is inside cover, on the books: ``t >= t_entry()`` and
    ``duration_mth(t) < end_mth()``.

    False before issue, from *Rentenbeginn*, and before the valuation date, which is no part
    of the projection.  Outside cover every count is zero, and so every cash flow, and no
    table is read at a year or an age the policy does not have.
    """
    return t >= t_entry() and duration_mth(t) < end_mth()


def policy_year(t):
    """The policy year containing month t, ``duration_mth(t) // 12 + 1``.

    The **contractual** label, and 1-based by contract: policy year 1 is policy months 0 to
    11.  It is derived and never indexed by, and it is the key into ``lapse_table.csv``.
    0 or less before issue.
    """
    return duration_mth(t) // 12 + 1


def age(t):
    """Attained age in month t, ``entry_age() + policy_year(t) - 1``.

    At ``t = proj_len() - 1`` this is ``annuity_age() - 1``, because the annuity begins at
    the **end** of that month.  Reading the *Rentenfaktor* off this cells instead of off
    :func:`annuity_age` is a listed pitfall and would fetch 24.45 in place of 25.00 on the
    anchor cell.
    """
    return entry_age() + policy_year(t) - 1


def scenario_year(t):
    """The year of the return path month t falls in, ``t // 12 + 1``; 0 outside cover.

    On the **valuation** clock: a path in *fund_scenario_table.csv* is the market's, so its
    first year is the year after the valuation date for every point, whatever the policy's
    age, and the frames of a block see one market.  ``FRV_DE_S`` reads the file at the
    contract's :func:`policy_year`; on a point issued at ``t = 0`` the two are the same.  A
    year the path does not give is refused, naming the point.
    """
    if not is_active(t):
        return 0
    s = data.scenario_no()[idx]                                      # noqa: F821
    y = t // 12 + 1
    if y > data.scenario_last_year()[s]:                             # noqa: F821
        raise ValueError(f"point_id {point_id()}: fund_scenario_table.csv has no return "
                         f"for year {y}")
    return y


# ----------------------------------------  the charge scale

def alpha_rate():
    """*Abschluss- und Vertriebskosten* rate on the *Beitragssumme*.

    2.50 % on ``std_gross`` — **the *Höchstzillmersatz* itself**, and the only number in
    the whole charge stack with any corroboration.  The composite takes the cap rather
    than a guessed interior point, on the ground that a reference implementation should
    demonstrate the binding constraint.  Zero on the *Nettotarif*.
    """
    c = data.charge_no()[idx]                                        # noqa: F821
    return float(data.alpha_rate()[c])                               # noqa: F821


def alpha_spread_months():
    """Months over which the acquisition charge is spread — 60 on every shipped tariff.

    § 169 VVG requires the *angesetzte Abschluss- und Vertriebskosten* to be spread evenly
    over the first five contract years, and a unit-linked tariff implements that inside
    the *Beitragsverrechnung*: only one sixtieth may be withheld per month, so units are
    bought from the start and the surrender value is positive from the first month.
    """
    c = data.charge_no()[idx]                                        # noqa: F821
    return int(data.alpha_spread_months()[c])                        # noqa: F821


def beta_rate():
    """*Beitragsbezogene Verwaltungskosten*: the rate on each gross *Beitrag*.

    Withheld from the premium before units are bought, for the whole premium-paying term,
    and it stops when premiums stop.  **[std]** at 4.00 % on the composite against an
    argued range of 2 % to 10 %; no carrier level was established.
    """
    c = data.charge_no()[idx]                                        # noqa: F821
    return float(data.beta_rate()[c])                                # noqa: F821


def gamma_rate_ann():
    """*Kapitalbezogene Verwaltungskosten* (*Gammakosten*): the annual rate on the fund.

    **[std]** at 0.30 % p.a. against an argued range of 0.10 % to 1.20 %.  This is the
    charge that continues after premiums stop, the one that makes a paid-up unit-linked
    policy decay, and — because it compounds against the whole accumulated fund — the
    dominant component of the reduction in yield on a long contract.
    """
    c = data.charge_no()[idx]                                        # noqa: F821
    return float(data.gamma_rate_ann()[c])                           # noqa: F821


def gamma_rate_mth():
    """The monthly *Gammakosten* rate, ``gamma_rate_ann() / 12``.

    Divided, not compounded, because a German tariff quotes a **nominal** monthly charge
    rate.  The fund *return* on the same contract is compounded geometrically because it
    is an effective annual rate.  That asymmetry is deliberate; collapsing it is a listed
    pitfall.  On the composite, ``0.0030 / 12 = 0.00025``.
    """
    return gamma_rate_ann() / 12.0


def policy_fee_mth():
    """*Stückkosten*: the fixed euro charge per policy per month.

    **[std]** at 3.00 EUR against an argued range of 0 to 5 EUR.  A euro amount rather
    than a rate, which is why it is the charge that can consume a small paid-up
    *Fondsguthaben* — the reason insurers set a minimum fund below which
    *Beitragsfreistellung* is refused.
    """
    c = data.charge_no()[idx]                                        # noqa: F821
    return float(data.policy_fee_mth()[c])                           # noqa: F821


def zuzahlung_charge_rate():
    """*Zuzahlungskosten*: the acquisition charge on a *Zuzahlung* or an *Einmalbeitrag*.

    **[std]** at 2.50 % on the composite.  A *Zuzahlung* pays this and **no**
    *beitragsbezogene* charge — it is not a regular *Beitrag* — and on a single-premium
    contract this rate is the whole of the acquisition charge, levied once on receipt.
    """
    c = data.charge_no()[idx]                                        # noqa: F821
    return float(data.zuzahlung_charge_rate()[c])                    # noqa: F821


def stornoabzug_rate():
    """*Stornoabzug*: the deduction from the *Rückkaufswert* on surrender.

    Permissible only if *vereinbart*, *beziffert* and *angemessen*, and **never for
    unamortised acquisition costs** — a deduction of that kind is ineffective under
    § 169 VVG, which is why :func:`stornoabzug_pp` is a flat rate on the *Fondsguthaben*
    and deliberately not a function of the unrecovered acquisition charge.  **[std]** at
    zero on the composite, because many unit-linked tariffs have none at all and a
    non-zero one would be an unsourced number attached to a contested clause; 2.00 % on
    ``std_high``, the only shipped tariff that carries one.
    """
    c = data.charge_no()[idx]                                        # noqa: F821
    return float(data.stornoabzug_rate()[c])                         # noqa: F821


# ----------------------------------------  premium and the Beitragsverrechnung

def dynamik_factor(t):
    """The *Beitragsdynamik* multiplier in month t, ``(1 + dynamik_rate())^(y(t) - 1)``.

    Steps at each policy anniversary, so it is 1.0 for the whole of policy year 1, and a
    policy in force carries on at the step its anniversaries have reached.
    """
    return (1.0 + dynamik_rate()) ** (policy_year(t) - 1)


def prem_pp(t):
    """The gross *Beitrag* per policy due in month t; zero in a month with no instalment.

    A premium falls when the frequency says so, the premium term has not expired and the
    contract is not yet *beitragsfrei*.  All three run on the policy clock: the cycle of the
    frequency starts at issue, so a policy valued between two bills pays its next one where
    its own calendar puts it.  An *Einmalbeitrag* falls whole at issue and nothing after
    it, so a single-premium policy in force pays nothing.  Zero outside cover.

    The amount is :func:`prem_pp_base` times the *Beitragsdynamik* factor and nothing
    else: the stated instalment already contains any *Ratenzahlungszuschlag*, so loading
    it again would charge the fractionation twice.
    """
    if not is_active(t):
        return 0.0
    mth = duration_mth(t)
    if is_einmal():
        return prem_pp_base() if mth == 0 else 0.0
    if mth >= 12 * prem_term_y():
        return 0.0
    if pup_month() > 0 and mth >= pup_month():
        return 0.0
    if mth % prem_mode_months() != 0:
        return 0.0
    return prem_pp_base() * dynamik_factor(t)


def topup_pp(t):
    """The *Zuzahlung* per policy in month t, policy month :func:`topup_month`; zero in
    every other month."""
    if topup_month() > 0 and is_active(t) and duration_mth(t) == topup_month():
        return topup_amount()
    return 0.0


def beitragssumme():
    """The *Beitragssumme*: the sum of premiums **payable**, at the **initial** level.

    ``prem_pp_base() x (12 / prem_mode_months()) x prem_term_y()`` on a recurring-premium
    contract — 200.00 x 12 x 30 = 72 000,00 EUR on the anchor cell — and the
    *Einmalbeitrag* itself on a single-premium one.

    It is the base of the acquisition charge and it is **invariant**: it does not shrink
    when the contract lapses, goes *beitragsfrei* or has paid some of its premiums, and it
    does not grow with a *Beitragsdynamik* increment or a *Zuzahlung*.  Letting it follow
    the premiums actually paid is a listed pitfall — it would make the acquisition charge a
    function of the lapse assumption, which is both wrong and circular.

    Only a policy issued at or after the valuation date needs it, for its acquisition
    charge and its *Abschlussprovision*.  On one in force it is struck on the *Beitrag* the
    model point states, which may have changed since issue, and no cash flow reads it; a
    policy that no longer states its payment frequency is refused, naming the point.
    """
    if is_einmal():
        return prem_pp_base()
    k = prem_mode_months()
    if k < 1:
        raise ValueError(f"point_id {point_id()}: prem_mode_months is not stated, so the "
                         f"Beitragssumme is not known")
    return prem_pp_base() * (12.0 / k) * prem_term_y()


def acq_window_months():
    """The policy months the acquisition charge is spread over, ``min(60, 12 x term)``.

    The five-year statutory spread, cut short where the premium term is shorter than five
    years: model point 12 pays for two years, so its window is 24 months and not 60.  Zero
    on a single-premium contract, whose acquisition charge is a one-off.
    """
    if is_einmal():
        return 0
    return min(alpha_spread_months(), 12 * prem_term_y())


def acq_instalments():
    """The number of acquisition instalments: the window divided by the premium frequency.

    60 on the anchor cell, 20 quarterly, 10 half-yearly, 5 annual, 24 on the two-year
    premium term, and 1 on a single premium.  The count matters because it divides the
    charge into its instalments (:func:`acq_instalment_pp`), so spreading a shortened window
    over sixty months would understate every one of them and leave the ledger short at the
    end.

    A window shorter than one payment period holds no instalment to take the charge in, and
    is refused, naming the point; ``FRV_DE_S`` divides by zero there.
    """
    if is_einmal():
        return 1
    k = prem_mode_months()
    n = acq_window_months() // k if k > 0 else 0
    if n < 1:
        raise ValueError(f"point_id {point_id()}: an acquisition charge spread over "
                         f"{acq_window_months()} months has no instalment on a premium "
                         f"paid every {k} months")
    return n


def charge_acq_total():
    """The whole *Abschluss- und Vertriebskosten* charge, before any *Zuzahlungskosten*.

    ``alpha_rate() x beitragssumme()`` on a recurring-premium contract — 2.50 % of
    72 000,00 = **1 800,00 EUR** on the anchor cell — and
    ``zuzahlung_charge_rate() x prem_pp_base()`` on a single-premium one, where there is
    no *Beitragssumme* to zillmer against and no five-year spread to obey.

    Read at issue alone, as :func:`beitragssumme` is: what a policy in force still owes of
    it is struck in :func:`charge_acq_pp_init`.
    """
    if is_einmal():
        return zuzahlung_charge_rate() * prem_pp_base()
    return alpha_rate() * beitragssumme()


def acq_instalment_pp():
    """One instalment of the acquisition charge: what each premium inside the window gives
    up to it, per policy.

    ``charge_acq_total() / acq_instalments()``, struck at issue on the premiums payable
    then: 1 800,00 / 60 = **30,00 EUR** on the anchor cell, and the whole charge on an
    *Einmalbeitrag*.  A policy in force states the amount, :func:`charge_acq_pp_init`,
    because it is a term of the contract that its present *Beitrag* need not give back: a
    premium halved since, or one that has declined a step of its *Beitragsdynamik*, gives up
    what it gave up before.
    """
    if duration_mth_init() > 0:
        return charge_acq_pp_init()
    return charge_acq_total() / acq_instalments()


def charge_acq_pp(t):
    """The acquisition charge withheld from month t's premium, per policy.

    One instalment, :func:`acq_instalment_pp`, on each premium date inside the window,
    nothing after it, plus the *Zuzahlungskosten* on any *Zuzahlung* falling in the month.
    On the anchor cell that is **30,00 EUR for policy months 0 to 59 and 0,00 from policy
    month 60** — 15 % of each of the first sixty premiums, then a cliff.  That cliff is the
    characteristic shape of a German unit-linked contract's early values and it is the
    reason this model runs monthly.

    The window runs on the policy clock, so a policy in force inside it pays the instalments
    it still owes, and one past it sees zero at every projected month: the charge and the
    commission it funded are both behind it.  Zero outside cover.
    """
    if not is_active(t):
        return 0.0
    mth = duration_mth(t)
    reg = 0.0
    if is_einmal():
        if mth == 0:
            reg = charge_acq_total()
    elif mth < acq_window_months() and prem_pp(t) > 0.0:
        reg = acq_instalment_pp()
    return reg + zuzahlung_charge_rate() * topup_pp(t)


def cum_charge_acq_pp(t):
    """Cumulative acquisition charge withheld from the valuation date to and including month
    t, per policy.

    The ledger :func:`check_acq_charge` closes against an independently counted
    expectation.  It opens at nothing, on a policy in force too, as ``FRV_DE_S``'s does on
    its own point in force: what was withheld before the valuation date is read by no cash
    flow, so the model point has no column for it.  On a policy issued at or after the
    valuation date it is the whole charge to date.
    """
    if t < t_entry():
        return 0.0
    if t == t_entry():
        return charge_acq_pp(t)
    return cum_charge_acq_pp(t - 1) + charge_acq_pp(t)


def charge_admin_prem_pp(t):
    """*Beitragsbezogene Verwaltungskosten* withheld from month t's premium, per policy.

    ``beta_rate() x prem_pp(t)`` — 4.00 % of 200.00 = **8,00 EUR** on the anchor cell,
    every month a premium falls and none in between.  Charged on the regular *Beitrag*
    only: a *Zuzahlung* pays its own charge and no second one.
    """
    return beta_rate() * prem_pp(t)


def prem_to_av_pp(t):
    """The *Anlagebeitrag*: what is left of the month's money to buy units, per policy.

    ``B(t) + Z(t) - alpha(t) - beta B(t)``.  On the anchor cell **162,00 EUR while the
    acquisition instalment runs and 192,00 EUR after it** — the step at policy month 60 is
    the whole point of the sixty-month window.
    """
    return (prem_pp(t) + topup_pp(t)
            - charge_acq_pp(t) - charge_admin_prem_pp(t))


def prem_charges_ok():
    """True where the *Beitrag* covers the charges taken from it.

    A premium inside the acquisition window gives up one instalment and the
    *beitragsbezogene* charge, and what is left buys units.  Together the two may take the
    whole of it, to within ``val_tol``, and no more: past that the *Anlagebeitrag* is
    negative, and the *Stückkosten*, capped at a fund that is below 0, hand the shortfall
    back to the policyholder.  ``FRV_DE_S`` computes that, with every check holding;
    here the point is refused, naming it and the amounts, by :func:`proj_len`.

    The first premium still to come decides for all of them: the *Beitragsdynamik* raises
    the later ones and no instalment.  It falls within a year of the first month on the
    books.
    """
    first = t_entry()
    for t in range(first, first + 12):
        if prem_pp(t) > 0.0:
            acq = 0.0
            if is_einmal() or duration_mth(t) < acq_window_months():
                acq = acq_instalment_pp()
            if acq + charge_admin_prem_pp(t) > prem_pp(t) * (1.0 + val_tol):  # noqa: F821
                raise ValueError(f"point_id {point_id()}: a Beitrag of {prem_pp(t)} does "
                                 f"not cover the charges taken from it, {acq} for "
                                 f"acquisition and {charge_admin_prem_pp(t)} for "
                                 f"administration")
            return True
    return True


def cum_prem_pp(t):
    """Cumulative **gross** premiums paid to and including month t, per policy.

    The *Beitragsrückgewähr* base, seeded at :func:`cum_prem_init`.  It is the premiums
    **paid**, not the premiums invested: on the anchor cell the first sixty come to
    12 000,00 EUR against 9 720,00 EUR actually put into units, so reading the death
    benefit off the invested amount would understate it by 19 %.  A *Zuzahlung* counts.

    The seed is added **inside** the first month on the books, and before it the sum is the
    seed.
    """
    if t < t_entry():
        return cum_prem_init()
    if t == t_entry():
        return cum_prem_init() + prem_pp(t) + topup_pp(t)
    return cum_prem_pp(t - 1) + prem_pp(t) + topup_pp(t)


# ----------------------------------------  the fund

def fund_return_gross_ann(t):
    """The assumed **gross** annual fund return in month t, before the TER; zero outside
    cover.

    Read from ``fund_scenario_table.csv`` at the point's path and :func:`scenario_year`,
    the year after the valuation date.  **[std]** and a scenario rather than a forecast:
    nothing in this product's corpus supplies a return, and PRIIPs deliberately does not —
    its scenarios are derived from an underlying's own return history, so nothing here may
    be compared with one.

    Where ``ablauf_flag`` is set, the *Ablaufmanagement* glide overrides it in the last
    ``glide_months`` months before *Rentenbeginn* with a linear ramp down to
    ``mmkt_return_ann``, reaching the money-market rate exactly in the final month.  The
    glide runs on the cover left, so a policy in force inside it is where its own contract
    has it.
    """
    if not is_active(t):
        return 0.0
    y = scenario_year(t)
    s = data.scenario_no()[idx]                                      # noqa: F821
    base = float(data.gross_return_array()[s, y])                    # noqa: F821
    if not ablauf_flag():
        return base
    remaining = (end_mth() - 1) - duration_mth(t)
    if remaining >= glide_months:                                    # noqa: F821
        return base
    step = (glide_months - remaining) / glide_months                 # noqa: F821
    return base + (mmkt_return_ann - base) * step                    # noqa: F821


def fund_ter_ann(t):
    """The fund's *TER* (*Gesamtkostenquote*) in month t, as an annual rate; zero outside
    cover.

    **A return item, never a policy charge.**  It is borne inside the *Anteilspreis* and
    accrues to the fund manager, so it appears in no ``charge_*`` cells and in no
    :func:`result_cf` column: the model nets it off the gross return instead.  Charging it
    explicitly double-counts the fund's costs; ignoring it overstates the policyholder's
    return.  0.45 % p.a. on the active composite fund, 0.15 % on the ETF.
    """
    if not is_active(t):
        return 0.0
    y = scenario_year(t)
    s = data.scenario_no()[idx]                                      # noqa: F821
    return float(data.ter_array()[s, y])                             # noqa: F821


def fund_return_net_ann(t):
    """The annual fund return net of the TER, ``gross - ter``.

    4.55 % p.a. on the base path — 5.00 % gross less a 0.45 % TER.  Netting rather than
    compounding the two is the [std] convention and is immaterial at these levels.  A
    return of -100 % or less leaves no price to buy units at, and is refused, naming the
    point.
    """
    net = fund_return_gross_ann(t) - fund_ter_ann(t)
    if not net > -1.0:
        raise ValueError(f"point_id {point_id()}: the fund's return net of its TER in "
                         f"month {t}, {net}, is not above -1")
    return net


def fund_return_net_mth(t):
    """The monthly fund return, ``(1 + fund_return_net_ann(t))^(1/12) - 1``.

    Compounded **geometrically**, because the annual rate is an effective rate and twelve
    monthly steps must reproduce it.  The charge rates on the same contract are divided by
    twelve instead, because a German tariff quotes them nominally.  On the base path
    ``(1.0455)^(1/12) - 1 = 0.00371482 per month``.
    """
    return (1.0 + fund_return_net_ann(t)) ** (1.0 / 12.0) - 1.0


def unit_price_open(t):
    """The *Anteilspreis* at the **start** of month t.

    :func:`unit_price_init` to the first month on the books, and the closing price of the
    month before after it.  Units bought out of month t's premium are bought at this price;
    everything cancelled during the month is cancelled at :func:`unit_price`.

    The month before's return is applied here, as :func:`unit_price` applies it, so that
    the chain of calls back to :func:`t_entry` is one cell a month: a compiled model runs
    that chain on the C stack.  ``FRV_DE_S`` reads ``unit_price(t - 1)``.
    """
    if t <= t_entry():
        return unit_price_init()
    return unit_price_open(t - 1) * (1.0 + fund_return_net_mth(t - 1))


def unit_price(t):
    """The *Anteilspreis* at the **end** of month t.

    ``unit_price_open(t) x (1 + fund_return_net_mth(t))``, and the opening price of month
    ``t + 1``.  The whole of the fund's own cost lives in this recursion and nowhere else.
    """
    return unit_price_open(t) * (1.0 + fund_return_net_mth(t))


def units_pp(t):
    """*Anteileinheiten* held per policy at the **start** of month t.

    **The state variable of the product**: what the insurer guarantees is the number of
    units, not their value, so the recursion is carried in units and euro are derived.
    :func:`units_init` to the first month on the books; thereafter the closing fund of the
    month before divided by that month's closing price.

    The closing fund is formed here from the units that opened the month before, less its
    charges, in the order and the floats of :func:`av_pp_at`, so that the chain of calls
    back to :func:`t_entry` is one cell a month: a compiled model runs that chain on the C
    stack.  ``FRV_DE_S`` reads ``av_pp_at(t - 1, "BEF_DECR")``, five cells a month.
    :func:`check_units_roll_fwd` and :func:`check_av_roll_fwd` hold the two together.
    """
    if t <= t_entry():
        return units_init()
    units = units_pp(t - 1)
    price = unit_price(t - 1)
    av = (units + units_bought_pp(t - 1)) * price
    av = av - charge_admin_fund_pp(t - 1) - charge_policy_fee_pp(t - 1)
    av = av - withdrawals_pp(t - 1)
    return (av - charge_risk_pp(t - 1)) / price


def units_bought_pp(t):
    """Units bought in month t with the *Anlagebeitrag*, at the **opening** price.

    ``prem_to_av_pp(t) / unit_price_open(t)``.  Premium is in advance, so the month's
    investment return accrues on the units it buys.
    """
    return prem_to_av_pp(t) / unit_price_open(t)


def units_cancelled_pp(t):
    """Units cancelled in month t for charges and any *Teilentnahme*, at the closing price.

    The fund-based administration charge, the *Stückkosten*, the *Teilentnahme* and the
    *Risikobeitrag*, all divided by ``unit_price(t)``.  Together with
    :func:`units_bought_pp` this closes :func:`check_units_roll_fwd`, an identity with
    **no price term in it at all** — which is exactly why it catches a charge taken in
    euro without the matching units being cancelled.
    """
    return (charge_admin_fund_pp(t) + charge_policy_fee_pp(t)
            + withdrawals_pp(t) + charge_risk_pp(t)) / unit_price(t)


def av_pp(t):
    """The *Fondsguthaben* per policy at the **start** of month t, before the premium.

    ``units_pp(t) x unit_price_open(t)``.  At ``t = 0`` on a policy in force it is what the
    policy brings, ``units_init() x unit_price_init()``.  The within-month balances are
    :func:`av_pp_at`; the closing fund of the surviving cohort is ``av_pp(t + 1) x
    pols_if(t + 1)`` and not any of them.
    """
    return units_pp(t) * unit_price_open(t)


def av_pp_at(t, timing):
    """The *Fondsguthaben* per policy at a named point inside month t.

    The four points of the monthly processing order, in order:

    ``BEF_CHARGE``
        after the premium has bought units and the month's return has accrued.
    ``AFT_CHARGE``
        less the fund-based administration charge and the *Stückkosten*.
    ``AFT_WD``
        less any *Teilentnahme*.  This is the balance the net amount at risk is measured
        against, so it is the fund the *Risikobeitrag* prices.
    ``BEF_DECR``
        less the *Risikobeitrag*.  The closing balance: what a death, a surrender or an
        annuitisation releases, and what rolls into ``units_pp(t + 1)``.

    The floors at the remaining balance inside the charges are **[std] safeguards**, not
    tariff terms; none of the shipped model points triggers one, and a contract that did
    would in practice have had its cover terminated.  Here a fund that runs dry stays at
    zero and the contract stays in force: the charges take what is there, and the death
    benefit above the fund is then paid for by nobody but the insurer.
    """
    if timing == BEF_CHARGE:                                         # noqa: F821
        return (units_pp(t) + units_bought_pp(t)) * unit_price(t)
    elif timing == AFT_CHARGE:                                       # noqa: F821
        return (av_pp_at(t, BEF_CHARGE) - charge_admin_fund_pp(t)    # noqa: F821
                - charge_policy_fee_pp(t))
    elif timing == AFT_WD:                                           # noqa: F821
        return av_pp_at(t, AFT_CHARGE) - withdrawals_pp(t)           # noqa: F821
    elif timing == BEF_DECR:                                         # noqa: F821
        return av_pp_at(t, AFT_WD) - charge_risk_pp(t)               # noqa: F821
    else:
        raise ValueError("invalid timing")


def av_at(t, timing):
    """The in-force *Fondsguthaben* at a named point inside month t.

    ``av_pp_at(t, timing) x pols_if(t)`` — the per-policy balance weighted by the count
    that weights every cash flow on that :func:`result_cf` row.  For the fund the
    **survivors** carry into month ``t + 1``, read ``av_pp(t + 1) x pols_if(t + 1)``
    instead: the decrements have acted by then and this cells has not applied them.
    """
    return av_pp_at(t, timing) * pols_if(t)


# ----------------------------------------  the charges taken out of the fund

def charge_admin_fund_pp(t):
    """*Kapitalbezogene Verwaltungskosten* in month t, per policy.

    ``gamma_rate_mth() x av_pp_at(t, BEF_CHARGE)`` — taken by **cancelling units**, on
    the fund as it stands after the premium and the month's return.  It continues when
    premiums stop, which is what makes a paid-up unit-linked contract decay; a model that
    netted it out of the *Beitrag* instead would be right until policy month 120 on model
    point 7 and wrong from then on.
    """
    return gamma_rate_mth() * av_pp_at(t, BEF_CHARGE)                # noqa: F821


def charge_policy_fee_pp(t):
    """*Stückkosten* in month t, per policy, floored at the remaining balance.

    A flat euro amount taken by cancelling units, independent of the premium and of the
    fund, so on a small decayed *Fondsguthaben* it is the charge that bites hardest.  The
    floor at the remaining balance is a **[std]** safeguard against a negative fund and is
    triggered by no shipped model point.
    """
    return min(av_pp_at(t, BEF_CHARGE) - charge_admin_fund_pp(t),    # noqa: F821
               policy_fee_mth())


def charge_risk_pp(t):
    """The *Risikobeitrag* in month t, per policy: the price of the death cover.

    ``mort_rate_tariff_mth(t) x nar_pp(t)``, floored at the remaining balance, taken by
    cancelling units.  Priced on the **first-order death table** — never on the annuity
    table behind the *Rentenfaktor*, and never on the projection's own best-estimate
    decrement, because the difference between the two is the *Risikoergebnis*.

    It is recomputed every month because both the death benefit and the *Fondsguthaben*
    move.  On the ``fund`` death-benefit shape it is identically zero, there being no net
    amount at risk to price.
    """
    return min(mort_rate_tariff_mth(t) * nar_pp(t), av_pp_at(t, AFT_WD))  # noqa: F821


def stornoabzug_pp(t):
    """The *Stornoabzug* per surrendering policy in month t.

    ``stornoabzug_rate() x av_pp_at(t, BEF_DECR)`` — a flat rate on the *Fondsguthaben*,
    and deliberately **not** a function of the unrecovered acquisition charge: § 169 VVG
    makes a deduction for *noch nicht getilgte Abschluss- und Vertriebskosten* ineffective,
    which is precisely what stops an insurer recovering through the deduction what the
    five-year spreading denies it.  Zero on every shipped tariff but ``std_high``.
    """
    return stornoabzug_rate() * av_pp_at(t, BEF_DECR)                # noqa: F821


def withdrawals_pp(t):
    """The *Teilentnahme* per policy in month t, floored at the balance available.

    Paid in policy month :func:`wd_month` and in no other.  An **owner election**, not a
    claim, which is why it is published under this name and never as ``claims_wd``.  It is
    settled by cancelling units at the closing *Anteilspreis*, after the fund-based charges
    and before the net amount at risk is measured — so a withdrawal raises the net amount
    at risk on a *Beitragsrückgewähr* contract and therefore the following months'
    *Risikobeitrag*.
    """
    if wd_month() > 0 and is_active(t) and duration_mth(t) == wd_month():
        return min(av_pp_at(t, AFT_CHARGE), wd_amount())             # noqa: F821
    return 0.0


# ----------------------------------------  the death benefit

def db_floor_pp(t):
    """The guaranteed minimum *Todesfallleistung* in month t, per policy; zero outside
    cover.

    The floor the fund is compared against, by ``Data.db_form_code``:

    ``FUND``
        0.00 — the benefit is the *Fondsguthaben* itself, so there is nothing to
        guarantee and no *Risikobeitrag*.
    ``PREM_RETURN``
        the *Beitragsrückgewähr*: ``cum_prem_pp(t)``, the gross premiums paid.  The
        composite, and the only shape with corroboration anywhere in this corpus.
    ``PCT_FUND``
        ``db_pct()`` times the *Fondsguthaben*, so the floor and the net amount at risk
        both grow with the fund.
    ``SUM_ASSURED``
        a fixed *garantierte Mindesttodesfallleistung*, independent of the fund.
    """
    if not is_active(t):
        return 0.0
    form = data.db_form_code()[idx]                                  # noqa: F821
    if form == FUND:                                                 # noqa: F821
        return 0.0
    elif form == PREM_RETURN:                                        # noqa: F821
        return cum_prem_pp(t)
    elif form == PCT_FUND:                                           # noqa: F821
        return db_pct() * av_pp_at(t, AFT_WD)                        # noqa: F821
    return sum_assured()


def nar_pp(t):
    """The *riskiertes Kapital* in month t: ``max(db_floor_pp(t) - fund, 0)``.

    Measured against ``av_pp_at(t, AFT_WD)`` — the fund **before** that month's
    *Risikobeitrag* — so the insurer's non-unit cost per death is exactly this amount and
    nothing else.

    **The floor at zero is load-bearing.**  Without it the contract would pay the insurer
    a negative charge in every month the fund is above the guarantee and
    :func:`death_strain` would turn negative, which books the fund's growth as insurance
    profit.  On the *Beitragsrückgewähr* shape this quantity is positive early, vanishes
    once the fund overtakes the premiums paid, and returns after a market fall.
    """
    return max(db_floor_pp(t) - av_pp_at(t, AFT_WD), 0.0)            # noqa: F821


def db_pp(t):
    """The *Todesfallleistung* actually paid on a death in month t, per policy.

    ``av_pp_at(t, BEF_DECR) + nar_pp(t)``: the closing *Fondsguthaben* the death
    releases, plus the net amount at risk the insurer funds.  Splitting it that way rather
    than writing ``max(floor, fund)`` is what keeps the unit and non-unit sides apart —
    the first term is the policyholder's own money and the second is the insurer's.
    """
    return av_pp_at(t, BEF_DECR) + nar_pp(t)                         # noqa: F821


# ----------------------------------------  decrements

def mort_rate_tariff_at_age(x):
    """The **first-order** annual death rate at attained age x, from ``mort_table.csv``.

    The tariff's own basis — a DAV 2008 T proxy, ``0.00080 x 1.10^(x - 37)`` — and the
    price of the death cover.  This cells and :func:`rentenfaktor_guar` are the model's
    two mortality reads, and **no cells reads both**: a German fondsgebundene contract
    prices its death charge on a death table and its conversion guarantee on an annuity
    table, and using one for both misprices one of them.  An age the table does not give is
    refused, naming the point.
    """
    if x < data.mort_age_first() or x > data.mort_age_last():        # noqa: F821
        raise ValueError(f"point_id {point_id()}: mort_table.csv has no rate at age {x}")
    return float(data.mort_rate_array()[x])                          # noqa: F821


def mort_rate_at_age(x):
    """The **second-order** annual death rate at attained age x, the projection's decrement.

    ``mort_be_factor x mort_rate_tariff_at_age(x)`` with a flat ``mort_be_factor = 0.75``.
    Flat is crude and is stated as such; what it buys is that the *Risikoergebnis* is
    exactly 25 % of the *Risikobeitrag* collected, which a reader can verify with a
    calculator.  What a replacement basis must preserve is the **direction**: a first-order
    death table carries its margin **above** best estimate.
    """
    return mort_be_factor * mort_rate_tariff_at_age(x)               # noqa: F821


def mort_rate_tariff(t):
    """The first-order annual death rate in month t, at ``age(t)``; zero outside cover.

    0.00080 in policy year 1 of the anchor cell, whose entry age is the proxy's anchor
    age.
    """
    return mort_rate_tariff_at_age(age(t)) if is_active(t) else 0.0


def mort_rate_tariff_mth(t):
    """The first-order **monthly** death rate, ``mort_rate_tariff(t) / 12``.

    Split **linearly**, not geometrically, because the tariff's *Risikobeitrag* is
    ``q(x)/12`` times the *riskiertes Kapital* and the charge and the decrement must rest
    on the same split.  At q = 0.00080 the two splits differ by 0.04 % — a difference that
    would land entirely in the risk result, which is exactly the quantity the model is
    trying to measure.
    """
    return mort_rate_tariff(t) / 12.0


def mort_rate(t):
    """The best-estimate **annual** death rate in month t, at ``age(t)``; zero outside
    cover.

    0.00060 in policy year 1 of the anchor cell: 0.75 x 0.00080.
    """
    return mort_rate_at_age(age(t)) if is_active(t) else 0.0


def mort_rate_mth(t):
    """The best-estimate **monthly** death rate, ``mort_rate(t) / 12``.

    The projection's decrement, and 0.00005 in policy year 1 of the anchor cell.  Split
    the same way as the tariff rate, for the reason given in
    :func:`mort_rate_tariff_mth`.  Capped at 1, certain death, past which the count would
    fall below zero; ``FRV_DE_S`` leaves it uncapped, and no shipped policy comes near.
    """
    return min(mort_rate(t) / 12.0, 1.0)


def lapse_rate_base(t):
    """The table annual lapse rate for the policy year containing month t; zero outside
    cover.

    **[std]** throughout — no German unit-linked *Stornoquote* was established anywhere.
    6 % in years 1 to 5, 3 % in 6 to 10, 2 % in 11 and 12, 3 % from 13.  The
    front-loading is a structural inference: the acquisition charge is being taken, the
    value is furthest below the premiums paid, and § 168 VVG makes the exit
    near-frictionless.  A policy year the table does not give is refused, naming the point.
    """
    if not is_active(t):
        return 0.0
    y = policy_year(t)
    if y > data.lapse_last_year():                                   # noqa: F821
        raise ValueError(f"point_id {point_id()}: lapse_table.csv has no rate for policy "
                         f"year {y}")
    return float(data.lapse_rate_array()[y])                         # noqa: F821


def lapse_tax_age():
    """The year of life the tax law asks the policyholder to have completed, on which
    :func:`lapse_tax_step` waits: 62, 60 or, for none, 0.

    62 on every policy issued at or after the valuation date, as ``FRV_DE_S`` has it for
    every contract.  A policy in force states its own, :func:`lapse_tax_age_init`, because
    the age is that of the law it was concluded under: 62 from 2012 on and 60 from 2005 to
    2011 (§ 52 Abs. 28 EStG).  A contract concluded before 2005 is not under that law, and 0
    puts its step at the twelve years alone **[std]**.
    """
    return lapse_tax_age_init() if duration_mth_init() > 0 else 62


def lapse_tax_step(t):
    """The tax-threshold multiplier on the lapse rate in month t: 2.5, or 1.0.

    Under § 20 Abs. 1 Nr. 6 EStG only **half** the *Unterschiedsbetrag* is taxable where
    the contract has run at least **twelve years** and payment falls after completion of
    the **62nd year of life**, :func:`lapse_tax_age` on an older contract.  Surrenders are
    suppressed as the threshold approaches and spike once both limbs are met, so the
    multiplier applies for the twelve months of the policy year
    ``max(13, lapse_tax_age() - entry_age() + 1)``: the thirteenth where the law asks no
    age.

    **Keying the spike on duration alone is wrong**, and is a listed pitfall: the anchor
    cell passes duration 12 at age 48, fourteen years before the tax benefit exists, so
    its step falls in policy year 26 — policy months 300 to 311, where the base 3.0 %
    becomes 7.5 %.  On model point 12 the step never fires, because its cover ends with
    policy month 143 and the step year begins at 144.

    The age is asked for only in a policy year that is some contract's step, the thirteenth
    or one at an attained age of 60 or 62, so a policy with none of them left need not state
    it.
    """
    y = policy_year(t)
    if y < 13 or (y > 13 and age(t) != 60 and age(t) != 62):
        return 1.0
    return 2.5 if y == max(13, lapse_tax_age() - entry_age() + 1) else 1.0


def lapse_dyn_add(t):
    """The dynamic-lapse addition in month t; **zero in the base run**, and outside cover.

    ``lapse_dyn_beta x max(0, 1 - av_pp(t) / cum_prem_pp(t))`` — the rate rises while the
    contract is under water against the premiums paid.  Unit-linked lapse is
    market-sensitive precisely because the exit is at fund value on short notice, and the
    feedback it introduces is real: a falling fund raises lapse, which removes the
    policies whose charges would have recovered the acquisition cost.  A policy in force
    brings both sides of the ratio, so it answers from its first month.

    The two sides of the ratio stand at two instants, as in ``FRV_DE_S``: the fund before
    the month's money, the premiums with it.  So a policy whose fund is worth every euro it
    has paid is still under water in the month a premium falls, by that premium, and one
    that has paid nothing before opens its first month at the whole of ``lapse_dyn_beta``: 6
    per cent becomes 21 on the anchor cell at 0.15, and 15.02 the month after.

    ``lapse_dyn_beta = 0`` in the base run and 0.15 is the reference value.  No German
    calibration evidence for a coefficient of any size exists in this corpus.
    """
    if lapse_dyn_beta == 0.0 or not is_active(t):                    # noqa: F821
        return 0.0
    if cum_prem_pp(t) <= 0.0:
        return 0.0
    return lapse_dyn_beta * max(1.0 - av_pp(t) / cum_prem_pp(t), 0.0)  # noqa: F821


def lapse_rate(t):
    """The **annual** lapse rate applied in month t.

    ``min(lapse_cap, lapse_rate_base(t) x lapse_tax_step(t) + lapse_dyn_add(t))`` with a
    **[std]** cap of 40 %.  Annual by the library's convention; the monthly rate the
    projection actually uses is :func:`lapse_rate_mth`.
    """
    return min(lapse_rate_base(t) * lapse_tax_step(t) + lapse_dyn_add(t),
               lapse_cap)                                            # noqa: F821


def lapse_rate_mth(t):
    """The **monthly** lapse rate, ``1 - (1 - lapse_rate(t))^(1/12)``; zero in the last
    month.

    Split **geometrically**, unlike the mortality rate, because nothing is priced off the
    lapse rate and the annual rate is the observable that twelve monthly steps must
    reproduce: 0.514301 % at 6 % p.a. and 0.253505 % at 3 %.

    Zero in policy month ``end_mth() - 1`` **[std]**: the end of the last covered month
    is *Rentenbeginn*, so a surrender and an annuitisation are the same event releasing the
    same *Fondsguthaben*, and the whole surviving cohort is booked as
    :func:`pols_maturity`.  No cash flow moves either way; the convention decides the
    split between the lapse total and the maturity count.
    """
    if duration_mth(t) >= end_mth() - 1:
        return 0.0
    return 1.0 - (1.0 - lapse_rate(t)) ** (1.0 / 12.0)


def pols_if(t):
    """l(t): the number of policies in force at time t, the count that weights row t.

    ``pols_if_at(t, BEF_DECR)``: the count carried in from month t - 1 plus month t's new
    business, before month t's decrements.  On a point issued at ``t = 0`` that is exactly
    ``FRV_DE_S``'s ``pols_if``, the count at the start of the month.  Dividing a flow of
    :func:`result_cf` by it recovers the per-policy amount.  Zero outside cover.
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

    ``AFT_DEATH``
        after deaths and before lapses — the ordering, deaths first, is **[std]**.

    ``AFT_DECR``
        after both, which before the last covered month is the count carried into month
        t + 1.  In the last it is the surviving cohort **before** the maturity sweep, and
        so equals :func:`pols_maturity`.

    ``BEF_NB`` takes month t - 1's decrements off itself, in ``FRV_DE_S``'s order, so that
    the chain of calls from month t back to :func:`t_entry` is one cell a month: a compiled
    model runs that chain on the C stack.
    """
    if timing == BEF_NB:                                             # noqa: F821
        if not is_active(t):
            return 0.0
        if t == t_entry():
            return pols_if_init()
        n = pols_if_at(t - 1, BEF_NB) + pols_new_biz(t - 1)          # noqa: F821
        return n * (1.0 - mort_rate_mth(t - 1)) * (1.0 - lapse_rate_mth(t - 1))
    elif timing == BEF_DECR:                                         # noqa: F821
        return pols_if_at(t, BEF_NB) + pols_new_biz(t)               # noqa: F821
    elif timing == AFT_DEATH:                                        # noqa: F821
        return pols_if(t) * (1.0 - mort_rate_mth(t))
    elif timing == AFT_DECR:                                         # noqa: F821
        return pols_if_at(t, AFT_DEATH) * (1.0 - lapse_rate_mth(t))  # noqa: F821
    else:
        raise ValueError("invalid timing")


def pols_new_biz(t):
    """Number of policies issued in month t: ``policy_count()`` where ``duration_mth(t)`` is
    0.

    ``t = 0`` for a point issued on the valuation date, ``t = k`` for one issued ``k``
    months later.  A point already in force at the valuation date has none.
    """
    return policy_count() if is_active(t) and duration_mth(t) == 0 else 0.0


def pols_death(t):
    """Expected deaths in month t, on the **best-estimate** basis.

    ``pols_if(t) x mort_rate_mth(t)``.  The tariff's first-order rate prices the charge;
    this rate produces the claims.  Their difference is the *Risikoergebnis*.
    """
    return pols_if(t) * mort_rate_mth(t)


def pols_lapse(t):
    """Expected surrenders in month t, on the survivors of the month's deaths.

    Zero in the last covered month by construction, where the whole surviving cohort is
    booked as :func:`pols_maturity` instead.
    """
    return pols_if_at(t, AFT_DEATH) * lapse_rate_mth(t)              # noqa: F821


def pols_maturity(t):
    """Policies reaching *Rentenbeginn*: zero except in the last covered month.

    In policy month ``end_mth() - 1`` it is the whole surviving cohort,
    ``pols_if_at(t, AFT_DECR)``, since the lapse rate is zero there.  Named
    ``pols_maturity`` and not ``pols_expiry`` per the library's register: it is the count
    whose cover ends at the scheduled end of the contract, and what is paid for it is
    ``claims(t, MATURITY)``.
    """
    if duration_mth(t) != end_mth() - 1:
        return 0.0
    return pols_if_at(t, AFT_DECR)                                   # noqa: F821


# ----------------------------------------  cash flows

def premiums(t):
    """Gross premium income in month t, including any *Zuzahlung*.

    ``(prem_pp(t) + topup_pp(t)) x pols_if(t)``.  It is published because the reader needs
    it, and it is **excluded from** :func:`net_cf`: almost all of it is the *Anlagebeitrag*,
    which is the policyholder's money passing into the unit fund.  What the insurer keeps
    out of it is :func:`charge_acq` and :func:`charge_admin_prem`, and
    :func:`check_prem_split` asserts that the three account for the whole premium.
    """
    return (prem_pp(t) + topup_pp(t)) * pols_if(t)


def prem_to_av(t):
    """The *Anlagebeitrag* credited to the unit fund in month t, in force."""
    return prem_to_av_pp(t) * pols_if(t)


def charge_acq(t):
    """*Abschluss- und Vertriebskosten* collected in month t, in force.

    Zero from policy month 60 on every shipped policy but one, whose *Zuzahlung* books its
    *Zuzahlungskosten* here, and so zero at every projected month of a policy in force past
    the window.
    """
    return charge_acq_pp(t) * pols_if(t)


def charge_admin_prem(t):
    """*Beitragsbezogene Verwaltungskosten* collected in month t, in force."""
    return charge_admin_prem_pp(t) * pols_if(t)


def charge_admin_fund(t):
    """*Kapitalbezogene Verwaltungskosten* collected in month t, in force.

    The charge that survives *Beitragsfreistellung*, and the one that grows with the fund
    — on a thirty-year contract it is the dominant term in the reduction in yield.
    """
    return charge_admin_fund_pp(t) * pols_if(t)


def charge_policy_fee(t):
    """*Stückkosten* collected in month t, in force."""
    return charge_policy_fee_pp(t) * pols_if(t)


def charge_risk(t):
    """*Risikobeitrag* collected in month t, in force.

    Priced on the first-order table.  ``sum(charge_risk) - sum(death_strain)`` is the
    *Risikoergebnis* and equals ``(1 - mort_be_factor) x sum(charge_risk)`` exactly, while
    the fund can pay it.
    """
    return charge_risk_pp(t) * pols_if(t)


def stornoabzug(t):
    """*Stornoabzug* retained from surrenders in month t, in force.

    Income to the insurer, so it is a **plus** in :func:`net_cf`, and simultaneously part
    of the account value released — which is why it appears on both sides of
    :func:`check_benefit_funding`.  Zero on every tariff but ``std_high``.
    """
    return stornoabzug_pp(t) * pols_lapse(t)


def withdrawals(t):
    """*Teilentnahmen* paid in month t, in force.

    An owner election funded entirely by cancelling the policyholder's own units, so it is
    outside :func:`net_cf` altogether.
    """
    return withdrawals_pp(t) * pols_if(t)


def claims(t, kind):
    """Benefit outgo in month t by kind.

    ``DEATH``
        ``pols_death(t) x db_pp(t)`` — the closing *Fondsguthaben* plus the net amount at
        risk.
    ``LAPSE``
        the *Rückkaufswert*: the *Fondsguthaben*, less any *Stornoabzug*.  There is no
        formula behind it beyond that — § 169 VVG sends a fondsgebundene contract to the
        *Zeitwert*, and on a pure unit-linked contract the *Zeitwert* **is** the fund.
    ``MATURITY``
        the *Fondsguthaben* released at *Rentenbeginn*, whether it buys the annuity or is
        taken under the *Kapitalwahlrecht*: both routes release the same capital from this
        model.
    ``ALL``
        the three together, which ``FRV_DE_S`` leaves to the reader.

    All are funded from the unit fund and are therefore **outside** :func:`net_cf`;
    only the death benefit's net-amount-at-risk component, published separately as
    :func:`death_strain`, is an insurer cost.
    """
    if kind == ALL:                                                  # noqa: F821
        return claims(t, DEATH) + claims(t, LAPSE) + claims(t, MATURITY)  # noqa: F821
    elif kind == DEATH:                                              # noqa: F821
        return pols_death(t) * db_pp(t)
    elif kind == LAPSE:                                              # noqa: F821
        return (pols_lapse(t) * av_pp_at(t, BEF_DECR)                # noqa: F821
                * (1.0 - stornoabzug_rate()))
    elif kind == MATURITY:                                           # noqa: F821
        return pols_maturity(t) * av_pp_at(t, BEF_DECR)              # noqa: F821
    else:
        raise ValueError("invalid kind")


def av_releases(t):
    """The *Fondsguthaben* released from the unit fund in month t, in force.

    Every exit's closing balance plus any *Teilentnahme*.  It is the unit-side total that
    :func:`check_benefit_funding` reconciles against the benefits actually paid: the two
    differ by exactly the death strain, which the insurer funds, and by the *Stornoabzug*,
    which it retains.
    """
    return ((pols_death(t) + pols_lapse(t) + pols_maturity(t))
            * av_pp_at(t, BEF_DECR) + withdrawals(t))                # noqa: F821


def death_strain(t):
    """The insurer's own cost of the death benefit in month t, ``pols_death(t) x
    nar_pp(t)``.

    The **only** part of any benefit this contract pays that is not the policyholder's own
    money.  Because the death benefit is observed before the month's *Risikobeitrag*, it is
    exactly the *riskiertes Kapital* — no more and no less — which is the discretization
    that makes the risk result a clean number.
    """
    return pols_death(t) * nar_pp(t)


def expense_acq_pp(t):
    """The issue expense per policy issued, in its issue month: ``expense_issue``, 200,00
    EUR.

    The insurer's own acquisition cost **excluding the commission**, which is
    :func:`comm_acq_pp` — the split :func:`expenses` and :func:`commissions` publish
    separately, and which is why this cell is not the whole 2 000,00 EUR of acquisition
    cash that leaves at inception.

    It falls in policy month 0 and only there, so a policy in force at the valuation date
    never incurs it.
    """
    return expense_issue if is_active(t) and duration_mth(t) == 0 else 0.0  # noqa: F821


def comm_acq_pp(t):
    """The *Abschlussprovision* per policy issued, in its issue month: ``comm_acq_rate x
    S``.

    On the anchor cell 2.50 % of a 72 000,00 EUR *Beitragssumme* = **1 800,00 EUR**, and
    zero at every other month.

    The commission is set **equal to the acquisition charge** deliberately, both at 2.50 %
    of the *Beitragssumme*: the insurer pays it at inception and recovers exactly that,
    undiscounted, over the following sixty months, so the model shows in one number the
    financing problem the *Höchstzillmersatz* and the five-year spread exist to regulate.
    No German commission scale was established, so any other level would be an unsourced
    number pretending to be an observation.

    ``comm_acq_rate`` is a **flat scalar**, so that equality holds on ``std_gross`` and
    fails on the two low-load tariffs: on ``std_netto`` and ``std_low`` the assumed
    commission exceeds the tariff's own acquisition charge and those policies carry a
    projected loss.  That is the flat assumption showing, not a product fact — a real
    *Nettotarif* pays **no** acquisition commission at all, the adviser being paid a fee
    by the client under a separate *Vergütungsvereinbarung*.

    It falls in policy month 0 and only there, so a policy in force at the valuation date
    never incurs it.
    """
    if is_active(t) and duration_mth(t) == 0:
        return comm_acq_rate * beitragssumme()                       # noqa: F821
    return 0.0


def expense_maint_pp(t):
    """Maintenance expense per policy in month t, inflating from the valuation date.

    ``expense_maint_mth x (1 + expense_infl)^(t/12)`` — 4,00 EUR a month at 2 % p.a., and
    exactly 4,00 EUR in the valuation month.  On the **valuation** clock, so the expense is
    in valuation-date euros whatever the policy's age, and every point of a block inflates
    alike.  ``FRV_DE_S`` inflates from issue, so the two part on a policy in force and are
    the same on one issued at ``t = 0``.
    """
    return expense_maint_mth * (1.0 + expense_infl) ** (t / 12.0)    # noqa: F821


def expenses(t):
    """Total insurer expense in month t, **excluding commission**.

    Five components: the issue expense on the policies issued in the month,
    :func:`pols_new_biz`; the inflating monthly maintenance expense; and the per-event
    expenses of a death, a surrender and an annuitisation.

    Commission is **not** in here.  It is :func:`commissions`, its own
    :func:`result_cf` column, and :func:`net_cf` subtracts the two separately, the delib
    convention.  Folding it back in while leaving the ``commissions`` column in the
    frame would charge it twice.
    """
    return (expense_acq_pp(t) * pols_new_biz(t)
            + expense_maint_pp(t) * pols_if(t)
            + expense_claim * pols_death(t)                          # noqa: F821
            + expense_surr * pols_lapse(t)                           # noqa: F821
            + expense_annuitisation * pols_maturity(t))              # noqa: F821


def commissions(t):
    """Commission outgo in month t, published beside :func:`expenses`.

    The *Abschlussprovision*, :func:`comm_acq_pp`, on the policies issued in the month,
    :func:`pols_new_biz`, and never on a policy already in force, whose commission is sunk;
    plus the *Bestandsprovision* ``comm_renew_rate x prem_pp(t)`` on every gross *Beitrag*
    collected.  Both **[std]**: no German unit-linked commission scale was established.
    """
    return (comm_acq_pp(t) * pols_new_biz(t)
            + comm_renew_rate * prem_pp(t) * pols_if(t))             # noqa: F821


def net_cf(t):
    """The **non-unit** net cash flow in month t, income positive.

    ``charges collected + stornoabzug - expenses - commissions - death_strain``.  Every
    benefit paid before *Rentenbeginn* is funded by cancelling the policyholder's own units
    and is therefore absent from this line; what the insurer earns is the charge stack and
    what it bears is its own expenses, its commission and the net amount at risk.

    On the anchor cell the issue month is **-1 966,22 EUR** — the acquisition commission and
    the issue expense both fall there while the acquisition charge that funds them arrives
    over sixty months — after which the margin turns positive and grows with the fund.  A
    policy in force has that month behind it.
    """
    return (charge_acq(t) + charge_admin_prem(t) + charge_admin_fund(t)
            + charge_policy_fee(t) + charge_risk(t) + stornoabzug(t)
            - expenses(t) - commissions(t) - death_strain(t))


def liability_cf(t):
    """The same stream outgo positive, ``-net_cf(t)`` exactly.

    The orientation a valuation layer consumes: the non-unit best estimate is
    ``sum v(t) x liability_cf(t)`` over whatever discount curve it supplies, with the unit
    liability — the *Fondsguthaben* itself, backed one-for-one by the *Anlagestock* —
    added at market value.  This model discounts nothing.
    """
    return -net_cf(t)


# ----------------------------------------  Rentenbeginn and the reduction in yield

def rentenfaktor_guar():
    """The *garantierter Rentenfaktor*: euro of monthly annuity per 10 000 EUR of fund.

    Read from ``rentenfaktor_table.csv`` at **``annuity_age()``**, not at
    ``age(proj_len() - 1)``, which is one lower: the annuity begins at the *end* of the
    last projected month.  On the anchor cell 25.00 at age 67; the off-by-one would fetch
    24.45.

    **[std]** and derived rather than observed — ``10 000 / (12 T_eff)`` at a 0 %
    *Rechnungszins* — and it is fixed for the life of the contract, so a policy in force
    keeps the row its ``rentenfaktor_id`` names.  A reduction under § 163 VVG with an
    independent *Treuhänder*'s confirmation is recorded as a model risk and not implemented.

    No cash flow reads it, so an id or an age the table does not give is refused here,
    naming the point, and stops no projection.
    """
    f = data.rentenfaktor_no()[idx]                                  # noqa: F821
    x = annuity_age()
    if (f < 0 or x < data.rentenfaktor_age_first()                   # noqa: F821
            or x > data.rentenfaktor_age_last()):                    # noqa: F821
        raise ValueError(f"point_id {point_id()}: rentenfaktor_table.csv has no factor for "
                         f"its rentenfaktor_id at annuity_age {x}")
    return float(data.rentenfaktor_guar_array()[f, x])               # noqa: F821


def rentenfaktor_curr():
    """The *aktueller Rentenfaktor* on the insurer's tariff at *Rentenbeginn*.

    Equal to the guaranteed factor on ``std_2026``, so the ``max()`` is exercised without
    injecting an unsourced uplift, and 12 % higher on ``rich_current``, where it visibly
    bites.  Both are **[std]**.  What the table does not give is refused as
    :func:`rentenfaktor_guar` refuses it.
    """
    f = data.rentenfaktor_no()[idx]                                  # noqa: F821
    x = annuity_age()
    if (f < 0 or x < data.rentenfaktor_age_first()                   # noqa: F821
            or x > data.rentenfaktor_age_last()):                    # noqa: F821
        raise ValueError(f"point_id {point_id()}: rentenfaktor_table.csv has no factor for "
                         f"its rentenfaktor_id at annuity_age {x}")
    return float(data.rentenfaktor_curr_array()[f, x])               # noqa: F821


def rentenfaktor_applied():
    """``max(rentenfaktor_guar(), rentenfaktor_curr())`` — the factor actually applied.

    The German rule is a **guarantee with upside**: the guaranteed factor is a floor, and
    where the insurer's current tariff is richer at *Rentenbeginn* the current one applies.
    A model that applies only the guaranteed factor understates the benefit whenever that
    happens.

    What is guaranteed is the **conversion terms** alone; the capital they multiply is the
    market's.  A guaranteed *Rentenfaktor* is therefore not a guaranteed pension, and any
    document implying otherwise is wrong.
    """
    return max(rentenfaktor_guar(), rentenfaktor_curr())


def av_maturity_pp():
    """The *Fondsguthaben* per policy at *Rentenbeginn*.

    ``av_pp_at(proj_len() - 1, BEF_DECR)``: the closing balance of the frame's last
    month, after that month's charges.  It is what the surviving cohort releases, and what
    the *Rentenfaktor* converts.
    """
    return av_pp_at(proj_len() - 1, BEF_DECR)                        # noqa: F821


def annuity_mth_pp():
    """The monthly annuity the *Fondsguthaben* buys at *Rentenbeginn*, per policy.

    ``av_maturity_pp() / 10 000 x rentenfaktor_applied()``.

    **This model stops here.**  The annuity is published, not projected: the payout phase —
    the *Überschussrente*, the *Rentengarantiezeit*, the *Rentenbezugskosten* — belongs to
    ``products/sofortrente/``.  Under the *Kapitalwahlrecht* the same capital is taken as a
    lump sum instead, which is why that flag changes no cash flow here.
    """
    return av_maturity_pp() / 10000.0 * rentenfaktor_applied()


def gross_return_ref():
    """The reference gross fund return over the projected months, annualised.

    The geometric mean of the scenario's **gross** returns from :func:`t_entry` to
    *Rentenbeginn*, before the TER and before every policy charge.  It is the yardstick the
    reduction in yield is measured against, and on a level path it is simply that path's
    rate — 5.00 % on the base scenario.  Every month weighs alike in it, whatever the policy
    holds then: a time-weighted return, as :func:`reduction_in_yield` says of a path that is
    not level.
    """
    n = proj_len()
    first = t_entry()
    prod = 1.0
    for t in range(first, n):
        prod *= (1.0 + fund_return_gross_ann(t)) ** (1.0 / 12.0)
    return prod ** (12.0 / (n - first)) - 1.0


def irr_ann():
    """The internal rate of return the policyholder's own money earns, annualised.

    Solved by bisection on a **single persisting contract** — no survivorship and no lapse
    — because a reduction in yield is a statement about one policy rather than about a
    cohort.  The premiums and any *Zuzahlung* are accumulated from the start of their month
    to *Rentenbeginn*, any *Teilentnahme* is taken out at the end of its month, and the
    accumulated value is matched to :func:`av_maturity_pp`.

    **On a policy in force it is the yield from the valuation date on**, not over the whole
    contract: the premiums already paid, and when, are not in its opening state.  Its
    *Fondsguthaben* at the valuation date enters as an inflow there, as ``FRV_DE_S`` enters
    it on its own point in force; without it the measure would credit the policy's charges
    with growing money the projection never received.

    The bracket is ``FRV_DE_S``'s, -99 % to 500 %, halved until no rate lies between its
    ends, which gives the rate its two hundred halvings give.  An end of it is no yield: a
    policy with no fund and nothing left to pay in returns the top, as there, and one whose
    charges use up all it has the bottom.
    """
    n = proj_len()
    first = t_entry()
    target = av_maturity_pp()
    lo = -0.99
    hi = 5.0
    mid = 0.5 * (lo + hi)
    while lo < mid and mid < hi:
        growth = (1.0 + mid) ** (1.0 / 12.0)
        value = av_pp(first)
        for t in range(first, n):
            value = (value + prem_pp(t) + topup_pp(t)) * growth - withdrawals_pp(t)
        if value > target:
            hi = mid
        else:
            lo = mid
        mid = 0.5 * (lo + hi)
    return mid


def reduction_in_yield():
    """The charge stack expressed as an annual reduction of the contract's return.

    ``gross_return_ref() - irr_ann()``.  The product's defining metric, because on a
    contract with no *Rechnungszins* the charge stack **is** the economics: everything the
    policyholder does not get is either a charge or the fund's own TER, and this number is
    both of them together.  On a policy in force it measures the charges still to come, on
    the money it holds and has yet to pay in (:func:`irr_ann`); the acquisition charge
    already taken is not in it.

    **It is the cost of the charges on a level path only.**  The reference is a
    time-weighted return and the yield a money-weighted one, and where the path moves, or
    the *Ablaufmanagement* glide does, the two differ before any charge is taken.  With
    every charge, the TER and the death rates at 0 the reduction is 0 on a level path,
    -1.67 % a year on model point 12, which pays in over the year its path falls and the
    year after, and +0.29 % on model point 8, whose fund is at its largest in the months of
    the glide.  And where the policy has no fund and no premium to come, or its charges use
    both up, the yield is an end of its bracket and the reduction says nothing.  The
    definition is ``FRV_DE_S``'s.

    **It is a delib-defined measure and it is not the statutory *Effektivkostenquote***.
    The German figure is aligned to the total-cost-indicator method of the PRIIPs RTS over
    a specified recommended holding period, and this model implements neither.  Any level
    it produces is arithmetic on this library's own **[std]** charge stack and **must never
    be quoted as a market figure**.
    """
    return gross_return_ref() - irr_ann()


# ----------------------------------------  the published identities

def check_net_cf_resid(t):
    """The residual of the cash flow statement's own reconciliation in month t; zero.

    **delib's first ruling.**  ``net_cf(t)`` must be reconstructible from the parts
    :func:`result_cf` publishes, so that the headline number of a cash flow model is not
    the one quantity nothing checks.  The identity is::

        net_cf = charge_acq + charge_admin_prem + charge_admin_fund
                 + charge_policy_fee + charge_risk + stornoabzug
                 - expenses - commissions - death_strain

    and this residual rebuilds the first two terms **by a different route** — as
    ``premiums - prem_to_av``, which is what the *Beitragsverrechnung* leaves behind —
    so the check crosses the unit / non-unit boundary rather than restating the formula.
    A charge added to the ledger and not to ``net_cf``, or an account-value benefit
    wrongly booked as an insurer outgo, fails here.
    """
    rebuilt = (premiums(t) - prem_to_av(t)
               + charge_admin_fund(t) + charge_policy_fee(t)
               + charge_risk(t) + stornoabzug(t)
               - expenses(t) - commissions(t) - death_strain(t))
    return net_cf(t) - rebuilt


def check_net_cf():
    """True when the cash flow statement reconciles in every projected month.

    No argument, one bool over all t, the library-wide shape;
    :func:`check_net_cf_resid` gives the signed residual of the month that failed.  Within
    ``val_tol`` of the amounts the statement adds, so that it holds for a point of any size.
    """
    n = proj_len()
    for t in range(n):
        size = (premiums(t) + expenses(t) + commissions(t) + death_strain(t)
                + abs(net_cf(t)))
        if not abs(check_net_cf_resid(t)) <= val_tol * max(size, 1.0):  # noqa: F821
            return False
    return True


def check_prem_split_resid(t):
    """The *Beitragsverrechnung* residual in month t; zero.

    ``premiums - (prem_to_av + charge_acq + charge_admin_prem)``.  What is withheld from a
    German unit-linked premium is the acquisition instalment and the premium-based
    administration charge, and what is left buys units: nothing else may come out of the
    premium.  A model that also netted the *Stückkosten* or the fund-based charge out of
    the *Beitrag* — the single most common way to get this product wrong — fails here.
    """
    return premiums(t) - (prem_to_av(t) + charge_acq(t)
                          + charge_admin_prem(t))


def check_prem_split():
    """True when the premium splits exactly three ways in every projected month."""
    n = proj_len()
    for t in range(n):
        if not abs(check_prem_split_resid(t)) <= val_tol * max(      # noqa: F821
                abs(premiums(t)), 1.0):
            return False
    return True


def check_units_roll_fwd_resid(t):
    """The unit roll-forward residual at the end of month t; zero.

    ``units_pp(t+1) - (units_pp(t) + units_bought_pp(t) - units_cancelled_pp(t))``.

    **This identity has no price term in it at all**, which is what makes it worth
    publishing beside :func:`check_av_roll_fwd_resid`.  Units move only when they are
    bought or cancelled, so a charge taken in euro without cancelling the matching units
    fails here while every euro total in the frame still looks plausible.
    """
    return units_pp(t + 1) - (units_pp(t) + units_bought_pp(t)
                              - units_cancelled_pp(t))


def check_units_roll_fwd():
    """True when the unit count rolls forward exactly in every projected month."""
    n = proj_len()
    for t in range(n):
        size = units_pp(t) + abs(units_bought_pp(t))
        if not abs(check_units_roll_fwd_resid(t)) <= val_tol * max(size, 1.0):  # noqa: F821
            return False
    return True


def check_av_roll_fwd_resid(t):
    """The account-value roll-forward residual in month t; zero.

    ``av_pp_at(t, BEF_DECR) - [ (av_pp(t) + prem_to_av_pp(t)) (1 + i(t))
    - charges - withdrawal ]``.

    The companion to :func:`check_units_roll_fwd_resid`, and not redundant with it: this
    one **carries the price**, so it fails if the month's return is applied at the wrong
    point in the order — to the fund before the premium is credited, or after the charges
    are taken instead of before.  An implementation can pass either identity alone.
    """
    rolled = ((av_pp(t) + prem_to_av_pp(t)) * (1.0 + fund_return_net_mth(t))
              - charge_admin_fund_pp(t) - charge_policy_fee_pp(t)
              - withdrawals_pp(t) - charge_risk_pp(t))
    return av_pp_at(t, BEF_DECR) - rolled                            # noqa: F821


def check_av_roll_fwd():
    """True when the *Fondsguthaben* rolls forward exactly in every projected month."""
    n = proj_len()
    for t in range(n):
        if not abs(check_av_roll_fwd_resid(t)) <= val_tol * max(     # noqa: F821
                abs(av_pp_at(t, BEF_CHARGE)), 1.0):                  # noqa: F821
            return False
    return True


def check_benefit_funding_resid(t):
    """The unit / non-unit funding residual in month t; zero.

    ``claims_death + claims_lapse + claims_maturity + withdrawals + stornoabzug
    - (av_releases + death_strain)``.

    Everything this contract pays before *Rentenbeginn* comes from one of exactly two
    places: the policyholder's own *Fondsguthaben*, or the insurer's pocket.  This
    identity says so arithmetically, and it is the check that catches the product's
    first-order failure mode — booking the whole account value as an insurer outgo, which
    would leave every column in the frame looking reasonable and the liability overstated
    by the entire fund.
    """
    return ((claims(t, DEATH) + claims(t, LAPSE) + claims(t, MATURITY)  # noqa: F821
             + withdrawals(t) + stornoabzug(t))
            - (av_releases(t) + death_strain(t)))


def check_benefit_funding():
    """True when every benefit is funded from the fund or the insurer, in every month."""
    n = proj_len()
    for t in range(n):
        if not abs(check_benefit_funding_resid(t)) <= val_tol * max(  # noqa: F821
                abs(av_releases(t)) + death_strain(t), 1.0):
            return False
    return True


def check_pols_roll_fwd_resid(t):
    """The in-force roll-forward residual in month t; zero.

    ``pols_if(t)`` less the month's deaths, surrenders and annuitisations and the count
    carried into month t + 1, ``pols_if_at(t + 1, BEF_NB)``.  Everyone who starts a month
    either dies, surrenders, reaches *Rentenbeginn* or is still there at the start of the
    next one.  ``pols_if(t + 1)`` adds ``pols_new_biz(t + 1)`` to the count carried.
    """
    return pols_if(t) - (pols_death(t) + pols_lapse(t) + pols_maturity(t)
                         + pols_if_at(t + 1, BEF_NB))                # noqa: F821


def check_pols_roll_fwd():
    """True when the in-force count rolls forward exactly in every projected month.

    And the exits over the whole frame account for :func:`policy_count`: every policy in
    force at the valuation date, or issued after it, leaves through exactly one door.
    """
    n = proj_len()
    tol = roll_fwd_tol * max(policy_count(), 1.0)                    # noqa: F821
    exits = 0.0
    for t in range(n):
        if not abs(check_pols_roll_fwd_resid(t)) <= tol:
            return False
        exits += pols_death(t) + pols_lapse(t) + pols_maturity(t)
    return abs(exits - policy_count()) <= tol


def check_acq_charge_resid(t):
    """The acquisition-charge ledger residual at the end of month t; zero.

    ``cum_charge_acq_pp(t)`` against an expectation **counted rather than accumulated**:
    the number of instalment dates from the valuation date to month t, times the instalment
    (:func:`acq_instalment_pp`), plus the *Zuzahlungskosten* on any *Zuzahlung* received in
    those months.
    Because the count is closed form and the ledger is a recursion, the two disagree if the
    window runs one month too long, if a shortened premium term is still spread over sixty
    months, if an instalment is charged in a month with no premium, or if a policy in force
    pays one its calendar does not have.

    On a policy issued at or after the valuation date it says at *Rentenbeginn* that the
    whole acquisition charge has been collected and no more: ``alpha_rate x
    beitragssumme()`` exactly, which on the anchor is 1 800,00 EUR.
    """
    mth = duration_mth(t)
    first = max(duration_mth_init(), 0)
    due = 0
    if is_einmal():
        if first == 0 and mth >= 0:
            due = 1
    else:
        last = min(mth, acq_window_months() - 1)
        if pup_month() > 0:
            last = min(last, pup_month() - 1)
        if last >= first:
            k = prem_mode_months()
            due = last // k + 1 - (first + k - 1) // k
    expected = 0.0
    if due > 0:
        expected = due * acq_instalment_pp()
    if 0 < topup_month() <= mth and topup_month() >= first:
        expected = expected + zuzahlung_charge_rate() * topup_amount()
    return cum_charge_acq_pp(t) - expected


def check_acq_charge():
    """True when the acquisition-charge ledger matches its counted expectation in every
    month."""
    n = proj_len()
    for t in range(n):
        if not abs(check_acq_charge_resid(t)) <= val_tol * max(      # noqa: F821
                cum_charge_acq_pp(t), 1.0):
            return False
    return True


# ----------------------------------------  result tables

def result_cf():
    """Result table of cash flows, one row per month ``t = 0 .. proj_len() - 1``.

    Row 0 is the valuation month for every model point, so the frames of a block line up and
    sum row by row.  A point issued after the valuation date has zeros until its issue
    month.  ``pols_if`` is the weight applied to every cash flow on the same row, so
    dividing a flow by it recovers the per-policy amount.  The end of the last month is
    *Rentenbeginn*.

    The columns are ``FRV_DE_S``'s and fall into three groups.  ``premiums`` and
    ``prem_to_av`` are the money coming in and the part of it that goes straight into the
    unit fund.  The six ``charge_*`` columns plus ``stornoabzug`` are what the insurer
    keeps.  ``claims_*``, ``withdrawals`` and ``av_releases`` are the unit fund paying
    itself out, and are **excluded from** ``net_cf`` — only ``death_strain``, the net
    amount at risk the insurer funds, crosses over.  ``expenses`` excludes
    ``commissions``, and ``liability_cf`` is ``net_cf`` outgo positive.
    """
    ts = list(range(proj_len()))
    return pd.DataFrame(                                             # noqa: F821
        {
            "pols_if": [pols_if(t) for t in ts],
            "premiums": [premiums(t) for t in ts],
            "prem_to_av": [prem_to_av(t) for t in ts],
            "charge_acq": [charge_acq(t) for t in ts],
            "charge_admin_prem": [charge_admin_prem(t) for t in ts],
            "charge_admin_fund": [charge_admin_fund(t) for t in ts],
            "charge_policy_fee": [charge_policy_fee(t) for t in ts],
            "charge_risk": [charge_risk(t) for t in ts],
            "stornoabzug": [stornoabzug(t) for t in ts],
            "withdrawals": [withdrawals(t) for t in ts],
            "claims_death": [claims(t, DEATH) for t in ts],          # noqa: F821
            "claims_lapse": [claims(t, LAPSE) for t in ts],          # noqa: F821
            "claims_maturity": [claims(t, MATURITY) for t in ts],    # noqa: F821
            "av_releases": [av_releases(t) for t in ts],
            "death_strain": [death_strain(t) for t in ts],
            "expenses": [expenses(t) for t in ts],
            "commissions": [commissions(t) for t in ts],
            "net_cf": [net_cf(t) for t in ts],
            "liability_cf": [liability_cf(t) for t in ts],
        },
        index=pd.Index(ts, name="t"),                                # noqa: F821
    )


def result_fund():
    """Result table of the unit fund and the decrements, one row per month of the frame.

    The per-policy view the cash flow table weights: the *Anteilspreis*, the unit count,
    the four within-month *Fondsguthaben* balances, the *Beitragsrückgewähr* base, the net
    amount at risk, and the three decrement rates, ``FRV_DE_S``'s columns.  This is roughly
    what a German *Standmitteilung* reports, which is not a coincidence — the statement's
    line items are this model's state vector.  Until the issue month of a point issued later
    the fund holds no units and the rates are zero.
    """
    ts = list(range(proj_len()))
    return pd.DataFrame(                                             # noqa: F821
        {
            "unit_price": [unit_price(t) for t in ts],
            "units_pp": [units_pp(t) for t in ts],
            "av_pp": [av_pp(t) for t in ts],
            "av_pp_bef_charge": [av_pp_at(t, BEF_CHARGE) for t in ts],  # noqa: F821
            "av_pp_aft_charge": [av_pp_at(t, AFT_CHARGE) for t in ts],  # noqa: F821
            "av_pp_aft_wd": [av_pp_at(t, AFT_WD) for t in ts],       # noqa: F821
            "av_pp_bef_decr": [av_pp_at(t, BEF_DECR) for t in ts],   # noqa: F821
            "cum_prem_pp": [cum_prem_pp(t) for t in ts],
            "db_floor_pp": [db_floor_pp(t) for t in ts],
            "nar_pp": [nar_pp(t) for t in ts],
            "mort_rate_mth": [mort_rate_mth(t) for t in ts],
            "mort_rate_tariff_mth": [mort_rate_tariff_mth(t) for t in ts],
            "lapse_rate_mth": [lapse_rate_mth(t) for t in ts],
        },
        index=pd.Index(ts, name="t"),                                # noqa: F821
    )


# ---------------------------------------------------------------------------
# References

data = ("Interface", ("..", "Data"), "auto")

idx = 0

BEF_NB = 0

BEF_DECR = 1

AFT_DEATH = 2

AFT_DECR = 3

BEF_CHARGE = 4

AFT_CHARGE = 5

AFT_WD = 6

DEATH = 0

LAPSE = 1

MATURITY = 2

ALL = 3

FUND = 0

PREM_RETURN = 1

PCT_FUND = 2

SUM_ASSURED = 3

entry_age_min = 18

annuity_age_max = 85

mort_be_factor = 0.75

lapse_cap = 0.4

lapse_dyn_beta = 0.0

mmkt_return_ann = 0.015

glide_months = 60.0

comm_acq_rate = 0.025

expense_issue = 200.0

expense_maint_mth = 4.0

expense_infl = 0.02

comm_renew_rate = 0.015

expense_claim = 150.0

expense_surr = 50.0

expense_annuitisation = 100.0

roll_fwd_tol = 1e-10

val_tol = 1e-10

pd = ("Module", "pandas")
