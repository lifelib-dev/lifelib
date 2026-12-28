# modelx: pseudo-python
# This file is part of a modelx model.
# It can be imported as a Python module, but functions defined herein
# are model formulas and may not be executable as standard Python.

"""The by-policy projection of the :mod:`~.Riester_DE_SEC` model; holds all formulas.

The Space is parameterized by ``idx``, the position of a model point in the table and in
every :mod:`~.Riester_DE_SEC.Data` vector, as ``basiclife.BasicTerm_SC`` is:
``Projection[0]`` is an ItemSpace projecting the table's first row, model point 1, three
years in force at the valuation date, and :func:`point_id` is its label::

    >>> Projection[0].result_cf()          # one row per month from the valuation date
    >>> Projection[0].result_acct()        # the accounts and the subsidy, by policy year
    >>> Projection[0].point_id()           # 1, the row's point_id

This is :mod:`~.Riester_DE_S` taught to run in force at a valuation date, as lifelib's
``basiclife.BasicTerm_SE`` extends ``basiclife.BasicTerm_S``, and then made to compile, as
``basiclife.BasicTerm_SC`` is made from ``basiclife.BasicTerm_S``. A formula of
:mod:`~.Riester_DE_S` is rewritten where it depends on where the projection starts, where it
must answer for a month outside cover, or where C cannot run what it holds; every other is
:mod:`~.Riester_DE_S`'s own. ``products/riester_rente/model-sec.md`` lists the rewritten
cells with the reason for each, and :mod:`~.Riester_DE_S`'s docstrings argue the product:
the two lags of the *Zulage*, the proportional *Kürzung*, the *Beitragsgarantie* that is
tested once, the *Kleinbetragsrente* that is computed and not assumed, the benefits that are
gross of the *Rückzahlungsbetrag*, and what the model leaves out.

.. rubric:: Input data

Inputs are **external files**: plain CSVs living in the model folder's parent directory,
``products/riester_rente/``, read at run time rather than stored inside the model. The model
folder therefore holds nothing but formulas — no ``_data/``, no IOSpec, no embedded values —
so a diff of the model shows logic changes only, and an input can be edited or swapped
without rewriting the model. The consequence worth knowing: **the model is not portable on
its own.** Copying the ``Riester_DE_SEC`` folder without its parent's CSVs produces a model
that reads and then fails on first evaluation.

No cell here but :func:`model_point`, a reporting cell, reads a DataFrame, and the label
accessors read through it. Every other reads :mod:`~.Riester_DE_SEC.Data`'s vectors and
arrays, one element at a time: a model point's attribute at its position,
``data.issue_age()[idx]``, a table at the integers that key it. ``Data``'s docstring lists
the files, the vectors and what is checked.

.. rubric:: Naming

Cells names follow lifelib's ``basiclife.BasicTerm_S``, ``savings.CashValue_SE`` and
:mod:`~.Riester_DE_S`. What running in force adds is named as ``basiclife.BasicTerm_SE``
names it: ``policy_count``, ``pols_new_biz``, ``pols_if_at`` with its ``BEF_NB`` timing, and
``is_active``; :func:`duration_mth_init`, :func:`t_entry` and :func:`end_mth` are this
library's. An amount carried into the valuation date holds ``_init``. A cell of a policy
year takes ``y``, the policy years completed when it begins.

.. rubric:: Two clocks

``t`` counts months from the **valuation date**, 0-based: ``t = 0`` is the valuation month
for every model point, however old the policy, period ``t`` runs from time ``t`` to time
``t + 1``, and the frame is ``t = 0 .. proj_len() - 1``. Row ``t`` is the same month for
every point, so the frames of a block line up and sum row by row.

``duration_mth(t)`` counts **policy months** from issue: ``duration_mth_init() + t``, where
:func:`duration_mth_init`, read from the model point, is the policy months begun before the
valuation date, so that month 0 is the first to begin on it or after it. It is 120 for a
policy whose tenth anniversary is the valuation date or two weeks after it, 121 for one
whose tenth anniversary was two weeks before it, 0 for one issued on it and ``-k`` for one
issued ``k`` months later. The contract runs on this clock: the contribution year, the
charges and the five years of the acquisition charge, the *Beitragsfreistellung*, the credit
of interest, the lapse table, the attained age, the *Rentenbeginn* and the
*Rentengarantiezeit*.

**Almost everything the contract does it does once a policy year, and the argument of a cell
says so.** The contribution, the *Zulage*, the two charges, the interest, both balances, the
*Beitragsgarantie* and the three values an exit is paid take ``y``, the 0-based policy year
counted from issue. What happens in a month takes ``t``: the count, the decrements, the
claims, the expenses, the commissions and every column of :func:`result_cf`.
:func:`duration` is the policy year of month ``t``. :mod:`~.Riester_DE_S` counts its years,
``k``, from the valuation date instead: ``y`` is ``k`` plus the contract years completed at
that date.

A policy year opens with the contributions, the *Zulage* earned by the year before and the
charges, and closes with the interest. :func:`y_start` is the policy year the projection
opens in, whose interest is the first it credits. :func:`y_next` is the first to begin in
the projection, whose contributions are the first it collects: the same year where month 0
opens it, and the next one where a year is under way, whose opening events are history.
:func:`t_year` is a policy year's first month in the projection, and :func:`y_conv` the
policy year that opens with the *Rentenbeginn*.

Five inputs read the valuation clock, because they are dated by the calendar and not by the
contract. The saver's earnings and the *Zulage* drivers are read at the year after the
valuation date a contribution year begins in (:func:`val_year`), and the declared rate at
the one its credit falls in (:func:`decl_year`). The annuitants' mortality improves, and the
maintenance expense inflates (:func:`inflation_factor`), by the years since the valuation
date, ``t // 12``, so that the expense is in valuation-date euros for every point alike.
Those years turn on the anniversaries of the valuation date, and with the calendar's where
it is a 1 January. :mod:`~.Riester_DE_S` inflates the expense from issue, on a policy in
force too; the other four it reads as here, its policies in force all standing on an
anniversary. On a point issued at ``t = 0`` the two clocks are one, and there every cell the
two models share agrees.

.. rubric:: Counts

``pols_if(t)`` is the count that weights row ``t``: ``pols_if_at(t, BEF_DECR)``, the count
carried in from ``t - 1`` (``BEF_NB``) plus the month's new business, :func:`pols_new_biz`,
before the month's decrements. A point in force at the valuation date opens with
:func:`pols_if_init`, its ``policy_count``; one issued at or after it opens with none, and
takes its ``policy_count`` as new business in its issue month. Nothing is counted outside
cover (:func:`is_active`): before issue every count, and so every cash flow, is zero.

.. rubric:: What a policy in force brings with it

Eleven amounts are read from the model point of a policy in force, because today's basis
would give them wrong. Three are balances: the *Deckungskapital* (:func:`dk_pp_init`), the
*Überschussguthaben* beside it (:func:`surplus_pp_init`) and the *Beitragsgarantie*
(:func:`guar_pp_init`). One is money on its way: the *Zulage* the last contribution year has
earned, which the *Zulagenstelle* pays a year in arrear (:func:`zulage_init_pp`); it was
granted on the law, the earnings and the contribution of that year. :func:`income_init` is
the earnings the first contribution to come is struck on, those of the year before it, which
a policy to be issued needs too. And :func:`prem_freq_load_init` is the *Ratenzuschlag* of
the contract's own tariff, whatever today's table charges.

A policy past its *Rentenbeginn* brings the monthly annuity it was converted into
(:func:`annuity_month_pp_init`), which no *Rentenfaktor* of today moves, and the policies
that were converted with it (:func:`pols_conv_init`): inside the *Rentengarantiezeit* the
instalment is paid on these, whether the annuitant is alive or not, so the count in force
cannot give it. Its conversion is history, and the cells that strike one are 0 there. The
accounts are gone, and a contract that was commuted instead is no longer in force.

The last three are totals of what has been credited, which a contract must keep for its tax
statement: the *Zulagen* (:func:`zulage_cum_pp_init`) and the subsidised and unsubsidised
contributions (:func:`pool_gefoerdert_pp_init`, :func:`pool_ungefoerdert_pp_init`). They
open diagnostics and enter no cash flow.

.. rubric:: Codes

What :mod:`~.Riester_DE_S` spells as text, a timing or a kind, is here an int Reference
named as the text it replaces, so that every cell takes and returns C numbers. A call site
reads as it did, less the quotes: ``claims(t, DEATH)``.

===========  =====  ================================================================
Reference    Value  Meaning
===========  =====  ================================================================
BEF_NB       0      :func:`pols_if_at`: the count carried in from month t - 1
BEF_DECR     1      :func:`pols_if_at`: that count plus month t's new business
AFT_DECR     2      :func:`pols_if_at`: after the month's exits
BEF_PREM     0      :func:`av_total_pp_at`: as policy year y begins
AFT_PREM     1      :func:`av_total_pp_at`: after its contributions and charges
AFT_INT      2      :func:`av_total_pp_at`: after its interest
DEATH        0      :func:`claims`: the account, on death
LAPSE        1      :func:`claims`: the *Rückkaufswert*, on a *Kündigung*
TRANSFER     2      :func:`claims`: the transfer value, on an *Anbieterwechsel*
LUMPSUM      3      :func:`claims`: the *Teilkapitalauszahlung* at *Rentenbeginn*
COMMUTATION  4      :func:`claims`: the *Kleinbetragsrenten-Abfindung* there
ANNUITY      5      :func:`claims`: the month's annuity instalments
ALL          6      :func:`claims`: the six together, ``Riester_DE_S``'s
                    ``claims(t)``
===========  =====  ================================================================

.. rubric:: Reporting cells

:func:`model_point`, the label accessors, which return the model point's text as the table
spells it, and the reports :func:`result_cf`, :func:`result_cf_annual` and
:func:`result_acct` return Python values, for a reader and for the comparison with
:mod:`~.Riester_DE_S`. No cell but these calls them, so they stay Python when the model
compiles, and every other cell returns a C ``bint``, ``long long`` or ``double``.

.. rubric:: Symbols

=========================  ==============================  ==========================
Notes symbol               Cells                           Meaning
=========================  ==============================  ==========================
(none)                     point_id(), policy_id()         The model point's label, and
                                                           its policy's identifier
(none)                     policy_count()                  Policies the point stands for
(none)                     duration_mth_init()             Policy months begun before
                                                           the valuation date
(none)                     duration_mth(t)                 Policy months from issue
(none)                     end_mth()                       Policy month the mortality
                                                           table ends at
12 n                       proj_len()                      Months from the valuation
                                                           date to that end
(none)                     t_entry()                       First month on the books
(none)                     is_active(t)                    Whether t is inside cover
(none)                     basis_ok()                      Whether the References can
                                                           be run on
d(t)                       duration(t)                     Completed policy years
(none)                     contract_year(t)                Contractual 1-based label
x(t), x(k)                 age(t), age_y(y)                Attained age
(none)                     is_anniv(t)                     Last month of a policy year
(none)                     prem_due(t)                     Month contributions fall due
(none)                     y_start()                       Policy year the projection
                                                           opens in
(none)                     y_next()                        First policy year to begin
                                                           in the projection
(none)                     y_end()                         Policy year the mortality
                                                           table ends before
T                          y_conv()                        Policy year that opens with
                                                           the Rentenbeginn
12 T                       conv_mth(), t_conv()            Its policy month, and its
                                                           month in the projection
(none)                     t_year(y)                       First month of a policy
                                                           year in the projection
(none)                     val_year(y)                     Year after the valuation
                                                           date it begins in
(none)                     decl_year(y)                    The one it closes in
(none)                     is_converted()                  Whether the Rentenbeginn
                                                           is past
(phase)                    is_accum(t), is_payout(t)       Accumulation / payout flag
(phase)                    is_accum_y(y), is_payout_y(y)   The same, of a policy year
(none)                     is_contrib_y(y)                 Whether the saver pays in y
tau(t)                     calendar_year(t)                Calendar year of month t
(1 + pi)^(t // 12)         inflation_factor(t)             Expense inflation, on the
                                                           valuation clock
l(t)                       pols_if(t)                      In force at the START of
                                                           month t
(none)                     pols_if_at(t, timing)           The count at three instants
l(0)                       pols_if_init()                  In force at the valuation
                                                           date
(none)                     pols_new_biz(t)                 Policies issued in month t
q(t)                       mort_rate(t)                    ANNUAL death rate
q_mth(t)                   mort_rate_mth(t)                Its geometric twelfth
(table)                    mort_rate_at_age(x)             Accumulation table rate at x
q(x, tau)                  annuity_mort_rate(x, j)         Generational annuitant rate,
                                                           j years after the
                                                           valuation year
w(t)                       lapse_rate(t)                   ANNUAL surrender rate
w_mth(t)                   lapse_rate_mth(t)               Its geometric twelfth
theta(t)                   transfer_rate(t)                ANNUAL Anbieterwechsel rate
theta_mth(t)               transfer_rate_mth(t)            Its geometric twelfth
(none)                     pols_death(t)                   Expected deaths in month t
(none)                     pols_lapse(t)                   Expected surrenders
(none)                     pols_transfer(t)                Expected transfers out
(none)                     pols_commute(t)                 Policies commuted
l(T)                       pols_conv(), pols_conv_init()   Policies reaching the
                                                           Rentenbeginn, and those of
                                                           a policy past it
(none)                     pols_annuity_pay(t)             Policies paid an instalment
Y(k)                       income_ref(y), income_init()    Previous year's earnings, and
                                                           those of the first
Z*(k)                      zulage_entitlement_pp(y)        Full Sec. 84/85 entitlement
Zhat(k)                    zulage_granted_pp(y)            After the Sec. 86 Kuerzung
Z(k)                       zulage_pp(y), zulage_init_pp()  Zulage CREDITED, and the one
                                                           in flight
(none)                     zulage_cum_pp(y),               Zulagen credited so far, and
                           zulage_cum_pp_init()            at the valuation date
M(k)                       mindesteigenbeitrag_pp(y)       The Sec. 86 minimum
E(k)                       eigenbeitrag_pp(y)              Own contribution, before phi
E(k) phi                   eigenbeitrag_paid_pp(y)         Own contribution, as paid
phi                        prem_freq_load(),               Ratenzuschlag multiplier, and
                           prem_freq_load_init()           that of a policy in force
(none)                     contrib_extra_pp_y(y)           Unsubsidised contribution
C(k)                       contrib_total_pp(y)             Total contribution received
K_a(k)                     acq_charge_pp(y)                Acquisition charge
K_v(k)                     admin_charge_pp(y)              Administration charge
S(k)                       prem_to_av_pp(y)                Sparbeitrag; MAY BE NEGATIVE
D(k), D(0)                 dk_pp(y), dk_pp_init()          Deckungskapital, and at the
                                                           valuation date
U(k), U(0)                 surplus_acct_pp(y),             Ueberschussguthaben, and at
                           surplus_pp_init()               the valuation date
A(k) = D(k) + U(k)         av_total_pp(y)                  Account value per policy
A(k), A(k)+S(k), A(k+1)    av_total_pp_at(y, timing)       The same at three instants
A(k) l(12k)                av_total_at(y, timing)          The same, aggregated
i                          rechnungszins()                 Guaranteed rate
j(k)                       decl_rate(y)                    Declared rate; INCLUDES i
i (D+S)                    int_guar_pp(y)                  Guaranteed interest
(j-i)(D+S) + j U           int_surplus_pp(y)               Declared surplus above it
(none)                     int_credited_pp(y)              Their sum
G(k), G(0)                 guar_pp(y), guar_pp_init()      Beitragsgarantie, and at the
                                                           valuation date
kappa(k)                   guar_carve_out_pp(y)            Biometric carve-out, 20 % cap
(none)                     garantieluecke_pp(y)            Running shortfall; DIAGNOSTIC
(none)                     pool_gefoerdert_pp(y),          Subsidised contributions so
                           pool_gefoerdert_pp_init()       far, and at the valuation
                                                           date
(none)                     pool_ungefoerdert_pp(y),        Unsubsidised ones
                           pool_ungefoerdert_pp_init()
(none)                     slueb_pp()                      Schlussueberschussanteil
(none)                     bewres_pp()                     Bewertungsreserven share
(none)                     account_conv_pp()               Account at Rentenbeginn
V                          capital_conv_pp()               Conversion capital
Lambda                     garantieluecke_conv_pp()        Shortfall the insurer funds
a-double-dot               ann_factor()                    First-order annuity-due
                                                           factor
R_c                        rentenfaktor_curr()             Current Rentenfaktor
R_g                        rentenfaktor_guar()             Guaranteed Rentenfaktor
R                          rentenfaktor_applied()          The better of the two
(none)                     annuity_month_pp(),             Monthly instalment, and as
                           annuity_month_pp_init()         fixed at the Rentenbeginn
(none)                     is_kleinbetrag()                The commutation test
(none)                     teilkapital_pp()                Teilkapitalauszahlung
(none)                     annuity_capital_pp()            Capital left to annuitise
(none)                     commutation_pp()                Kleinbetragsrenten-Abfindung
a(k)                       annuity_pp(y)                   Annual annuity, 12 instalments
(none)                     db_pp(y)                        Death benefit, gross
(none)                     cv_pp(y)                        Rueckkaufswert, gross
(none)                     transfer_value_pp(y)            Anbieterwechsel value
(none)                     exit_charge_pp(t)               Stornoabzug and transfer
                                                           charge on the exits; an
                                                           AGGREGATE
(none)                     premiums(t)                     Eigenbeitrag income
(none)                     zulagen(t)                      Zulage income, SEPARATE
(none)                     int_credited(y)                 Interest credited, REPORTED
(none)                     claims(t, kind)                 Benefit outgo by kind
(none)                     expenses(t)                     Expense outgo
(none)                     commissions(t)                  Commission outgo
net_cf(t)                  net_cf(t)                       Net cash flow, income positive
liability_cf(t)            liability_cf(t)                 The same, outgo positive
=========================  ==============================  ==========================

The notes' ``k`` counts projection years, and is ``y`` on a policy issued at the valuation
date.

.. rubric:: Sign convention

:func:`net_cf` is **income positive** — contributions and *Zulagen* in, benefits, expenses
and commission out — the library-wide sign, and :func:`liability_cf` publishes the same
stream outgo-positive. The *Zulage* is a contribution with a different payer, published in
its own column and never folded into ``premiums``; the interest credited moves inside the
account and is in neither.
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
    """The saver's sex, as the table spells it.  **Reporting only: it enters no rate.**

    Riester tariffs have been **unisex** since a 2006 vintage, six years before the general
    unisex rule, so neither the contribution, the decrements nor the *Rentenfaktor* may read
    this cell.  It is carried because the administration records it, and its absence from
    every formula is the assertion worth making.
    """
    return model_point()["sex"]


def issue_age():
    """The attained age at which the contract was concluded, age last birthday.

    The age at issue, not at the valuation date: ``age(0)`` is the attained age then.
    """
    return int(data.issue_age()[idx])                                # noqa: F821


def rentenbeginn_age():
    """The attained age at which the payout phase begins, on a policy anniversary.

    Not before the completed 62nd year for a contract concluded from 2012, or the 60th
    before that, unless a statutory old-age benefit begins earlier: a certification
    condition of the AltZertG and not a tariff term.  Model point 13 sits at 62.
    """
    return int(data.rentenbeginn_age()[idx])                         # noqa: F821


def rentengarantie_years():
    """The *Rentengarantiezeit* in years from *Rentenbeginn*; 0 for a pure lifelong annuity.

    It changes **who is paid** — payments continue to beneficiaries — and never **how
    much**.
    """
    return int(data.rentengarantie_years()[idx])                     # noqa: F821


def rechnungszins():
    """i: the tariff's guaranteed rate of interest.

    At or below the *Höchstrechnungszins* of the contract's vintage: 0,25 % for the
    2024-vintage anchor, 0,90 % on the older model point 3.  A **model point** attribute, so
    each cohort of a block in force keeps its own.
    """
    return float(data.rechnungszins()[idx])                          # noqa: F821


def beitragssumme():
    """The *Beitragssumme* fixed at conclusion, in euros.

    The base of the acquisition charge, and on a policy to be issued of the initial
    commission and of the acquisition expense.  On the ``mindest`` contribution form it is a
    contractual figure rather than the sum the projection collects, because the § 86 minimum
    moves with income.  In force it is read until the last charge is taken, and for that
    alone, whatever the contribution has become since: :func:`proj_len` asks for it then.
    """
    return float(data.beitragssumme()[idx])                          # noqa: F821


def contrib_form():
    """The contribution form, ``mindest`` or ``fixed``, as the table spells it.

    ``mindest`` recomputes the § 86 *Mindesteigenbeitrag* every year from the previous
    calendar year's earnings, so the contribution rises with income and steps up when a
    *Kinderzulage* stops.  ``fixed`` is a level contractual contribution, which is what a
    *mittelbar* eligible spouse paying the 60 € *Sockelbeitrag* has, and a saver
    contributing at the § 10a ceiling.  A reporting cell: the projection reads
    ``Data.is_fixed``.
    """
    return model_point()["contrib_form"]


def contrib_fixed_pp():
    """The level own contribution under the ``fixed`` form, per policy a year."""
    return float(data.contrib_fixed_pp()[idx])                       # noqa: F821


def contrib_ratio():
    """The fraction of the *Mindesteigenbeitrag* actually paid, on the ``mindest`` form.

    1.00 pays the minimum in full and draws the full Zulagen.  Below 1.00 the § 86 Kürzung
    reduces the **subsidy** in the same proportion: it is not a lapse, not a premium holiday
    and not a cliff edge.  Model point 7 sits at 0.50 and draws exactly half.  Above 1.00
    the saver pays more than the minimum and draws no more for it.  At most 10, so that 100
    for the whole of it is refused.
    """
    return float(data.contrib_ratio()[idx])                          # noqa: F821


def contrib_extra_pp():
    """The unsubsidised contribution above the § 10a ceiling, per policy a year.

    It enters the account **and** the *Beitragsgarantie*, because the guarantee is on the
    *Altersvorsorgebeiträge* paid in and does not distinguish the pools, but it draws no
    Zulage and does not enlarge the entitlement.
    """
    return float(data.contrib_extra_pp()[idx])                       # noqa: F821


def rider_prem_pp():
    """The contribution applied to a biometric rider, per policy a year.

    **Not a cash flow of this model.**  The rider's own liability lives in
    ``products/berufsunfaehigkeit/``; what it does here is create the guarantee carve-out
    of :func:`guar_carve_out_pp`.  It is no part of :func:`eigenbeitrag_pp`, on which the
    *Mindesteigenbeitrag* is tested.
    """
    return float(data.rider_prem_pp()[idx])                          # noqa: F821


def bfs_year():
    """The 0-based policy year contributions stop from (*Beitragsfreistellung*); -1 for
    never.

    Counted from issue, as every policy year here: 4 stops them on the fourth anniversary,
    whatever the valuation date.  ``Riester_DE_S`` counts it from the valuation date.  A
    **state change, not a termination**: the count is continuous across it, the account
    keeps rolling, the guarantee stands still once the last Zulage has landed, and the
    acquisition charge keeps biting for its five contract years, which is what drives
    :func:`prem_to_av_pp` negative on model point 10.
    """
    return int(data.bfs_year()[idx])                                 # noqa: F821


def prem_freq():
    """The payment frequency, as the table spells it.

    A reporting cell: the projection reads ``Data.prem_freq_load``.
    """
    return model_point()["prem_freq"]


def income_id():
    """The key into *income_schedule.csv*, as the table spells it: a reporting cell."""
    return model_point()["income_id"]


def zulage_id():
    """The key into *zulage_schedule.csv*, as the table spells it: a reporting cell."""
    return model_point()["zulage_id"]


def scenario_id():
    """The key into *surplus_scenario.csv*, as the table spells it: a reporting cell."""
    return model_point()["scenario_id"]


def teilkapital_share():
    """The elected *Teilkapitalauszahlung*, as a share of the conversion capital.

    Zero to the statutory 0.30, at which :func:`teilkapital_pp` clamps it.  There is **no**
    lump sum on a commuted contract: a *Kleinbetragsrenten-Abfindung* is the whole capital
    in one payment.
    """
    return float(data.teilkapital_share()[idx])                      # noqa: F821


def rentenfaktor_guar():
    """R_g: the guaranteed *Rentenfaktor*, euros of monthly annuity per 10 000 € of capital.

    Struck at inception and contractual thereafter.  It is an **independent contract term**
    rather than a function of the model's own annuity basis, so it and
    :func:`rentenfaktor_curr` can disagree; :func:`rentenfaktor_applied` says which wins.
    1 or more, so that a factor left out, or given for one euro, is refused; a contract that
    guarantees none is given 1, and :func:`rentenfaktor_curr` strikes its annuity.  One on
    1 000 euros, or a year's, lies far from today's, and :func:`proj_len` refuses it.
    """
    return float(data.rentenfaktor_guar()[idx])                      # noqa: F821


def policy_count():
    """The number of policies the model point stands for, its ``policy_count`` column.

    A point in force at the valuation date counts the policies in force then, before any
    month-0 event: none that has ended by that date, and past the *Rentenbeginn* the
    policies whose annuitant is alive, whom :func:`pols_conv_init` counts with the dead of a
    running *Rentengarantiezeit*.  Any other point counts the policies it issues.  Either
    way the count enters the projection once: as :func:`pols_if_init` for the first, as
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


def dk_pp_init():
    """D(0): the *Deckungskapital* per policy in force at the valuation date, in euros, as
    month 0 opens.

    Where :func:`duration_mth_init` is a multiple of 12, the balance the policy year opens
    on, with the interest of the year before and without the contributions of month 0; on
    any other number, the balance after the contributions and charges of the year under way
    and before its interest.  0 on a policy not in force.
    """
    return float(data.dk_pp_init()[idx])                             # noqa: F821


def surplus_pp_init():
    """U(0): the *Überschussguthaben* per policy in force at the valuation date, in euros,
    as month 0 opens, like :func:`dk_pp_init`; 0 on a policy not in force."""
    return float(data.surplus_pp_init()[idx])                        # noqa: F821


def guar_pp_init():
    """G(0): the *Beitragsgarantie* per policy in force at the valuation date.

    The *Altersvorsorgebeiträge* credited so far, the saver's own and the Zulagen actually
    credited, less what a rider carved out and what an *Eigenheimbetrag* or a
    *Versorgungsausgleich* has taken off it, as month 0 opens: without the contributions of
    month 0 where it opens a policy year, and with those of the year under way otherwise.
    On the anchor it is **above** the account, the normal state of a charged contract in its
    early durations.  0 on a policy not in force.
    """
    return float(data.guar_pp_init()[idx])                           # noqa: F821


def zulage_init_pp():
    """The *Zulage* in flight at the valuation date, credited at the first policy
    anniversary on it or after it.

    The one the last contribution year begun before month 0 has earned, which the ZfA pays
    in arrear.  Where month 0 opens a policy year, that is the year before it, and the
    credit is month 0's; otherwise it is the year under way.  On model point 6 it carries
    the once-in-a-lifetime 200 € *Berufseinsteiger-Bonus* alongside the *Grundzulage*.  0 on
    a policy not in force, which has no contribution year behind it.
    """
    return float(data.zulage_init_pp()[idx])                         # noqa: F821


def income_init():
    """The contribution-liable earnings the first contribution of the projection is struck
    on, where it falls due within a year of the valuation date.

    Those of the calendar year before it, because the § 86 base is the *previous* year's.
    A policy to be issued needs it like one in force.  Zero for a *mittelbar
    zulageberechtigt* spouse, whose *Mindesteigenbeitrag* is then the 60 € *Sockelbeitrag*.
    """
    return float(data.income_init()[idx])                            # noqa: F821


def zulage_cum_pp_init():
    """The *Zulagen* a policy in force has been credited by the valuation date; 0 on any
    other."""
    return float(data.zulage_cum_pp_init()[idx])                     # noqa: F821


def pool_gefoerdert_pp_init():
    """The **subsidised** contributions a policy in force has been credited by the valuation
    date, the *Zulagen* among them; 0 on any other."""
    return float(data.pool_gefoerdert_pp_init()[idx])                # noqa: F821


def pool_ungefoerdert_pp_init():
    """The **unsubsidised** contributions a policy in force has been credited by the
    valuation date; 0 on any other."""
    return float(data.pool_ungefoerdert_pp_init()[idx])              # noqa: F821


def prem_freq_load_init():
    """The *Ratenzuschlag* multiplier a policy in force pays, that of its own tariff for the
    payment frequency it has now; 0 on any other."""
    return float(data.prem_freq_load_init()[idx])                    # noqa: F821


def annuity_month_pp_init():
    """The monthly annuity a policy past its *Rentenbeginn* is paid, fixed there; 0 on any
    other."""
    return float(data.annuity_month_pp_init()[idx])                  # noqa: F821


def pols_conv_init():
    """The policies that reached the *Rentenbeginn* with those in force past it; 0 on any
    other point.

    What a running *Rentengarantiezeit* pays: annuitants who have died since are among them,
    so it is ``policy_count()`` or more.
    """
    return float(data.pols_conv_init()[idx])                         # noqa: F821


# ==========================================================================
# The two clocks


def basis_ok():
    """True once every float Reference holds a number the formulas can run on.

    One that does not is refused by name, on every point alike, before anything is
    projected: :func:`proj_len` reads this first, and every report and check reads
    :func:`proj_len` first.  A NaN would otherwise read as a contract that is never
    commuted, an infinity as certain death at a cap, and a rate past 1 would turn a benefit
    negative.  The bound of each rate lies below what its shipped value would be in per
    cent: 0.1 for the interest of the annuity, and 0.2 for the *Bewertungsreserven*, whose
    1 % would otherwise double the account.
    """
    if not (valuation_year >= 1900.0 and valuation_year <= 2200.0):  # noqa: F821
        raise ValueError(f"valuation_year must be a number from 1900 to 2200, not "
                         f"{float(valuation_year)}")                 # noqa: F821
    if not (grundzulage >= 0.0 and grundzulage - grundzulage == 0.0):  # noqa: F821
        raise ValueError(f"grundzulage must be a number, 0 or more, not "
                         f"{float(grundzulage)}")                    # noqa: F821
    if not (kinderzulage_pre2008 >= 0.0                              # noqa: F821
            and kinderzulage_pre2008 - kinderzulage_pre2008 == 0.0):  # noqa: F821
        raise ValueError(f"kinderzulage_pre2008 must be a number, 0 or more, not "
                         f"{float(kinderzulage_pre2008)}")           # noqa: F821
    if not (kinderzulage_post2008 >= 0.0                             # noqa: F821
            and kinderzulage_post2008 - kinderzulage_post2008 == 0.0):  # noqa: F821
        raise ValueError(f"kinderzulage_post2008 must be a number, 0 or more, not "
                         f"{float(kinderzulage_post2008)}")          # noqa: F821
    if not (berufseinsteiger_bonus >= 0.0                            # noqa: F821
            and berufseinsteiger_bonus - berufseinsteiger_bonus == 0.0):  # noqa: F821
        raise ValueError(f"berufseinsteiger_bonus must be a number, 0 or more, not "
                         f"{float(berufseinsteiger_bonus)}")         # noqa: F821
    if not (mindest_rate >= 0.0 and mindest_rate <= 1.0):            # noqa: F821
        raise ValueError(f"mindest_rate must be a number from 0 to 1, not "
                         f"{float(mindest_rate)}")                   # noqa: F821
    if not (foerder_ceiling >= 0.0                                   # noqa: F821
            and foerder_ceiling - foerder_ceiling == 0.0):           # noqa: F821
        raise ValueError(f"foerder_ceiling must be a number, 0 or more, not "
                         f"{float(foerder_ceiling)}")                # noqa: F821
    if not (sockelbeitrag >= 0.0 and sockelbeitrag - sockelbeitrag == 0.0):  # noqa: F821
        raise ValueError(f"sockelbeitrag must be a number, 0 or more, not "
                         f"{float(sockelbeitrag)}")                  # noqa: F821
    if not (acq_charge_rate >= 0.0 and acq_charge_rate <= 1.0):      # noqa: F821
        raise ValueError(f"acq_charge_rate must be a number from 0 to 1, not "
                         f"{float(acq_charge_rate)}")                # noqa: F821
    if not (acq_charge_years >= 1.0                                  # noqa: F821
            and acq_charge_years - acq_charge_years == 0.0):         # noqa: F821
        raise ValueError(f"acq_charge_years must be a number, 1 or more, not "
                         f"{float(acq_charge_years)}")               # noqa: F821
    if not (admin_charge_prem_rate >= 0.0 and admin_charge_prem_rate <= 1.0):  # noqa: F821
        raise ValueError(f"admin_charge_prem_rate must be a number from 0 to 1, not "
                         f"{float(admin_charge_prem_rate)}")         # noqa: F821
    if not (admin_charge_fixed >= 0.0                                # noqa: F821
            and admin_charge_fixed - admin_charge_fixed == 0.0):     # noqa: F821
        raise ValueError(f"admin_charge_fixed must be a number, 0 or more, not "
                         f"{float(admin_charge_fixed)}")             # noqa: F821
    if not (guar_carve_out_cap >= 0.0 and guar_carve_out_cap <= 1.0):  # noqa: F821
        raise ValueError(f"guar_carve_out_cap must be a number from 0 to 1, not "
                         f"{float(guar_carve_out_cap)}")             # noqa: F821
    if not (slueb_rate >= 0.0 and slueb_rate <= 1.0):                # noqa: F821
        raise ValueError(f"slueb_rate must be a number from 0 to 1, not "
                         f"{float(slueb_rate)}")                     # noqa: F821
    if not (bewres_rate >= 0.0 and bewres_rate <= 0.2):              # noqa: F821
        raise ValueError(f"bewres_rate must be a number from 0 to 0.2, not "
                         f"{float(bewres_rate)}")                    # noqa: F821
    if not (teilkapital_cap >= 0.0 and teilkapital_cap <= 1.0):      # noqa: F821
        raise ValueError(f"teilkapital_cap must be a number from 0 to 1, not "
                         f"{float(teilkapital_cap)}")                # noqa: F821
    if not (kleinbetrag_threshold_mth >= 0.0                         # noqa: F821
            and kleinbetrag_threshold_mth - kleinbetrag_threshold_mth == 0.0):  # noqa: F821
        raise ValueError(f"kleinbetrag_threshold_mth must be a number, 0 or more, not "
                         f"{float(kleinbetrag_threshold_mth)}")      # noqa: F821
    if not (rentenfaktor_margin >= 0.0 and rentenfaktor_margin <= 1.0):  # noqa: F821
        raise ValueError(f"rentenfaktor_margin must be a number from 0 to 1, not "
                         f"{float(rentenfaktor_margin)}")            # noqa: F821
    if not (annuity_rechnungszins >= 0.0 and annuity_rechnungszins <= 0.1):  # noqa: F821
        raise ValueError(f"annuity_rechnungszins must be a number from 0 to 0.1, not "
                         f"{float(annuity_rechnungszins)}")          # noqa: F821
    if not (woolhouse >= 0.0 and woolhouse <= 0.5):                  # noqa: F821
        raise ValueError(f"woolhouse must be a number from 0 to 0.5, not "
                         f"{float(woolhouse)}")                      # noqa: F821
    if not (mort_be_factor >= 0.0 and mort_be_factor <= 10.0):       # noqa: F821
        raise ValueError(f"mort_be_factor must be a number from 0 to 10, not "
                         f"{float(mort_be_factor)}")                 # noqa: F821
    if not (annuity_mort_be_factor >= 0.0 and annuity_mort_be_factor <= 10.0):  # noqa: F821
        raise ValueError(f"annuity_mort_be_factor must be a number from 0 to 10, not "
                         f"{float(annuity_mort_be_factor)}")         # noqa: F821
    if not (annuity_base_year >= 1900.0 and annuity_base_year <= 2200.0):  # noqa: F821
        raise ValueError(f"annuity_base_year must be a number from 1900 to 2200, not "
                         f"{float(annuity_base_year)}")              # noqa: F821
    if not (stornoabzug_rate >= 0.0 and stornoabzug_rate <= 1.0):    # noqa: F821
        raise ValueError(f"stornoabzug_rate must be a number from 0 to 1, not "
                         f"{float(stornoabzug_rate)}")               # noqa: F821
    if not (transfer_charge >= 0.0                                   # noqa: F821
            and transfer_charge - transfer_charge == 0.0):           # noqa: F821
        raise ValueError(f"transfer_charge must be a number, 0 or more, not "
                         f"{float(transfer_charge)}")                # noqa: F821
    if not (expense_maint >= 0.0 and expense_maint - expense_maint == 0.0):  # noqa: F821
        raise ValueError(f"expense_maint must be a number, 0 or more, not "
                         f"{float(expense_maint)}")                  # noqa: F821
    if not (expense_infl >= -1.0 and expense_infl <= 1.0):           # noqa: F821
        raise ValueError(f"expense_infl must be a number from -1 to 1, not "
                         f"{float(expense_infl)}")                   # noqa: F821
    if not (expense_annuity >= 0.0                                   # noqa: F821
            and expense_annuity - expense_annuity == 0.0):           # noqa: F821
        raise ValueError(f"expense_annuity must be a number, 0 or more, not "
                         f"{float(expense_annuity)}")                # noqa: F821
    if not (expense_claim >= 0.0 and expense_claim - expense_claim == 0.0):  # noqa: F821
        raise ValueError(f"expense_claim must be a number, 0 or more, not "
                         f"{float(expense_claim)}")                  # noqa: F821
    if not (expense_acq >= 0.0 and expense_acq - expense_acq == 0.0):  # noqa: F821
        raise ValueError(f"expense_acq must be a number, 0 or more, not "
                         f"{float(expense_acq)}")                    # noqa: F821
    if not (expense_acq_rate >= 0.0 and expense_acq_rate <= 1.0):    # noqa: F821
        raise ValueError(f"expense_acq_rate must be a number from 0 to 1, not "
                         f"{float(expense_acq_rate)}")               # noqa: F821
    if not (comm_rate_init >= 0.0 and comm_rate_init <= 1.0):        # noqa: F821
        raise ValueError(f"comm_rate_init must be a number from 0 to 1, not "
                         f"{float(comm_rate_init)}")                 # noqa: F821
    if not (comm_rate_renew >= 0.0 and comm_rate_renew <= 1.0):      # noqa: F821
        raise ValueError(f"comm_rate_renew must be a number from 0 to 1, not "
                         f"{float(comm_rate_renew)}")                # noqa: F821
    if not (roll_fwd_tol >= 0.0 and roll_fwd_tol <= 1.0):            # noqa: F821
        raise ValueError(f"roll_fwd_tol must be a number from 0 to 1, not "
                         f"{float(roll_fwd_tol)}")                   # noqa: F821
    if acq_charge_years % 1.0 != 0.0:                                # noqa: F821
        raise ValueError(f"acq_charge_years must be a whole number of years, not "
                         f"{float(acq_charge_years)}")               # noqa: F821
    return True


def end_mth():
    """The policy month the projection ends at, ``12 * y_end()``: the end of the policy year
    in which the attained age is ``omega_age``.

    Counted from issue; :func:`proj_len` counts from the valuation date instead.  The last
    projected policy month is ``end_mth() - 1``.
    """
    return 12 * y_end()


def proj_len():
    """The number of months from the valuation date to the end of the mortality table.

    ``end_mth() - duration_mth_init()``: 768 for model point 2, issued at ``t = 0`` at age
    47, 732 for the anchor, three years into the same contract, and 771 for model point 24,
    issued three months after the valuation date.  The frame is ``t = 0, 1, ...,
    proj_len() - 1``; ``proj_len()`` is its exclusive end and the row count of
    :func:`result_cf`.  It runs to the last annuitant, so that the lifelong annuity is
    projected to exhaustion, and a contract commuted at the *Rentenbeginn* carries zeros to
    the end.

    It refuses, raising ``ValueError``, a Reference the formulas cannot run on
    (:func:`basis_ok`); a ``zulage_lag`` other than 1, because the opening state holds the
    *Zulage* of one year in flight; and, naming the point:

    * one at or past the end of the mortality table, which an in-force extract should not
      carry;
    * one the contract does not issue: an age at issue below ``issue_age_min``, 16;
    * a *Rentenbeginn* past ``omega_age``, or a *Rentengarantiezeit* that outlasts the
      mortality table, whose last instalments no month would pay;
    * one without a *Beitragssumme* whose acquisition charge is not all taken yet;
    * one still to be converted whose guaranteed *Rentenfaktor* lies below a third of
      today's, :func:`rentenfaktor_curr`, or above three times it, as one on 1 000 euros or
      a year's does.  1 passes: it stands for no guarantee.

    ``issue_age_min``, ``omega_age`` and ``Data.future_horizon_mth`` are the contract the
    compiled model's caches are sized from (``spec_sec.py``).  Lowering the first, or
    raising either of the others, needs the spec's sizes raised and the model rebuilt.
    """
    basis_ok()
    if zulage_lag != 1:                                              # noqa: F821
        raise ValueError(f"zulage_lag must be 1, not {zulage_lag}")  # noqa: F821
    n = end_mth() - duration_mth_init()
    if n <= 0:
        raise ValueError(f"point_id {point_id()}: duration_mth {duration_mth_init()} is at "
                         f"or past the end of the mortality table, policy month "
                         f"{end_mth()}")
    if issue_age() < issue_age_min:                                  # noqa: F821
        raise ValueError(f"point_id {point_id()}: issue_age {issue_age()} is below "
                         f"issue_age_min, {issue_age_min}")          # noqa: F821
    if rentenbeginn_age() > omega_age:                               # noqa: F821
        raise ValueError(f"point_id {point_id()}: rentenbeginn_age {rentenbeginn_age()} is "
                         f"above omega_age, {omega_age}")            # noqa: F821
    if y_conv() + rentengarantie_years() > y_end():
        raise ValueError(f"point_id {point_id()}: the Rentengarantiezeit ends at age "
                         f"{rentenbeginn_age() + rentengarantie_years()}, after the "
                         f"mortality table, omega_age {omega_age}")  # noqa: F821
    if (y_next() <= y_conv() and y_next() < acq_charge_years         # noqa: F821
            and acq_charge_rate > 0.0 and not beitragssumme() > 0.0):  # noqa: F821
        raise ValueError(f"point_id {point_id()}: beitragssumme must be a number above 0 "
                         f"until the last acquisition charge is taken")
    factor = rentenfaktor_guar()
    if not is_converted() and factor != 1.0:
        today = rentenfaktor_curr()
        if not (3.0 * factor >= today and factor <= 3.0 * today):
            raise ValueError(f"point_id {point_id()}: rentenfaktor_guar must be from a "
                             f"third of today's {today:.2f} to three times it, or 1 for "
                             f"none, in euros a month for 10 000 euros of capital, not "
                             f"{factor}")
    return n


def duration_mth_init():
    """The policy months begun before the valuation date, the ``duration_mth`` column.

    36 for a policy issued three years before the valuation date, to the day or two weeks
    short of it, whose fourth year's contribution is month 0's; 37 for one issued three
    years and two weeks before it, which has paid that; 0 for one issued on it; and -3 for
    one to be issued three months after it, which ``Data`` admits up to
    ``future_horizon_mth`` months ahead.
    """
    return int(data.duration_mth()[idx])                             # noqa: F821


def duration_mth(t):
    """Policy months from issue to the start of month t, the **policy** clock.

    ``duration_mth_init() + t``.  Negative before issue.  Everything contractual reads this
    clock, through :func:`duration`, :func:`contract_year` and :func:`age`.
    """
    return duration_mth_init() + t


def t_entry():
    """The first month the policy is on the books: ``max(0, -duration_mth_init())``.

    0 for a point in force at the valuation date or issued at it, ``k`` for one issued ``k``
    months later: the base of the count's recursion.
    """
    return max(0, -duration_mth_init())


def is_active(t):
    """Whether month t is inside cover, on the books: ``t >= t_entry()`` and
    ``duration_mth(t) < end_mth()``.

    False before issue, from the end of the mortality table, and before the valuation date,
    which is no part of the projection.  Outside cover every count is zero, and so every
    cash flow, and no table is read at a contract year or an age the policy does not have.
    """
    return t >= t_entry() and duration_mth(t) < end_mth()


def duration(t):
    """d(t): completed policy **years** at the start of month t, ``duration_mth(t) // 12``.

    The policy year ``y`` month t falls in, at which every cell of a year is read.  It steps
    on the anniversary.  Negative before issue.
    """
    return duration_mth(t) // 12


def contract_year(t):
    """The contractual **1-based** contract year label of month t, ``duration(t) + 1``.

    The key of *lapse_table.csv*.
    """
    return duration(t) + 1


def age(t):
    """x(t): attained age last birthday in month t, ``issue_age + duration(t)``.

    The age **steps on the anniversary** and not monthly, so the twelve months of a policy
    year share one annual death rate.
    """
    return issue_age() + duration(t)


def age_y(y):
    """x(k): attained age last birthday in policy year y, ``issue_age + y``."""
    return issue_age() + y


def is_anniv(t):
    """Whether month t is the **last** of a policy year inside cover.

    Where a policy year closes: the interest credit, and the certainty that the terminal
    year kills the last survivor.
    """
    return is_active(t) and duration_mth(t) % 12 == 11


def prem_due(t):
    """Whether month t is the **first** of a policy year inside cover, in which its
    contributions fall due.

    The *Eigenbeitrag*, the unsubsidised contribution and the ZfA's Zulage payment are all
    **annual** events and all fall there.  The *Ratenzuschlag* is why a fractionated payment
    mode needs no finer grid than this: a German tariff prices monthly or quarterly payment
    by **loading the amount** through :func:`prem_freq_load`, not by moving the contribution
    year.  The Zulage is not fractionated at all: the ZfA pays the provider once a year.
    """
    return is_active(t) and duration_mth(t) % 12 == 0


def y_start():
    """The policy year the projection opens in: ``max(duration_mth_init(), 0) // 12``.

    0 for a policy not in force.  For one in force it is the year under way, or the one
    month 0 opens where :func:`duration_mth_init` is a multiple of 12.  Its interest is the
    first the projection credits; what earlier years did is in the opening state, and the
    cells of a year are 0 there.
    """
    return max(duration_mth_init(), 0) // 12


def y_next():
    """The first policy year to **begin** in the projection.

    :func:`y_start` where month 0 opens it, and otherwise the year after it: the
    contributions, the Zulage and the charges of the year under way are history, which the
    opening balances hold, and those of the next are the first to come.
    """
    return (max(duration_mth_init(), 0) + 11) // 12


def y_conv():
    """T: the policy year that opens with the *Rentenbeginn*, ``rentenbeginn_age -
    issue_age``.

    The boundary between the two phases and the single moment at which the
    *Beitragsgarantie* is tested.  ``is_accum_y(y)`` holds strictly before it; this year is
    the first payout year, because the first annuity instalment falls at *Rentenbeginn* and
    the account is extinguished there.  Before :func:`y_start` on most policies past it.
    """
    return rentenbeginn_age() - issue_age()


def y_end():
    """The policy year the projection ends before, ``omega_age - issue_age + 1``.

    The number of policy years from issue to the end of the mortality table: in year
    ``y_end() - 1`` the attained age is ``omega_age`` and ``mort_rate`` is 1.
    """
    return omega_age - issue_age() + 1                               # noqa: F821


def t_year(y):
    """The first month of policy year y in the projection: ``max(12 y -
    duration_mth_init(), 0)``.

    The month it begins in, and 0 for the one under way at the valuation date.  Its last
    month is ``t_year(y + 1) - 1``.
    """
    return max(12 * y - duration_mth_init(), 0)


def conv_mth():
    """The policy month of the *Rentenbeginn*, ``12 * y_conv()``."""
    return 12 * y_conv()


def t_conv():
    """The month of the *Rentenbeginn* in the projection, ``conv_mth() -
    duration_mth_init()``.

    The last accumulation month is ``t_conv() - 1``; the *Teilkapitalauszahlung*, the
    *Abfindung* and the first monthly annuity instalment are all paid at ``t = t_conv()``.
    Negative on a policy past it.
    """
    return conv_mth() - duration_mth_init()


def is_converted():
    """Whether the *Rentenbeginn* lies before the valuation date.

    Its conversion is history then: the annuity it bought and the policies it was struck on
    are read from the model point.  A policy whose *Rentenbeginn* **is** the valuation date,
    or is less than a month after it, converts in month 0, and is not.
    """
    return duration_mth_init() > conv_mth()


def is_accum_y(y):
    """Whether policy year y is one of accumulation, ``y < y_conv()``.

    Contributions, the charges, the interest credit and the surrender and transfer
    decrements all live here.  The Zulage credit also runs **at** ``y_conv()``: the final
    contribution year's subsidy lands in the conversion year, and dropping it silently
    removes a full year's subsidy from both the account and the guarantee.
    """
    return y < y_conv()


def is_accum(t):
    """Whether the contract is accumulating in month t: inside cover, before
    :func:`t_conv`."""
    return is_active(t) and t < t_conv()


def is_payout_y(y):
    """Whether policy year y is one of payout, ``y >= y_conv()``."""
    return y >= y_conv()


def is_payout(t):
    """Whether month t is in the payout phase: inside cover, from :func:`t_conv` on.

    The conversion month is its first: the lump sum, the commutation and the first monthly
    annuity instalment are all paid there.
    """
    return is_active(t) and t >= t_conv()


def is_contrib_y(y):
    """Whether the saver pays a contribution in policy year y.

    A year that begins in the projection (:func:`y_next`), before the *Rentenbeginn* and
    before the *Beitragsfreistellung* where the contract has one.
    """
    return y >= y_next() and y < y_conv() and (bfs_year() < 0 or y < bfs_year())


def val_year(y):
    """The year after the valuation date policy year y begins in, 0-based:
    ``(12 y - duration_mth_init()) // 12``.

    The row of *zulage_schedule.csv* its contribution year reads, and one more than the row
    of *income_schedule.csv*.  0 for the first policy year to begin in the projection,
    except on a policy issued a year or more after the valuation date.
    """
    return (12 * y - duration_mth_init()) // 12


def decl_year(y):
    """The year after the valuation date policy year y closes in, 0-based: ``(12 (y + 1) - 1
    - duration_mth_init()) // 12``.

    The row of *surplus_scenario.csv* its credit of interest takes: that of the month the
    interest is credited in, the policy year's last.  0 for the policy year under way at the
    valuation date, and ``y`` on a policy issued at it.
    """
    return (12 * (y + 1) - 1 - duration_mth_init()) // 12


def calendar_year(t):
    """tau(t): the calendar year of month t, ``valuation_year + t // 12``.

    On the **valuation** clock: it steps each year after the valuation date, for every point
    alike.  The annuitants' mortality of month t is improved to it.
    """
    return valuation_year + t // 12                                  # noqa: F821


def inflation_factor(t):
    """Expense inflation on the maintenance expense, ``(1 + pi) ** (t // 12)``.

    On the **valuation** clock: ``t`` counts months from the valuation date, so the expense
    is in valuation-date euros whatever the policy's age, and every point of a block
    inflates alike.  ``Riester_DE_S`` inflates from issue; on a point issued at ``t = 0``
    the two are the same.
    """
    return (1.0 + expense_infl) ** (t // 12)                         # noqa: F821


# ==========================================================================
# Decrement rates


def mort_rate_at_age(x):
    """The accumulation-phase table death rate at attained age x.

    A **[std]** proxy for DAV 2008 T, read from *mort_table_accum.csv* and carrying no
    improvement dimension.  Forced to 1 at ``omega_age`` so that the exits close exactly
    whatever the table says; an age the table does not give is refused, naming the point.
    """
    if x >= omega_age:                                               # noqa: F821
        return 1.0
    if x < data.mort_accum_age_first() or x > data.mort_accum_age_last():  # noqa: F821
        raise ValueError(f"point_id {point_id()}: mort_table_accum.csv has no rate at age "
                         f"{x}")
    return float(data.mort_accum_array()[x])                         # noqa: F821


def annuity_mort_rate(x, j):
    """q(x, tau): the **generational** annuitant death rate at age x, ``j`` years after the
    valuation year.

    ``qx_base(x) x (1 - improvement(x))^(tau - annuity_base_year)`` in the calendar year
    ``tau = valuation_year + j``, from *annuity_mort_table.csv*, a **[std]** proxy for DAV
    2004 R.  It depends on **both** arguments, and that is the property a replacement may
    not drop: a twenty-year-deferred annuitisation happens on the mortality of its own
    conversion year, and a period-table proxy understates it by a margin that dwarfs every
    other assumption here.  Strictly decreasing in ``j`` below ``omega_age``, where it is
    forced to 1.  Capped at 1, which ``Riester_DE_S`` leaves uncapped: a table whose base
    year lies after the valuation date is improved backwards.  An age the table does not
    give is refused, naming the point.
    """
    if x >= omega_age:                                               # noqa: F821
        return 1.0
    if x < data.annuity_age_first() or x > data.annuity_age_last():  # noqa: F821
        raise ValueError(f"point_id {point_id()}: annuity_mort_table.csv has no rate at "
                         f"age {x}")
    qx = float(data.annuity_qx_array()[x])                           # noqa: F821
    improvement = float(data.annuity_improve_array()[x])             # noqa: F821
    return min(qx * (1.0 - improvement)
               ** (valuation_year + j - annuity_base_year), 1.0)     # noqa: F821


def mort_rate(t):
    """q(t): the **annual** death rate of month t, on the best-estimate basis; 0 outside
    cover.

    The basis **switches at ``t_conv()``**, and the two adjustments run in opposite
    directions because the direction of prudence forks by product.  In accumulation the
    rate is ``mort_rate_at_age(x(t)) x mort_be_factor`` with the factor at 0.80: a
    first-order *death* table assumes mortality higher than expected, so the best estimate
    sits below it.  In payout it is ``annuity_mort_rate(x(t), t // 12) x
    annuity_mort_be_factor`` with the factor at 1.15: a first-order *annuity* table assumes
    mortality lower than expected, so the best estimate sits above it.  Using one table for
    both phases, or one factor in both directions, is a listed pitfall.

    The age steps on the policy anniversary, and the calendar year the annuitants' rate is
    improved to on the anniversary of the valuation date.
    """
    if not is_active(t):
        return 0.0
    x = age(t)
    if x >= omega_age:                                               # noqa: F821
        return 1.0
    if is_accum(t):
        return min(mort_rate_at_age(x) * mort_be_factor, 1.0)        # noqa: F821
    return min(annuity_mort_rate(x, t // 12) * annuity_mort_be_factor, 1.0)  # noqa: F821


def mort_rate_mth(t):
    """The **monthly** death rate applied in month t, ``1 - (1 - mort_rate(t))^(1/12)``.

    The geometric twelfth, so that twelve months compound back to the annual rate.
    ``mort_rate(t) / 12`` would not close, and the residue it leaves grows with the rate —
    largest exactly where this product's cash flows are, in the tail of a lifelong annuity.

    A rate of **1 is a certainty and is not twelfth-rooted**: at the terminal age the whole
    cohort dies in the policy year's last month, so the annuity is paid for the whole of
    that year and nobody is left after it.
    """
    q = mort_rate(t)
    if q >= 1.0:
        return 1.0 if is_anniv(t) else 0.0
    return 1.0 - (1.0 - q) ** (1.0 / 12.0)


def lapse_rate(t):
    """w(t): the **annual** surrender rate of the contract year month t falls in.

    Read from *lapse_table.csv* at ``contract_year(t)``; a year the table does not give is
    refused, naming the point.  Zero from ``t_conv()``: a contract in payment cannot be
    surrendered.  The level is deliberately small — a *Kündigung* is *schädliche
    Verwendung*, repaying every Zulage and every § 10a relief and taxing the accumulated
    growth, against a surrender value already below the contributions paid in the early
    years — so the German market's description of a Riester contract as economically
    unsurrenderable is stated numerically rather than only in prose.
    """
    if not is_accum(t):
        return 0.0
    n = contract_year(t)
    if n > data.lapse_last_year():                                   # noqa: F821
        raise ValueError(f"point_id {point_id()}: lapse_table.csv has no rates for "
                         f"contract year {n}")
    return float(data.lapse_rate_array()[n])                         # noqa: F821


def lapse_rate_mth(t):
    """The **monthly** surrender rate applied in month t, the geometric twelfth of ``w(t)``.

    ``1 - (1 - lapse_rate(t))^(1/12)``, so that twelve months compound back to the contract
    year's annual rate.  A rate of 1 falls whole in the year's last month.
    """
    w = lapse_rate(t)
    if w <= 0.0:
        return 0.0
    if w >= 1.0:
        return 1.0 if is_anniv(t) else 0.0
    return 1.0 - (1.0 - w) ** (1.0 / 12.0)


def transfer_rate(t):
    """theta(t): the **annual** *Anbieterwechsel* rate of the contract year, from
    *lapse_table.csv*.

    Set **above** :func:`lapse_rate` at every duration.  The statutory *Wechselrecht* moves
    the capital to another certified contract with no subsidy consequence at all, so it
    dominates surrender for any saver who wants out of the provider but not out of the
    system.  Zero from ``t_conv()``; a year the table does not give is refused, naming the
    point.
    """
    if not is_accum(t):
        return 0.0
    n = contract_year(t)
    if n > data.lapse_last_year():                                   # noqa: F821
        raise ValueError(f"point_id {point_id()}: lapse_table.csv has no rates for "
                         f"contract year {n}")
    return float(data.transfer_rate_array()[n])                      # noqa: F821


def transfer_rate_mth(t):
    """The **monthly** *Anbieterwechsel* rate applied in month t, the geometric twelfth."""
    h = transfer_rate(t)
    if h <= 0.0:
        return 0.0
    if h >= 1.0:
        return 1.0 if is_anniv(t) else 0.0
    return 1.0 - (1.0 - h) ** (1.0 / 12.0)


# ==========================================================================
# The subsidy: the reference earnings, the entitlement and its two lags


def income_ref(y):
    """Y(k): the contribution-liable earnings the § 86 minimum of policy year y is struck
    on.

    The **previous calendar year's** earnings: ``income_init()`` where the year begins
    within a year of the valuation date, otherwise the row of *income_schedule.csv* one
    year before :func:`val_year`.  This is the first of the model's two lags and it is a
    **calendar** lag; the second, the ZfA payment lag in :func:`zulage_pp`, runs from one
    contribution year to the next.  They are different lags and collapsing them into one is
    the first listed pitfall.  Zero once the accumulation has ended, in a policy year that
    had begun before the valuation date, and where no contribution to come needs a path and
    the point names none.  A year the path does not give is refused, naming the point.
    """
    if y < y_next() or y >= y_conv():
        return 0.0
    j = val_year(y)
    if j == 0:
        return income_init()
    path = data.income_no()[idx]                                     # noqa: F821
    if path < 0:
        return 0.0
    if j - 1 > data.income_last_year()[path]:                        # noqa: F821
        raise ValueError(f"point_id {point_id()}: income_schedule.csv has no earnings for "
                         f"year {j - 1}")
    return float(data.income_array()[path, j - 1])                   # noqa: F821


def zulage_entitlement_pp(y):
    """Z*(k): the full § 84/85 *Altersvorsorgezulage* entitlement of contribution year y.

    ``grundzulage x unmittelbar + kinderzulage_pre2008 x n_pre + kinderzulage_post2008 x
    n_post + berufseinsteiger_bonus x bonus``, with the drivers read from
    *zulage_schedule.csv* at :func:`val_year`.  The two *Kinderzulage* rates are a permanent
    **birth-cohort** split rather than a transitional rule, so a contract can draw both at
    once — model point 3 draws 175 + 185 + 300 = 660,00 € — and using a single rate is a
    listed pitfall.  Zero where :func:`income_ref` is; a year the path does not give is
    refused, naming the point.
    """
    if y < y_next() or y >= y_conv():
        return 0.0
    path = data.zulage_no()[idx]                                     # noqa: F821
    if path < 0:
        return 0.0
    j = val_year(y)
    if j > data.zulage_last_year()[path]:                            # noqa: F821
        raise ValueError(f"point_id {point_id()}: zulage_schedule.csv has no entitlement "
                         f"for year {j}")
    direct = float(data.zulage_unmittelbar_array()[path, j])         # noqa: F821
    pre = float(data.kinder_pre2008_array()[path, j])                # noqa: F821
    post = float(data.kinder_post2008_array()[path, j])              # noqa: F821
    bonus = float(data.zulage_bonus_array()[path, j])                # noqa: F821
    return (grundzulage * direct + kinderzulage_pre2008 * pre        # noqa: F821
            + kinderzulage_post2008 * post                           # noqa: F821
            + berufseinsteiger_bonus * bonus)                        # noqa: F821


def mindesteigenbeitrag_pp(y):
    """M(k): the § 86 *Mindesteigenbeitrag* of contribution year y.

    ``max(sockelbeitrag, min(mindest_rate x Y(k), foerder_ceiling) - Z*(k))``: 4 % of the
    previous calendar year's contribution-liable earnings, capped at the 2 100 €
    *Sonderausgaben* ceiling, **less** the full entitlement, and floored at the 60 €
    *Sockelbeitrag*.  The floor is what makes the product's economics extraordinary at low
    incomes: on model point 4, 60,00 € of own money draws 775,00 € of Zulagen.  Zero where
    :func:`income_ref` is past.
    """
    if y < y_next() or y >= y_conv():
        return 0.0
    return max(min(mindest_rate * income_ref(y), foerder_ceiling)    # noqa: F821
               - zulage_entitlement_pp(y), sockelbeitrag)            # noqa: F821


def eigenbeitrag_pp(y):
    """E(k): the saver's own contribution in policy year y, **before** the *Ratenzuschlag*.

    ``contrib_ratio() x M(k)`` on the ``mindest`` form and ``contrib_fixed_pp()`` on the
    ``fixed`` one, in the years the saver pays (:func:`is_contrib_y`): the last is
    ``y_conv() - 1``.  This is the amount that reaches the *Sparbeitrag* base and the
    *Beitragsgarantie*; :func:`eigenbeitrag_paid_pp` is what the saver hands over.
    """
    if not is_contrib_y(y):
        return 0.0
    if data.is_fixed()[idx] == 1:                                    # noqa: F821
        return contrib_fixed_pp()
    return contrib_ratio() * mindesteigenbeitrag_pp(y)


def prem_freq_load():
    """phi: the *Ratenzuschlag* multiplier of this policy's payment frequency.

    A **charge**: the saver pays ``E(k) x phi`` and only ``E(k)`` reaches the *Sparbeitrag*
    base and the *Beitragsgarantie*, so the loading enlarges :func:`premiums` and leaves
    :func:`prem_to_av_pp`, :func:`guar_pp` and every benefit untouched.  A term of the
    contract: a policy in force keeps its own, :func:`prem_freq_load_init`, and
    *freq_loading.csv* prices new business.
    """
    if duration_mth_init() > 0:
        return prem_freq_load_init()
    return float(data.prem_freq_load()[idx])                         # noqa: F821


def eigenbeitrag_paid_pp(y):
    """E(k) phi: the own contribution the saver actually pays, after the *Ratenzuschlag*.

    The loading is a charge, so this is larger than :func:`eigenbeitrag_pp` on any
    non-annual frequency while nothing that touches the account or the guarantee changes.
    """
    return eigenbeitrag_pp(y) * prem_freq_load()


def zulage_granted_pp(y):
    """Zhat(k): the entitlement of contribution year y after the § 86 Kürzung.

    ``Z*(k) x min(1, E(k) / M(k))``.  The sanction for underpaying is **proportional, not a
    cliff edge**: a saver paying half the *Mindesteigenbeitrag* draws half the Zulagen
    rather than none.  Model point 7 sits at exactly that.  Zero in a year the saver pays
    nothing, and in one that had begun before the valuation date, whose Zulage is in flight:
    :func:`zulage_init_pp`.
    """
    if not is_contrib_y(y):
        return 0.0
    m = mindesteigenbeitrag_pp(y)
    if m <= 0.0:
        return 0.0
    return zulage_entitlement_pp(y) * min(eigenbeitrag_pp(y) / m, 1.0)


def zulage_pp(y):
    """Z(k): the Zulage actually **credited** to the contract in policy year y.

    That of the contribution year before, because the ZfA determines an entitlement per
    contribution year and pays the provider in the following one: ``zulage_init_pp()`` in
    the first policy year to begin in the projection, and ``zulage_granted_pp(y - 1)``
    after it.  This is the **second** of the model's two lags and not the calendar lag of
    :func:`income_ref`.

    ``zulage_pp(y_conv())`` is **non-zero**: contributions stop at ``y_conv() - 1`` and the
    Zulage they earned lands in the conversion year, where it must be credited, guaranteed
    and converted before the *Beitragsgarantie* is tested.  It is zero after that, and
    before the valuation date.
    """
    if y < y_next() or y > y_conv():
        return 0.0
    if y == y_next():
        return zulage_init_pp()
    return zulage_granted_pp(y - zulage_lag)                         # noqa: F821


def zulage_cum_pp(y):
    """Cumulative Zulagen credited up to and including policy year y, from issue.

    The ZfA-reclaimable limb of the *Rückzahlungsbetrag* that a *Kündigung* triggers, and a
    **diagnostic only**: it is never netted from a benefit, because the withholding is a
    tax collection the provider performs on the state's behalf and not a reduction in the
    insurer's obligation.  A policy in force brings what it has been credited,
    :func:`zulage_cum_pp_init`; zero before :func:`y_start`.
    """
    if y < y_start():
        return 0.0
    if y == y_start():
        return zulage_cum_pp_init() + zulage_pp(y)
    return zulage_cum_pp(y - 1) + zulage_pp(y)


# ==========================================================================
# Contributions, charges and the Sparbeitrag


def contrib_extra_pp_y(y):
    """The unsubsidised contribution of policy year y, per policy: ``contrib_extra_pp()`` in
    the years the saver pays (:func:`is_contrib_y`), and zero in every other."""
    return contrib_extra_pp() if is_contrib_y(y) else 0.0


def contrib_total_pp(y):
    """C(k): the total contribution **received** in policy year y, per policy.

    ``eigenbeitrag_paid_pp(y) + zulage_pp(y) + contrib_extra_pp_y(y)``.  It carries the
    *Ratenzuschlag*, which :func:`admin_charge_pp` deducts straight back out, so the loading
    is taken exactly once and :func:`prem_to_av_pp` is invariant to the payment frequency.
    """
    return eigenbeitrag_paid_pp(y) + zulage_pp(y) + contrib_extra_pp_y(y)


def acq_charge_pp(y):
    """K_a(k): the acquisition charge deducted in policy year y, per policy.

    ``acq_charge_rate x beitragssumme() / acq_charge_years`` in contract years 1 to 5 and
    zero afterwards.  The AltZertG requires acquisition and distribution costs to be spread
    over **at least five years**, which is a materially tighter constraint on *Zillmerung*
    than anything the VVG imposes on a Schicht-3 contract.  The charge runs for its five
    contract years **whether or not contributions are paid**, so on a *beitragsfrei*
    contract it drives :func:`prem_to_av_pp` negative; stopping it at *Beitragsfreistellung*
    is a listed pitfall.  A policy in force bears the charges of the contract years it has
    left: zero in a year that had begun before the valuation date.
    """
    if y < y_next() or y > y_conv() or y >= acq_charge_years:        # noqa: F821
        return 0.0
    return acq_charge_rate * beitragssumme() / acq_charge_years      # noqa: F821


def admin_charge_pp(y):
    """K_v(k): the administration charge deducted in policy year y, per policy.

    ``admin_charge_prem_rate`` of the contribution credited — **Zulagen included**, which
    is a standardization the German corpus does not settle and which matters most on
    exactly the low-income cells the product was designed for — plus a fixed
    ``admin_charge_fixed`` a year, plus the *Ratenzuschlag* ``E(k)(phi - 1)`` that
    :func:`contrib_total_pp` collected.  The percentage base is the **unloaded**
    contribution, so the loading is neither charged twice nor credited.  Zero after the
    conversion year, and in a year that had begun before the valuation date.
    """
    if y < y_next() or y > y_conv():
        return 0.0
    base = eigenbeitrag_pp(y) + zulage_pp(y) + contrib_extra_pp_y(y)
    return (admin_charge_prem_rate * base + admin_charge_fixed       # noqa: F821
            + eigenbeitrag_pp(y) * (prem_freq_load() - 1.0))


def prem_to_av_pp(y):
    """S(k): the *Sparbeitrag* — the part of the contribution credited to the account.

    ``contrib_total_pp(y) - acq_charge_pp(y) - admin_charge_pp(y)``.  **It may be
    negative**: the fixed administration charge and the five-year acquisition charge
    continue on a *beitragsfrei* contract with no contribution to meet them, so the
    *Deckungskapital* falls.  That is the mechanic model point 10 exists to show, and it is
    a property of the German cost-spreading rule rather than a modelling artefact.  Zero in
    a policy year that had begun before the valuation date: :func:`dk_pp_init` holds it.
    """
    if y < y_next() or y > y_conv():
        return 0.0
    return contrib_total_pp(y) - acq_charge_pp(y) - admin_charge_pp(y)


# ==========================================================================
# The account: two balances, one credited rate


def decl_rate(y):
    """j(k): the declared *laufende Verzinsung* policy year y is credited, from
    *surplus_scenario.csv* at :func:`decl_year`.

    It **includes** the *Rechnungszins*: ``j - i`` is the *laufende
    Zinsüberschussbeteiligung* and adding the two together is the German arithmetic error
    this model is built to make visible.  Today's declaration, which reaches the policies in
    force and those still to be issued alike.  Zero from ``y_conv()``, where the account is
    extinguished, and before :func:`y_start`.  The largest single lever in the model and the
    least supported — no declared rate at any carrier was established, so ``base`` is a
    round number and ``low`` is a stress rather than a forecast.  A year the path does not
    give is refused, naming the point.
    """
    if y < y_start() or y >= y_conv():
        return 0.0
    path = data.scenario_no()[idx]                                   # noqa: F821
    j = decl_year(y)
    if j > data.decl_last_year()[path]:                              # noqa: F821
        raise ValueError(f"point_id {point_id()}: surplus_scenario.csv has no rate for "
                         f"year {j}")
    return float(data.decl_rate_array()[path, j])                    # noqa: F821


def int_guar_pp(y):
    """The guaranteed interest credited at the end of policy year y, ``i x (D(k) + S(k))``.

    Credited on the *Deckungskapital* **plus the year's Sparbeitrag**, so a contribution
    earns a full year's interest in the year it is paid: contributions fall at the start of
    the year and interest at the end of it.
    """
    if y < y_start() or y >= y_conv():
        return 0.0
    return rechnungszins() * (dk_pp(y) + prem_to_av_pp(y))


def int_surplus_pp(y):
    """The declared surplus above the guaranteed rate, credited at the end of policy year y.

    ``(j(k) - i) x (D(k) + S(k)) + j(k) x U(k)``.  The *Überschussguthaben* bears the
    **whole** declared rate, because it carries no guarantee to carve out of it; the
    *Deckungskapital* bears only the excess here, having already been credited ``i`` in
    :func:`int_guar_pp`.
    """
    if y < y_start() or y >= y_conv():
        return 0.0
    return ((decl_rate(y) - rechnungszins()) * (dk_pp(y) + prem_to_av_pp(y))
            + decl_rate(y) * surplus_acct_pp(y))


def int_credited_pp(y):
    """The total interest credited to the account in policy year y, per policy.

    ``int_guar_pp(y) + int_surplus_pp(y)``, which equals ``j(k) x (D(k) + S(k) + U(k))``
    exactly: the whole account grows at the declared rate and the split between the two
    legs is guarantee accounting rather than two investment strategies.
    """
    return int_guar_pp(y) + int_surplus_pp(y)


def dk_pp(y):
    """D(k): the *Deckungskapital* per policy at the **start** of policy year y.

    ``(D(k-1) + S(k-1)) x (1 + i)``: the part of the account the *Rechnungszins*
    guarantees, from :func:`dk_pp_init` at :func:`y_start`.  In the policy year under way at
    the valuation date that is the balance after its contributions and charges, which
    :func:`prem_to_av_pp` therefore does not add again.  Extinguished from ``y_conv() + 1``,
    where the capital has become an annuity, on a policy past its *Rentenbeginn* throughout,
    and zero before :func:`y_start`.
    """
    if y < y_start() or y > y_conv() or is_converted():
        return 0.0
    if y == y_start():
        return dk_pp_init()
    return (dk_pp(y - 1) + prem_to_av_pp(y - 1)) * (1.0 + rechnungszins())


def surplus_acct_pp(y):
    """U(k): the *Überschussguthaben* per policy at the start of policy year y.

    *Verzinsliche Ansammlung*: the declared surplus accrues in a second account beside the
    *Deckungskapital* and bears the declared rate, from :func:`surplus_pp_init` at
    :func:`y_start`.  Zero wherever :func:`dk_pp` is extinguished or not yet carried.
    """
    if y < y_start() or y > y_conv() or is_converted():
        return 0.0
    if y == y_start():
        return surplus_pp_init()
    return surplus_acct_pp(y - 1) + int_surplus_pp(y - 1)


def av_total_pp(y):
    """A(k) = D(k) + U(k): the total account value per policy at the start of policy year y.

    The death benefit, the base of the *Rückkaufswert* and of the transfer value, and the
    quantity the *Beitragsgarantie* is compared with at *Rentenbeginn*.  **Zero for
    ``y > y_conv()``**: the account is extinguished at conversion, which is why a death in
    the payout phase pays nothing outside the *Rentengarantiezeit*.

    **Named ``av_total_pp`` and not ``av_pp``.**  Across delib ``av_pp`` is the *principal*
    balance alone, with the *verzinsliche Ansammlung* beside it as ``av_sur_pp``.  This
    model's two balances are :func:`dk_pp` and :func:`surplus_acct_pp`, and what the
    benefits are struck on is their **sum**, which is a third quantity.
    """
    return dk_pp(y) + surplus_acct_pp(y)


def av_total_pp_at(y, timing):
    """The account value per policy at an instant of policy year y.

    ``BEF_PREM``
        A(k), before the year's contribution is credited; in the year under way at the
        valuation date, the balance that date finds, which lies after it.

    ``AFT_PREM``
        A(k) + S(k), after the *Sparbeitrag* and before interest: the base the year's
        interest is credited on.

    ``AFT_INT``
        A(k+1), after interest and before the decrements act.  This is what a death,
        surrender or transfer benefit of policy year y is struck on: an exiting policy takes
        the full year's interest.
    """
    if timing == BEF_PREM:                                           # noqa: F821
        return av_total_pp(y)
    if timing == AFT_PREM:                                           # noqa: F821
        return av_total_pp(y) + prem_to_av_pp(y)
    if timing == AFT_INT:                                            # noqa: F821
        return av_total_pp(y + 1)
    raise ValueError("invalid timing")


def av_total_at(y, timing):
    """The aggregate account value inside policy year y.

    ``av_total_pp_at(y, timing) x pols_if(t_year(y))``, weighted on the count in the year's
    first month in the projection, which is what the account's own roll-forward is stated
    on.
    """
    return av_total_pp_at(y, timing) * pols_if(t_year(y))


# ==========================================================================
# The Beitragsgarantie, and the two contribution pools


def guar_carve_out_pp(y):
    """kappa(k): the biometric-rider carve-out from the guarantee in policy year y.

    ``min(rider_prem_pp(), 0.20 x (E + Z + extra + rider))``.  Contributions used to insure
    reduced earning capacity or a survivor's benefit are excluded from the
    *Beitragserhaltungszusage*, but only up to a share of all contributions.  Model point 9
    is past the cap: of 400,00 € of rider premium in 1 200,00 € of contributions 240,00 €
    are carved out.  Zero once the accumulation has ended, and in a policy year that had
    begun before the valuation date.

    The statute takes it off all contributions, the rider's premium among them.
    :func:`guar_pp`, like ``Riester_DE_S``'s, takes it off the others, and so lacks the
    whole premium of every year: ``model-sec.md`` has the figures, and what an extract gives
    instead.
    """
    if y < y_next() or y >= y_conv():
        return 0.0
    total = (eigenbeitrag_pp(y) + zulage_pp(y) + contrib_extra_pp_y(y)
             + rider_prem_pp())
    return min(rider_prem_pp(), guar_carve_out_cap * total)          # noqa: F821


def guar_pp(y):
    """G(k): the *Beitragsgarantie* accumulator per policy at the start of policy year y.

    ``G(k+1) = G(k) + E(k) + Z(k) + extra(k) - kappa(k)`` up to the conversion year, and
    frozen after it, from :func:`guar_pp_init` at :func:`y_start` and before.  Three things
    this encodes.  It counts **Zulagen credited**, in the year they are credited, not
    entitlements in the year they are earned.  It counts **unsubsidised** contributions too,
    because the undertaking is on the *Altersvorsorgebeiträge* paid in and does not
    distinguish the pools.  And it never counts interest: the guarantee is nominal.
    """
    if y <= y_start():
        return guar_pp_init()
    if y > y_conv() + 1:
        return guar_pp(y_conv() + 1)
    return (guar_pp(y - 1) + eigenbeitrag_pp(y - 1) + zulage_pp(y - 1)
            + contrib_extra_pp_y(y - 1) - guar_carve_out_pp(y - 1))


def garantieluecke_pp(y):
    """The running *Garantielücke*, ``max(0, G(k) - A(k))``.  **A diagnostic.**

    Positive in the early durations of any charged contract — the anchor opens at
    358,94 € — and normally closing later as interest accrues.  The *Beitragsgarantie* is
    tested **once**, at *Rentenbeginn*, so this number affects **no** benefit: flooring
    :func:`db_pp`, :func:`cv_pp` or :func:`transfer_value_pp` at the guarantee is a listed
    pitfall and would misstate every early-duration exit.  After the conversion year, whose
    account has become an annuity, it is the whole of the frozen guarantee, as in
    ``Riester_DE_S``, and nothing is owed on it.
    """
    return max(guar_pp(y) - av_total_pp(y), 0.0)


def pool_gefoerdert_pp(y):
    """Cumulative **subsidised** contributions credited up to policy year y, per policy.

    The saver's own contribution plus the Zulagen — the money whose benefit is taxed in
    full under § 22 Nr. 5 with no *Ertragsanteil*.  **Contributions only**: the model does
    not apportion investment return between the two pools, which a real
    *Leistungsmitteilung* must do.  From :func:`pool_gefoerdert_pp_init` at
    :func:`y_start`; zero before it.
    """
    if y < y_start():
        return 0.0
    if y == y_start():
        return pool_gefoerdert_pp_init() + (eigenbeitrag_pp(y) + zulage_pp(y))
    return pool_gefoerdert_pp(y - 1) + (eigenbeitrag_pp(y) + zulage_pp(y))


def pool_ungefoerdert_pp(y):
    """Cumulative **unsubsidised** contributions credited up to policy year y, per policy.

    Money paid into the same contract above the § 10a ceiling.  It enters the account and
    the *Beitragsgarantie* but draws no Zulage, and its benefit falls under the ordinary
    private-annuity rules rather than § 22 Nr. 5, so the provider must track the pools for
    the life of the contract.  Model point 8 is the cell that exercises it.  From
    :func:`pool_ungefoerdert_pp_init` at :func:`y_start`; zero before it.
    """
    if y < y_start():
        return 0.0
    if y == y_start():
        return pool_ungefoerdert_pp_init() + contrib_extra_pp_y(y)
    return pool_ungefoerdert_pp(y - 1) + contrib_extra_pp_y(y)


# ==========================================================================
# In-force and the decrements


def pols_if(t):
    """l(t): the number of policies in force at the **start** of month t, the count that
    weights row t.

    ``pols_if_at(t, BEF_DECR)``: the count carried in from month t - 1 plus month t's new
    business, before month t's decrements.  On a point issued at ``t = 0`` that is exactly
    ``Riester_DE_S``'s ``pols_if``.  *Beitragsfreistellung* does not remove a policy: a
    paid-up contract stays in force.  Zero outside cover.
    """
    return pols_if_at(t, BEF_DECR)                                   # noqa: F821


def pols_if_at(t, timing):
    """The number of policies in force in month t, at the instant ``timing`` names.

    ``BEF_NB``
        The count carried in from month t - 1, before month t's new business.  At
        :func:`t_entry`, the first month on the books, it is :func:`pols_if_init`, the count
        in force at the valuation date.  Zero outside cover.

    ``BEF_DECR``
        That count plus :func:`pols_new_biz`: what weights month t, :func:`pols_if`.

    ``AFT_DECR``
        After the month's exits.  In accumulation that is mortality first, then surrender on
        the survivors of mortality, then transfer on the survivors of both, a stated
        **[std]** ordering.  In the conversion month of a **commuted** contract it is zero:
        the *Kleinbetragsrenten-Abfindung* discharges the contract outright
        (:func:`pols_commute`).

    ``BEF_NB`` takes month t - 1's exits off itself, as ``Riester_DE_S`` subtracts them, so
    that the chain of calls from month t back to :func:`t_entry` is one cell a month: a
    compiled model runs that chain on the C stack.
    """
    if timing == BEF_NB:                                             # noqa: F821
        if not is_active(t):
            return 0.0
        if t == t_entry():
            return pols_if_init()
        if t - 1 == t_conv() and is_kleinbetrag():
            return 0.0
        n = pols_if_at(t - 1, BEF_NB) + pols_new_biz(t - 1)          # noqa: F821
        q = mort_rate_mth(t - 1)
        w = lapse_rate_mth(t - 1)
        return (n - n * q - n * (1.0 - q) * w
                - n * (1.0 - q) * (1.0 - w) * transfer_rate_mth(t - 1))
    if timing == BEF_DECR:                                           # noqa: F821
        return pols_if_at(t, BEF_NB) + pols_new_biz(t)               # noqa: F821
    if timing == AFT_DECR:                                           # noqa: F821
        return (pols_if(t) - pols_death(t) - pols_lapse(t) - pols_transfer(t)
                - pols_commute(t))
    raise ValueError("invalid timing")


def pols_new_biz(t):
    """The number of policies issued in month t: ``policy_count()`` where
    ``duration_mth(t)`` is 0.

    ``t = 0`` for a point issued at the valuation date, ``t = k`` for one issued ``k``
    months later.  A point already in force at the valuation date has none.
    """
    return policy_count() if is_active(t) and duration_mth(t) == 0 else 0.0


def pols_death(t):
    """l(t) q_mth(t): expected deaths in month t, at the end of the month.

    In accumulation the claim is the account value — the **annual** one, struck at the end
    of the contract year, so the month decides when the account is released and not how
    much.  In payout the account is already extinguished, so a death moves :func:`pols_if`
    and pays nothing except through the *Rentengarantiezeit*, which pays the **survivors'
    beneficiaries** rather than the estate.  Zero in the conversion month of a commuted
    contract, where the whole population leaves through the *Abfindung* instead.
    """
    if t == t_conv() and is_kleinbetrag():
        return 0.0
    return pols_if(t) * mort_rate_mth(t)


def pols_lapse(t):
    """Expected surrenders in month t, on the survivors of that month's mortality.

    A *Kündigung*: *schädliche Verwendung*, paying :func:`cv_pp` gross of the
    *Rückzahlungsbetrag* the provider withholds and remits.  Zero from ``t_conv()``.
    """
    if not is_accum(t):
        return 0.0
    return pols_if(t) * (1.0 - mort_rate_mth(t)) * lapse_rate_mth(t)


def pols_transfer(t):
    """Expected *Anbieterwechsel* exits in month t, on the survivors of both prior
    decrements.

    A **separate decrement from surrender**, not a variant of it: the transfer moves the
    capital to another certified contract at full value less a flat charge, with no
    *Stornoabzug* and no subsidy consequence.  Collapsing the two is a listed pitfall.
    Zero from ``t_conv()``.
    """
    if not is_accum(t):
        return 0.0
    return (pols_if(t) * (1.0 - mort_rate_mth(t)) * (1.0 - lapse_rate_mth(t))
            * transfer_rate_mth(t))


def pols_commute(t):
    """The policies a *Kleinbetragsrenten-Abfindung* discharges in month t: all in force at
    the *Rentenbeginn* of a contract that is commuted, and none in any other month.

    An exit that is not a decrement.  ``Riester_DE_S`` forms it inside
    ``check_pols_roll_fwd_resid``.
    """
    if t == t_conv() and is_kleinbetrag():
        return pols_if(t)
    return 0.0


def pols_conv():
    """l(T): the policies that reach *Rentenbeginn* and convert, ``pols_if(t_conv())``.

    Struck once.  It is the count the lump sum, the commutation and — during the
    *Rentengarantiezeit* — the monthly annuity instalment are paid on.  A policy past its
    *Rentenbeginn* brings it, :func:`pols_conv_init`: no month of the projection holds it.
    """
    if is_converted():
        return pols_conv_init()
    return pols_if(t_conv())


def pols_annuity_pay(t):
    """The policies a monthly annuity instalment is actually paid on in month t.

    ``pols_conv()`` while ``t - t_conv() < 12 x rentengarantie_years()``, because during the
    *Rentengarantiezeit* the instalment continues to a deceased annuitant's beneficiaries;
    ``pols_if(t)`` afterwards.  Zero before *Rentenbeginn* and zero on a commuted contract,
    which pays no annuity at all.
    """
    if not is_payout(t) or is_kleinbetrag():
        return 0.0
    if t - t_conv() < 12 * rentengarantie_years():
        return pols_conv()
    return pols_if(t)


# ==========================================================================
# Conversion at the Rentenbeginn


def slueb_pp():
    """The *Schlussüberschussanteil* declared at *Rentenbeginn*, per policy.

    ``slueb_rate`` of the contributions credited over the life of the contract, which is
    ``guar_pp(y_conv() + 1)`` where no rider carve-out ran — the guarantee accumulator is
    exactly that sum, opening balance included, and lower beside a rider
    (:func:`guar_carve_out_pp`).  It is **counted toward the guarantee**, which is the
    provider-favourable reading of a question the German corpus does not settle; excluding
    it, and the *Bewertungsreserven* share with it, raises the projected guarantee cost by
    their whole amount.  Zero where the *Rentenbeginn* is past, as every cell of the
    conversion but the annuity it bought.
    """
    if is_converted():
        return 0.0
    return slueb_rate * guar_pp(y_conv() + 1)                        # noqa: F821


def bewres_pp():
    """The *Bewertungsreserven* share allocated at *Rentenbeginn*, per policy.

    ``bewres_rate`` of the account at conversion — the individual entitlement to the
    *hälftige* participation in unrealised gains that § 153 Abs. 3 VVG gives on
    termination.  Like the *Schlussüberschussanteil* it is counted toward the guarantee
    here, and the level is a standardization.
    """
    y = y_conv()
    return bewres_rate * (dk_pp(y) + prem_to_av_pp(y)                # noqa: F821
                          + surplus_acct_pp(y))


def account_conv_pp():
    """The account available at *Rentenbeginn* before the guarantee is applied, per policy.

    ``D(T) + S(T) + U(T) + slueb_pp() + bewres_pp()``.  ``S(T)`` is there because the final
    contribution year's Zulage is credited **in** the conversion year; no interest is
    credited in the conversion year, because the account is converted at the start of it.
    """
    y = y_conv()
    return (dk_pp(y) + prem_to_av_pp(y) + surplus_acct_pp(y)
            + slueb_pp() + bewres_pp())


def capital_conv_pp():
    """V: the capital actually converted at *Rentenbeginn*, per policy.

    ``max(account_conv_pp(), guar_pp(y_conv() + 1))`` — the *Beitragserhaltungszusage*
    applied, once, at the only moment the AltZertG requires it.  Where the account falls
    short the insurer makes up the difference out of its own funds; that difference is
    :func:`garantieluecke_conv_pp`.
    """
    if is_converted():
        return 0.0
    return max(account_conv_pp(), guar_pp(y_conv() + 1))


def garantieluecke_conv_pp():
    """Lambda: the *Garantielücke* the insurer funds at *Rentenbeginn*, per policy.

    ``max(0, guar_pp(y_conv() + 1) - account_conv_pp())``.  **The product's signature
    output**: it is the realised cost of the 100 % *Beitragsgarantie* on this path, and it
    is a *declared-rate* question rather than a *Rechnungszins* question — model point 11
    is the anchor on a 0,50 % declared rate and exists to make that visible.  The
    deterministic path reports it on one scenario; a time-value-of-options-and-guarantees
    calculation would re-evaluate the crediting rule per stochastic scenario, and the two
    scenarios shipped are a sensitivity rather than a distribution.
    """
    if is_converted():
        return 0.0
    return max(guar_pp(y_conv() + 1) - account_conv_pp(), 0.0)


def ann_factor():
    """a-double-dot: the annuity-due factor at *Rentenbeginn* on the **first-order** basis.

    ``sum_{k>=0} v^k x kp(x(T), tau(T)) - 11/24`` at ``annuity_rechnungszins``, with
    survivorship on the generational annuitant table at factor **1.00** — the basis the
    market's *Rentenfaktor* is struck on — and the Woolhouse ``-11/24`` correction, which
    converts the annual-due factor to a monthly-due one.  The projection's own
    survivorship, by contrast, runs on the **second-order** basis at
    ``annuity_mort_be_factor``; the wedge between the two is the *Risikoüberschuss* in
    payment, which this model does not distribute.

    On the anchor — age 67 in calendar 2044 — it is 20,87222879, and that is the number a
    substitute annuity table must reproduce for the notes' worked example to close.  The sum
    runs to ``omega_age``, the last age anybody reaches.
    """
    if is_converted():
        return 0.0
    v = 1.0 / (1.0 + annuity_rechnungszins)                          # noqa: F821
    x0 = rentenbeginn_age()
    j0 = t_conv() // 12
    total = 0.0
    kp = 1.0
    for k in range(omega_age - x0 + 1):                              # noqa: F821
        total += v ** k * kp
        kp *= 1.0 - annuity_mort_rate(x0 + k, j0 + k)
    return total - woolhouse                                         # noqa: F821


def rentenfaktor_curr():
    """R_c: the current *Rentenfaktor* implied by the model's own annuity basis.

    ``(1 - rentenfaktor_margin) x 10 000 / (12 x ann_factor())``.  The whole payout-phase
    loading — the *Sicherheitsabschlag* and the administration margin — sits in this one
    deduction rather than being taken partly here and partly out of each instalment, which
    would double-count; the insurer's real payout administration is instead an explicit
    expense cash flow.  On the anchor it is 27,947822, **below** the guaranteed 29,00, so
    the guarantee binds.
    """
    if is_converted():
        return 0.0
    return ((1.0 - rentenfaktor_margin) * 10000.0                    # noqa: F821
            / (12.0 * ann_factor()))


def rentenfaktor_applied():
    """R: the *Rentenfaktor* actually applied, ``max(rentenfaktor_guar(),
    rentenfaktor_curr())``.

    The German market's own construction: the guaranteed factor is a floor struck at
    inception, and a provider whose current basis has become more generous applies the
    better one.  The two are **independent** — one is a contract term, the other a function
    of the shipped annuity table — so the model states which is authoritative when they
    disagree instead of leaving it to be inferred.
    """
    if is_converted():
        return 0.0
    return max(rentenfaktor_guar(), rentenfaktor_curr())


def annuity_month_pp():
    """The monthly annuity instalment per policy, in euros.

    ``annuity_capital_pp() / 10 000 x rentenfaktor_applied()`` — the *Rentenfaktor* is
    quoted per 10 000 € of capital, which is the German market's convention and the reason
    a factor of 29,00 is a monthly and not an annual amount.  Zero on a commuted contract.
    A policy past its *Rentenbeginn* is paid the annuity fixed there,
    :func:`annuity_month_pp_init`.
    """
    if is_converted():
        return annuity_month_pp_init()
    return annuity_capital_pp() / 10000.0 * rentenfaktor_applied()


def is_kleinbetrag():
    """Whether the annuity is small enough to be commuted as a *Kleinbetragsrente*.

    The provider may pay the whole capital as an *Abfindung*, without *schädliche
    Verwendung*, where the monthly annuity would not exceed a share of the monthly
    *Bezugsgröße* of § 18 SGB IV.  Three choices of ``Riester_DE_S``'s are kept, and
    ``technical-notes.md`` weighs them.  ``kleinbetrag_threshold_mth`` is 1 % of it, where
    § 93 Abs. 3 EStG says 1.5 %, and is held **flat in nominal terms**, while the
    *Bezugsgröße* is reset annually: both commute too few contracts.  And the test is
    applied to the annuity **payable after the elected lump sum**, which commutes one that
    the lump sum alone brings down to the threshold, as the GDV's model wording does not.

    The commutation is **computed, not assumed**: the model tests the annuity it has
    actually produced, so the commutation rate on a book is an output rather than an input.
    Given how much of the German Riester book runs at the *Sockelbeitrag*, that is the right
    way round.

    Tested at the *Rentenbeginn* and never again: False on a policy past it, which is paid
    its annuity because it was not commuted, however small that annuity is.
    """
    if is_converted():
        return False
    test = ((1.0 - min(teilkapital_share(), teilkapital_cap))        # noqa: F821
            * capital_conv_pp() / 10000.0
            * rentenfaktor_applied())
    return test <= kleinbetrag_threshold_mth                         # noqa: F821


def teilkapital_pp():
    """The *Teilkapitalauszahlung* paid at *Rentenbeginn*, per policy.

    ``min(teilkapital_share(), teilkapital_cap) x capital_conv_pp()``: the elected share,
    clamped at the statutory 30 %, taken as a lump sum without losing the subsidy.  A larger
    election would be *schädliche Verwendung* of the excess rather than a bigger lump sum,
    so the model caps it rather than modelling the sanction.  **Zero on a commuted
    contract**: an *Abfindung* is the whole capital in one payment, so there is no lump sum
    beside it.
    """
    if is_kleinbetrag():
        return 0.0
    return min(teilkapital_share(), teilkapital_cap) * capital_conv_pp()  # noqa: F821


def annuity_capital_pp():
    """The capital left to annuitise after the elected lump sum, per policy.

    ``capital_conv_pp() - teilkapital_pp()``, and zero on a commuted contract.  The AltZertG
    requires the remainder after the lump sum to buy a **lifelong** benefit with constant or
    rising payments; a falling annuity is not certifiable and a pure drawdown with no
    lifelong element is not either.
    """
    if is_kleinbetrag():
        return 0.0
    return capital_conv_pp() - teilkapital_pp()


def commutation_pp():
    """The *Kleinbetragsrenten-Abfindung* paid at *Rentenbeginn*, per policy.

    The **whole** conversion capital where :func:`is_kleinbetrag` holds, and zero
    otherwise.  It is *förderunschädlich* — no Zulage is repaid — and since 2018 it is taxed
    under the *Fünftelregelung* of § 34 EStG, which is context rather than a cash flow here
    because this model publishes gross liability flows.
    """
    return capital_conv_pp() if is_kleinbetrag() else 0.0


def annuity_pp(y):
    """a(k): the **annual** annuity per policy in payout year y, twelve monthly instalments.

    ``12 x annuity_month_pp()``, level for life.  It does **not** read
    :func:`rentengarantie_years`: the guarantee period changes who is paid and never how
    much, and a model point with no guarantee period pays the *same* annuity to a smaller
    count.  Zero before *Rentenbeginn*, before :func:`y_start` and on a commuted contract.

    This is a reporting figure and is nobody's payment: the *Rentenfaktor* is quoted in euro
    a **month**, and :func:`annuity_month_pp` is the instalment that is actually paid.
    """
    if y < y_start() or not is_payout_y(y) or y >= y_end() or is_kleinbetrag():
        return 0.0
    return 12.0 * annuity_month_pp()


# ==========================================================================
# Benefits per policy


def db_pp(y):
    """The death benefit per policy in policy year y, **gross** of the *Rückzahlungsbetrag*.

    The account value after the year's interest, ``av_total_pp_at(y, AFT_INT)``, so there is
    no sum at risk and no *Risikobeitrag* anywhere in the accumulation.  Zero in payout, the
    account having become an annuity, and before :func:`y_start`.  It is **not** floored at
    :func:`guar_pp`: the *Beitragsgarantie* is tested at *Rentenbeginn* and nowhere else.
    On death without a transfer to a surviving spouse's own certified contract the provider
    withholds the Zulagen and the § 10a relief and remits them, but that is a tax collection
    and netting it here would understate the insurer's outgo.
    """
    if y < y_start() or not is_accum_y(y):
        return 0.0
    return av_total_pp_at(y, AFT_INT)                                # noqa: F821


def cv_pp(y):
    """The *Rückkaufswert* per policy in policy year y, gross of the *Rückzahlungsbetrag*.

    ``av_total_pp_at(y, AFT_INT) x (1 - stornoabzug_rate)``.  The statutory floor is the
    *Deckungskapital* computed on at least five-year cost spreading, which is satisfied by
    construction here because the acquisition charge is spread over exactly five years.
    Not floored at the guarantee.
    """
    if y < y_start() or not is_accum_y(y):
        return 0.0
    return av_total_pp_at(y, AFT_INT) * (1.0 - stornoabzug_rate)     # noqa: F821


def transfer_value_pp(y):
    """The *Anbieterwechsel* transfer value per policy in policy year y.

    ``max(0, av_total_pp_at(y, AFT_INT) - transfer_charge)``: the full account less a flat
    charge, with **no** *Stornoabzug*.  That is the whole economic difference between a
    transfer and a surrender, and collapsing the two into one decrement is a listed
    pitfall — it would apply a percentage charge where a flat one belongs and, far worse,
    would attribute the *schädliche Verwendung* consequences of a *Kündigung* to an exit
    that has none.
    """
    if y < y_start() or not is_accum_y(y):
        return 0.0
    return max(av_total_pp_at(y, AFT_INT) - transfer_charge, 0.0)    # noqa: F821


def exit_charge_pp(t):
    """The charge the insurer retains on the month's exits — an **aggregate**, not per
    policy.

    ``stornoabzug_rate x A(k+1) x pols_lapse(t) + min(transfer_charge, A(k+1)) x
    pols_transfer(t)``, with ``A(k+1)`` the **annual** end-of-year account value every exit
    of that contract year is struck on.  It is the residue that keeps the account
    roll-forward exact: the account released by an exiting policy either leaves as a benefit
    or stays with the insurer as this charge, and :func:`check_av_roll_fwd` closes only when
    both are counted.  The name keeps the ``_pp`` suffix of the notes' own symbol table.
    """
    if not is_accum(t):
        return 0.0
    a = av_total_pp_at(duration(t), AFT_INT)                         # noqa: F821
    return (stornoabzug_rate * a * pols_lapse(t)                     # noqa: F821
            + min(a, transfer_charge) * pols_transfer(t))            # noqa: F821


# ==========================================================================
# Cash flows


def claims(t, kind):
    """Benefit outgo in month t, by kind.

    Every kind is paid in the **month** it falls; the per-policy amounts behind three of
    them are **annual**, struck at the end of the contract year, because that is where the
    account is struck.  So the month decides when a benefit is paid and not how much.

    ``DEATH``
        the account value paid at the end of the month of death, gross of the
        *Rückzahlungsbetrag*.  Zero in payout.

    ``LAPSE``
        the *Rückkaufswert* on a *Kündigung*, net of the *Stornoabzug* and gross of the
        *Rückzahlungsbetrag*.

    ``TRANSFER``
        the *Anbieterwechsel* transfer value, a **separate** decrement from surrender with
        no *Stornoabzug* and no subsidy consequence.

    ``LUMPSUM``
        the *Teilkapitalauszahlung* at *Rentenbeginn*, on ``pols_conv()``, in the
        conversion **month** only.

    ``COMMUTATION``
        the *Kleinbetragsrenten-Abfindung* at *Rentenbeginn*, on ``pols_conv()``, in the
        conversion month only.  A contract pays this **or** a lump sum and an annuity, never
        both.

    ``ANNUITY``
        **one** monthly instalment, on ``pols_annuity_pay(t)`` — which is ``pols_conv()``
        inside the *Rentengarantiezeit* and ``pols_if(t)`` afterwards.

    ``ALL``
        the six together, ``Riester_DE_S``'s ``claims(t)``.
    """
    if kind == ALL:                                                  # noqa: F821
        return (claims(t, DEATH) + claims(t, LAPSE)                  # noqa: F821
                + claims(t, TRANSFER) + claims(t, LUMPSUM)           # noqa: F821
                + claims(t, COMMUTATION) + claims(t, ANNUITY))       # noqa: F821
    if kind == DEATH:                                                # noqa: F821
        return db_pp(duration(t)) * pols_death(t) if is_accum(t) else 0.0
    if kind == LAPSE:                                                # noqa: F821
        return cv_pp(duration(t)) * pols_lapse(t) if is_accum(t) else 0.0
    if kind == TRANSFER:                                             # noqa: F821
        return transfer_value_pp(duration(t)) * pols_transfer(t) if is_accum(t) else 0.0
    if kind == LUMPSUM:                                              # noqa: F821
        return teilkapital_pp() * pols_conv() if t == t_conv() else 0.0
    if kind == COMMUTATION:                                          # noqa: F821
        return commutation_pp() * pols_conv() if t == t_conv() else 0.0
    if kind == ANNUITY:                                              # noqa: F821
        return annuity_month_pp() * pols_annuity_pay(t) if is_payout(t) else 0.0
    raise ValueError("invalid kind")


def premiums(t):
    """The saver's own contribution income in month t, an inflow.

    ``(eigenbeitrag_paid_pp(y) + contrib_extra_pp_y(y)) x l(t)`` in the month the year's
    contribution falls due and zero in the other eleven: the *Eigenbeitrag* **after** the
    *Ratenzuschlag*, plus any unsubsidised contribution.  It excludes the Zulagen, which are
    :func:`zulagen`, and it excludes ``rider_prem_pp``, which is the biometric rider's
    premium and belongs to the rider's own liability rather than to this one.

    **The contribution keeps the annual grid, and the *Ratenzuschlag* is the reason.** A
    fractionated payment mode is priced by loading the amount — that is what
    :func:`prem_freq_load` is — rather than by moving the contribution year, and the account
    the contribution is credited to is struck per year.  The weight is therefore the count
    at the start of the policy year.
    """
    if not prem_due(t):
        return 0.0
    y = duration(t)
    return (eigenbeitrag_paid_pp(y) + contrib_extra_pp_y(y)) * pols_if(t)


def zulagen(t):
    """The state *Zulage* income in month t, an inflow: ``zulage_pp(y) x l(t)``, once a
    year.

    **A contribution with a different payer**, published in its own column and never folded
    into :func:`premiums`.  It is paid by the ZfA to the provider, credited to the
    contract, counted in the *Beitragsgarantie* and invested; it never reaches the saver's
    bank account and it never appears with a negative sign.  On the low-income model points
    it is the **majority** of the contribution, which is the whole economics of the product
    and is invisible in a statement that nets it against the premium.

    The ZfA pays the provider **once a year**, so this is not fractionated on any payment
    mode and falls in the same month as the *Eigenbeitrag*.  ``zulage_pp(y_conv())`` is
    non-zero, so the conversion month carries the last contribution year's subsidy.
    """
    if not prem_due(t):
        return 0.0
    return zulage_pp(duration(t)) * pols_if(t)


def int_credited(y):
    """Interest credited to the account in policy year y: ``int_credited_pp(y) x
    l(t_year(y))``.

    **Reported, not summed into** :func:`net_cf`: it is money moving inside the account,
    not across the insurer's boundary — and it is not a column of :func:`result_cf` at all,
    because it moves once a *Versicherungsjahr* and belongs with the two balances in
    :func:`result_acct`.  It is published because the account roll-forward is unreadable
    without it and because the guarantee's cost is entirely a question of how it compares
    with the contributions the guarantee accumulates.
    """
    return int_credited_pp(y) * pols_if(t_year(y))


def expenses(t):
    """Total expense outgo in month t, excluding commission.

    Four components, all **[std]** because no German insurer publishes a unit cost.  The
    acquisition expense ``expense_acq + expense_acq_rate x beitragssumme()`` on the policies
    issued in the month, :func:`pols_new_biz`, never on one already in force.  A **twelfth**
    of the annual per-policy maintenance ``expense_maint``, inflated by
    :func:`inflation_factor`, on the in-force, in accumulation only.  A twelfth of
    ``expense_annuity`` per annuitant actually paid, in payout.  And ``expense_claim`` per
    death, surrender or transfer, which is a per-**event** cost and so falls whole in the
    month of the event.  The maintenance figure carries the Zulage administration — the
    *Dauerzulageantrag*, the annual data exchange with the ZfA and the
    *Leistungsmitteilung* — which is a real and product-specific cost.
    """
    total = ((expense_acq + expense_acq_rate * beitragssumme())      # noqa: F821
             * pols_new_biz(t))
    if is_accum(t):
        total += expense_maint / 12.0 * inflation_factor(t) * pols_if(t)  # noqa: F821
    total += expense_annuity / 12.0 * pols_annuity_pay(t)            # noqa: F821
    total += expense_claim * (pols_death(t) + pols_lapse(t)          # noqa: F821
                              + pols_transfer(t))
    return total


def commissions(t):
    """Commission outgo in month t **[std]**, published beside :func:`expenses`.

    ``comm_rate_init x beitragssumme()`` on the policies issued in the month, and from the
    second policy year ``comm_rate_renew`` of the contributions credited — the
    *Eigenbeitrag* and the Zulagen alike, because the provider is remunerated on what it
    administers.  The renewal commission is a percentage of a contribution, so it falls in
    the month the contribution does and in no other.  The initial rate sits at the
    *Höchstzillmersatz*; **the cash leaves at issue while the charge is recovered over five
    years**, and that gap is the new-business strain the insurer carries.  Zero from
    *Rentenbeginn*.  It is a **separate** column from :func:`expenses` and :func:`net_cf`
    subtracts each exactly once.
    """
    renew = 0.0
    if is_accum(t) and prem_due(t) and duration(t) >= 1:
        y = duration(t)
        renew = (comm_rate_renew * (eigenbeitrag_pp(y) + zulage_pp(y))  # noqa: F821
                 * pols_if(t))
    return comm_rate_init * beitragssumme() * pols_new_biz(t) + renew  # noqa: F821


def net_cf(t):
    """The net liability cash flow of month t, **income positive**.

    Contributions and Zulagen in, the six kinds of benefit out, expenses and commission
    out.  ``int_credited`` is **not** in it: interest moves money inside the account rather
    than across the insurer's boundary.  The notes' own sign and the library-wide one.

    The shape to expect on the monthly frame is a saw-tooth: the whole year's contribution
    and Zulage land in the first month of a policy year and nothing else does, so that month
    is strongly positive and the other eleven carry a twelfth of the maintenance expense and
    the month's exits.  Summed into years by :func:`result_cf_annual` the familiar shape
    returns: a modest positive in accumulation, a very large negative in the conversion year
    as the *Teilkapitalauszahlung* or the *Abfindung* leaves in one payment, then a long
    thin negative tail of monthly annuity instalments.
    """
    return (premiums(t) + zulagen(t)
            - claims(t, DEATH) - claims(t, LAPSE)                    # noqa: F821
            - claims(t, TRANSFER) - claims(t, LUMPSUM)               # noqa: F821
            - claims(t, COMMUTATION) - claims(t, ANNUITY)            # noqa: F821
            - expenses(t) - commissions(t))


def liability_cf(t):
    """The same stream as :func:`net_cf`, outgo positive: ``-net_cf(t)`` exactly.

    The orientation a valuation layer consumes: a Solvency II best estimate is
    ``sum v(t) liability_cf(t)`` over the relevant risk-free term structure, plus a risk
    margin.  Published as a column beside :func:`net_cf` so the sign convention is
    verifiable in the frame rather than only in prose.
    """
    return -net_cf(t)


# ==========================================================================
# The published check_* identities


def check_net_cf_resid(t):
    """The cash flow statement's own reconciliation residual in month t; zero everywhere.

    :func:`net_cf`, which takes the six kinds of claim one by one, less the statement
    rebuilt from their total, ``premiums + zulagen - claims(t, ALL) - expenses -
    commissions``.  What it catches is a flow that is in the model but not in the total, or
    in the total twice: dropping ``zulagen`` from the sum, folding ``commissions`` into
    ``expenses`` and subtracting both, or a kind of claim one of the two leaves out.
    ``Riester_DE_S`` rebuilds it from :func:`result_cf`'s row; a compiled cell cannot read a
    report, so this reads the cells the report prints, and a test holds the two together.
    """
    return net_cf(t) - (premiums(t) + zulagen(t) - claims(t, ALL)    # noqa: F821
                        - expenses(t) - commissions(t))


def check_net_cf():
    """True when the cash flow statement reconciles in every projected **month**.

    Within ``roll_fwd_tol`` of the month's flows together, each without its sign, or of one
    euro where they come to less: a block of a million policies is held as one policy is.
    """
    for t in range(proj_len()):
        flows = (premiums(t) + zulagen(t) + expenses(t) + commissions(t)
                 + abs(claims(t, DEATH)) + abs(claims(t, LAPSE))     # noqa: F821
                 + abs(claims(t, TRANSFER)) + abs(claims(t, LUMPSUM))  # noqa: F821
                 + abs(claims(t, COMMUTATION)) + abs(claims(t, ANNUITY)))  # noqa: F821
        if not abs(check_net_cf_resid(t)) <= roll_fwd_tol * max(flows, 1.0):  # noqa: F821
            return False
    return True


def check_av_roll_fwd_resid(y):
    """The aggregate account roll-forward residual in policy year y; zero everywhere.

    The account is an annual construction — one contribution, two charges and one interest
    credit a *Versicherungsjahr* — so its roll-forward is stated per year and this residual
    takes ``y``, not ``t``.  While ``y < y_conv()``: the account at the start of ``y + 1``
    less the account at the start of ``y``, the year's *Sparbeitrag* and the year's credited
    interest, plus the year's three exit benefits and the charge the insurer retained on
    them — each summed over the year's months in the projection, because that is where the
    exits fall.  Every euro that leaves the account either becomes a benefit or stays with
    the insurer as :func:`exit_charge_pp`, and omitting the second is the way this identity
    usually fails — the *Stornoabzug* and the transfer charge look like income rather than
    like account released.

    It closes **whatever the split** of the year's exits between death, surrender and
    transfer, because all three release the same annual end-of-year account value; and it
    closes over the rest of a policy year under way at the valuation date, whose
    *Sparbeitrag* the opening balance holds.

    From ``y_conv()`` the identity becomes the assertion that the account is **gone**: the
    residual is ``av_total_pp(y + 1)``, which is zero because conversion extinguishes it.
    Zero before :func:`y_start`, where there is nothing to roll.
    """
    if y < y_start():
        return 0.0
    if y >= y_conv():
        return av_total_pp(y + 1)
    out = 0.0
    for t in range(t_year(y), t_year(y + 1)):
        out += (claims(t, DEATH) + claims(t, LAPSE)                  # noqa: F821
                + claims(t, TRANSFER) + exit_charge_pp(t))           # noqa: F821
    return (av_total_at(y + 1, BEF_PREM)                             # noqa: F821
            - (av_total_at(y, BEF_PREM)                              # noqa: F821
               + prem_to_av_pp(y) * pols_if(t_year(y))
               + int_credited(y) - out))


def check_av_roll_fwd():
    """True when the account rolls forward exactly in every projected policy year.

    Within ``roll_fwd_tol`` of the account as the year opens, after its contributions and as
    it closes, the three together for all the policies of the point, or of one euro where
    they come to less.  From the *Rentenbeginn* the residual is the account of one policy,
    which must be gone: within ``roll_fwd_tol`` of one euro, however many there are.
    """
    proj_len()
    for y in range(y_start(), y_end()):
        held = 1.0
        if y < y_conv():
            held = max(abs(av_total_at(y, BEF_PREM))                 # noqa: F821
                       + abs(av_total_at(y, AFT_PREM))               # noqa: F821
                       + abs(av_total_at(y, AFT_INT)), 1.0)          # noqa: F821
        if not abs(check_av_roll_fwd_resid(y)) <= roll_fwd_tol * held:  # noqa: F821
            return False
    return True


def check_guar_roll_fwd_resid(y):
    """The *Beitragsgarantie* accumulator's roll-forward residual in policy year y; zero
    everywhere.

    ``G(k+1) - G(k) - E(k) - Z(k) - extra(k) + kappa(k)`` while ``y <= y_conv()``, and
    ``G(k+1) - G(k)`` afterwards, where the accumulator is frozen.  It catches the three
    ways this accumulator is usually built wrong: adding the entitlement of year ``y``
    rather than the Zulage **credited** in it, adding interest to a guarantee that is
    nominal, and dropping the unsubsidised contribution, which the undertaking covers
    because it is on the *Altersvorsorgebeiträge* paid in and does not distinguish the
    pools.

    Stated per policy **year**, because the accumulator counts contributions and a
    contribution is an annual event; the guarantee is nominal and never accrues, so there is
    nothing for a month to do here.
    """
    if y > y_conv():
        return guar_pp(y + 1) - guar_pp(y)
    return (guar_pp(y + 1) - guar_pp(y) - eigenbeitrag_pp(y)
            - zulage_pp(y) - contrib_extra_pp_y(y) + guar_carve_out_pp(y))


def check_guar_roll_fwd():
    """True when the guarantee accumulator rolls forward and the 20 % carve-out cap holds.

    Two conditions, because the second is the one a rider premium breaks silently:
    ``guar_carve_out_pp(y)`` must never exceed ``guar_carve_out_cap`` times the total
    contribution including the rider premium.  Both are stated per policy **year**, of one
    policy, and hold within ``roll_fwd_tol`` of the guarantee, or of one euro.
    """
    proj_len()
    for y in range(y_start(), y_end()):
        tol = roll_fwd_tol * max(abs(guar_pp(y)), abs(guar_pp(y + 1)), 1.0)  # noqa: F821
        if not abs(check_guar_roll_fwd_resid(y)) <= tol:
            return False
        if y >= y_next() and y < y_conv():
            total = (eigenbeitrag_pp(y) + zulage_pp(y) + contrib_extra_pp_y(y)
                     + rider_prem_pp())
            if not guar_carve_out_pp(y) <= guar_carve_out_cap * total + tol:  # noqa: F821
                return False
    return True


def check_pols_roll_fwd_resid(t):
    """The in-force roll-forward residual in month t; zero everywhere.

    ``pols_if(t)`` less the count carried into month t + 1, ``pols_if_at(t + 1, BEF_NB)``,
    less the month's deaths, surrenders and transfers, and less the whole converting cohort
    in the conversion month of a **commuted** contract (:func:`pols_commute`).
    ``pols_if(t + 1)`` adds ``pols_new_biz(t + 1)`` to the count carried.  What it catches
    is a misindexed recursion — rolling forward with ``w(t-1)`` or ``q(t+1)`` — a transfer
    decrement that moves ``pols_if`` without being counted, and a recursion that applied the
    **annual** rate where the monthly one belongs.
    """
    return (pols_if(t) - pols_if_at(t + 1, BEF_NB)                   # noqa: F821
            - pols_death(t) - pols_lapse(t) - pols_transfer(t) - pols_commute(t))


def check_pols_roll_fwd():
    """True when the in-force roll-forward closes and the whole cohort is accounted for.

    Two conditions.  The monthly recursion above, and the **closure identity**: the deaths,
    surrenders, transfers and any commuted cohort summed over the whole projection equal
    :func:`policy_count`, the policies in force at the valuation date or issued after it.
    The second is built by direct summation over the exit cells with no reference to the
    recursion that produced ``pols_if``, so it catches a wrong starting cohort and an exit
    counted in two places, which the telescoping first condition cannot.  ``mort_rate`` is 1
    at ``omega_age``, so nobody is left at the end of the frame.
    """
    n = proj_len()
    tol = roll_fwd_tol * max(policy_count(), 1.0)                    # noqa: F821
    exits = 0.0
    for t in range(n):
        if not abs(check_pols_roll_fwd_resid(t)) <= tol:
            return False
        exits += pols_death(t) + pols_lapse(t) + pols_transfer(t) + pols_commute(t)
    return abs(exits - policy_count()) <= tol


def check_conversion_resid(y):
    """The total absolute conversion residual, reported at ``y = y_conv()`` and zero
    elsewhere.

    Four identities are summed, all of them at the conversion year, because conversion is
    a single event rather than a recursion.  First, the guarantee is applied:
    ``capital_conv_pp() = max(account_conv_pp(), guar_pp(y_conv() + 1))``.  Second, the
    capital is fully disposed of: ``capital_conv_pp() = teilkapital_pp() +
    annuity_capital_pp() + commutation_pp()``, so a commuted contract pays no lump sum
    beside the *Abfindung* and an annuitised one pays no *Abfindung* beside the annuity.
    Third, the current *Rentenfaktor* and the annuity factor are consistent by
    construction: ``rentenfaktor_curr() x 12 x ann_factor() = (1 - rentenfaktor_margin) x
    10 000``, which is the identity that catches a Woolhouse correction applied twice, a
    factor struck on the second-order basis, or a margin taken both in the factor and in the
    instalment.  Fourth, the instalment is the **monthly** one the factor quotes:
    ``12 x annuity_month_pp() = annuity_pp(y)``, so an annual amount cannot reach a monthly
    frame by accident.

    Unlike the other residuals this one is an absolute total rather than a signed
    difference, because the components have different units and there is nothing a signed
    sum of them would mean.  Zero throughout on a policy past its *Rentenbeginn*, whose
    conversion is no part of the projection.
    """
    if y != y_conv() or is_converted():
        return 0.0
    r1 = capital_conv_pp() - max(account_conv_pp(), guar_pp(y_conv() + 1))
    r2 = capital_conv_pp() - (teilkapital_pp() + annuity_capital_pp()
                              + commutation_pp())
    r3 = (rentenfaktor_curr() * 12.0 * ann_factor()
          - (1.0 - rentenfaktor_margin) * 10000.0)                   # noqa: F821
    r4 = 12.0 * annuity_month_pp() - annuity_pp(y)
    return abs(r1) + abs(r2) + abs(r3) + abs(r4)


def check_conversion():
    """True when the conversion at *Rentenbeginn* closes on all four identities, those of
    one policy, within ``roll_fwd_tol`` of its capital or of one euro."""
    proj_len()
    tol = roll_fwd_tol * max(abs(capital_conv_pp()), 1.0)            # noqa: F821
    for y in range(y_start(), y_end()):
        if not abs(check_conversion_resid(y)) <= tol:
            return False
    return True


def check_zulage_lag_resid(y):
    """The Zulage-lag residual in policy year y; zero everywhere.

    ``zulage_pp(y)`` less what the ZfA lag says it must be: ``zulage_init_pp()`` at
    :func:`y_next`, ``zulage_granted_pp(y - 1)`` after it up to ``y_conv()``, and zero in
    every other year.  It is the mechanical form of the first listed pitfall — collapsing
    the calendar lag on income and the payment lag on cash into one offset — and of the
    second, dropping the final contribution year's Zulage, which the ``y = y_conv()`` case
    pins down.

    Annual, because the ZfA determines an entitlement per contribution **year** and pays the
    provider once in the following one.
    """
    if y < y_next() or y > y_conv():
        return zulage_pp(y)
    if y == y_next():
        return zulage_pp(y) - zulage_init_pp()
    return zulage_pp(y) - zulage_granted_pp(y - 1)


def check_zulage_lag():
    """True when the Zulage is credited one policy year after it is earned, everywhere,
    within ``roll_fwd_tol`` of one euro a policy."""
    proj_len()
    for y in range(y_start(), y_end()):
        if not abs(check_zulage_lag_resid(y)) <= roll_fwd_tol:       # noqa: F821
            return False
    return True


# ==========================================================================
# Result frames


def result_cf():
    """Result table of cash flows, one row per month ``t = 0 .. proj_len() - 1``.

    Row 0 is the valuation month for every model point, so the frames of a block line up and
    sum row by row.  A point issued after the valuation date has zeros until its issue
    month, and a contract commuted at *Rentenbeginn* zeros from there to the end.

    The columns are ``Riester_DE_S``'s.  ``pols_if`` is the **start**-of-month count, which
    is the weight applied to every cash flow on the same row, and ``pols_annuity_pay`` is
    beside it because during the *Rentengarantiezeit* the two differ and the annuity is paid
    on the second.  ``premiums`` and ``zulagen`` are **separate** income columns — the
    Zulage is a contribution with a different payer, and folding it into the premium
    destroys the one number this product is about — and both are non-zero in the first month
    of a policy year and in no other.  The six ``claims_*`` columns are the split of
    ``claims(t, kind)``; there is no bare ``claims`` subtotal column, because a statement
    must not publish a subtotal beside its own parts.  ``liability_cf`` is ``net_cf``
    outgo-positive.

    **The interest credit is not a column here.**  It moves once a *Versicherungsjahr*, like
    the two balances it moves between, so it lives in :func:`result_acct` with them.
    """
    ts = list(range(proj_len()))
    return pd.DataFrame(                                             # noqa: F821
        {
            "pols_if": [pols_if(t) for t in ts],
            "pols_annuity_pay": [pols_annuity_pay(t) for t in ts],
            "premiums": [premiums(t) for t in ts],
            "zulagen": [zulagen(t) for t in ts],
            "claims_death": [claims(t, DEATH) for t in ts],          # noqa: F821
            "claims_lapse": [claims(t, LAPSE) for t in ts],          # noqa: F821
            "claims_transfer": [claims(t, TRANSFER) for t in ts],    # noqa: F821
            "claims_lumpsum": [claims(t, LUMPSUM) for t in ts],      # noqa: F821
            "claims_commutation": [claims(t, COMMUTATION) for t in ts],  # noqa: F821
            "claims_annuity": [claims(t, ANNUITY) for t in ts],      # noqa: F821
            "expenses": [expenses(t) for t in ts],
            "commissions": [commissions(t) for t in ts],
            "net_cf": [net_cf(t) for t in ts],
            "liability_cf": [liability_cf(t) for t in ts],
        },
        index=pd.Index(ts, name="t"),                                # noqa: F821
    )


def result_cf_annual():
    """:func:`result_cf` summed into policy years, indexed by ``y``, 0-based from issue.

    The twelve cash flow columns are **summed** over each policy year's months in the frame
    and the two counts are taken in the first of them.  It is a regrouping of the monthly
    frame and not a second projection.

    The rows are the policy years in the projection, ``y_start()`` to ``y_end() - 1``, so
    the first row of a point in force is the year under way, and holds the rest of that year
    only.  The months before issue belong to no policy year and are left out; every flow is
    zero there.  On a point issued at the valuation date ``y`` is ``Riester_DE_S``'s ``k``
    and the table is its table.
    """
    df = result_cf()
    ys = list(range(y_start(), y_end()))
    flows = ["premiums", "zulagen", "claims_death", "claims_lapse", "claims_transfer",
             "claims_lumpsum", "claims_commutation", "claims_annuity", "expenses",
             "commissions", "net_cf", "liability_cf"]
    out = {"pols_if": [pols_if(t_year(y)) for y in ys],
           "pols_annuity_pay": [pols_annuity_pay(t_year(y)) for y in ys]}
    for col in flows:
        out[col] = [float(df[col].iloc[t_year(y):t_year(y + 1)].sum()) for y in ys]
    return pd.DataFrame(out, index=pd.Index(ys, name="y"))           # noqa: F821


def result_acct():
    """Result table of the two state variables and the subsidy chain, indexed by policy year
    ``y``.

    The model's **annual** view: the account and the guarantee side by side with the
    contribution that drives both, so a reader can follow the *Garantielücke* opening and
    closing.  Every quantity here moves once a *Versicherungsjahr* — one contribution, one
    Zulage, two charges, one interest credit — which is why it is indexed by ``y`` and why
    the interest credit lives here rather than in the monthly cash flow statement.

    ``age`` and ``contract_year`` are published beside them so the annual frame can be read
    without converting; ``mort_rate`` is the annual rate of the year's first month in the
    frame and ``mort_rate_mth`` the twelfth the recursion applies, printed together because
    confusing the two is the easiest way to break a monthly model of an annual product.

    The rows are those of :func:`result_cf_annual`.  In a policy year under way at the
    valuation date the balances are those the policy brought, after the year's
    contributions, and the contribution columns, whose day has passed, are zero.
    """
    proj_len()
    ys = list(range(y_start(), y_end()))
    return pd.DataFrame(                                             # noqa: F821
        {
            "age": [age_y(y) for y in ys],
            "contract_year": [y + 1 for y in ys],
            "pols_if": [pols_if(t_year(y)) for y in ys],
            "mort_rate": [mort_rate(t_year(y)) for y in ys],
            "mort_rate_mth": [mort_rate_mth(t_year(y)) for y in ys],
            "income_ref": [income_ref(y) for y in ys],
            "zulage_entitlement_pp": [zulage_entitlement_pp(y) for y in ys],
            "zulage_pp": [zulage_pp(y) for y in ys],
            "mindesteigenbeitrag_pp": [mindesteigenbeitrag_pp(y) for y in ys],
            "eigenbeitrag_pp": [eigenbeitrag_pp(y) for y in ys],
            "acq_charge_pp": [acq_charge_pp(y) for y in ys],
            "admin_charge_pp": [admin_charge_pp(y) for y in ys],
            "prem_to_av_pp": [prem_to_av_pp(y) for y in ys],
            "int_credited_pp": [int_credited_pp(y) for y in ys],
            "int_credited": [int_credited(y) for y in ys],
            "dk_pp": [dk_pp(y) for y in ys],
            "surplus_acct_pp": [surplus_acct_pp(y) for y in ys],
            "av_total_pp": [av_total_pp(y) for y in ys],
            "guar_pp": [guar_pp(y) for y in ys],
            "garantieluecke_pp": [garantieluecke_pp(y) for y in ys],
        },
        index=pd.Index(ys, name="y"),                                # noqa: F821
    )


# ---------------------------------------------------------------------------
# References

data = ("Interface", ("..", "Data"), "auto")

idx = 0

BEF_NB = 0

BEF_DECR = 1

AFT_DECR = 2

BEF_PREM = 0

AFT_PREM = 1

AFT_INT = 2

DEATH = 0

LAPSE = 1

TRANSFER = 2

LUMPSUM = 3

COMMUTATION = 4

ANNUITY = 5

ALL = 6

issue_age_min = 16

omega_age = 110

zulage_lag = 1

valuation_year = 2027.0

grundzulage = 175.0

kinderzulage_pre2008 = 185.0

kinderzulage_post2008 = 300.0

berufseinsteiger_bonus = 200.0

mindest_rate = 0.04

foerder_ceiling = 2100.0

sockelbeitrag = 60.0

acq_charge_rate = 0.025

acq_charge_years = 5.0

admin_charge_prem_rate = 0.04

admin_charge_fixed = 12.0

guar_carve_out_cap = 0.2

slueb_rate = 0.02

bewres_rate = 0.01

teilkapital_cap = 0.3

kleinbetrag_threshold_mth = 39.55

rentenfaktor_margin = 0.3

annuity_rechnungszins = 0.01

woolhouse = 0.4583333333333333

mort_be_factor = 0.8

annuity_mort_be_factor = 1.15

annuity_base_year = 2027.0

stornoabzug_rate = 0.02

transfer_charge = 50.0

expense_maint = 30.0

expense_infl = 0.02

expense_annuity = 24.0

expense_claim = 80.0

expense_acq = 150.0

expense_acq_rate = 0.02

comm_rate_init = 0.025

comm_rate_renew = 0.015

roll_fwd_tol = 1e-09

pd = ("Module", "pandas")
