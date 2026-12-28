# modelx: pseudo-python
# This file is part of a modelx model.
# It can be imported as a Python module, but functions defined herein
# are model formulas and may not be executable as standard Python.

"""The by-policy projection of the :mod:`~.Basis_DE_SEC` model; holds all formulas.

The Space is parameterized by ``idx``, the position of a model point in the table and in
every :mod:`~.Basis_DE_SEC.Data` vector, as ``basiclife.BasicTerm_SC`` is:
``Projection[13]`` is an ItemSpace projecting the table's fourteenth row, model point 14,
ten years and five months in force at the valuation date, and :func:`point_id` is its
label::

    >>> Projection[13].result_cf()         # one row per month from the valuation date
    >>> Projection[13].result_pols()       # one row per policy year: ledgers, rates, fund
    >>> Projection[13].point_id()          # 14, the row's point_id

This is :mod:`~.Basis_DE_S` taught to run in force from any month of any policy year, as
lifelib's ``basiclife.BasicTerm_SE`` extends ``basiclife.BasicTerm_S``, and then made to
compile, as ``basiclife.BasicTerm_SC`` is made from ``basiclife.BasicTerm_S``. A formula of
:mod:`~.Basis_DE_S` is rewritten where it depends on where the projection starts, where it
must answer for a month outside the contract, or where C cannot run what it holds; every
other is :mod:`~.Basis_DE_S`'s own. ``products/basisrente/model-sec.md`` lists the rewritten
cells with the reason for each, and :mod:`~.Basis_DE_S`'s docstrings argue the product: the
five prohibitions, the two ledgers a *Beitragsfreistellung* moves between, the declared rate
that is the whole credited rate, the conversion on a basis that is not the projection's, the
*Rentengarantiezeit* that is a stream and never a sum.

.. rubric:: Input data

Inputs are **external files**: plain CSVs living in the model folder's parent directory,
``products/basisrente/``, read at run time rather than stored inside the model. The model
folder therefore holds nothing but formulas — no ``_data/``, no IOSpec, no embedded values —
so a diff of the model shows logic changes only, and an input can be edited or swapped
without rewriting the model. The consequence worth knowing: **the model is not portable on
its own.** Copying the ``Basis_DE_SEC`` folder without its parent's CSVs produces a model
that reads and then fails on first evaluation.

No cell here but :func:`model_point`, a reporting cell, reads a DataFrame: its rows come
from *model_point_table_sec.csv*. Every other reads :mod:`~.Basis_DE_SEC.Data`'s vectors and
arrays, one element at a time: a model point's attribute at its position,
``data.entry_age()[idx]``, a table at the integers that key it. ``Data``'s docstring lists
the files, the vectors and what is checked.

.. rubric:: Naming

Cells names follow lifelib's ``basiclife.BasicTerm_S``, ``savings.CashValue_SE`` and
:mod:`~.Basis_DE_S`. What running in force adds is named as ``basiclife.BasicTerm_SE`` names
it: ``policy_count``, ``pols_new_biz``, ``pols_if_at`` with its ``BEF_NB`` timing, and
``is_active``; :func:`duration_mth_init`, :func:`t_entry` and :func:`end_mth` are this
library's. An amount carried into the valuation date ends ``_init``. A policy month is
``_mth``: :func:`ret_mth` and :func:`gtd_end_mth` are :mod:`~.Basis_DE_S`'s ``ret_t`` and
``gtd_end_t``, counted from issue.

``av_pp_at`` is per premium-paying policy, ``av_pu_pp_at`` per paid-up policy, and
``av_pu_at`` and ``av_at`` are at fund level. The two per-policy accounts are not two
spellings of one and must not be averaged: a policy that froze after five years holds
another reserve than one that froze after fifteen or one still paying, and
``av_pu_pp_at`` is the average of the paid-up block alone.

.. rubric:: Two clocks

``t`` counts months from the **valuation date**, 0-based: ``t = 0`` is the valuation month
for every model point, however old the policy, period ``t`` runs from time ``t`` to time
``t + 1``, and the frame is ``t = 0 .. proj_len() - 1``. Row ``t`` is the same month for
every point, so the frames of a block line up and sum row by row.

``duration_mth(t)`` counts **policy months** from issue: ``duration_mth_init() + t``, where
:func:`duration_mth_init`, read from the model point, is the policy months begun before the
valuation date, so that month 0 is the first to begin on it or after it. It is 120 for a
policy whose tenth anniversary is the valuation date or two weeks after it, 121 for one
whose tenth anniversary was two weeks before it, 0 for one issued on it or two weeks after
it, and ``-k`` for one issued ``k`` whole months later. Everything contractual reads this
clock: :func:`duration`, :func:`age` and :func:`cal_year`, *Rentenbeginn*
(:func:`ret_mth`) and the end of the *Rentengarantiezeit* (:func:`gtd_end_mth`).

**A cell of the policy year takes** ``y``, the policy years completed when it begins, 0 in
the first: the *Beitrag*, the *Zuzahlung*, the charges, the credited rate, the
*Deckungskapital*, the *Überschussrente*. ``y`` is the policy clock's ``duration``, and
:mod:`~.Basis_DE_S`'s ``k`` counts projection years instead, from an anniversary its month 0
must be: on a policy issued at ``t = 0`` the two are one. :func:`t_year` is the first month
of policy year ``y`` in the frame, and :func:`anniv_mth` its last.

Two inputs read the **valuation clock**, for every point alike. The unit costs inflate from
the valuation date, :func:`inflation_factor`, so that they are in valuation-date euros. And
the surplus path starts there: policy year ``y`` is credited at its end, so it is credited
what is declared for the valuation year of its last month, :func:`decl_year`. The policy
year under way at the valuation date ends within the first valuation year and takes today's
declaration; an *Überschussrente* moves at the next policy anniversary, and until then the
annuity is the one in payment.

The mortality improvement is no surplus and no cost: it runs on the calendar year of the
contract, ``conclusion_year`` and the policy years since.

.. rubric:: Counts

``pols_if(t)`` is the count that weights row ``t``: ``pols_if_at(t, BEF_DECR)``, the count
carried in from ``t - 1`` (``BEF_NB``) plus the month's new business, :func:`pols_new_biz`,
before the month's deaths. A point in force at the valuation date opens with
:func:`pols_if_init`, its ``policy_count``; one issued at or after it opens with none, and
takes its ``policy_count`` as new business in its issue month. Nothing is counted outside
the contract (:func:`is_active`): before issue every count, and so every cash flow, is zero.

**Mortality alone moves it.** A *Beitragsfreistellung* moves a policy from
:func:`pols_paying` to :func:`pols_paidup`, which deaths take at one rate, so the two are
shares of :func:`pols_if`, and the share, :func:`pols_paidup_share`, moves once a policy
year. :func:`check_pols_roll_fwd` rolls each of the two forward on its own.

.. rubric:: What a policy in force brings with it

Eight columns hold what a policy in force carries into month 0.

- :func:`pols_paidup_init` is the share of the point's policies that is *beitragsfrei*.
  :mod:`~.Basis_DE_S`'s ``paidup_at_init`` is its 0 or its 1; a block some years old holds
  both. An *Einmalbeitrag* that has been paid is no *Beitragsfreistellung*: its policy
  counts among those that pay, and bears what is left of its *Zillmerung*.
- :func:`av_pp_init` and :func:`av_pu_pp_init` are the *Deckungskapital* of a paying policy
  and of a paid-up one at the start of month 0. Where that opens a policy year,
  ``duration_mth`` a multiple of 12, it is the balance with the whole interest of the year
  before, and without the *Beitrag* and the charges, which are month 0's. The anniversary
  may be up to a month ahead of the valuation date, its interest still to be made: no month
  here credits it. Inside a policy year it is the balance after the year's *Beitrag* and
  charges, whose interest is still to come.
- :func:`ann_pp_init` is the annuity in payment, past *Rentenbeginn*, and
  :func:`pols_gtd_init` the annuities running on to survivors, a count of its own, for the
  lives they follow are no longer in ``policy_count``.
- :func:`beitragssumme_pp_init` is the sum the *Zillmerung* was struck on. The contributions
  still to come do not give it where an increase was declined since issue, or the *Beitrag*
  cut.
- :func:`prem_freq_load_init` and :func:`rf_option_factor_init` are factors of the tariff
  the contract was written on. Today's *option_table.csv* prices new business: a new
  surcharge moves no *Beitrag* already agreed, and a new price of an option no guaranteed
  *Rentenfaktor*.

**The policy year under way** (:func:`is_opening_year`) has had its *Beitrag*, its
*Zuzahlung* and its charges: they are 0 here, and the account opens past them. Its interest
and its *Beitragsfreistellungen* are to come, and the deaths of the months it has left.

**Today's tables and References reach a policy in force** with the declared surplus, the
*Schlussüberschussanteil* among it, the *aktueller Rentenfaktor*, the behaviour, the
best-estimate mortality, the chance that a death leaves an eligible survivor, the insurer's
running expenses and renewal commission, and the inflation of every unit cost. The option
factors, the acquisition expense and the *Abschlussprovision* reach new business alone. The
charges on its account are its own tariff's; and the years a *Zillmerung* runs,
``zill_spread_y``, and the capital a *Rentenfaktor* is quoted on, ``rf_unit``, are one for
every policy. ``ann_freq`` is 12 and nothing else: every annuity is paid by the month
(:func:`basis_ok`).

.. rubric:: Codes

What :mod:`~.Basis_DE_S` spells as text, a timing or a kind, is here an int Reference named
as the text it replaces, so that every cell takes and returns C numbers. A call site reads
as it did, less the quotes: ``claims(t, DEATH)``.

==========  =====  =================================================================
Reference   Value  Meaning
==========  =====  =================================================================
BEF_NB      0      :func:`pols_if_at`: the count carried in from month t - 1
BEF_DECR    1      :func:`pols_if_at`: that count plus month t's new business
AFT_DEATH   2      :func:`pols_if_at`: after the month's deaths
AFT_FREEZE  3      :func:`pols_if_at`: after the Beitragsfreistellung, the same
DEATH       0      :func:`claims`: the reserve released to a survivor's annuity
ANNUITY     1      :func:`claims`: the Rente instalments to the annuitants
SURVIVOR    2      :func:`claims`: the instalments of the Rentengarantiezeit
ALL         3      :func:`claims`: the three together, ``Basis_DE_S``'s ``claims(t)``
BEF_PREM    0      an account: before the policy year's premium and charges
AFT_PREM    1      an account: after them
AFT_INT     2      an account: after the interest credited at the year's end
==========  =====  =================================================================

.. rubric:: Reporting cells

:func:`model_point` and the reports :func:`result_cf`, :func:`result_cf_annual` and
:func:`result_pols` return pandas values, for a reader and for the comparison with
:mod:`~.Basis_DE_S`. No cell but these calls them, so they stay Python when the model
compiles, and every other cell returns a C ``bint``, ``long long`` or ``double``.

.. rubric:: Symbols

==========================  ==============================  ==========================
Notes symbol                Cells                           Meaning
==========================  ==============================  ==========================
(none)                      model_point(), point_id()       The selected row, its label
(none)                      policy_count()                  Policies the point stands for
(none)                      duration_mth_init()             Policy months begun before
                                                            the valuation date
(none)                      duration_mth(t)                 Policy months from issue
(none)                      end_mth()                       Policy month the mortality
                                                            table ends at
(frame)                     proj_len()                      Months from the valuation
                                                            date to that end
(none)                      t_entry()                       First month on the books
(none)                      is_active(t)                    Whether t is in the contract
(none)                      basis_ok()                      Whether the References can
                                                            be run on
omega                       omega_age()                     Last age of the table
n = omega - x + 1           proj_len_y()                    Policy years from issue to
                                                            the table's end
(none)                      y_start()                       Policy year under way, or
                                                            opening, at t = 0
(none)                      is_opening_year(y)              Whether y began before the
                                                            valuation date
(none)                      t_year(y), anniv_mth(y)         First month of y in the
                                                            frame, and its last
k = t // 12                 proj_year(t)                    Valuation year of month t
(none)                      decl_year(y)                    Valuation year y is
                                                            credited in
(1 + infl)^k                inflation_factor(t)             Unit cost inflation, on the
                                                            valuation clock
d(t)                        duration(t)                     Completed policy years
(none)                      policy_year(t)                  Contractual 1-based label
(none)                      is_anniv(t)                     Last month of a policy year
x(y), x(t)                  age_y(y), age(t)                Attained age
y(k), y(t)                  cal_year_y(y), cal_year(t)      Calendar year of the
                                                            mortality basis
(none)                      entry_age(), ret_age(),         The contract's ages and its
                            conclusion_year()               year
T                           ret_y(), ret_mth()              Rentenbeginn, policy year
                                                            and policy month
(none)                      guarantee_period_y(),           Rentengarantiezeit, and its
                            gtd_end_mth()                   last policy month
S                           beitragssumme_pp(),             Beitragssumme at inception,
                            beitragssumme_pp_init()         and as a policy in force
                                                            brings it
P0 (1 + delta)^d            prem_base_pp(y),                Contractual Beitrag before
                            prem_dyn_rate()                 phi, and the Dynamik
phi                         prem_freq_load(),               Ratenzahlungszuschlag, and
                            prem_freq_load_init()           as agreed at issue
P(k)                        prem_pp(y)                      Beitrag a paying policy
(none)                      prem_due(t)                     True in the month it falls
                                                            due
Z(k)                        zuz_pp(y)                       Zuzahlung a paying policy
(take-up)                   zuz_take_up(y),                 Its utilisation, and the
                            zuzahlung_end_dur()             policy years it is planned
(none)                      prem_total_pp(y),               Total contribution with the
                            buz_prem_share()                BUZ, and the BUZ's share
zill_rate x S               alpha_total_pp(), zill_rate()   Zillmerised acquisition
                                                            charge, and its rate
alpha(k)                    alpha_amort_pp(y),              Its annual instalment, and
                            alpha_amort_ahead()             whether one is to come
alpha_z(k)                  alpha_zuz_pp(y),                Acquisition charge on a
                            alpha_zuz_rate()                Zuzahlung, and its rate
u(k)                        unit_cost_pp(y)                 Stueckkosten, inflating
beta                        beta_prem()                     Charge on every premium
N(k)                        prem_to_av_pp(y)                Premium credited after
                                                            charges
premiums(t)                 premiums(t)                     Laufende Beitraege
zuzahlungen(t)              zuzahlungen(t)                  Zuzahlungen
q^t(x, y)                   mort_rate_base(t)               First-order table rate
q(t)                        mort_rate(t)                    Best-estimate annual rate
q_mth(t)                    mort_rate_mth(t)                Its geometric twelfth
f(t)                        bf_rate(t), bf_rate_y(y)        Beitragsfreistellung rate,
                                                            annual
l(t)                        pols_if(t)                      In force weighting month t
l(0)                        pols_if_init()                  In force at the valuation
                                                            date
(none)                      pols_if_at(t, timing)           The count at four instants
(none)                      pols_new_biz(t)                 Policies issued in month t
l^f / l                     pols_paidup_share(y),           The premium-free share, and
                            pols_paidup_init()              as month 0 opens
l^p(t)                      pols_paying(t)                  Premium-paying subset
l^f(t)                      pols_paidup(t)                  Premium-free subset
(none)                      pols_death(t)                   Expected deaths in month t
(none)                      pols_death_paying(t),           of which premium-paying and
                            pols_death_paidup(t)            premium-free
(none)                      pols_freeze(t)                  Beitragsfreistellungen
g(t)                        pols_gtd(t), pols_gtd_init()    Rentengarantiezeit
                                                            continuations, and as month
                                                            0 opens
(declared)                  decl_rate(y)                    Declared laufende Verzinsung
(guaranteed)                gtd_rate()                      Rechnungszins of the contract
i(k)                        cred_rate(y)                    The higher of the two
gamma                       gamma_av()                      Charge on the reserve
A^p(k)                      av_pp(y), av_pp_init()          Deckungskapital a paying
                                                            policy, start of year, and
                                                            as month 0 opens
A^p(k, .)                   av_pp_at(y, timing)             The same inside the year
A^f(k, .) / l^f             av_pu_pp_at(y, timing),         Deckungskapital a paid-up
                            av_pu_pp_init()                 policy, and as month 0
                                                            opens
A^f(k, .)                   av_pu_at(y, timing)             Premium-free block, fund
                                                            level
A(k, .), A(k)               av_at(y, timing), av(y)         Whole fund, and at the start
                                                            of the year
(guaranteed)                rentenfaktor_gtd()              Guaranteed Rentenfaktor
(current)                   rentenfaktor_curr()             Aktueller Rentenfaktor
(options)                   rf_option_factor(),             What the options leave of
                            rf_option_factor_init()         it, and as agreed at issue
R                           rentenfaktor_applied()          The factor applied
(sigma)                     terminal_bonus_rate()           Schlussueberschussanteil
F                           fund_at_conv(),                 Fund converted at
                            fund_at_conv_pp()               Rentenbeginn, and a policy's
b(k)                        ann_bonus_rate(y)               Ueberschussrente uplift
a(k)                        ann_pp(y), ann_pp_init()        Annual annuity a life, and
                                                            as in payment at t = 0
a(k) / 12                   ann_mth_pp(t)                   The monthly instalment
(none)                      db_pp(y), db_pu_pp(y)           Reserve released per death
(none)                      surv_annuity_rate()             Survivor's annuity, a share
claims_death, _annuity,     claims(t, kind)                 Benefit outgo by kind
claims_survivor
(tariff)                    acq_expense_pp(),               The insurer's own unit
                            maint_expense_pp(),             costs, before inflation, and
                            annuity_admin_pp(),             their inflation
                            expense_infl()
E(t)                        expenses(t)                     Insurer expense outgo
(tariff)                    comm_init_rate(),               Commission rates
                            comm_renew_rate()
C(t)                        commissions(t)                  Commission outgo
net_cf(t)                   net_cf(t)                       Net cash flow, income
                                                            positive
liability_cf(t)             liability_cf(t)                 The same, outgo positive
==========================  ==============================  ==========================

.. rubric:: Sign convention

:func:`net_cf` is **income positive** — *laufende Beiträge* and *Zuzahlungen* in, death
benefits, annuity instalments, survivor continuations, expenses and commission out — the
library-wide sign, and :func:`liability_cf` publishes the same stream outgo-positive.
``expenses`` **excludes** ``commissions``, as in :mod:`~.Basis_DE_S`.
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


def entry_age():
    """The *Eintrittsalter*, age last birthday at conclusion.

    The age at issue, not at the valuation date: ``age(0)`` is the attained age then.
    """
    return int(data.entry_age()[idx])                                # noqa: F821


def conclusion_year():
    """The calendar year the contract was concluded in, or is to be concluded in.

    It dates the mortality basis (:func:`cal_year_y`) and nothing else.
    """
    return int(data.conclusion_year()[idx])                          # noqa: F821


def ret_age():
    """The attained age at *Rentenbeginn*."""
    return int(data.ret_age()[idx])                                  # noqa: F821


def guarantee_period_y():
    """The *Rentengarantiezeit* in whole years from *Rentenbeginn*; 0 where none was
    chosen."""
    return int(data.guarantee_period_y()[idx])                       # noqa: F821


def surv_annuity_rate():
    """The survivor's annuity as a share of the main one; 0 where the rider is off."""
    return float(data.surv_annuity_rate()[idx])                      # noqa: F821


def gtd_rate():
    """The contract's *Rechnungszins*, fixed at conclusion for the whole term."""
    return float(data.gtd_rate()[idx])                               # noqa: F821


def rentenfaktor_gtd():
    """The guaranteed *Rentenfaktor*, euro of monthly annuity per 10 000 € of capital.

    Struck at inception on **first-order** DAV 2004 R with a prudential margin and a
    conservative interest basis; it is not, and must not be, the projection's own
    best-estimate basis.
    """
    return float(data.rentenfaktor_gtd()[idx])                       # noqa: F821


def prem_dyn_rate():
    """The *Beitragsdynamik*: the *Beitrag* grows by it every policy year, from issue."""
    return float(data.prem_dyn_rate()[idx])                          # noqa: F821


def zuzahlung_end_dur():
    """The number of policy years, from issue, a *Zuzahlung* is planned in."""
    return int(data.zuzahlung_end_dur()[idx])                        # noqa: F821


def buz_prem_share():
    """The BUZ's share of the total contribution, which the law keeps below one half."""
    return float(data.buz_prem_share()[idx])                         # noqa: F821


def zill_rate():
    """The tariff's *Zillmerung* rate on the *Beitragssumme*, 0.025 for 25 ‰."""
    c = data.tariff_no()[idx]                                        # noqa: F821
    return float(data.zill_rate()[c])                                # noqa: F821


def alpha_zuz_rate():
    """The tariff's acquisition charge on a *Zuzahlung*."""
    c = data.tariff_no()[idx]                                        # noqa: F821
    return float(data.alpha_zuz_rate()[c])                           # noqa: F821


def beta_prem():
    """The tariff's charge on every premium paid."""
    c = data.tariff_no()[idx]                                        # noqa: F821
    return float(data.beta_prem()[c])                                # noqa: F821


def gamma_av():
    """The tariff's annual charge on the *Deckungskapital*, netted off the credited rate."""
    c = data.tariff_no()[idx]                                        # noqa: F821
    return float(data.gamma_av()[c])                                 # noqa: F821


def terminal_bonus_rate():
    """The tariff's *Schlussüberschussanteil* at *Rentenbeginn*."""
    c = data.tariff_no()[idx]                                        # noqa: F821
    return float(data.terminal_bonus_rate()[c])                      # noqa: F821


def acq_expense_pp():
    """The insurer's acquisition expense for a policy issued."""
    c = data.tariff_no()[idx]                                        # noqa: F821
    return float(data.acq_expense_pp()[c])                           # noqa: F821


def comm_init_rate():
    """The *Abschlussprovision* on the *Beitragssumme*."""
    c = data.tariff_no()[idx]                                        # noqa: F821
    return float(data.comm_init_rate()[c])                           # noqa: F821


def comm_renew_rate():
    """The *Bestandsprovision* on the premiums paid after the first year's."""
    c = data.tariff_no()[idx]                                        # noqa: F821
    return float(data.comm_renew_rate()[c])                          # noqa: F821


def maint_expense_pp():
    """The insurer's annual maintenance expense for a policy before *Rentenbeginn*, in
    valuation-date euros."""
    c = data.tariff_no()[idx]                                        # noqa: F821
    return float(data.maint_expense_pp()[c])                         # noqa: F821


def annuity_admin_pp():
    """The insurer's annual administration of an annuity in payment, in valuation-date
    euros."""
    c = data.tariff_no()[idx]                                        # noqa: F821
    return float(data.annuity_admin_pp()[c])                         # noqa: F821


def expense_infl():
    """The annual inflation of the unit costs."""
    c = data.tariff_no()[idx]                                        # noqa: F821
    return float(data.expense_infl()[c])                             # noqa: F821


def policy_count():
    """The number of policies the model point stands for, its ``policy_count`` column.

    A point in force at the valuation date counts the policies in force then, paying,
    *beitragsfrei* and in payment, before any month-0 event; any other point counts the
    policies it issues.  Either way the count enters the projection once: as
    :func:`pols_if_init` for the first, as :func:`pols_new_biz` in the issue month for the
    second.
    """
    return float(data.policy_count()[idx])                           # noqa: F821


def pols_if_init():
    """Policies in force at the valuation date, before any month-0 event.

    ``policy_count()`` for a point already in force at ``t = 0``, and 0 for one issued at or
    after it, whose policies enter through :func:`pols_new_biz`, as in
    ``basiclife.BasicTerm_SE``.
    """
    return policy_count() if duration_mth_init() > 0 else 0.0


def pols_paidup_init():
    """The share of the policies in force that is *beitragsfrei* at the start of month 0.

    From 0 to 1; 0 on a policy not in force, and before *Rentenbeginn* on an
    *Einmalbeitrag*, which has no *Beitrag* left to stop.  Past *Rentenbeginn*, where nobody
    pays any more and the share weights nothing, 0 unless the table gives one.
    """
    return float(data.pols_paidup_init()[idx])                       # noqa: F821


def av_pp_init():
    """The *Deckungskapital* of a premium-paying policy at the start of month 0.

    With the interest of the year before and none of the new year's *Beitrag* where month 0
    opens a policy year, and after the year's *Beitrag*, with no interest since, inside one;
    0 on a policy not in force, and in no cash flow past *Rentenbeginn*.
    """
    return float(data.av_pp_init()[idx])                             # noqa: F821


def av_pu_pp_init():
    """The *Deckungskapital* of a paid-up policy at the start of month 0, the average of the
    block, struck as :func:`av_pp_init` is."""
    return float(data.av_pu_pp_init()[idx])                          # noqa: F821


def ann_pp_init():
    """The annual annuity in payment at the start of month 0, past *Rentenbeginn*.

    Of the payout year month 0 falls in, its uplift made where that year opens there; 0 up
    to *Rentenbeginn* and on a policy not in force.
    """
    return float(data.ann_pp_init()[idx])                            # noqa: F821


def pols_gtd_init():
    """The annuities running on in the *Rentengarantiezeit* at the start of month 0.

    A count on the scale of :func:`policy_count` and no part of it: each follows a life that
    died after *Rentenbeginn* and left an eligible survivor.
    """
    return float(data.pols_gtd_init()[idx])                          # noqa: F821


def beitragssumme_pp_init():
    """The *Beitragssumme* the *Zillmerung* of a policy in force was struck on at issue; 0
    on any other."""
    return float(data.beitragssumme_pp_init()[idx])                  # noqa: F821


def prem_freq_load_init():
    """The *Ratenzahlungszuschlag* multiplier a policy in force was written with; 0 on any
    other, and in no cash flow where no *laufender Beitrag* is still to fall due."""
    return float(data.prem_freq_load_init()[idx])                    # noqa: F821


def rf_option_factor_init():
    """What the options of a policy in force leave of its *Rentenfaktor*, as agreed; 0 on
    any other, and in no cash flow past *Rentenbeginn*."""
    return float(data.rf_option_factor_init()[idx])                  # noqa: F821


# ==========================================================================
# The two clocks


def basis_ok():
    """True once every float Reference holds a number the formulas can run on.

    One that does not is refused by name, on every point alike, before anything is
    projected: :func:`proj_len` reads this first, and every report and check reads
    :func:`proj_len` first.  A NaN would otherwise read as a window that is never open or as
    certain death at a cap, and a share past 1 would pay more survivors than there are
    deaths.

    ``ann_freq`` is taken at 12 alone.  An instalment is the year's annuity over it, and
    falls due every month whatever it is: at 1 the annuity would be paid twelve times over.
    """
    if not (mort_be_factor >= 0.0                                    # noqa: F821
            and mort_be_factor - mort_be_factor == 0.0):             # noqa: F821
        raise ValueError(f"mort_be_factor must be a number, 0 or more, not "
                         f"{float(mort_be_factor)}")                 # noqa: F821
    if not (elig_surv_prob >= 0.0 and elig_surv_prob <= 1.0):        # noqa: F821
        raise ValueError(f"elig_surv_prob must be a number from 0 to 1, not "
                         f"{float(elig_surv_prob)}")                 # noqa: F821
    if not (mort_base_year >= 1900.0 and mort_base_year <= 2200.0):  # noqa: F821
        raise ValueError(f"mort_base_year must be a number from 1900 to 2200, not "
                         f"{float(mort_base_year)}")                 # noqa: F821
    if not (zill_spread_y >= 1.0                                     # noqa: F821
            and zill_spread_y - zill_spread_y == 0.0):               # noqa: F821
        raise ValueError(f"zill_spread_y must be a number, 1 or more, not "
                         f"{float(zill_spread_y)}")                  # noqa: F821
    if zill_spread_y % 1.0 != 0.0:                                   # noqa: F821
        raise ValueError(f"zill_spread_y must be a whole number of years, not "
                         f"{float(zill_spread_y)}")                  # noqa: F821
    if not (rf_unit >= 1.0 and rf_unit - rf_unit == 0.0):            # noqa: F821
        raise ValueError(f"rf_unit must be a number, 1 or more, not "
                         f"{float(rf_unit)}")                        # noqa: F821
    if not ann_freq - ann_freq == 0.0:                               # noqa: F821
        raise ValueError(f"ann_freq must be a number, not "
                         f"{float(ann_freq)}")                       # noqa: F821
    if ann_freq != 12.0:                                             # noqa: F821
        raise ValueError(f"ann_freq must be 12, the instalments of a year, not "
                         f"{float(ann_freq)}")                       # noqa: F821
    if not (roll_fwd_tol >= 0.0 and roll_fwd_tol <= 1.0):            # noqa: F821
        raise ValueError(f"roll_fwd_tol must be a number from 0 to 1, not "
                         f"{float(roll_fwd_tol)}")                   # noqa: F821
    return True


def omega_age():
    """The terminal age of the mortality table: the last ``age`` in *mort_table.csv*.

    121 on the shipped **[std]** table, the age German annuity tables are conventionally
    carried to.  The projection runs to it because the annuity is lifelong, and
    :func:`mort_rate` returns 1.0 there, so the last survivor dies in the last month of the
    terminal year, at ``t = proj_len() - 1``, and there is no tail state of any kind.
    """
    return int(data.mort_age_last())                                 # noqa: F821


def proj_len_y():
    """n: the policy years from issue to the end of the mortality table,
    ``omega_age() - entry_age() + 1``.

    The annual coordinate of the contract, ``y = 0 .. proj_len_y() - 1``, on the policy
    clock: 77 for the anchor cell, twenty-two years of *Aufschubphase* at attained ages 45
    to 66 and fifty-five of *Rentenphase* at 67 to 121.  A policy in force has some of them
    behind it: its projected years start at :func:`y_start`.
    """
    return omega_age() - entry_age() + 1


def end_mth():
    """The policy month the mortality table ends at, ``12 * proj_len_y()``.

    ``Basis_DE_S``'s frame length, counted from issue; :func:`proj_len` counts from the
    valuation date instead.  The last projected month is ``end_mth() - 1``.
    """
    return 12 * proj_len_y()


def proj_len():
    """The number of months from the valuation date to the end of the mortality table.

    ``end_mth() - duration_mth_init()``: 924 for the anchor cell issued at ``t = 0``, 799
    for model point 14, the same contract ten years and five months in, and 927 for the
    anchor cell issued three months after the valuation date.  The frame is ``t = 0, 1, ...,
    proj_len() - 1``; ``proj_len()`` is its exclusive end and the row count of
    :func:`result_cf`.  The last survivor dies in its last month.

    It refuses, raising ``ValueError``, a Reference the formulas cannot run on
    (:func:`basis_ok`), a mortality table that runs past ``omega_age_max``, 121, and, naming
    the point:

    * one the mortality table has no month left for, which an in-force extract should not
      carry;
    * one the contract does not issue: an *Eintrittsalter* below ``entry_age_min``, 18, or a
      *Rentenbeginn* past the table's last age;
    * a *Rentengarantiezeit* that runs past that age, as one of ten years given in months
      does;
    * a policy in force with an instalment of its *Zillmerung* to come and no
      :func:`beitragssumme_pp_init`, or one far from its *Beitrag* over the years to
      *Rentenbeginn*.  Below a tenth of it a year's *Beitrag* stands for the sum; above ten
      times it, with its *Dynamik*, a monthly instalment stands for the year's *Beitrag*.
      Nothing nearer is refused, for the *Beitrag* may have been raised or cut since, and
      the sum struck with the *Dynamik* or without; one raised or cut further is given on a
      tariff of its own, as ``model-sec.md`` says.  ``Data`` cannot tell: how long the
      *Zillmerung* runs is a Reference here.

    The two bounds and ``Data.future_horizon_mth`` are the contract the compiled model's
    caches are sized from (``spec_sec.py``).  Lowering ``entry_age_min`` or raising
    ``omega_age_max`` or the horizon needs the spec's sizes raised and the model rebuilt.
    """
    basis_ok()
    if omega_age() > omega_age_max:                                  # noqa: F821
        raise ValueError(f"mort_table.csv runs to attained age {omega_age()}, above "
                         f"omega_age_max, {omega_age_max}")          # noqa: F821
    n = end_mth() - duration_mth_init()
    if n <= 0:
        raise ValueError(f"point_id {point_id()}: duration_mth {duration_mth_init()} is at "
                         f"or past the end of the mortality table, policy month "
                         f"{end_mth()}")
    if entry_age() < entry_age_min:                                  # noqa: F821
        raise ValueError(f"point_id {point_id()}: entry_age {entry_age()} is below "
                         f"entry_age_min, {entry_age_min}")          # noqa: F821
    if ret_age() > omega_age():
        raise ValueError(f"point_id {point_id()}: ret_age {ret_age()} is above the last "
                         f"age of mort_table.csv, {omega_age()}")
    if gtd_end_mth() >= end_mth():
        raise ValueError(f"point_id {point_id()}: guarantee_period_y "
                         f"{guarantee_period_y()} runs past the last age of "
                         f"mort_table.csv, {omega_age()}")
    if duration_mth_init() > 0 and alpha_amort_ahead():
        s = beitragssumme_pp_init()
        if not (s > 0.0 and s - s == 0.0):
            raise ValueError(f"point_id {point_id()}: beitragssumme_pp_init must be a "
                             f"number above 0 while the Zillmerung runs")
        if data.is_single()[idx] == 0:                               # noqa: F821
            base = float(data.prem_base_pp()[idx])                   # noqa: F821
            rising = 0.0
            for u in range(ret_y()):
                rising += base * (1.0 + prem_dyn_rate()) ** u
            if s < 0.1 * ret_y() * base or s > 10.0 * rising:
                raise ValueError(f"point_id {point_id()}: beitragssumme_pp_init must be "
                                 f"from a tenth to ten times prem_base_pp over the years "
                                 f"to Rentenbeginn")
    return n


def duration_mth_init():
    """The policy months begun before the valuation date, the ``duration_mth`` column.

    120 for a policy whose tenth anniversary is the valuation date or two weeks after it:
    its eleventh annual *Beitrag* is month 0's.  121 for one whose tenth anniversary was two
    weeks before it, which has paid that; 0 for one issued on it or less than a month after
    it; and -3 for one to be issued three whole months after it, which ``Data`` admits up to
    ``future_horizon_mth`` months ahead.
    """
    return int(data.duration_mth()[idx])                             # noqa: F821


def duration_mth(t):
    """Policy months from issue to the start of month t, the **policy** clock.

    ``duration_mth_init() + t``.  Negative before issue.  Everything contractual reads this
    clock, through :func:`duration`, :func:`age` and :func:`cal_year`.
    """
    return duration_mth_init() + t


def t_entry():
    """The first month the policy is on the books: ``max(0, -duration_mth_init())``.

    0 for a point in force at the valuation date or issued at it, ``k`` for one issued ``k``
    months later: the base of the count's recursion and of :func:`pols_gtd`'s.
    """
    return max(0, -duration_mth_init())


def is_active(t):
    """Whether month t is inside the contract, on the books: ``t >= t_entry()`` and
    ``duration_mth(t) < end_mth()``.

    False before issue, from the month after the last survivor's death, and before the
    valuation date, which is no part of the projection.  Outside the contract every count is
    zero, and so every cash flow, and no table is read at an age the policy does not have.
    """
    return t >= t_entry() and duration_mth(t) < end_mth()


def proj_year(t):
    """k(t): the 0-based **valuation year** month t falls in, ``t // 12``.

    The year of the valuation clock, which the unit costs inflate on
    (:func:`inflation_factor`) and the declared surplus is published by (:func:`decl_year`).
    On a policy issued at ``t = 0`` it is the policy year too, :func:`duration`, and it is
    no other point's.
    """
    return t // 12


def inflation_factor(t):
    """The unit cost inflation from the valuation date to month t, ``(1 + infl)^(t // 12)``.

    A step once a valuation year, for every point alike, because an expense assumption is
    quoted per policy per year in valuation-date euros.
    """
    return (1.0 + expense_infl()) ** proj_year(t)


def duration(t):
    """d(t): **completed** policy years at the start of month t, ``duration_mth(t) // 12``.

    Negative before issue.  It steps on the policy anniversary, so the twelve months of a
    *Versicherungsjahr* share one policy duration, and it is the ``y`` every annual cell is
    read at.
    """
    return duration_mth(t) // 12


def policy_year(t):
    """The contractual **1-based** policy year label of month t, ``duration(t) + 1``.

    The label the AVB and *behaviour_table.csv* use: the first year of the contract is
    policy year 1 and ``duration`` is 0 through the whole of it.
    """
    return duration(t) + 1


def age_y(y):
    """x(y): the attained age in the policy year after ``y`` completed years,
    ``entry_age + y``.

    Age last birthday at conclusion (*Eintrittsalter*), stepping on the policy anniversary
    **[std]**.
    """
    return entry_age() + y


def age(t):
    """x(t): the attained age in month t, ``entry_age + duration(t)``.

    The age **steps on the anniversary** and not monthly, which is what lets one
    generational mortality surface serve every month of a *Versicherungsjahr*.
    """
    return entry_age() + duration(t)


def cal_year_y(y):
    """y(k): the calendar year of the mortality basis after ``y`` completed policy years,
    ``conclusion_year + y``.

    Carried because the basis is **generational**: DAV 2004 R is a *Generationentafel* with
    the improvement inside the table, so two model points that reach one attained age in
    different calendar years see different rates.  It is the contract's calendar and no
    valuation assumption, so it stays on the policy clock.
    """
    return conclusion_year() + y


def cal_year(t):
    """y(t): the calendar year of the mortality basis in month t,
    ``conclusion_year + duration(t)``.

    Steps on the policy anniversary rather than on 1 January, as the attained age does.
    """
    return conclusion_year() + duration(t)


def y_start():
    """The policy year month 0 falls in: the one it opens, or the one under way.

    ``duration_mth_init() // 12`` on a policy in force, and 0 on one issued at the valuation
    date or after it: the first ``y`` of every annual schedule in the frame.  Before it a
    schedule is history.
    """
    return max(duration_mth_init(), 0) // 12


def is_opening_year(y):
    """Whether policy year ``y`` began before the valuation date and has not ended.

    ``12 y < duration_mth_init() < 12 (y + 1)``.  Its *Beitrag*, its *Zuzahlung* and its
    charges fell due on its first day and are behind the valuation date; its interest and
    its *Beitragsfreistellungen* are to come, and the deaths of the months it has left.
    Never where month 0 opens a policy year, nor on a policy issued at the valuation date or
    after it.
    """
    return 12 * y < duration_mth_init() and duration_mth_init() < 12 * (y + 1)


def t_year(y):
    """The first month of policy year ``y`` in the frame, ``max(12 y - duration_mth_init(),
    0)``.

    The month of the anniversary, and month 0 for the year under way.
    """
    return max(12 * y - duration_mth_init(), 0)


def anniv_mth(y):
    """The last month of policy year ``y``, ``12 y + 11 - duration_mth_init()``.

    Where the year's interest is credited, its *Beitragsfreistellung* takes effect and the
    *Überschussrente* is declared: the end of the *Versicherungsjahr*.
    """
    return 12 * y + 11 - duration_mth_init()


def decl_year(y):
    """The valuation year policy year ``y`` is credited in, ``anniv_mth(y) // 12``.

    The row of *surplus_table.csv* its interest and its *Überschussrente* uplift are read
    from.  The policy year under way at the valuation date ends within the first valuation
    year and reads row 0, today's declaration; on a policy issued at the valuation date it
    is ``y``.
    """
    return anniv_mth(y) // 12


def is_anniv(t):
    """True in the **last** month of a policy year, ``duration_mth(t) % 12 == 11``.

    The month before the next anniversary.  It is where everything contractually annual
    falls but the *Beitrag*: the year's *Beitragsfreistellung*, the interest credit, and the
    certainty that the terminal year kills the last survivor.  Never outside the contract.
    """
    return is_active(t) and duration_mth(t) % 12 == 11


def ret_y():
    """T: the policy year in which *Rentenbeginn* falls, ``ret_age - entry_age``.

    22 on the anchor cell, however long the policy has been in force.  ``Basis_DE_S`` counts
    it from the valuation date, where it is negative for a policy already in payment; here a
    policy is in payment where :func:`duration_mth_init` is past :func:`ret_mth`.

    The earliest permitted *Rentenbeginn* is the completion of the 62nd year of life for
    contracts concluded after 31 December 2011 and the 60th for earlier ones; the model
    reads ``ret_age`` from the model point and does not enforce the floor, which is a
    contract-writing rule rather than a projection rule.
    """
    return ret_age() - entry_age()


def ret_mth():
    """The policy **month** of the first annuity instalment, ``12 * ret_y()``.

    The *Rentenbeginn* falls at the end of the deferment: the last accumulation month is
    ``ret_mth() - 1``, the fund is converted on the balance struck there, and the first of
    the monthly instalments is paid in the month whose ``duration_mth`` is ``ret_mth()``.
    """
    return 12 * ret_y()


def gtd_end_mth():
    """The last policy **month** in which a *Rentengarantiezeit* continuation is payable.

    ``ret_mth() + 12 guarantee_period_y - 1``.  The guarantee runs from *Rentenbeginn*,
    **not** from each death, so every continuation ends on the same date and
    :func:`pols_gtd` is zero past it however late the death that started it.  A policy in
    payment has the months since *Rentenbeginn* behind it.
    """
    return ret_mth() + 12 * guarantee_period_y() - 1


# ==========================================================================
# What is paid: the Beitrag, the Zuzahlung and the charges, by policy year


def beitragssumme_pp():
    """S: the contract's *Beitragssumme* at inception, per policy.

    The sum of the contractual *laufende Beiträge* over the whole premium term **including**
    the *Beitragsdynamik* and **excluding** *Zuzahlungen* and the *Ratenzahlungszuschlag*::

        S = sum_{u=0}^{m-1} prem_base_pp x (1 + prem_dyn_rate)^u,   m = ret_age - entry_age

    and simply ``prem_base_pp`` for a single premium.  It is the base of the 25 ‰
    *Höchstzillmersatz* cap on the acquisition charge and of the initial commission.  Struck
    once, at inception, from the terms of that day, so a policy in force carries the S it
    was written with, :func:`beitragssumme_pp_init`.  Its ``prem_base_pp`` and
    ``prem_dyn_rate`` state the contributions still to come, which belong to another sum
    where it has declined an increase since.
    """
    if duration_mth_init() > 0:
        return beitragssumme_pp_init()
    base = float(data.prem_base_pp()[idx])                           # noqa: F821
    if data.is_single()[idx] == 1:                                   # noqa: F821
        return base
    total = 0.0
    for u in range(ret_y()):
        total += base * (1.0 + prem_dyn_rate()) ** u
    return total


def prem_freq_load():
    """phi: the *Ratenzahlungszuschlag* multiplier of the contract's payment frequency.

    From *option_table.csv* under ``prem_mode`` on new business: 1.000 annual, 1.020
    half-yearly, 1.030 quarterly, 1.050 monthly **[std]**.  A policy in force keeps the one
    it was written with, :func:`prem_freq_load_init`.  It multiplies the *laufender Beitrag*
    and **nothing else**: not the *Zuzahlung*, which is a single payment, and not a single
    premium, where it is 1.0.
    """
    if data.is_single()[idx] == 1:                                   # noqa: F821
        return 1.0
    if duration_mth_init() > 0:
        return prem_freq_load_init()
    return float(data.prem_freq_load()[idx])                         # noqa: F821


def prem_base_pp(y):
    """The contractual *laufender Beitrag* of policy year ``y``, before the
    *Ratenzahlungszuschlag*.

    ``prem_base_pp x (1 + prem_dyn_rate)^y`` on the ``regular`` form: the *Beitragsdynamik*
    compounds on the base premium from **inception**.  An *Einmalbeitrag* is paid once, in
    the first policy year.

    This is the contractual amount.  What is actually charged is :func:`prem_pp`, which
    applies phi, stops at *Rentenbeginn*, and leaves out what was paid before the valuation
    date.
    """
    base = float(data.prem_base_pp()[idx])                           # noqa: F821
    if data.is_single()[idx] == 1:                                   # noqa: F821
        return base if y == 0 else 0.0
    return base * (1.0 + prem_dyn_rate()) ** y


def prem_pp(y):
    """P(y): the *laufender Beitrag* charged per premium-paying policy in policy year ``y``.

    ``prem_base_pp(y) x prem_freq_load()``, taken on the **first day** of the year (annual
    in advance; a fractionated mode changes the amount through the *Ratenzahlungszuschlag*,
    not the grid).  Zero from ``y = ret_y()``, as premiums stop at *Rentenbeginn*; zero on a
    point all of whose policies are *beitragsfrei*; and zero in a year begun before the
    valuation date, whose *Beitrag* is in the account the point opens with.
    """
    if y < y_start() or y >= ret_y() or is_opening_year(y):
        return 0.0
    if pols_paidup_init() >= 1.0:
        return 0.0
    return prem_base_pp(y) * prem_freq_load()


def zuz_take_up(y):
    """The *Zuzahlung* utilisation rate of policy year ``y``, from *behaviour_table.csv*.

    Looked up at the 1-based policy year, ``y + 1``: 0.70 at policy years 1 to 5, 0.85 at 6
    to 15, 0.90 from 16 **[std]**, the last row holding beyond the table.  A *utilisation
    rate*, not a contract term, and today's for every point.  Zero where the point names no
    table, which ``Data`` admits only where nothing reads it.
    """
    b = data.beh_no()[idx]                                           # noqa: F821
    if b < 0:
        return 0.0
    n = min(y + 1, data.beh_last_year()[b])                          # noqa: F821
    return float(data.zuz_take_up_array()[b, n])                     # noqa: F821


def zuz_pp(y):
    """Z(y): the *Zuzahlung* paid per premium-paying policy in policy year ``y``.

    ``zuzahlung_pp x zuz_take_up(y)``, taken alongside the *laufender Beitrag* and carrying
    **no** *Ratenzahlungszuschlag*.  Zero from ``y = ret_y()``, zero once ``y >=
    zuzahlung_end_dur``, and zero where :func:`prem_pp` is for a policy that pays nothing or
    a year begun before the valuation date.

    The *Zuzahlung* is the product's signature premium form — a self-employed buyer tops the
    contract up out of a good year — and it is a distinct premium form on a distinct charge
    basis, carrying ``alpha_zuz_rate`` instead of a share of the *Zillmerung*.
    """
    if y < y_start() or y >= ret_y() or is_opening_year(y):
        return 0.0
    if pols_paidup_init() >= 1.0 or y >= zuzahlung_end_dur():
        return 0.0
    return float(data.zuzahlung_pp()[idx]) * zuz_take_up(y)          # noqa: F821


def prem_total_pp(y):
    """The **total** contribution the policyholder pays in policy year ``y``, with the BUZ.

    ``(prem_pp(y) + zuz_pp(y)) / (1 - buz_prem_share)``.  A **reporting figure that enters
    no cash flow**: ``prem_base_pp`` is the *old-age* contribution, the BUZ premium buys a
    cover this model does not project, and its disability mechanics belong to ``BU_DE_S``.

    ``buz_prem_share < 0.50`` is the statutory invariant — the supplementary covers together
    must stay strictly below half the total contribution or the whole contribution loses its
    *Sonderausgabenabzug* — and model point 11 sits at 0.49, the boundary.
    """
    paid = prem_pp(y) + zuz_pp(y)
    return paid / (1.0 - buz_prem_share()) if paid > 0.0 else 0.0


def alpha_total_pp():
    """The zillmerised acquisition charge written into the account, per policy.

    ``zill_rate x beitragssumme_pp()``.  The *Höchstzillmersatz* caps it at **25 ‰ of the
    *Beitragssumme*** for business written from 1 January 2015, reduced from 40 ‰ by the
    LVRG; a policy written before carries the older rate in its own tariff.

    This is a **deduction from the policyholder's *Deckungskapital***, hence insurer income
    — not an expense.
    """
    return zill_rate() * beitragssumme_pp()


def alpha_amort_ahead():
    """Whether an instalment of the *Zillmerung* is still to be struck in the frame.

    True where the first policy year whose charges fall in the frame, :func:`y_start` or the
    year after it where that one is under way, is inside the ``zill_spread_y`` years and
    before *Rentenbeginn*, the tariff zillmerises, and a policy of the point still pays.
    Then the account reads the *Beitragssumme*, and :func:`proj_len` asks a policy in force
    for its own.
    """
    y = y_start() + 1 if is_opening_year(y_start()) else y_start()
    return (y < zill_spread_y and y < ret_y() and zill_rate() > 0.0  # noqa: F821
            and pols_paidup_init() < 1.0)


def alpha_amort_pp(y):
    """alpha(y): the *Zillmerung* instalment struck against the account in policy year
    ``y``.

    ``alpha_total_pp() / zill_spread_y`` in equal instalments over the contract's first
    ``zill_spread_y = 5`` years of *Aufschubphase*, and zero thereafter; zero in a year
    begun before the valuation date, whose instalment is behind it.  A single-premium
    contract runs the same five instalments.  Zero on a point all of whose policies are
    *beitragsfrei*.

    Whether the AltZertG's five-year spreading of acquisition and distribution costs reaches
    *Basisrentenverträge* at all was not established; the five years here are the LVRG-era
    German market shape and are **[std]**.
    """
    if y < y_start() or y >= ret_y() or is_opening_year(y):
        return 0.0
    if pols_paidup_init() >= 1.0 or y >= zill_spread_y:              # noqa: F821
        return 0.0
    return alpha_total_pp() / zill_spread_y                          # noqa: F821


def alpha_zuz_pp(y):
    """alpha_z(y): the acquisition charge on the year's *Zuzahlung*, per paying policy.

    ``alpha_zuz_rate x zuz_pp(y)``, charged in the year the *Zuzahlung* is paid **[std]**.
    A *Zuzahlung* is not part of the *Beitragssumme* and so carries no share of the
    *Zillmerung*; it carries its own single charge instead.
    """
    return alpha_zuz_rate() * zuz_pp(y)


def unit_cost_pp(y):
    """u(y): the *Stückkosten* charged to the account in policy year ``y``, per policy.

    The tariff's amount at the inflation of the month they are struck in,
    ``inflation_factor(t_year(y))`` **[std]**: 36,00 € in valuation-date euros, inflating at
    1,5 % a year.  Charged to **both** blocks: a premium-free policy keeps paying the
    *Stückkosten* and the reserve charge and stops paying beta and the *Zillmerung*
    instalment, which is the whole economic content of a *Beitragsfreistellung*.  Zero in a
    year begun before the valuation date, which has paid them.

    An account deduction, not an expense.
    """
    if y < y_start() or is_opening_year(y):
        return 0.0
    c = data.tariff_no()[idx]                                        # noqa: F821
    return float(data.unit_cost_pp()[c]) * inflation_factor(t_year(y))  # noqa: F821


def prem_to_av_pp(y):
    """N(y): the premium credited to the account in policy year ``y``, after all four
    charges.

    ``(P(y) + Z(y)) x (1 - beta_prem) - alpha_amort_pp(y) - alpha_zuz_pp(y) -
    unit_cost_pp(y)``.

    **N(y) may be negative** in the first years of a heavily zillmerised contract, and it is
    **not floored**: there is no *Rückkaufswert* on this product for a floor to protect.
    Zero from ``y = ret_y()``, as there is no account in the *Rentenphase*, and zero in a
    year begun before the valuation date.
    """
    if y < y_start() or y >= ret_y() or is_opening_year(y):
        return 0.0
    return ((prem_pp(y) + zuz_pp(y)) * (1.0 - beta_prem())
            - alpha_amort_pp(y) - alpha_zuz_pp(y) - unit_cost_pp(y))


def prem_due(t):
    """True in the month the year's *Beitrag* falls due, ``duration_mth(t) % 12 == 0``.

    The whole *Versicherungsjahr*'s contribution is taken in its **first month**, with the
    *Zuzahlung* beside it.  A German tariff prices half-yearly, quarterly and monthly
    payment by **loading the amount**, not by moving the *Versicherungsperiode*, so
    :func:`prem_freq_load` changes what is paid and this cell changes nothing.  Never
    outside the contract.
    """
    return is_active(t) and duration_mth(t) % 12 == 0


def premiums(t):
    """*Laufende Beiträge* collected in month t at fund level, an inflow.

    ``prem_pp(duration(t)) x pols_paying(t)`` in the month the year's premium falls due and
    zero in the other eleven, weighted by the **premium-paying** count at the **start** of
    the month: the year's deaths come after it, so a policy that dies during the year has
    already paid for it.
    """
    return prem_pp(duration(t)) * pols_paying(t) if prem_due(t) else 0.0


def zuzahlungen(t):
    """*Zuzahlungen* collected in month t at fund level, an inflow.

    ``zuz_pp(duration(t)) x pols_paying(t)`` in the month the year's premium falls due and
    zero in the other eleven.  Published as a column of its own rather than folded into
    :func:`premiums` because it is a distinct premium form on a distinct charge basis.
    """
    return zuz_pp(duration(t)) * pols_paying(t) if prem_due(t) else 0.0


# ==========================================================================
# Decrement rates: mortality, and the Beitragsfreistellung


def mort_rate_base(t):
    """q^t(x(t), y(t)): the **first-order** table death rate of month t, an **annual** rate.

    ``qx(x) x (1 - trend(x))^(y - mort_base_year)`` at :func:`age` and :func:`cal_year`,
    clipped to ``[0, 1]``.  The generational form: the improvement lives **inside** the
    basis, which is what makes DAV 2004 R a *Generationentafel* and what a replacement table
    must preserve; the shipped table is anchored at 0.014 at age 67 in 2005.  First order,
    so it carries the DAV's prudential margins: the guaranteed *Rentenfaktor* is struck on
    this basis, and the projection runs on :func:`mort_rate`.

    The one cell that reads *mort_table.csv*; an age below the table's first is refused,
    naming the point.  Zero outside the contract.
    """
    if not is_active(t):
        return 0.0
    x = age(t)
    if x < data.mort_age_first():                                    # noqa: F821
        raise ValueError(f"point_id {point_id()}: mort_table.csv has no rate at age {x}")
    q = (float(data.mort_qx_array()[x])                              # noqa: F821
         * (1.0 - float(data.mort_trend_array()[x]))                 # noqa: F821
         ** (cal_year(t) - mort_base_year))                          # noqa: F821
    return min(max(q, 0.0), 1.0)


def mort_rate(t):
    """q(t): the best-estimate **annual** death rate of the policy year month t falls in.

    ``mort_be_factor x mort_rate_base(t)``, the step from the shipped first-order table to a
    best estimate, capped at 1.  ``mort_be_factor = 0.85`` is **[std]** and is the single
    largest unanchored number in the payout phase.

    **The terminal age is absorbing**: 1.0 where ``age(t) >= omega_age()``, whatever
    ``mort_be_factor`` says, so the last survivor dies in the **last month** of the terminal
    year and ``pols_if(proj_len())`` is 0 exactly.  Without it the generational trend would
    carry the table's own terminal rate below 1 and leave a residue in force after the end
    of the table.  Zero outside the contract.

    Deaths fall at the end of the **month**, after that month's annuity instalment; the
    interest credit and the premium are annual and fall at the two ends of the year, so a
    dying policy has been credited its year's interest and has paid its year's premium.
    """
    if not is_active(t):
        return 0.0
    if age(t) >= omega_age():
        return 1.0
    return min(mort_be_factor * mort_rate_base(t), 1.0)              # noqa: F821


def mort_rate_mth(t):
    """The **monthly** death rate applied in month t.

    ``1 - (1 - mort_rate(t))^(1/12)``: the geometric twelfth of the year's annual rate, so
    the twelve months of a policy year compound back to it **exactly**.

    A rate of **1 is a certainty and is not twelfth-rooted**: at the terminal age the whole
    cohort dies, and it dies in the last month of the year rather than a little in each, so
    the annuity is paid for the whole terminal year and ``pols_if(proj_len()) = 0``.
    """
    q = mort_rate(t)
    if q >= 1.0:
        return 1.0 if is_anniv(t) else 0.0
    return 1.0 - (1.0 - q) ** (1.0 / 12.0)


def bf_rate_y(y):
    """f(y): the **annual** *Beitragsfreistellung* rate of policy year ``y``.

    Read from *behaviour_table.csv* at the 1-based policy year, ``y + 1``: 4,0 % at policy
    years 1 to 5, 3,0 % at 6 to 10, 2,0 % from 11 **[std]**, the last row holding beyond the
    table.  Today's for every point.

    **This is not a lapse rate and there is no lapse decrement on this product.** § 165 VVG
    survives and is the contract's only behavioural exit, but it removes the premium, not
    the policy: the rate moves policies from :func:`pols_paying` to :func:`pols_paidup` and
    appears nowhere in :func:`pols_if`.

    Zero from ``y = ret_y()``, where there is no premium left to stop, and zero on a
    single-premium contract for the same reason.  Applied to the **survivors** of the year's
    deaths.
    """
    b = data.beh_no()[idx]                                           # noqa: F821
    if y >= ret_y() or b < 0 or data.is_single()[idx] == 1:          # noqa: F821
        return 0.0
    n = min(y + 1, data.beh_last_year()[b])                          # noqa: F821
    return float(data.bf_rate_array()[b, n])                         # noqa: F821


def bf_rate(t):
    """f(t): the **annual** *Beitragsfreistellung* rate of the policy year month t falls in.

    :func:`bf_rate_y` at ``duration(t)``, and zero outside the contract.  An annual rate
    applied once a year, not a monthly one: § 165 VVG lets the policyholder demand a
    *Beitragsfreistellung* "für den Schluss der laufenden Versicherungsperiode", and § 12
    Abs. 1 VVG makes that period the *Versicherungsjahr* here, so :func:`pols_freeze` is
    non-zero only in the last month of a policy year.
    """
    return bf_rate_y(duration(t)) if is_active(t) else 0.0


# ==========================================================================
# Policies in force, paying and beitragsfrei


def pols_if(t):
    """l(t): policies in force at the **start** of month t, both cohorts: row t's weight.

    ``pols_if_at(t, BEF_DECR)``: the count carried in from month t - 1 plus month t's new
    business, before month t's deaths.  Mortality alone moves it: ``bf_rate`` is **absent**,
    because a *Beitragsfreistellung* is a transfer between the two ledgers and not an exit.
    That is the whole of what distinguishes this product's decrement structure from a
    Schicht-3 annuity's.

    Zero outside the contract, and zero in the month after its last by the arithmetic too,
    :func:`mort_rate` being 1 in the terminal year.
    """
    return pols_if_at(t, BEF_DECR)                                   # noqa: F821


def pols_if_at(t, timing):
    """The number of policies in force in month t, at the instant ``timing`` names.

    ``BEF_NB``
        The count carried in from month t - 1, before month t's new business.  At
        :func:`t_entry`, the first month on the books, it is :func:`pols_if_init`, the count
        in force at the valuation date.  Zero outside the contract.

    ``BEF_DECR``
        That count plus :func:`pols_new_biz`: what weights month t, :func:`pols_if`.

    ``AFT_DEATH``
        ``l(t) x (1 - q_mth(t))``, after the month's deaths.  In the last month of a policy
        year this is the population the *Beitragsfreistellung* is taken from.

    ``AFT_FREEZE``
        After the *Beitragsfreistellung*.  **The same number as** ``AFT_DEATH``, and
        deliberately so: the freeze moves policies between :func:`pols_paying` and
        :func:`pols_paidup` without removing any.  The two timings exist so that the
        processing order is readable in the code.

    ``BEF_NB`` takes month t - 1's deaths off itself, so that the chain of calls from month
    t back to :func:`t_entry` is one cell a month: a compiled model runs that chain on the C
    stack.
    """
    if timing == BEF_NB:                                             # noqa: F821
        if not is_active(t):
            return 0.0
        if t == t_entry():
            return pols_if_init()
        n = pols_if_at(t - 1, BEF_NB) + pols_new_biz(t - 1)          # noqa: F821
        return n * (1.0 - mort_rate_mth(t - 1))
    elif timing == BEF_DECR:                                         # noqa: F821
        return pols_if_at(t, BEF_NB) + pols_new_biz(t)               # noqa: F821
    elif timing == AFT_DEATH or timing == AFT_FREEZE:                # noqa: F821
        return pols_if(t) * (1.0 - mort_rate_mth(t))
    else:
        raise ValueError("invalid timing")


def pols_new_biz(t):
    """Number of policies issued in month t: ``policy_count()`` where ``duration_mth(t)`` is
    0.

    ``t = 0`` for a point issued at the valuation date, ``t = k`` for one issued ``k``
    months after it, never for a point in force, whose issue lies before the frame.  They
    enter :func:`pols_if` before the month's deaths, and carry the acquisition expense and
    the *Abschlussprovision*.
    """
    return policy_count() if is_active(t) and duration_mth(t) == 0 else 0.0


def pols_paidup_share(y):
    """The share of the policies in force that is *beitragsfrei* in policy year ``y``.

    :func:`pols_paidup_init` in the first year of the frame, 0 where the policy is issued in
    it, then ``s(y) = s(y - 1) + (1 - s(y - 1)) bf_rate_y(y - 1)``: the year's
    *Beitragsfreistellung* falls at its end, on the survivors of deaths that take both
    cohorts at one rate, so the share moves once a year and only by it.  The block is
    **absorbing**: no *Wiederinkraftsetzung* is modelled, because none was established,
    which is conservative on premium income and a standardization rather than a contract
    fact.
    """
    if y <= y_start():
        return pols_paidup_init()
    s = pols_paidup_share(y - 1)
    return s + (1.0 - s) * bf_rate_y(y - 1)


def pols_paying(t):
    """l^p(t): premium-paying policies at the **start** of month t.

    ``pols_if(t)`` less the premium-free share: the month's deaths, and in the last month of
    a policy year the *Beitragsfreistellung* on its survivors, take ``l^p(t + 1) = l^p(t) (1
    - q_mth(t)) - pols_freeze(t)``.  The weight on :func:`premiums` and :func:`zuzahlungen`,
    which are due in the first month of a policy year.  Zero outside the contract.
    """
    if not is_active(t):
        return 0.0
    return pols_if(t) * (1.0 - pols_paidup_share(duration(t)))


def pols_paidup(t):
    """l^f(t): premium-free (*beitragsfreie*) policies at the start of month t.

    ``pols_if(t)`` times :func:`pols_paidup_share`: ``l^f(t + 1) = l^f(t) (1 - q_mth(t)) +
    pols_freeze(t)``.  A premium-free policy is still in force, still certified, still
    protected and still converts at *Rentenbeginn*.  It keeps paying the *Stückkosten* and
    the reserve charge out of its own *Deckungskapital* and stops paying beta and the
    *Zillmerung* instalment.  Zero outside the contract.
    """
    if not is_active(t):
        return 0.0
    return pols_if(t) * pols_paidup_share(duration(t))


def pols_death_paying(t):
    """Expected deaths among premium-paying policies in month t: ``l^p(t) x q_mth(t)``.

    Split from :func:`pols_death_paidup` because the two cohorts release **different**
    reserves, :func:`db_pp` per policy against :func:`db_pu_pp`.
    """
    return pols_paying(t) * mort_rate_mth(t)


def pols_death_paidup(t):
    """Expected deaths among premium-free policies in month t: ``l^f(t) x q_mth(t)``."""
    return pols_paidup(t) * mort_rate_mth(t)


def pols_death(t):
    """Expected deaths in month t, both cohorts.

    ``pols_death_paying(t) + pols_death_paidup(t)``, equivalently ``l(t) x q_mth(t)``.  In
    the *Aufschubphase* a death pays **nothing** in the base design — the reserve is
    released as a mortality profit, because the entitlement is *nicht vererblich* — and with
    the survivor rider on it pays only where an eligible survivor exists.  In the
    *Rentenphase* the annuity simply stops with that month's instalment, and each death
    contributes ``elig_surv_prob`` of a *Rentengarantiezeit* continuation where one is
    running.
    """
    return pols_death_paying(t) + pols_death_paidup(t)


def pols_freeze(t):
    """Policies going *beitragsfrei* at the end of month t.

    ``l^p(t) x (1 - q_mth(t)) x f(t)`` in the **last month of a policy year** and zero in
    the other eleven, taken on the **survivors** of that month's deaths **[std]**.  Zero in
    the *Rentenphase* and zero on a single-premium contract.

    Each frozen policy carries ``av_pp_at(y, AFT_INT)`` of *Deckungskapital* with it from
    the paying block into the premium-free block: the freeze and the year's interest credit
    fall at the same instant, the end of the *Versicherungsjahr*.  Nothing leaves the fund.
    """
    if not is_anniv(t):
        return 0.0
    return pols_paying(t) * (1.0 - mort_rate_mth(t)) * bf_rate(t)


def pols_gtd(t):
    """g(t): *Rentengarantiezeit* continuations running at the start of month t.

    The guarantee runs ``guarantee_period_y`` years **from *Rentenbeginn***, so every
    continuation ends on the same date::

        g(t) = 0                    up to and at Rentenbeginn, and past gtd_end_mth()
        g(t) = pols_gtd_init()      at t = 0, on a policy whose guarantee is running
        g(t) = g(t - 1) + pols_death(t - 1) x elig_surv_prob    inside the window

    ``elig_surv_prob`` is what makes this a Schicht-1 guarantee rather than a Schicht-3 one:
    the instalments continue **only to a permitted survivor** — a spouse, a registered
    partner, or a child while *Kindergeld* runs — and where none exists the payments simply
    cease.  They are also **never commutable**: :func:`claims` pays ``ann_mth_pp(t) x g(t)``
    as a stream and nothing anywhere discounts a continuation into a capital sum.
    """
    if (not is_active(t) or duration_mth(t) <= ret_mth()
            or duration_mth(t) > gtd_end_mth()):
        return 0.0
    if t == t_entry():
        return pols_gtd_init()
    return pols_gtd(t - 1) + pols_death(t - 1) * elig_surv_prob      # noqa: F821


# ==========================================================================
# The Deckungskapital, by policy year


def decl_rate(y):
    """The declared *laufende Verzinsung* policy year ``y`` is credited, from
    *surplus_table.csv*.

    Read at the valuation year the policy year ends in, :func:`decl_year`: in the ``base``
    scenario 2,60 % for the first ten, 2,40 % for the next ten, 2,20 % thereafter **[std]**,
    the last row holding beyond the table.  Zero in a policy year that ended before the
    valuation date, which this model does not credit.

    **It is the total credited rate, not a spread over the *Rechnungszins*.**  German
    declared rates are quoted that way, which is why :func:`cred_rate` is a maximum and not
    a sum.  A scenario rather than a forecast.
    """
    if y < y_start():
        return 0.0
    s = data.surplus_no()[idx]                                       # noqa: F821
    v = min(decl_year(y), data.surplus_last_year()[s])               # noqa: F821
    return float(data.decl_rate_array()[s, v])                       # noqa: F821


def cred_rate(y):
    """i(y): the rate credited to the *Deckungskapital* at the end of policy year ``y``.

    ``max(gtd_rate, decl_rate(y))`` — a **maximum**, not a sum.  ``gtd_rate`` is the
    contract's *Rechnungszins*, capped at the *Höchstrechnungszins* in force at conclusion
    and fixed for the whole term, so a book carries a stack of guarantee vintages and the
    ``max`` picks a different branch on each.  The reserve charge gamma is netted inside the
    same crediting step, in :func:`av_pp_at` and :func:`av_pu_pp_at`.
    """
    return max(gtd_rate(), decl_rate(y))


def av_pp(y):
    """A^p(y): the *Deckungskapital* **per premium-paying policy** at the start of policy
    year ``y``.

    :func:`av_pp_init` in the first year of the frame, 0 where the policy is issued in it,
    then ``av_pp_at(y - 1, AFT_INT)``.  In a year begun before the valuation date it is the
    balance left after that year's *Beitrag* and charges.  Zero before :func:`y_start` and
    from ``y = ret_y() + 1``, the fund having become an annuity obligation.

    Where every policy of the point is *beitragsfrei* nobody has this account: it goes on
    from what the column holds, 0 for a text or an infinity, and no cash flow reads it.

    Per **policy**, against :func:`av_pu_pp_at`, which is per premium-free policy.  The two
    diverge from the first freeze and must not be averaged into one figure.
    """
    if y < y_start() or y > ret_y() or duration_mth_init() > ret_mth():
        return 0.0
    if y == y_start():
        av = av_pp_init()
        return av if av - av == 0.0 else 0.0
    return av_pp_at(y - 1, AFT_INT)                                  # noqa: F821


def av_pp_at(y, timing):
    """A^p(y, .): the *Deckungskapital* per premium-paying policy inside policy year ``y``.

    ``BEF_PREM``
        :func:`av_pp`, the start of the year before the premium is taken.

    ``AFT_PREM``
        After the year's premium, *Zuzahlung* and all four charges:
        ``av_pp_at(y, BEF_PREM) + prem_to_av_pp(y)``.  The same as ``BEF_PREM`` in a year
        begun before the valuation date, which has had them.

    ``AFT_INT``
        After interest, credited at the **end** of the year net of the reserve charge:
        ``av_pp_at(y, AFT_PREM) x (1 + cred_rate(y) - gamma_av)``.  The whole year's, in the
        year under way too: the account is a *Deckungskapital* struck per
        *Versicherungsjahr*.  A policy that dies during the year has been credited a full
        year's interest, because deaths fall after crediting.

    All three are zero from ``y = ret_y()`` except ``BEF_PREM`` at ``y = ret_y()`` itself,
    which is the fund the annuity is struck on.
    """
    if timing == BEF_PREM:                                           # noqa: F821
        return av_pp(y)
    elif timing == AFT_PREM:                                         # noqa: F821
        if y < y_start() or y >= ret_y():
            return 0.0
        return av_pp(y) + prem_to_av_pp(y)
    elif timing == AFT_INT:                                          # noqa: F821
        if y < y_start() or y >= ret_y():
            return 0.0
        return av_pp_at(y, AFT_PREM) * (1.0 + cred_rate(y) - gamma_av())  # noqa: F821
    else:
        raise ValueError("invalid timing")


def av_pu_pp_at(y, timing):
    """A^f(y, .) / l^f: the *Deckungskapital* per premium-free policy inside policy year
    ``y``, the average of the block.

    Policies that froze at different durations hold different reserves, and only their
    average is meaningful: deaths are a uniform share of the block, so it is exact.

    ``BEF_PREM``
        :func:`av_pu_pp_init` in the first year of the frame, then the block's own balance
        and the reserve each of last year's freezes brought across, ``av_pp_at(y - 1,
        AFT_INT)``, averaged by the policies that carry them.

    ``AFT_PREM``
        Less :func:`unit_cost_pp`.  The block pays the *Stückkosten* and nothing else: no
        premium, so no beta and no *Zillmerung* instalment.  That asymmetry is the whole
        economic content of a *Beitragsfreistellung*.

    ``AFT_INT``
        As for the paying block, ``x (1 + cred_rate(y) - gamma_av)``.

    Zero where the block is empty, and where :func:`av_pp_at` is.
    """
    if timing == BEF_PREM:                                           # noqa: F821
        if y < y_start() or y > ret_y() or duration_mth_init() > ret_mth():
            return 0.0
        if y == y_start():
            return av_pu_pp_init() if pols_paidup_init() > 0.0 else 0.0
        s = pols_paidup_share(y)
        if s <= 0.0:
            return 0.0
        b = pols_paidup_share(y - 1)
        return (b * av_pu_pp_at(y - 1, AFT_INT)                      # noqa: F821
                + (1.0 - b) * bf_rate_y(y - 1) * av_pp_at(y - 1, AFT_INT)) / s  # noqa: F821
    elif timing == AFT_PREM:                                         # noqa: F821
        if y < y_start() or y >= ret_y() or pols_paidup_share(y) <= 0.0:
            return 0.0
        return av_pu_pp_at(y, BEF_PREM) - unit_cost_pp(y)            # noqa: F821
    elif timing == AFT_INT:                                          # noqa: F821
        if y < y_start() or y >= ret_y():
            return 0.0
        return av_pu_pp_at(y, AFT_PREM) * (1.0 + cred_rate(y) - gamma_av())  # noqa: F821
    else:
        raise ValueError("invalid timing")


def av_pu_at(y, timing):
    """A^f(y, .): the premium-free block's *Deckungskapital*, at **fund** level.

    :func:`av_pu_pp_at` on the policies that are premium-free at the start of the year, or
    of month 0 in the year under way.
    """
    return av_pu_pp_at(y, timing) * pols_paidup(t_year(y))


def av_at(y, timing):
    """A(y, .): the whole *Deckungskapital* at fund level inside policy year ``y``.

    ``av_pp_at(y, timing) x pols_paying(t_year(y)) + av_pu_at(y, timing)``, with the
    **opening** counts as the weights at every timing, because deaths fall after interest.

    This is the only one of the account cells that rolls forward on mortality alone, and
    :func:`check_av_roll_fwd` holds **whether or not** the survivor rider is on, because the
    reserve of a policy terminated by death leaves the fund either way: as a claim where an
    eligible survivor exists, as a mortality profit where none does.  It is the arithmetic
    content of *nicht vererblich*.
    """
    return av_pp_at(y, timing) * pols_paying(t_year(y)) + av_pu_at(y, timing)


def av(y):
    """A(y): the *Deckungskapital* at the start of policy year ``y``, fund level.

    ``av_at(y, BEF_PREM)``.  A **state variable, reported and not summed**: a balance, not a
    cash flow.  Zero for every ``y > ret_y()``; at ``y = ret_y()`` itself it is the
    **pre-conversion fund**, which is the number the annuity is struck on, and
    :func:`fund_at_conv` grosses it up by the *Schlussüberschussanteil*.
    """
    return av_at(y, BEF_PREM)                                        # noqa: F821


# ==========================================================================
# Rentenbeginn: the conversion, and the annuity it strikes


def rentenfaktor_curr():
    """The insurer's *aktueller Rentenfaktor* at the conversion age.

    From *rentenfaktor_table.csv* at the point's scenario and ``ret_age``: euro of monthly
    annuity per 10 000 € of capital, 31,50 € at age 67 in the ``base`` scenario, and about
    12 % less in the ``low`` one.  Entirely **[std]**: no *Rentenfaktor* level, range or
    time series exists anywhere in the delib corpus.  It converts the entire accumulated
    fund into the entire payout-phase liability, and it is the insurer's at *Rentenbeginn*,
    so a policy in force reads today's table.  Zero where the conversion is behind the
    valuation date.
    """
    if duration_mth_init() > ret_mth():
        return 0.0
    return float(data.rentenfaktor_curr()[idx])                      # noqa: F821


def rf_option_factor():
    """The multiplicative reduction in the *Rentenfaktor* bought by the two options.

    From *option_table.csv* on new business: 1,000 for no *Rentengarantiezeit*, 0,995 for
    ten years and 0,974 for twenty; 1,000 for no survivor's annuity and 0,930 for one at
    60 % of the main annuity, multiplied.  All **[std]**.  A policy in force keeps the one
    it was written with, :func:`rf_option_factor_init`: the options are part of the
    guaranteed *Rentenfaktor*.

    A German tariff pays for both covers **out of the annuity** rather than by scaling the
    death benefit, which is why they appear here and not in :func:`claims`.
    """
    if duration_mth_init() > 0:
        return rf_option_factor_init()
    return float(data.rf_option_factor()[idx])                       # noqa: F821


def rentenfaktor_applied():
    """R: the *Rentenfaktor* actually applied at *Rentenbeginn*.

    ``max(rentenfaktor_gtd, rentenfaktor_curr()) x rf_option_factor()``.  The ``max`` is the
    contract's own rule and it is a genuine discontinuity: the projection is sensitive to
    whichever factor is higher and completely insensitive to the other.  The anchor cell
    converts at the current 31,50 € against a guaranteed 28,00 €; model point 13 converts at
    its guaranteed 34,00 € against a ``low``-scenario current 27,72 €.
    """
    return max(rentenfaktor_gtd(), rentenfaktor_curr()) * rf_option_factor()


def fund_at_conv_pp():
    """The fund converted at *Rentenbeginn* per policy that reaches it, both cohorts.

    ``(1 - s) av_pp_at(T, BEF_PREM) + s av_pu_pp_at(T, BEF_PREM)`` at the premium-free share
    ``s`` of the last year before it, grossed up by the *Schlussüberschussanteil*: the
    cohort average, which no number of policies enters.  Zero where the conversion is behind
    the valuation date.

    The loop runs the account forward from the first year of the frame, so that a call from
    the last month of the contract finds every earlier balance and does not recurse through
    them.
    """
    if duration_mth_init() > ret_mth():
        return 0.0
    fund = 0.0
    for y in range(y_start(), ret_y() + 1):
        s = pols_paidup_share(y)
        fund = ((1.0 - s) * av_pp_at(y, BEF_PREM)                    # noqa: F821
                + s * av_pu_pp_at(y, BEF_PREM))                      # noqa: F821
    return fund * (1.0 + terminal_bonus_rate())


def fund_at_conv():
    """F: the fund converted at *Rentenbeginn*, including the *Schlussüberschussanteil*.

    ``av_at(ret_y(), BEF_PREM) x (1 + terminal_bonus_rate)``, at fund level: the balance
    carried out of the last accumulation year, before any annuity is paid.

    The *Schlussüberschussanteil* is allocated at this **single date** and at no other,
    which is a contract fact rather than a standardization: the contract has no earlier exit
    — no surrender, no capital option — so there is no earlier trigger for a terminal bonus
    to attach to.  The 4,0 % level is **[std]** with nothing behind it.

    Zero for a policy in payment at the valuation date, whose conversion is behind it.
    """
    if duration_mth_init() > ret_mth():
        return 0.0
    return av_at(ret_y(), BEF_PREM) * (1.0 + terminal_bonus_rate())  # noqa: F821


def ann_bonus_rate(y):
    """b(y): the *Überschussrente* uplift applied at the end of payout year ``y``.

    1,0 % p.a. compounding in the ``base`` scenario **[std]**, read from *surplus_table.csv*
    at the valuation year the policy year ends in, :func:`decl_year`.  A *teildynamische
    Rente*: a *volldynamische* one would consume the whole first-order margin released in
    the payout phase and a *konstante* one none, and 1,0 % is deliberately in between.

    It is the mechanism that gives the conversion-basis wedge back to the annuitant, so this
    lever and ``mort_be_factor`` between them decide the payout phase's whole economics.
    Zero in a policy year that ended before the valuation date.
    """
    if y < y_start():
        return 0.0
    s = data.surplus_no()[idx]                                       # noqa: F821
    v = min(decl_year(y), data.surplus_last_year()[s])               # noqa: F821
    return float(data.ann_bonus_rate_array()[s, v])                  # noqa: F821


def ann_pp(y):
    """a(y): the **annual** annuity per surviving annuitant in policy year ``y``.

    Zero before *Rentenbeginn*; at ``y = ret_y()`` the conversion::

        ann_pp(T) = fund_at_conv_pp() / rf_unit x rentenfaktor_applied() x ann_freq

    which is the **cohort-average** annual annuity per annuitant — exact at fund level even
    though the paying and premium-free cohorts arrive with different reserves — and
    thereafter ``ann_pp(y) = ann_pp(y - 1) x (1 + ann_bonus_rate(y - 1))``.

    A policy in payment at the valuation date opens on :func:`ann_pp_init`, which holds
    until its next policy anniversary.  Zero before :func:`y_start`, and zero where the
    point stands for no policy.

    This is an **annual** amount and is not what anybody is paid: ``ann_freq = 12`` because
    the *Rentenfaktor* is quoted in euro a **month**, and :func:`ann_mth_pp` is the
    instalment.
    """
    if y < y_start() or y < ret_y() or y >= proj_len_y():
        return 0.0
    if y == y_start() and duration_mth_init() > ret_mth():
        return ann_pp_init()
    if y == ret_y():
        if pols_if(t_year(y)) <= 0.0:
            return 0.0
        return (fund_at_conv_pp() / rf_unit                          # noqa: F821
                * rentenfaktor_applied() * ann_freq)                 # noqa: F821
    return ann_pp(y - 1) * (1.0 + ann_bonus_rate(y - 1))


def ann_mth_pp(t):
    """The monthly *Rente* instalment per surviving annuitant in month t.

    ``ann_pp(duration(t)) / ann_freq``, paid **monthly in advance** from *Rentenbeginn* and
    zero before it.  This is the amount the contract actually promises: a *Rentenfaktor* is
    quoted as euro of monthly annuity per 10 000 € of capital, and a *Leibrente* is paid
    monthly.

    The uplift steps once a year, on the payout anniversary, because the *Überschussrente*
    is declared annually: the twelve instalments of a payout year are equal and the
    thirteenth is ``(1 + ann_bonus_rate)`` times the twelfth.  Zero outside the contract.
    """
    if not is_active(t) or duration_mth(t) < ret_mth():
        return 0.0
    return ann_pp(duration(t)) / ann_freq                            # noqa: F821


# ==========================================================================
# Cash flows


def db_pp(y):
    """The *Deckungskapital* released per dying **premium-paying** policy in policy year
    ``y``.

    ``av_pp_at(y, AFT_INT)``: deaths fall after interest is credited, so the reserve
    released is the end-of-year one.  What is *paid* is this amount only where the survivor
    rider is on **and** an eligible survivor exists; otherwise the whole of it is a
    mortality profit and nothing is paid.  See :func:`claims`.
    """
    return av_pp_at(y, AFT_INT)                                      # noqa: F821


def db_pu_pp(y):
    """The *Deckungskapital* released per dying **premium-free** policy in policy year
    ``y``.

    ``av_pu_pp_at(y, AFT_INT)``, the average over policies that froze at different
    durations.  Zero where the block is empty.
    """
    if pols_paidup(t_year(y)) <= 0.0:
        return 0.0
    return av_pu_pp_at(y, AFT_INT)                                   # noqa: F821


def claims(t, kind):
    """Benefit outgo in month t, by kind.

    ``DEATH``
        The *Deckungskapital* released by the month's deaths in the *Aufschubphase*,
        weighted by ``elig_surv_prob``.  The amount released per policy is the reserve at
        the end of the *Versicherungsjahr*, which is where the account is struck.  What the
        month decides is **when** it is released, not how much.

        **Structurally zero where ``surv_annuity_rate = 0``**, which is the base design: the
        entitlement is *nicht vererblich*, so a death before *Rentenbeginn* pays nothing and
        the reserve is released as a mortality profit.  Zero from *Rentenbeginn* in every
        case.

        Where the rider is on this is **not a lump sum to a beneficiary**.  Everything paid
        to a survivor must be paid as an annuity, so what is booked is the reserve leaving
        this contract as the **single premium of a survivor's annuity** — a new liability,
        an immediate annuity, that this model does not project.

    ``ANNUITY``
        ``ann_mth_pp(t) x pols_if(t)``: one monthly instalment, in advance, to the lives in
        force at the start of the month.

    ``SURVIVOR``
        ``ann_mth_pp(t) x pols_gtd(t)``: the *Rentengarantiezeit* stream, payable only to a
        permitted survivor and **never commutable**.

    ``ALL``
        The three together, ``Basis_DE_S``'s ``claims(t)``.  There is no fourth kind, and
        there can be none: no surrender value, no capital option, no partial capital payment
        and no commutation exist on this product.
    """
    if kind == ALL:                                                  # noqa: F821
        return (claims(t, DEATH) + claims(t, ANNUITY)                # noqa: F821
                + claims(t, SURVIVOR))                               # noqa: F821
    elif kind == DEATH:                                              # noqa: F821
        if (not is_active(t) or duration_mth(t) >= ret_mth()
                or surv_annuity_rate() <= 0.0):
            return 0.0
        return elig_surv_prob * (                                    # noqa: F821
            db_pp(duration(t)) * pols_death_paying(t)
            + db_pu_pp(duration(t)) * pols_death_paidup(t))
    elif kind == ANNUITY:                                            # noqa: F821
        return ann_mth_pp(t) * pols_if(t)
    elif kind == SURVIVOR:                                           # noqa: F821
        return ann_mth_pp(t) * pols_gtd(t)
    else:
        raise ValueError("invalid kind")


def expenses(t):
    """E(t): the insurer's own expense outgo in month t, fund level.

    The acquisition expense of the policies issued in the month, not inflated however late
    that is, as in ``basiclife.BasicTerm_SE``; then a **twelfth** of the annual maintenance
    expense per policy in force in the *Aufschubphase* and a twelfth of the annual annuity
    administration per annuitant **and per *Rentengarantiezeit* continuation** in the
    *Rentenphase*, both inflating at ``expense_infl`` from the valuation date.

    **The commission is not in here.**  It is a separate line of the notes' cash flow
    statement and a separate column of :func:`result_cf`, and :func:`net_cf` subtracts each
    once.  Nor are the *charges*: beta, gamma, the *Stückkosten* and the *Zillmerung*
    amortisation are deductions from the policyholder's account and hence insurer
    **income**.  Zero outside the contract.
    """
    if not is_active(t):
        return 0.0
    if duration_mth(t) < ret_mth():
        running = maint_expense_pp() / 12.0 * inflation_factor(t) * pols_if(t)
    else:
        running = (annuity_admin_pp() / 12.0 * inflation_factor(t)
                   * (pols_if(t) + pols_gtd(t)))
    return acq_expense_pp() * pols_new_biz(t) + running


def commissions(t):
    """C(t): commission outgo in month t, fund level.

    ``comm_init_rate x beitragssumme_pp()`` for each policy issued in the month — the
    *Abschlussprovision*, sized to the *Zillmerung* cap — plus ``comm_renew_rate x
    (premiums(t) + zuzahlungen(t))`` from the second policy month on, the
    *Bestandsprovision*.  Both **[std]**: the corpus's only datum is a 1 575 €
    *Abschlussprovision* on one specimen quotation, and it is [unverified].

    The renewal commission is a percentage of a contribution, so it falls in the month the
    contribution does; the first policy year's carries none, and every later one does, month
    0's of a policy in force included, which ``Basis_DE_S`` leaves out.
    """
    if duration_mth(t) == 0:
        return comm_init_rate() * beitragssumme_pp() * pols_new_biz(t)
    if duration_mth(t) < 0:
        return 0.0
    return comm_renew_rate() * (premiums(t) + zuzahlungen(t))


def net_cf(t):
    """The net liability cash flow of month t, **income positive**.

    ``premiums + zuzahlungen - claims_death - claims_annuity - claims_survivor - expenses -
    commissions``.  The library-wide sign; :func:`liability_cf` publishes the same stream
    outgo-positive.

    ``expenses`` here does **not** include the commission — the two are separate lines and
    each is subtracted once — and the *Deckungskapital* is a balance rather than a cash flow
    and enters nothing.  ``prem_total_pp`` enters nothing either: the BUZ premium buys a
    cover this model does not project.
    """
    return (premiums(t) + zuzahlungen(t)
            - claims(t, DEATH) - claims(t, ANNUITY) - claims(t, SURVIVOR)  # noqa: F821
            - expenses(t) - commissions(t))


def liability_cf(t):
    """The same stream as :func:`net_cf`, outgo positive: ``-net_cf(t)`` exactly.

    The orientation the technical notes print and the one a valuation layer consumes: a
    Solvency II best estimate is ``sum v(t) x liability_cf(t)`` over the relevant risk-free
    term structure, plus a risk margin.  This library discounts nothing and computes no
    reserve.
    """
    return -net_cf(t)


# ==========================================================================
# Checks


def check_net_cf_resid(t):
    """The cash flow statement's residual in month t; zero everywhere.

    ``net_cf(t)`` less the statement: the two premium streams in, the benefits of every
    kind, ``claims(t, ALL)``, the expenses and the commissions out.
    """
    return net_cf(t) - (premiums(t) + zuzahlungen(t) - claims(t, ALL)  # noqa: F821
                        - expenses(t) - commissions(t))


def check_net_cf():
    """True when the published cash flow statement reconciles in every projected month.

    Within ``roll_fwd_tol`` of the largest ``|net_cf|`` in the run, so that the tolerance
    means the same thing on a 300 € contribution and on a 30 826 € one.
    """
    n = proj_len()
    scale = 1.0
    for t in range(n):
        scale = max(scale, abs(net_cf(t)))
    for t in range(n):
        if not abs(check_net_cf_resid(t)) <= roll_fwd_tol * scale:   # noqa: F821
            return False
    return True


def check_pols_roll_fwd_resid(t):
    """The policy-ledger residual in month t; zero everywhere.

    A **non-negative** residual, because it closes four identities at once and a signed sum
    could let them cancel: the two ledgers exhaust the count in force; the count decrements
    on **mortality alone**; and each ledger rolls forward on its own, the paying one losing
    the month's *Beitragsfreistellungen* and the premium-free one gaining them::

        |pols_paying(t) + pols_paidup(t) - pols_if(t)|
        |pols_if_at(t + 1, BEF_NB) - pols_if_at(t, AFT_FREEZE)|
        |pols_paying(t + 1) - pols_new_biz(t + 1)
            - (pols_paying(t) x (1 - mort_rate_mth(t)) - pols_freeze(t))|
        |pols_paidup(t + 1) - (pols_paidup(t) x (1 - mort_rate_mth(t)) + pols_freeze(t))|

    ``bf_rate`` does not appear in the second: a *Beitragsfreistellung* is a transfer
    between the ledgers and not an exit.
    """
    survival = 1.0 - mort_rate_mth(t)
    return (abs(pols_paying(t) + pols_paidup(t) - pols_if(t))
            + abs(pols_if_at(t + 1, BEF_NB) - pols_if_at(t, AFT_FREEZE))  # noqa: F821
            + abs(pols_paying(t + 1) - pols_new_biz(t + 1)
                  - (pols_paying(t) * survival - pols_freeze(t)))
            + abs(pols_paidup(t + 1) - (pols_paidup(t) * survival + pols_freeze(t))))


def check_pols_roll_fwd():
    """True when the policy-ledger identities close in every projected month.

    And the deaths over the whole frame account for :func:`policy_count`: every policy in
    force at the valuation date, or issued after it, leaves by death and by nothing else.
    """
    n = proj_len()
    tol = roll_fwd_tol * max(policy_count(), 1.0)                    # noqa: F821
    deaths = 0.0
    for t in range(n):
        if not abs(check_pols_roll_fwd_resid(t)) <= tol:
            return False
        deaths += pols_death(t)
    return abs(deaths - policy_count()) <= tol


def check_av_roll_fwd_resid(y):
    """The *Deckungskapital* residual in policy year ``y``; zero everywhere.

    The account is an annual construction — one premium, one set of charges and one interest
    credit per *Versicherungsjahr* — so its roll-forward is stated per year and this
    residual takes ``y``, not ``t``.  Before *Rentenbeginn*::

        av_at(y + 1, BEF_PREM) - av_at(y, AFT_INT) x (1 - mort_rate)^(m / 12)

    the fund-level roll-forward on **mortality alone**, over the ``m`` months of the year in
    the frame: twelve, or fewer in the year under way at the valuation date.  It holds
    across a *Beitragsfreistellung*, because a freeze moves reserve between the two blocks
    without removing any, and whether or not the survivor rider is on.

    At ``y = ret_y()`` the residual is ``av_at(y, AFT_INT)``: the conversion empties the
    account, so nothing is credited into it in the conversion year.  After it the residual
    adds ``av(y)`` as well, so a *Deckungskapital* surviving into the *Rentenphase* fails
    here.
    """
    if y < ret_y():
        months = float(t_year(y + 1) - t_year(y))
        survival = (1.0 - mort_rate(t_year(y))) ** (months / 12.0)
        return av_at(y + 1, BEF_PREM) - av_at(y, AFT_INT) * survival  # noqa: F821
    if y == ret_y():
        return av_at(y, AFT_INT)                                     # noqa: F821
    return av_at(y, AFT_INT) + av(y)                                 # noqa: F821


def check_av_roll_fwd():
    """True when the *Deckungskapital* rolls forward and is emptied at *Rentenbeginn*, in
    every policy year of the frame."""
    proj_len()
    for y in range(y_start(), proj_len_y()):
        tol = roll_fwd_tol * max(abs(av_at(y, AFT_INT)), abs(av(y)), 1.0)  # noqa: F821
        if not abs(check_av_roll_fwd_resid(y)) <= tol:
            return False
    return True


def check_conversion_resid(y):
    """The conversion residual; zero at every ``y``, and non-trivial only at ``ret_y()``.

    Inverts the conversion identity at ``T = ret_y()``::

        ann_pp(T) x pols_if(t_year(T)) x rf_unit / (rentenfaktor_applied() x ann_freq)
        - fund_at_conv()

    so it catches a fund a policy that is not its share of the block's, and an annuity
    struck by another factor, on another unit or for another number of instalments than
    :func:`rentenfaktor_applied`, ``rf_unit`` and ``ann_freq`` say.  A Reference that is
    itself wrong stands on both sides and passes: :func:`basis_ok` refuses an ``ann_freq``
    other than 12, and an ``rf_unit`` is taken as given.  Zero at every other ``y``: the
    fund converts **exactly once**, and there is no second conversion, no partial
    commutation and no re-quotation.

    Zero for a policy in payment at the valuation date, whose conversion is behind it.
    """
    if (duration_mth_init() > ret_mth() or y != ret_y()
            or rentenfaktor_applied() <= 0.0):
        return 0.0
    return (ann_pp(y) * pols_if(t_year(y)) * rf_unit                 # noqa: F821
            / (rentenfaktor_applied() * ann_freq) - fund_at_conv())  # noqa: F821


def check_conversion():
    """True when the whole fund converts exactly once, at *Rentenbeginn*."""
    proj_len()
    tol = roll_fwd_tol * max(abs(fund_at_conv()), 1.0)               # noqa: F821
    for y in range(y_start(), proj_len_y()):
        if not abs(check_conversion_resid(y)) <= tol:
            return False
    return True


def check_no_capital_resid(t):
    """The *nicht kapitalisierbar* residual in month t; zero everywhere.

    A **non-negative** residual with two limbs:

    * ``|claims(t, DEATH)|`` wherever the survivor rider is off, ``surv_annuity_rate = 0``,
      or *Rentenbeginn* is reached.  A death before *Rentenbeginn* pays **nothing** in the
      base design, and after it the annuity simply stops.
    * ``|claims(t, ALL) - claims(t, DEATH) - claims(t, ANNUITY) - claims(t, SURVIVOR)|``,
      which asserts that there is **no fourth kind of payment**: no surrender value, no
      *Rückkaufswert*, no *Kapitalwahlrecht*, no *Teilkapitalauszahlung* and no commutation
      of a *Rentengarantiezeit*.  The *Kleinbetragsrenten-Abfindung* is absent too, but by
      standardization rather than by prohibition — Schicht 1 does permit it — so this
      residual records a property of **this implementation** and not of the statute.
    """
    resid = abs(claims(t, ALL) - claims(t, DEATH)                    # noqa: F821
                - claims(t, ANNUITY) - claims(t, SURVIVOR))          # noqa: F821
    if surv_annuity_rate() <= 0.0 or duration_mth(t) >= ret_mth():
        resid += abs(claims(t, DEATH))                               # noqa: F821
    return resid


def check_no_capital():
    """True when no payment other than a permitted annuity or survivor benefit is made."""
    n = proj_len()
    scale = 1.0
    for t in range(n):
        scale = max(scale, abs(claims(t, ALL)))                      # noqa: F821
    for t in range(n):
        if not abs(check_no_capital_resid(t)) <= roll_fwd_tol * scale:  # noqa: F821
            return False
    return True


def check_annuity_roll_fwd_resid(y):
    """The annuity and *Rentengarantiezeit* residual in policy year ``y``; zero everywhere.

    A **non-negative** residual with four limbs, stated per year because the annuity is
    struck once and uplifted once a year while its instalments are monthly:

    * inside the payout phase, ``|ann_pp(y) - ann_pp(y - 1) x (1 + ann_bonus_rate(y - 1))|``
      — the *Überschussrente* compounds and nothing else touches the annuity once it is
      struck;
    * before it, ``|ann_pp(y)|`` and the year's ``|pols_gtd(t)|`` — nothing is in payment
      before *Rentenbeginn*;
    * ``|ann_freq x ann_mth_pp(t) - ann_pp(y)|`` over the year's months in the frame — the
      instalments of a payout year are equal and are exactly the annual amount;
    * past ``gtd_end_mth()``, ``|pols_gtd(t)|`` — the *Rentengarantiezeit* runs from
      *Rentenbeginn*, not from each death.
    """
    start = max(y_start(), ret_y())
    resid = 0.0
    if y < start:
        resid += abs(ann_pp(y))
    elif y > start:
        resid += abs(ann_pp(y) - ann_pp(y - 1) * (1.0 + ann_bonus_rate(y - 1)))
    for t in range(t_year(y), t_year(y + 1)):
        if y < start or duration_mth(t) > gtd_end_mth():
            resid += abs(pols_gtd(t))
        if y >= start:
            resid += abs(ann_freq * ann_mth_pp(t) - ann_pp(y))       # noqa: F821
    return resid


def check_annuity_roll_fwd():
    """True when the annuity compounds and the guarantee window closes on time, in every
    policy year of the frame."""
    proj_len()
    tol = roll_fwd_tol * max(abs(ann_pp(max(y_start(), ret_y()))), 1.0)  # noqa: F821
    for y in range(y_start(), proj_len_y()):
        if not abs(check_annuity_roll_fwd_resid(y)) <= tol:
            return False
    return True


# ==========================================================================
# Result frames


def result_cf():
    """Result table of cash flows, one row per month ``t = 0 .. proj_len() - 1``.

    Row 0 is the valuation month for every model point, so the frames of a block line up and
    sum row by row.  A point issued after the valuation date has zeros until its issue
    month.  The columns are ``Basis_DE_S``'s: ``pols_if`` is the start-of-month count and
    the weight on every cash flow of its row; ``pols_paying`` the premium-paying subset and
    the weight on the two premium columns, which are non-zero only in the first month of a
    policy year; and ``liability_cf`` is ``net_cf`` outgo-positive.

    The *Deckungskapital* is **not** a column here: it is a balance on the annual clock and
    lives in :func:`result_pols`.  ``claims_death`` is structurally zero wherever
    ``surv_annuity_rate = 0`` and ``claims_survivor`` wherever ``guarantee_period_y = 0``;
    both are published rather than dropped, because a column of zeros states the product
    fact.  There is **no ``claims_lapse`` column and no surrender column of any name**: the
    entitlement is *nicht kapitalisierbar*.
    """
    ts = list(range(proj_len()))
    return pd.DataFrame(                                             # noqa: F821
        {
            "pols_if": [pols_if(t) for t in ts],
            "pols_paying": [pols_paying(t) for t in ts],
            "premiums": [premiums(t) for t in ts],
            "zuzahlungen": [zuzahlungen(t) for t in ts],
            "claims_death": [claims(t, DEATH) for t in ts],          # noqa: F821
            "claims_annuity": [claims(t, ANNUITY) for t in ts],      # noqa: F821
            "claims_survivor": [claims(t, SURVIVOR) for t in ts],    # noqa: F821
            "expenses": [expenses(t) for t in ts],
            "commissions": [commissions(t) for t in ts],
            "net_cf": [net_cf(t) for t in ts],
            "liability_cf": [liability_cf(t) for t in ts],
        },
        index=pd.Index(ts, name="t"),                                # noqa: F821
    )


def result_cf_annual():
    """:func:`result_cf` summed into policy years, indexed by ``y``, the years completed.

    The nine cash flow columns are the totals of the year's months in the frame, and the two
    counts are taken in its first month in the frame.  The months before issue belong to no
    policy year and are left out.  On a point issued at ``t = 0`` every year is whole and
    the table is ``Basis_DE_S``'s; a point in force may open part-way through a policy year,
    and its first row then holds the rest of that year only.
    """
    df = result_cf()
    df = df.loc[[t for t in df.index if is_active(t)]]
    years = pd.Index([duration(t) for t in df.index], name="y")      # noqa: F821
    counts = ["pols_if", "pols_paying"]
    return pd.concat([df[counts].groupby(years).first(),             # noqa: F821
                      df.drop(columns=counts).groupby(years).sum()], axis=1)


def result_pols():
    """The annual state, one row per policy year of the frame, indexed by ``y``.

    The companion to :func:`result_cf`, with ``Basis_DE_S``'s columns: the two policy
    ledgers at the start of the year and the transfers between them, the rates the year is
    run on, the per-policy premium and *Zuzahlung*, the *Deckungskapital* of a paying policy
    and of the fund, and the annual annuity with the monthly instalment it is paid in.

    Every rate here is the **annual** one but ``mort_rate_mth``, the twelfth the recursion
    applies, printed beside ``mort_rate`` because confusing them is the easiest way to break
    a monthly model of an annual product.  ``pols_death`` and ``pols_freeze`` are the year's
    **totals**.  In the year under way at the valuation date the counts are those of month
    0, the deaths those still to come, and the premium and the charges 0, being behind it.
    """
    proj_len()
    ys = list(range(y_start(), proj_len_y()))
    ts = [t_year(y) for y in ys]
    return pd.DataFrame(                                             # noqa: F821
        {
            "policy_year": [y + 1 for y in ys],
            "age": [age_y(y) for y in ys],
            "pols_if": [pols_if(t) for t in ts],
            "pols_paidup": [pols_paidup(t) for t in ts],
            "pols_death": [sum(pols_death(t) for t in range(t_year(y), t_year(y + 1)))
                           for y in ys],
            "pols_freeze": [sum(pols_freeze(t) for t in range(t_year(y), t_year(y + 1)))
                            for y in ys],
            "pols_gtd": [pols_gtd(t) for t in ts],
            "mort_rate": [mort_rate(t) for t in ts],
            "mort_rate_mth": [mort_rate_mth(t) for t in ts],
            "bf_rate": [bf_rate(t) for t in ts],
            "cred_rate": [cred_rate(y) for y in ys],
            "prem_pp": [prem_pp(y) for y in ys],
            "zuz_pp": [zuz_pp(y) for y in ys],
            "prem_to_av_pp": [prem_to_av_pp(y) for y in ys],
            "av_pp": [av_pp(y) for y in ys],
            "av": [av(y) for y in ys],
            "ann_pp": [ann_pp(y) for y in ys],
            "ann_mth_pp": [ann_mth_pp(t) for t in ts],
        },
        index=pd.Index(ys, name="y"),                                # noqa: F821
    )


# ---------------------------------------------------------------------------
# References

data = ("Interface", ("..", "Data"), "auto")

idx = 0

BEF_NB = 0

BEF_DECR = 1

AFT_DEATH = 2

AFT_FREEZE = 3

DEATH = 0

ANNUITY = 1

SURVIVOR = 2

ALL = 3

BEF_PREM = 0

AFT_PREM = 1

AFT_INT = 2

entry_age_min = 18

omega_age_max = 121

mort_be_factor = 0.85

elig_surv_prob = 0.55

mort_base_year = 2005.0

zill_spread_y = 5.0

rf_unit = 10000.0

ann_freq = 12.0

roll_fwd_tol = 1e-09

pd = ("Module", "pandas")
