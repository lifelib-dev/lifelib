# modelx: pseudo-python
# This file is part of a modelx model.
# It can be imported as a Python module, but functions defined herein
# are model formulas and may not be executable as standard Python.

"""The by-policy projection of the :mod:`~.Index_DE_SEC` model; holds all formulas.

The Space is parameterized by ``idx``, the position of a model point in the table and in
every :mod:`~.Index_DE_SEC.Data` vector, as ``basiclife.BasicTerm_SC`` is: ``Projection[7]``
is an ItemSpace projecting the table's eighth row, model point 8, eight years in force at
the valuation date, and :func:`point_id` is its label::

    >>> Projection[7].result_cf()          # one row per month from the valuation date
    >>> Projection[7].result_index()       # the annual state behind it, by policy year
    >>> Projection[7].point_id()           # 8, the row's point_id

This is :mod:`~.Index_DE_S` taught to run in force at a valuation date, as lifelib's
``basiclife.BasicTerm_SE`` extends ``basiclife.BasicTerm_S``, and then made to compile, as
``basiclife.BasicTerm_SC`` is made from ``basiclife.BasicTerm_S``. A formula of
:mod:`~.Index_DE_S` is rewritten where it depends on where the projection starts, where it
must answer for a month outside the *Aufschubphase*, or where C cannot run what it holds;
every other is :mod:`~.Index_DE_S`'s own. ``products/indexpolice/model-sec.md`` lists the
rewritten cells with the reason for each, and :mod:`~.Index_DE_S`'s docstrings argue the
product: the capital in the *Sicherungsvermögen*, the one budget that is spent on options or
credited as interest, the month capped above and not floored below, the credit that is
locked in, and what the model leaves out.

.. rubric:: Input data

Inputs are **external files**: plain CSVs living in the model folder's parent directory,
``products/indexpolice/``, read at run time rather than stored inside the model. The model
folder therefore holds nothing but formulas — no ``_data/``, no IOSpec, no embedded values —
so a diff of the model shows logic changes only, and an input can be edited or swapped
without rewriting the model. The consequence worth knowing: **the model is not portable on
its own.** Copying the ``Index_DE_SEC`` folder without its parent's CSVs produces a model
that reads and then fails on first evaluation.

No cell here but :func:`model_point`, a reporting cell, reads a DataFrame, and the label
accessors read through it. Every other reads :mod:`~.Index_DE_SEC.Data`'s vectors and
arrays, one element at a time: a model point's attribute at its position,
``data.entry_age()[idx]``, a table at the integers that key it. ``Data``'s docstring lists
the files, the vectors and what is checked.

.. rubric:: Naming

Cells names follow lifelib's ``basiclife.BasicTerm_S``, ``savings.CashValue_SE`` and
:mod:`~.Index_DE_S`. What running in force adds is named as ``basiclife.BasicTerm_SE`` names
it: ``policy_count``, ``pols_new_biz``, ``pols_if_at`` with its ``BEF_NB`` timing, and
``is_active``; :func:`duration_mth_init`, :func:`t_entry` and :func:`end_mth` are this
library's. An amount carried into the valuation date ends ``_init``. A cell of a policy
year takes ``k``, as in :mod:`~.Index_DE_S`.

.. rubric:: Two clocks

``t`` counts months from the **valuation date**, 0-based: ``t = 0`` is the valuation month
for every model point, however old the policy, period ``t`` runs from time ``t`` to time
``t + 1``, and the frame is ``t = 0 .. proj_len() - 1``. Row ``t`` is the same month for
every point, so the frames of a block line up and sum row by row.

``duration_mth(t)`` counts **policy months** from issue: ``duration_mth_init() + t``, where
:func:`duration_mth_init`, read from the model point, is the policy months begun before the
valuation date, so that month 0 is the first to begin on it or after it. It is 120 for a
policy whose tenth anniversary is the valuation date or falls two weeks after it, 121 for
one whose tenth anniversary was two weeks before it, 0 for one issued on it or less than a
month after it, and ``-k`` for one issued ``k`` months later. The clock is
:mod:`~.Index_DE_S`'s ``t``, and the contract runs on it: the premium and its paying term,
the *Indexjahr*, the lapse table and the zero of the final policy year, the *Wahlrecht*, the
attained age.

**Almost nothing on this product is monthly, and the argument of a cell says so.** What the
contract does once a year takes the 0-based policy year ``k``, counted from issue as in
:mod:`~.Index_DE_S`: the premium and its charges, the account and its § 169 Abs. 3 shadow,
the whole *Indexjahr*, the ledger, the guaranteed capital and the three benefits. What
happens in a month takes ``t``: the count, the decrements, the claims, the expenses and
every column of :func:`result_cf`. :func:`duration` is the policy year of month ``t``;
:func:`k_start` is the policy year the projection opens in, :func:`t_year` the first month
of a policy year in the projection, and :func:`is_opening_year_y` says whether a policy year
had begun before the valuation date.

Four inputs read the valuation clock instead. The index is a market path: month ``t`` of the
projection is month ``t`` of the path, for every policy, whatever month of its *Indexjahr*
it is in (:func:`index_return_mth`). The Cap, the Quote and the *Überschussanteilsatz* are
declared for a date: an *Indexjahr* takes those of the year after the valuation date it
begins in (:func:`val_year`). And expense inflation compounds from the valuation date
(:func:`inflation_factor`), so that the maintenance expense is in valuation-date euros for
every point alike. :mod:`~.Index_DE_S` reads all four from issue. On a point issued at
``t = 0`` the two clocks are one, and there every cell the two models share agrees.

.. rubric:: Counts

``pols_if(t)`` is the count that weights row ``t``: ``pols_if_at(t, BEF_DECR)``, the count
carried in from ``t - 1`` (``BEF_NB``) plus the month's new business, :func:`pols_new_biz`,
before the month's decrements. A point in force at the valuation date opens with
:func:`pols_if_init`, its ``policy_count``; one issued at or after it opens with none, and
takes its ``policy_count`` as new business in its issue month. Nothing is counted outside
the *Aufschubphase* (:func:`is_active`): before issue every count, and so every cash flow,
is zero. What a policy year moves at fund level is struck on :func:`pols_if_y`, the policies
in force as it begins, or at the valuation date where it had begun before.

.. rubric:: What a policy in force brings with it

Thirteen numbers a policy in force carries into the valuation date are read from its model
point, because today's basis would give them wrong. Four are balances: the account
(:func:`av_pp_init`), its § 169 Abs. 3 shadow (:func:`av_min_pp_init`), the
*Höchststandsicherung* ledger (:func:`guar_locked_init`) and the premiums paid
(:func:`prem_paid_init`), on which the guarantee at *Rentenbeginn* stands. They are those
month 0 opens on: where that is an anniversary, the interest and the credits of the year
that closes there are in them, made or not on the valuation date, because no month of the
projection makes them. Two were struck at issue: the *Ratenzahlungszuschlag* its premium was
guaranteed with (:func:`freq_load_init`), whatever today's table charges, and its
acquisition charge (:func:`acq_charge_pp_init`), whatever its premium has become since. The
*Beitragssumme* needs none: it is the premiums paid and those still to fall due
(:func:`prem_sum`).

The other seven are of the *Indexjahr* a policy is part-way through
(:func:`is_opening_year_y`). Its premium, the charges on it and the charge on the account
fell due when it began, and are behind the valuation date: the opening accounts hold them,
and in that year these cells are zero. Its interest and its credits fall at its end, and are
made for the whole of it: the interest on the opening account; the credits on the base, the
election, the declared surplus and the Cap or the Quote it began with, and on all twelve
months of the index, those behind month 0 from :func:`index_sum_init` or
:func:`index_return_year_init` and the rest from the path. **What is elected or declared
today reaches a policy at its next anniversary.**

Nor does the rest of today's basis reach every policy alike. The index, the two decrement
tables, the *Stornoabzug* and the maintenance expense count from the valuation date on, in
the policy year under way too. The charges on the premium and the account, and the number of
premiums the acquisition charge is spread over, reach a policy at its next anniversary; they
are the tariff's, and the model holds one, so a new value moves every point.
*freq_load_table.csv*, ``acq_cost_rate``, ``zill_cap_rate``, ``acq_expense_rate`` and the
bounds of what is issued, all but ``proj_len_y_max``, are new business's alone.

.. rubric:: Codes

What :mod:`~.Index_DE_S` spells as text, a timing or a kind, is here an int Reference named
as the text it replaces, so that every cell takes and returns C numbers. A call site reads
as it did, less the quotes: ``claims(t, DEATH)``.

==========  =====  =================================================================
Reference   Value  Meaning
==========  =====  =================================================================
BEF_NB      0      :func:`pols_if_at`: the count carried in from month t - 1
BEF_DECR    1      :func:`pols_if_at`: that count plus month t's new business
AFT_DEATH   2      :func:`pols_if_at`: after the month's deaths, before its lapses
AFT_LAPSE   3      :func:`pols_if_at`: after both, before any maturity
DEATH       0      :func:`claims`: the *Todesfallleistung*
LAPSE       1      :func:`claims`: the *Rückkaufswert*
MATURITY    2      :func:`claims`: the capital falling due at *Rentenbeginn*
ALL         3      :func:`claims`: the three together, ``Index_DE_S``'s ``claims(t)``
BEF_PREM    0      :func:`av_pp_at`: the policy year's opening balance
AFT_PREM    1      :func:`av_pp_at`: after its premium, net of the charges on it
AFT_CHARGE  2      :func:`av_pp_at`: after the charge on the account
AFT_GUAR    3      :func:`av_pp_at`: after the guaranteed interest
AFT_CREDIT  4      :func:`av_pp_at`: after the year's two credits
==========  =====  =================================================================

.. rubric:: Reporting cells

:func:`model_point`, the label accessors, which return the model point's text as the table
spells it, and the reports :func:`result_cf`, :func:`result_cf_annual` and
:func:`result_index` return Python values, for a reader and for the comparison with
:mod:`~.Index_DE_S`. No cell but these calls them, so they stay Python when the model
compiles, and every other cell returns a C ``bint``, ``long long`` or ``double``.

.. rubric:: Symbols

=========================  ==============================  ===========================
Notes symbol               Cells                           Meaning
=========================  ==============================  ===========================
(none)                     point_id()                      The model point's label
(none)                     policy_count()                  Policies the point stands for
(none)                     duration_mth_init()             Policy months begun before
                                                           the valuation date
t                          duration_mth(t)                 The notes' month index
n = ann_start - entry      proj_len_y()                    Policy years to Rentenbeginn
12 n                       end_mth()                       Policy month of Rentenbeginn
(frame)                    proj_len()                      Months from the valuation
                                                           date to Rentenbeginn
(none)                     t_entry()                       First month on the books
(none)                     is_active(t)                    Whether t is inside the
                                                           Aufschubphase
(none)                     basis_ok()                      Whether the References can
                                                           be run on
k0                         k_start()                       Policy year the projection
                                                           opens in
(none)                     years_begun()                   Policy years begun before
                                                           the valuation date
(none)                     is_opening_year_y(k)            Whether k was under way at
                                                           the valuation date
12 k                       t_year(k)                       First month of k in the
                                                           projection
(none)                     val_year(k)                     Year from the valuation date
                                                           that k begins in
k(t)                       duration(t)                     0-based policy year of t
t + 1 (contractual)        policy_year(t)                  1-based policy year label
(none)                     is_anniv(t)                     Last month of a policy year
m(t)                       index_month(t)                  Month of the Indexjahr, 1-12
x(k), x(t)                 age_y(k), age(t)                Attained age
l(t)                       pols_if(t)                      In force weighting month t
(none)                     pols_if_at(t, timing)           The count at four instants
(l(t0))                    pols_if_init()                  In force at the valuation
                                                           date
(none)                     pols_new_biz(t)                 Policies issued in month t
l(12 k)                    pols_if_y(k)                    In force as k begins, or at
                                                           the valuation date
(year end)                 pols_surv_year_end(k)           Survivors the year's credits
                                                           are given to
(year)                     pols_death_year(k),             Deaths and surrenders of k
                           pols_lapse_year(k)
q_d(t), q^m_d(t)           mort_rate(t), mort_rate_mth(t)  Death rate, annual and
                                                           monthly
w_l(t), w^m_l(t)           lapse_rate(t),                  Surrender rate, annual and
                           lapse_rate_mth(t)               monthly
(table)                    lapse_rate_base(t)              Table surrender rate
phi                        freq_load(), freq_load_init()   Ratenzahlungszuschlag, and
                                                           as fixed at issue
P_b(k)                     prem_base_pp(k)                 Annual-mode premium due
P(k)                       prem_gross_pp(k)                Premium actually collected
(none)                     prem_due(t)                     Whether P falls due in t
BS                         prem_sum()                      Beitragssumme
(none)                     acq_charge_pp(),                Acquisition charge, the
                           acq_charge_pp_init()            whole, and as fixed at issue
alpha(k)                   prem_charge_acq_pp(k)           Acquisition charge, tariff
alpha_5(k)                 prem_charge_acq_min_pp(k)       The same over five years
beta P(k)                  prem_charge_adm_pp(k)           Charge on the premium
P+(k)                      prem_to_av_pp(k)                Premium to the account
Pi(k)                      prem_paid_pp(k),                Annual-mode premiums paid,
                           prem_paid_init()                and before t = 0
A(k)                       av_pp(k), av_pp_init()          Deckungskapital, and as the
                                                           projection opens
(within year)              av_pp_at(k, timing)             The same at five instants
F(k)                       av_charge_pp(k)                 Charge on the account
i_g, I(k)                  guar_rate(), guar_int_pp(k)     Rechnungszins, and interest
(shadow)                   av_min_pp(k), av_min_pp_init()  The Para 169 Abs. 3 account
(shadow)                   av_min_pp_at(k, timing)         The same at five instants
G(k)                       index_base_pp(k),               Capital the Indexjahr
                           index_base_pp_init()            participates on
b(k)                       surplus_rate(k),                Declared
                           surplus_rate_init()             Ueberschussanteilsatz
w(k)                       elect_index(k),                 Fraction elected to the index
                           elect_index_init()
B(k)                       opt_budget_pp(k)                Option budget, spent
U(k)                       surplus_credit_pp(k)            Safe-arm credit
r(t)                       index_return_mth(t)             Month t's index return
r(k,m)                     index_return(k, m)              The same, by Indexjahr
C(k)                       index_cap(k), index_cap_init()  Monthly Cap
q(k)                       index_quote(k),                 Partizipationsquote
                           index_quote_init()
min(r, C)                  index_return_capped_mth(t),     Capped above, not floored
                           index_return_capped(k, m)       below
S(k)                       index_sum(k), index_sum_init()  Sum of the capped months, and
                                                           of those before t = 0
Y(k)                       index_return_year(k),           Compounded raw return, and
                           index_return_year_init()        over the months before t = 0
rho(k)                     index_credit_rate(k)            The Indexrendite
X(k)                       index_credit_pp(k)              The Indexgutschrift
(diagnostic)               index_budget_ratio()            Credits over budget
K(k)                       credit_cum_pp(k),               Hoechststandsicherung
                           guar_locked_init()              ledger, and as t = 0 opens
guar_level Pi(k)           guar_floor_pp(k)                The Beitragsgarantie
Gamma(k)                   guar_cap_pp(k)                  Guaranteed capital
D(k)                       db_pp(k)                        Death benefit
V(k)                       cv_pp(k)                        Surrender value
(169 Abs. 3)               min_surr_pp(k)                  Minimum surrender value
(Stornoabzug)              surr_charge_pp(k)               Surrender charge
M(n-1)                     mat_pp(k)                       Benefit at Rentenbeginn
claims_death, ...          claims(t, kind)                 Benefit outgo by kind
(released)                 av_released(k)                  Account the exits carry out
(1 + pi)^(t // 12)         inflation_factor(t)             Expense inflation, on the
                                                           valuation clock
(none)                     exp_acq_pp(t), exp_maint_pp(t)  Acquisition and maintenance
                                                           expense per policy
E(t)                       expenses(t)                     Insurer expense outgo
net_cf(t)                  net_cf(t)                       Net cash flow, income positive
liability_cf(t)            liability_cf(t)                 The same, outgo positive
=========================  ==============================  ===========================

.. rubric:: Sign convention

:func:`net_cf` is **income positive** — premiums in, benefits and expenses out — the
library-wide sign, and :func:`liability_cf` publishes the same stream outgo-positive. A
**charge** is a deduction from the policyholder's account and an **expense** the insurer's
own outgo: only the second is in it.
"""

from modelx.serialize.jsonvalues import *

_formula = lambda idx: None

_bases = []

_allow_none = None

_spaces = []

# ---------------------------------------------------------------------------
# Cells

# ==========================================================================
# The model point, and what it brings


def model_point():
    """The selected model point: the table row at ``idx``, as a Series.

    A reporting cell: the label cells below read it, and every other reads ``Data``'s
    vectors.
    """
    return data.model_point_table().iloc[idx]                        # noqa: F821


def point_id():
    """The label of the selected model point, ``point_id``, which its refusals quote."""
    return int(data.point_id()[idx])                                 # noqa: F821


def policy_id():
    """The policy identifier, as the table spells it: a reporting cell."""
    return model_point()["policy_id"]


def sex():
    """``M`` or ``F``, as the table spells it.

    A reporting cell: :func:`mort_rate` reads ``Data.sex_code``.  **Never a rating factor**:
    it selects a decrement, and no premium, charge or benefit depends on it.
    """
    return model_point()["sex"]


def entry_age():
    """*Eintrittsalter*: age last birthday at issue, the origin of :func:`age`."""
    return int(data.entry_age()[idx])                                # noqa: F821


def ann_start_age():
    """The attained age at *Rentenbeginn*, the end of the *Aufschubphase*."""
    return int(data.ann_start_age()[idx])                            # noqa: F821


def prem_form():
    """``level`` (*laufender Beitrag*) or ``single`` (*Einmalbeitrag*), as the table spells
    it.

    A reporting cell: ``Data.prem_term_y`` checks it, the paying term of an *Einmalbeitrag*
    being one year.
    """
    return model_point()["prem_form"]


def prem_freq():
    """The *Zahlweise*, as the table spells it.

    A reporting cell: it selects the *Ratenzahlungszuschlag*, which :func:`freq_load` reads
    from ``Data``, and does nothing else.
    """
    return model_point()["prem_freq"]


def prem_term_y():
    """*Beitragszahlungsdauer* in policy years; 1 on a single premium."""
    return int(data.prem_term_y()[idx])                              # noqa: F821


def guar_level():
    """*Garantieniveau*: the *Beitragsgarantie* as a fraction of the premiums paid."""
    return float(data.guar_level()[idx])                             # noqa: F821


def guar_rate():
    """``i_g``: the contract's *Rechnungszins*, a **cohort** fact and not today's rate.

    1.00 % on the shipped new business, 0.90 % and 0.25 % on the two older cohorts in force.
    At 0.25 % it equals the charge on the account, which then falls in a year that credits
    nothing.
    """
    return float(data.guar_rate()[idx])                              # noqa: F821


def payoff_form():
    """``cap`` (the monthly Cap) or ``quote`` (the *Partizipationsquote*), as the table
    spells it.

    A reporting cell: :func:`index_credit_rate` reads ``Data.is_quote``.
    """
    return model_point()["payoff_form"]


def index_id():
    """The key into *index_return_table.csv* and *index_param_table.csv*, as the table
    spells it: a reporting cell."""
    return model_point()["index_id"]


def elect_id():
    """The key into *election_table.csv*, this policy's *Wahlrecht* path, as the table
    spells it: a reporting cell."""
    return model_point()["elect_id"]


def death_min_rate():
    """The *Mindesttodesfallschutz*: the floor on the death benefit, a fraction of ``BS``.

    0.50 on the shipped points that carry it.  A floor on the benefit, and never a sum at
    risk added to it.
    """
    return float(data.death_min_rate()[idx])                         # noqa: F821


def ann_option():
    """``annuity`` or ``cash``, how the terminal capital is **reported**, as the table
    spells it.

    A reporting cell: :func:`ann_monthly_pp` reads ``Data.is_annuity``.
    """
    return model_point()["ann_option"]


def surr_charge_on():
    """1 if the contractual *Stornoabzug* applies to this policy, 0 if not."""
    return int(data.surr_charge_on()[idx])                           # noqa: F821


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


def av_pp_init():
    """The *Deckungskapital* per policy as month 0 opens; 0 on a policy not in force.

    On an anniversary the balance before that year's premium, with the interest and the
    credits of the year that closes in it.  Inside a policy year the balance after its
    premium, the charges on it and the charge on the account, and before its interest.
    """
    return float(data.av_pp_init()[idx])                             # noqa: F821


def av_min_pp_init():
    """The § 169 Abs. 3 shadow of that balance, at the same instant; 0 where not in force.

    The *Deckungskapital* had the acquisition cost been spread evenly over five years.
    ``Index_DE_S`` has no column for it and opens the shadow at the account.
    """
    return float(data.av_min_pp_init()[idx])                         # noqa: F821


def guar_locked_init():
    """The *Höchststandsicherung* ledger as month 0 opens; 0 where not in force.

    Every credit made until then, of either arm.  The account says what the policy is worth,
    the ledger how much of it can never be lost.
    """
    return float(data.guar_locked_init()[idx])                       # noqa: F821


def prem_paid_init():
    """The annual-mode premiums of the policy years begun before the valuation date, each of
    them whole; 0 where not in force.

    The base of the guarantee so far.  That of the year under way is whole too, though some
    of its instalments may still have to be paid: they are in no month of the projection.
    """
    return float(data.prem_paid_init()[idx])                         # noqa: F821


def freq_load_init():
    """The *Ratenzahlungszuschlag* multiplier a policy in force was written with; 0 on any
    other."""
    return float(data.freq_load_init()[idx])                         # noqa: F821


def acq_charge_pp_init():
    """The acquisition charge a policy in force was written with, the whole of it; 0 on any
    other."""
    return float(data.acq_charge_pp_init()[idx])                     # noqa: F821


def index_base_pp_init():
    """The base of the *Indexjahr* under way, the balance it opened with; 0 where none is.

    History that no other column holds: :func:`av_pp_init` has that year's premium in it.
    """
    return float(data.index_base_pp_init()[idx])                     # noqa: F821


def elect_index_init():
    """The share of its surplus the policyholder left to the index for the *Indexjahr* under
    way; 0 where none is."""
    return float(data.elect_index_init()[idx])                       # noqa: F821


def surplus_rate_init():
    """The *Überschussanteilsatz* declared for the *Indexjahr* under way; 0 where none
    is."""
    return float(data.surplus_rate_init()[idx])                      # noqa: F821


def index_cap_init():
    """The monthly Cap of the *Indexjahr* under way; 0 where none is."""
    return float(data.index_cap_init()[idx])                         # noqa: F821


def index_quote_init():
    """The *Partizipationsquote* of the *Indexjahr* under way; 0 where none is."""
    return float(data.index_quote_init()[idx])                       # noqa: F821


def index_sum_init():
    """The sum of its months behind month 0, each capped above and not floored below; 0
    where no *Indexjahr* is under way.

    ``duration_mth_init() % 12`` months.  One under way on the valuation date is among them,
    with its return so far or the return expected of it: month 0 is the next.
    """
    return float(data.index_sum_init()[idx])                         # noqa: F821


def index_return_year_init():
    """The index's growth over the same months, compounded and uncapped; 0 where no
    *Indexjahr* is under way."""
    return float(data.index_return_year_init()[idx])                 # noqa: F821


# ==========================================================================
# The two clocks


def basis_ok():
    """True once every float Reference holds a number the formulas can run on.

    One that does not is refused by name, on every point alike, before anything is
    projected: :func:`proj_len` reads this first, and every report and check reads
    :func:`proj_len` first.  A NaN would otherwise read as a floor that never binds, and a
    ``zill_years`` that is not a whole number would take more than the charge it spreads.
    """
    if not (acq_cost_rate >= 0.0 and acq_cost_rate <= 1.0):          # noqa: F821
        raise ValueError(f"acq_cost_rate must be a number from 0 to 1, not "
                         f"{float(acq_cost_rate)}")                  # noqa: F821
    if not (acq_expense_rate >= 0.0 and acq_expense_rate <= 1.0):    # noqa: F821
        raise ValueError(f"acq_expense_rate must be a number from 0 to 1, not "
                         f"{float(acq_expense_rate)}")               # noqa: F821
    if not (zill_years >= 1.0 and zill_years - zill_years == 0.0):   # noqa: F821
        raise ValueError(f"zill_years must be a number, 1 or more, not "
                         f"{float(zill_years)}")                     # noqa: F821
    if zill_years % 1.0 != 0.0:                                      # noqa: F821
        raise ValueError(f"zill_years must be a whole number of years, not "
                         f"{float(zill_years)}")                     # noqa: F821
    if not (zill_cap_rate >= 0.0 and zill_cap_rate <= 1.0):          # noqa: F821
        raise ValueError(f"zill_cap_rate must be a number from 0 to 1, not "
                         f"{float(zill_cap_rate)}")                  # noqa: F821
    if not (exp_prem_rate >= 0.0 and exp_prem_rate <= 1.0):          # noqa: F821
        raise ValueError(f"exp_prem_rate must be a number from 0 to 1, not "
                         f"{float(exp_prem_rate)}")                  # noqa: F821
    if not (exp_av_rate >= 0.0 and exp_av_rate <= 1.0):              # noqa: F821
        raise ValueError(f"exp_av_rate must be a number from 0 to 1, not "
                         f"{float(exp_av_rate)}")                    # noqa: F821
    if not (exp_fixed_pp >= 0.0 and exp_fixed_pp - exp_fixed_pp == 0.0):  # noqa: F821
        raise ValueError(f"exp_fixed_pp must be a number, 0 or more, not "
                         f"{float(exp_fixed_pp)}")                   # noqa: F821
    if not (exp_infl >= -1.0 and exp_infl <= 1.0):                   # noqa: F821
        raise ValueError(f"exp_infl must be a number from -1 to 1, not "
                         f"{float(exp_infl)}")                       # noqa: F821
    if not (storno_rate >= 0.0 and storno_rate <= 1.0):              # noqa: F821
        raise ValueError(f"storno_rate must be a number from 0 to 1, not "
                         f"{float(storno_rate)}")                    # noqa: F821
    if not (rentenfaktor_guar >= 0.0                                 # noqa: F821
            and rentenfaktor_guar - rentenfaktor_guar == 0.0):       # noqa: F821
        raise ValueError(f"rentenfaktor_guar must be a number, 0 or more, not "
                         f"{float(rentenfaktor_guar)}")              # noqa: F821
    if not (rentenfaktor_curr >= 0.0                                 # noqa: F821
            and rentenfaktor_curr - rentenfaktor_curr == 0.0):       # noqa: F821
        raise ValueError(f"rentenfaktor_curr must be a number, 0 or more, not "
                         f"{float(rentenfaktor_curr)}")              # noqa: F821
    if not (roll_fwd_tol >= 0.0 and roll_fwd_tol <= 1.0):            # noqa: F821
        raise ValueError(f"roll_fwd_tol must be a number from 0 to 1, not "
                         f"{float(roll_fwd_tol)}")                   # noqa: F821
    return True


def proj_len_y():
    """``n``: the policy years from issue to *Rentenbeginn*, ``ann_start_age() -
    entry_age()``.

    Policy year ``n - 1`` is the last and ends at *Rentenbeginn*, at time ``n``, when the
    capital falls due.  There is no policy year ``n``, while ``av_pp(n)`` and
    ``guar_cap_pp(n)`` are defined: the per-policy amounts the maturity benefit is struck
    on.
    """
    return ann_start_age() - entry_age()


def end_mth():
    """The policy month of *Rentenbeginn*, ``12 * proj_len_y()``.

    ``Index_DE_S``'s frame length, counted from issue; :func:`proj_len` counts from the
    valuation date instead.  The last month of the *Aufschubphase* is ``end_mth() - 1``.
    """
    return 12 * proj_len_y()


def proj_len():
    """The number of months from the valuation date to *Rentenbeginn*.

    ``end_mth() - duration_mth_init()``: 324 for the anchor cell issued at ``t = 0``, 228
    for model point 8, eight years into twenty-seven, and 327 for the anchor cell issued
    three months after the valuation date.  The frame is ``t = 0, 1, ..., proj_len() - 1``;
    ``proj_len()`` is its exclusive end and the row count of :func:`result_cf`.

    It refuses, raising ``ValueError``, a Reference the formulas cannot run on
    (:func:`basis_ok`) and, naming the point:

    * one whose *Rentenbeginn* falls in month 0 or fell before it.  A policy less than a
      month before its *Rentenbeginn* is given one month fewer, its last (``Data``);
    * one issued from the valuation date on that the contract does not issue: an
      *Eintrittsalter* outside ``entry_age_min``, 25, and ``entry_age_max``, 55; a
      *Rentenbeginn* outside ``ann_start_age_min``, 62, and ``ann_start_age_max``, 70; an
      *Aufschubdauer* below ``proj_len_y_min``, 12 (``product-spec.md``).  A policy in force
      was issued on the terms of its own day, and a contract of before 2012 may begin its
      *Rente* at 60;
    * one with an *Aufschubdauer* above ``proj_len_y_max``, 40, in force or not;
    * one in force whose :func:`acq_charge_pp_init` is nothing while a premium that bears
      part of the charge is still to fall due, on a tariff that has such a charge.

    ``proj_len_y_max`` and ``Data.future_horizon_mth`` are what the compiled model's caches
    are sized from (``spec_sec.py``).  Raising either needs the spec's sizes raised and the
    model rebuilt.
    """
    basis_ok()
    n = end_mth() - duration_mth_init()
    if n <= 0:
        raise ValueError(f"point_id {point_id()}: duration_mth {duration_mth_init()} is at "
                         f"or past Rentenbeginn, policy month {end_mth()}")
    if duration_mth_init() <= 0:
        if entry_age() < entry_age_min:                              # noqa: F821
            raise ValueError(f"point_id {point_id()}: entry_age {entry_age()} is below "
                             f"entry_age_min, {entry_age_min}")      # noqa: F821
        if entry_age() > entry_age_max:                              # noqa: F821
            raise ValueError(f"point_id {point_id()}: entry_age {entry_age()} is above "
                             f"entry_age_max, {entry_age_max}")      # noqa: F821
        if ann_start_age() < ann_start_age_min:                      # noqa: F821
            raise ValueError(f"point_id {point_id()}: ann_start_age {ann_start_age()} is "
                             f"below ann_start_age_min, {ann_start_age_min}")  # noqa: F821
        if ann_start_age() > ann_start_age_max:                      # noqa: F821
            raise ValueError(f"point_id {point_id()}: ann_start_age {ann_start_age()} is "
                             f"above ann_start_age_max, {ann_start_age_max}")  # noqa: F821
        if proj_len_y() < proj_len_y_min:                            # noqa: F821
            raise ValueError(f"point_id {point_id()}: an Aufschubdauer of {proj_len_y()} "
                             f"years is below proj_len_y_min, "
                             f"{proj_len_y_min}")                    # noqa: F821
    elif not acq_charge_pp_init() > 0.0:
        bearing = min(max(zill_years, 5.0), float(prem_term_y()))    # noqa: F821
        if (float(years_begun()) < bearing
                and min(acq_cost_rate, zill_cap_rate) > 0.0):        # noqa: F821
            raise ValueError(f"point_id {point_id()}: acq_charge_pp_init must be above 0 "
                             f"while a premium that bears the charge is still to fall due")
    if proj_len_y() > proj_len_y_max:                                # noqa: F821
        raise ValueError(f"point_id {point_id()}: an Aufschubdauer of {proj_len_y()} years "
                         f"is above proj_len_y_max, {proj_len_y_max}")  # noqa: F821
    return n


def duration_mth_init():
    """The policy months begun before the valuation date, the ``duration_mth`` column.

    96 for a policy whose eighth anniversary is the valuation date or falls two weeks after
    it, and whose ninth premium is month 0's; 97 for one whose eighth anniversary was two
    weeks before it, which has paid that premium; 0 for one issued on it; and -3 for one to
    be issued three months after it, which ``Data`` admits up to ``future_horizon_mth``
    months ahead.
    """
    return int(data.duration_mth()[idx])                             # noqa: F821


def duration_mth(t):
    """Policy months from issue to the start of month t, the **policy** clock.

    ``duration_mth_init() + t``.  Negative before issue.  The contract reads this clock,
    through :func:`duration`, :func:`index_month` and :func:`age`.
    """
    return duration_mth_init() + t


def t_entry():
    """The first month the policy is on the books: ``max(0, -duration_mth_init())``.

    0 for a point in force at the valuation date or issued at it, ``k`` for one issued ``k``
    months later: the base of the count's recursion.
    """
    return max(0, -duration_mth_init())


def is_active(t):
    """Whether month t is inside the *Aufschubphase*, on the books: ``t >= t_entry()`` and
    ``duration_mth(t) < end_mth()``.

    False before issue, from *Rentenbeginn* on, and before the valuation date, which is no
    part of the projection.  Outside it every count is zero, and so every cash flow, and no
    table is read at a policy year or an age the policy does not have.
    """
    return t >= t_entry() and duration_mth(t) < end_mth()


def k_start():
    """``k0``: the policy year the projection opens in, ``max(duration_mth_init(), 0) //
    12``.

    0 for a policy not in force.  For one in force it is the year under way, or the one that
    begins with month 0 where that opens on an anniversary.  Every annual construction is
    defined from here: what came before it is in the opening state.
    """
    return max(duration_mth_init(), 0) // 12


def years_begun():
    """The policy years begun before the valuation date, whose premiums are behind it.

    ``duration_mth_init()`` in years, a part of one counted whole: 8 at 96 months, 9 at 97,
    and 0 on a policy not in force.  Policy year ``years_begun()`` is the first to begin in
    the projection.
    """
    return (max(duration_mth_init(), 0) + 11) // 12


def is_opening_year_y(k):
    """Whether policy year k had begun before the valuation date and ends after it.

    ``12 k < duration_mth_init() < 12 (k + 1)``.  Its opening events, the premium, the
    charges and the terms of the *Indexjahr*, are history, which the opening state holds;
    its interest and its credits are still to come.  Never on a policy whose anniversary
    falls in month 0, nor on one issued at the valuation date or after it.
    """
    return 12 * k < duration_mth_init() < 12 * (k + 1)


def t_year(k):
    """The first month of policy year k in the projection: ``max(12 k -
    duration_mth_init(), 0)``.

    The month it begins in, and 0 for the one under way at the valuation date.  Its last
    month is ``t_year(k + 1) - 1``.
    """
    return max(12 * k - duration_mth_init(), 0)


def val_year(k):
    """The year from the valuation date policy year k begins in, 0-based:
    ``(12 k - duration_mth_init()) // 12``.

    What the insurer declares for a date is read at it: two *Indexjahre* that begin in the
    same twelve months run on one declaration, whatever the ages of the policies.
    """
    return (12 * k - duration_mth_init()) // 12


def duration(t):
    """``k(t)``: the **0-based policy year** month t falls in, ``duration_mth(t) // 12``.

    The bridge between a month and what the contract does by the year.  Negative before
    issue.
    """
    return duration_mth(t) // 12


def is_anniv(t):
    """Whether month t is the **last** month of its policy year, ``duration_mth(t) % 12 ==
    11``.

    The month the *Indexjahr* closes in, whose end strikes the credits and locks them in.
    """
    return duration_mth(t) % 12 == 11


def policy_year(t):
    """The **contractual, 1-based** policy year of month t: ``duration(t) + 1``."""
    return duration(t) + 1


def index_month(t):
    """``m(t)``: which month of its *Indexjahr* month t is, **1-based**.

    ``duration_mth(t) % 12 + 1``: the *Indexjahr* is aligned with the policy year **[std]**,
    so month 1 opens on the anniversary and month 12 closes on the next one.
    """
    return duration_mth(t) % 12 + 1


def age_y(k):
    """``x(k)``: the attained age in policy year k, ``entry_age() + k``."""
    return entry_age() + k


def age(t):
    """``x(t)``: the attained age in month t, ``entry_age() + duration(t)``.

    Age last birthday, stepping on the policy anniversary and not monthly.
    """
    return entry_age() + duration(t)


# ==========================================================================
# The premium and its charges


def prem_sum():
    """``BS``: the *Beitragssumme*, on the **annual-mode** premium.

    The premiums payable over the whole contract, ``prem_gross_pp x prem_term_y``; a single
    premium is its own sum.  A policy in force may have had its premium changed since issue,
    or a *Zuzahlung* taken in, so there it is what has been paid, :func:`prem_paid_init`,
    and the premiums still to fall due.

    The *Ratenzahlungszuschlag* does **not** enter it: a surcharge for paying in instalments
    is not more insurance bought, so it may not inflate the acquisition charge or the floor
    on the death benefit.
    """
    ahead = prem_term_y() - years_begun()
    if ahead <= 0:
        return prem_paid_init()
    return prem_paid_init() + float(data.prem_gross_pp()[idx]) * ahead  # noqa: F821


def freq_load():
    """``phi``: the *Ratenzahlungszuschlag* multiplier of this policy's *Zahlweise*
    **[std]**.

    Part of the premium the policy was written at: one in force keeps its own,
    :func:`freq_load_init`, and *freq_load_table.csv* prices new business.  It multiplies
    the premium **collected** and nothing else; see :func:`prem_sum`.
    """
    if duration_mth_init() > 0:
        return freq_load_init()
    return float(data.freq_load()[idx])                              # noqa: F821


def prem_base_pp(k):
    """``P_b(k)``: the annual-mode premium due in policy year k, per policy.

    ``prem_gross_pp`` in each of the first :func:`prem_term_y` policy years, which may be
    fewer than the projection's; a single premium is a paying term of one.  Zero in the
    policy year under way at the valuation date, whose premium is behind it.
    """
    if k < k_start() or is_opening_year_y(k) or k >= prem_term_y():
        return 0.0
    return float(data.prem_gross_pp()[idx])                          # noqa: F821


def prem_gross_pp(k):
    """``P(k)``: the premium actually collected in policy year k, ``P_b(k) x phi``.

    Annual in advance, at the start of the policy year.  It is what reaches
    :func:`premiums` and what the charges are taken out of.
    """
    return prem_base_pp(k) * freq_load()


def acq_charge_pp():
    """The acquisition charge of the contract, the whole of it, per policy.

    ``min(acq_cost_rate, zill_cap_rate) x BS``, 2.5 % of the *Beitragssumme* at the DeckRV
    *Höchstzillmersatz* of 25 per mille.  It is struck once, at issue, on the premium and
    the tariff of that day: one in force keeps its own, :func:`acq_charge_pp_init`, however
    its premium or the tariff has changed since.

    A **charge**, a deduction from the policyholder's account.  The insurer's own
    acquisition **expense** is :func:`exp_acq_pp`, which falls in one lump at issue.
    """
    if duration_mth_init() > 0:
        return acq_charge_pp_init()
    return min(acq_cost_rate, zill_cap_rate) * prem_sum()            # noqa: F821


def prem_charge_acq_pp(k):
    """``alpha(k)``: the acquisition charge deducted from the premium of policy year k.

    :func:`acq_charge_pp` spread evenly over the first ``zill_years`` premiums, or all of
    them where there are fewer.  Zero in the policy year under way at the valuation date,
    whose premium has borne it.
    """
    if k < k_start() or is_opening_year_y(k):
        return 0.0
    spread = min(zill_years, float(prem_term_y()))                   # noqa: F821
    if k >= spread:
        return 0.0
    return acq_charge_pp() / spread


def prem_charge_acq_min_pp(k):
    """``alpha_5(k)``: the same charge on the **five-year** spread of § 169 Abs. 3 VVG.

    For the *Mindestrückkaufswert* the acquisition cost is spread over at least the first
    five years, whatever the tariff does: the 5 is statutory, where ``zill_years`` is a
    tariff parameter.  At ``zill_years = 5`` the two coincide and the floor never binds;
    at 1 it does.  A single premium is taken once, and bears the whole charge on either.
    """
    if k < k_start() or is_opening_year_y(k):
        return 0.0
    spread = min(5.0, float(prem_term_y()))
    if k >= spread:
        return 0.0
    return acq_charge_pp() / spread


def prem_charge_adm_pp(k):
    """``beta P(k)``: the administration charge on the premium collected, 3 % of it
    **[std]**."""
    return exp_prem_rate * prem_gross_pp(k)                          # noqa: F821


def prem_to_av_pp(k):
    """``P+(k)``: the part of the premium credited to the account, ``P(k) - alpha(k) -
    beta P(k)``."""
    return prem_gross_pp(k) - prem_charge_acq_pp(k) - prem_charge_adm_pp(k)


def prem_to_av(k):
    """The premium credited to the account at fund level: ``P+(k) x pols_if_y(k)``.

    On the policies in force as the policy year begins, because the lives that decrement
    during the year have paid its premium in advance.
    """
    return prem_to_av_pp(k) * pols_if_y(k)


def prem_paid_pp(k):
    """``Pi(k)``: cumulative annual-mode premiums paid to time k, the start of policy year
    k.

    :func:`prem_paid_init` at :func:`k_start`, and each year's ``P_b`` after it.  In the
    policy year under way at the valuation date it holds that year's premium already.
    ``Pi(n)`` is the whole *Beitragssumme* of a policy that pays throughout.
    """
    if k <= k_start():
        return prem_paid_init()
    return prem_paid_pp(k - 1) + prem_base_pp(k - 1)


def prem_due(t):
    """Whether a policy year's premium falls due at the **beginning** of month t.

    ``duration_mth(t) % 12 == 0`` inside the *Aufschubphase*: the first month of each policy
    year and no other.  The *Versicherungsperiode* of this tariff is the year (§ 12 Abs. 1
    VVG), and the *Indexjahr* is struck on the balance at the anniversary; a sub-annual
    *Zahlweise* costs the *Ratenzahlungszuschlag* and does nothing else.
    """
    return is_active(t) and duration_mth(t) % 12 == 0


def premiums(t):
    """Premium income in month t, an inflow: ``P(k) x l(t)`` where :func:`prem_due`, or
    zero.

    Not further multiplied by ``1 - q``: decrements fall at the **end** of a month, so a
    life that dies in the first month of a policy year has paid that year's premium.
    """
    return prem_gross_pp(duration(t)) * pols_if(t) if prem_due(t) else 0.0


# ==========================================================================
# The surplus, the election and the option budget


def surplus_rate(k):
    """``b(k)``: the *Überschussanteilsatz* declared for policy year k.

    2.50 % a year of ``G(k)``, level **[std]**.  **This rate is the option budget**: a
    contract in the index arm has the declared amount spent on options instead of credited
    as interest, so it has the risk budget of a classic contract of the same vintage and
    spends it differently.

    Read from *surplus_rate_table.csv* at :func:`val_year`, on the valuation clock; the
    policy year under way at the valuation date keeps what was declared for it,
    :func:`surplus_rate_init`.  A year the table does not give is refused, naming the point.
    """
    if is_opening_year_y(k):
        return surplus_rate_init()
    y = val_year(k)
    if y < 0 or y > data.surplus_last_year():                        # noqa: F821
        raise ValueError(f"point_id {point_id()}: surplus_rate_table.csv has no rate at "
                         f"t = {y}")
    return float(data.surplus_rate_array()[y])                       # noqa: F821


def elect_index(k):
    """``w(k)``: the fraction of policy year k's declared surplus elected to the index arm.

    The *Wahlrecht*, read from this policy's path at the **policy** year, the path being the
    policyholder's own.  It is made before the year begins: one under way at the valuation
    date runs on :func:`elect_index_init`, whatever the path says now.  A fraction in [0,
    1], because some tariffs permit a partial election.  A **behavioural** assumption and
    not a contractual one.  A policy year the path does not give is refused, naming the
    point.
    """
    if is_opening_year_y(k):
        return elect_index_init()
    e = data.elect_no()[idx]                                         # noqa: F821
    if k < 0 or k > data.election_last_year()[e]:                    # noqa: F821
        raise ValueError(f"point_id {point_id()}: election_table.csv has no share of its "
                         f"election at t = {k}")
    return float(data.election_array()[e, k])                        # noqa: F821


def index_base_pp(k):
    """``G(k)``: the capital *Indexjahr* k participates on, its **opening** balance.

    ``av_pp(k)``, struck **before** the year's premium and charges, so a policy credits
    nothing in its first year however well the index does, and a premium participates from
    the year after it.  For the *Indexjahr* under way at the valuation date that balance is
    history, :func:`index_base_pp_init`.  Whether a carrier's base is the whole
    *Deckungskapital* was not established: it is **[std]**, and rescales every credit.
    """
    if is_opening_year_y(k):
        return index_base_pp_init()
    return av_pp(k)


def opt_budget_pp(k):
    """``B(k)``: the option budget of *Indexjahr* k, ``w(k) b(k) G(k)``.

    The money the insurer spends on the options that replicate the promised payoff.  It is
    **spent, not credited**: where the *Indexjahr* ends at or below zero, one year's surplus
    is the whole of the policyholder's loss.
    """
    return elect_index(k) * surplus_rate(k) * index_base_pp(k)


def surplus_credit_pp(k):
    """``U(k)``: the safe-arm credit of policy year k, ``(1 - w(k)) b(k) G(k)``.

    The part of the declared surplus **not** elected to the index arm, credited to the
    account as interest and guaranteed from the moment it is credited.
    """
    return (1.0 - elect_index(k)) * surplus_rate(k) * index_base_pp(k)


def surplus_credit(k):
    """The safe-arm credit at fund level: ``U(k) x pols_surv_year_end(k)``.

    On the **survivors**: like the index credit, it is struck at the end of the *Indexjahr*,
    and the lives that died or surrendered during the year were not there for it.
    """
    return surplus_credit_pp(k) * pols_surv_year_end(k)


# ==========================================================================
# The Indexjahr


def index_return_mth(t):
    """``r(t)``: the index return of month t, as a decimal.

    Month ``t`` of this policy's path in *index_return_table.csv*, counted from the
    **valuation date**: row ``t // 12``, column ``m(t % 12 + 1)``, the same month of the
    market for every policy, whatever month of its *Indexjahr* it is in.  Zero outside the
    *Aufschubphase*.  The one cell that reads the table; a month past the path is refused,
    naming the point.
    """
    if not is_active(t):
        return 0.0
    i = data.index_no()[idx]                                         # noqa: F821
    if t > data.index_last_mth()[i]:                                 # noqa: F821
        raise ValueError(f"point_id {point_id()}: index_return_table.csv has no return of "
                         f"its index at month t = {t}")
    return float(data.index_return_array()[i, t])                    # noqa: F821


def index_return(k, m):
    """``r(k, m)``: the index return of month m of *Indexjahr* k, m from 1 to 12.

    :func:`index_return_mth` by policy year.  A month behind month 0 is refused, naming the
    point: the path begins there, and what the index did before is in the opening state.
    """
    t = 12 * k + m - 1 - duration_mth_init()
    if t < 0:
        raise ValueError(f"point_id {point_id()}: month {m} of Indexjahr {k} is behind "
                         f"month 0")
    return index_return_mth(t)


def index_cap(k):
    """``C(k)``: the monthly Cap of *Indexjahr* k.

    3.00 % on the equity path **[std]** and 6.00 % on the low-volatility house path.  Fixed
    before the *Indexjahr* begins and binding for its whole length: one under way at the
    valuation date runs on :func:`index_cap_init`, and a later one on the Cap declared in
    the year from the valuation date it begins in, :func:`val_year`.  A year the table does
    not give is refused, naming the point.

    The Cap is the solution of a pricing equation and not a free parameter: the level at
    which the twelve-month capped payoff costs the option budget.  See
    :func:`index_budget_ratio`.
    """
    if is_opening_year_y(k):
        return index_cap_init()
    i = data.index_no()[idx]                                         # noqa: F821
    y = val_year(k)
    if y < 0 or y > data.index_param_last_year()[i]:                 # noqa: F821
        raise ValueError(f"point_id {point_id()}: index_param_table.csv has no Cap of its "
                         f"index at t = {y}")
    return float(data.index_cap_array()[i, y])                       # noqa: F821


def index_quote(k):
    """``q(k)``: the *Partizipationsquote* of *Indexjahr* k, which the Quote design pays by.

    60 % on the equity path and 100 % on the house path **[std]**.  Read as the Cap is: the
    *Indexjahr* under way keeps its own, :func:`index_quote_init`.
    """
    if is_opening_year_y(k):
        return index_quote_init()
    i = data.index_no()[idx]                                         # noqa: F821
    y = val_year(k)
    if y < 0 or y > data.index_param_last_year()[i]:                 # noqa: F821
        raise ValueError(f"point_id {point_id()}: index_param_table.csv has no Quote of "
                         f"its index at t = {y}")
    return float(data.index_quote_array()[i, y])                     # noqa: F821


def index_return_capped_mth(t):
    """``min(r(t), C(k))``: month t's return, **capped above and not floored below**.

    The asymmetry is the product, and it must never be softened: a month in which the index
    rises 8 % contributes ``C``, and one in which it falls 8 % contributes the whole -8 %.
    A model that floors the month at zero credits something in every year with an up-month
    in it.  Zero outside the *Aufschubphase*.
    """
    if not is_active(t):
        return 0.0
    r = index_return_mth(t)
    c = index_cap(duration(t))
    return min(r, c)


def index_return_capped(k, m):
    """``min(r(k, m), C(k))``: the same for month m of *Indexjahr* k, m from 1 to 12.

    Refused, as :func:`index_return` is, for a month behind month 0.
    """
    r = index_return(k, m)
    c = index_cap(k)
    return min(r, c)


def index_sum(k):
    """``S(k)``: the **sum** of the twelve capped monthly returns of *Indexjahr* k.

    Summed, not compounded: that is the contract's formula, and the two differ at every
    duration.  In the *Indexjahr* under way at the valuation date the months behind month 0
    are :func:`index_sum_init`, and the rest are the path's.
    """
    total = index_sum_init() if is_opening_year_y(k) else 0.0
    for t in range(t_year(k), t_year(k + 1)):
        total += index_return_capped_mth(t)
    return total


def index_return_year(k):
    """``Y(k)``: the compounded **raw** index return of *Indexjahr* k, ``prod(1 + r) - 1``.

    The uncapped, unfloored movement of the index itself, the months behind month 0
    :func:`index_return_year_init`'s.  It drives the *Partizipationsquote* design and is
    otherwise a diagnostic: a year may end above zero here and credit nothing under the Cap.
    """
    growth = 1.0 + index_return_year_init() if is_opening_year_y(k) else 1.0
    for t in range(t_year(k), t_year(k + 1)):
        growth = growth * (1.0 + index_return_mth(t))
    return growth - 1.0


def index_credit_rate(k):
    """``rho(k)``: the *Indexrendite* of *Indexjahr* k, the rate the credit is struck at.

    ``max(S(k), 0)`` in the Cap design, ``max(q(k) Y(k), 0)`` in the *Partizipationsquote*
    design.  **The floor is on the year, not on the month**, and in the Cap design on the
    sum of capped returns, not on the compounded raw return.  Never negative: the worst
    *Indexjahr* credits zero and leaves the capital untouched.
    """
    if data.is_quote()[idx] == 1:                                    # noqa: F821
        return max(index_quote(k) * index_return_year(k), 0.0)
    return max(index_sum(k), 0.0)


def index_credit_pp(k):
    """``X(k)``: the *Indexgutschrift* per policy, ``rho(k) w(k) G(k)``.

    Credited at the end of the *Indexjahr* and **locked in**: from then on it is guaranteed
    capital, earns the guaranteed rate like the rest of the *Deckungskapital*, and enters
    the base of every later *Indexjahr*.  Zero in the first policy year, whose base is zero.
    """
    if k < k_start() or k >= proj_len_y():
        return 0.0
    return index_credit_rate(k) * elect_index(k) * index_base_pp(k)


def index_credit(k):
    """The *Indexgutschrift* at fund level: ``X(k) x pols_surv_year_end(k)``.

    On the **survivors** of both decrements.  A life that died or surrendered during the
    *Indexjahr* forfeits it **[std]**: the payoff exists only at the year end.  Crediting
    the year to the lives that left is caught by :func:`check_av_roll_fwd`.
    """
    return index_credit_pp(k) * pols_surv_year_end(k)


def index_budget_ratio():
    """Total index credits over total option budget, per policy, over the policy years of
    the projection.

    Whether the Cap and the declared surplus rate are mutually consistent: the Cap is the
    level at which the options cost the budget, so over a long enough path the credits
    should average the budget and the ratio sit near 1.  **Above 1** the model hands the
    policyholder more than the budget could buy, **below 1** it charges for options it does
    not deliver.  On a single path it is sampling noise too: an order of magnitude, not a
    calibration.

    On a policy in force it covers the years from :func:`k_start` on, the *Indexjahr* under
    way whole, its budget and its credit both; and neither where the point leaves
    :func:`surplus_rate_init` unsaid, which no cash flow of a policy wholly in the index arm
    reads.  Returns 0.0 where nothing is elected to the index arm.
    """
    proj_len()
    budget = 0.0
    credits = 0.0
    for k in range(k_start(), proj_len_y()):
        if is_opening_year_y(k) and surplus_rate_init() == 0.0:
            continue
        budget += opt_budget_pp(k)
        credits += index_credit_pp(k)
    if budget <= 0.0:
        return 0.0
    return credits / budget


# ==========================================================================
# The account


def av_pp(k):
    """``A(k)``: the *Deckungskapital* per policy at time k, the **start** of policy year k.

    :func:`av_pp_init` at :func:`k_start`, then ``av_pp_at(k - 1, AFT_CREDIT)``.  In the
    policy year under way at the valuation date it is the balance the projection opens on,
    after that year's premium and charges.  Defined at ``k = proj_len_y()``,
    *Rentenbeginn*, where the maturity benefit is struck on it, and zero elsewhere.

    **Not monotone.**  What ratchets is the ledger of credits, not the balance: with the
    charge on the account at or above the guaranteed rate it falls in a year that credits
    nothing.
    """
    if k < k_start() or k > proj_len_y():
        return 0.0
    if k == k_start():
        return av_pp_init()
    return av_pp_at(k - 1, AFT_CREDIT)                               # noqa: F821


def av_pp_at(k, timing):
    """The *Deckungskapital* per policy at an instant of policy year k.

    ``BEF_PREM``
        ``A(k)``, the opening balance, and the base ``G(k)`` of a year that begins in the
        projection.

    ``AFT_PREM``
        After the premium net of its charges has been credited.

    ``AFT_CHARGE``
        After the charge on the post-premium balance.  In the policy year under way at the
        valuation date this is :func:`av_pp_init`, and so are the two instants before it,
        whose balances are history.

    ``AFT_GUAR``
        After the guaranteed interest.  **The balance a death or a surrender is measured
        on**: before the year's credits, because an exit during the year forfeits the
        running *Indexjahr* **[std]**.

    ``AFT_CREDIT``
        After the *Indexgutschrift* and the safe-arm credit, ``A(k + 1)``, which the
        maturity benefit is struck on.
    """
    if timing == BEF_PREM:                                           # noqa: F821
        return av_pp(k)
    elif timing == AFT_PREM:                                         # noqa: F821
        return av_pp(k) + prem_to_av_pp(k)
    elif timing == AFT_CHARGE:                                       # noqa: F821
        return av_pp_at(k, AFT_PREM) - av_charge_pp(k)               # noqa: F821
    elif timing == AFT_GUAR:                                         # noqa: F821
        return av_pp_at(k, AFT_CHARGE) + guar_int_pp(k)              # noqa: F821
    elif timing == AFT_CREDIT:                                       # noqa: F821
        return (av_pp_at(k, AFT_GUAR)                                # noqa: F821
                + index_credit_pp(k) + surplus_credit_pp(k))
    else:
        raise ValueError("invalid timing")


def av_charge_pp(k):
    """``F(k)``: the charge on the account in policy year k, ``gamma`` on the post-premium
    balance.

    0.25 % a year of ``av_pp_at(k, AFT_PREM)`` **[std]**, *Verwaltungskosten* taken from the
    account rather than from the premium.  Zero in the policy year under way at the
    valuation date, which has borne it.  A **charge**, not an expense: it is not in
    ``net_cf``.
    """
    if is_opening_year_y(k):
        return 0.0
    return exp_av_rate * av_pp_at(k, AFT_PREM)                       # noqa: F821


def av_charge(k):
    """The charge on the account at fund level: ``F(k) x pols_if_y(k)``."""
    return av_charge_pp(k) * pols_if_y(k)


def guar_int_pp(k):
    """``I(k)``: the guaranteed interest of policy year k, ``i_g`` on the post-charge
    balance.

    The year's, whole, also in the policy year under way at the valuation date: the
    *Rechnungszins* of this tariff is credited per *Versicherungsjahr*.  The **only**
    interest the index arm credits: the declared surplus is not added on top of it, it is
    spent.
    """
    return guar_rate() * av_pp_at(k, AFT_CHARGE)                     # noqa: F821


def guar_int(k):
    """The guaranteed interest at fund level: ``I(k) x pols_if_y(k)``.

    On the policies in force as the policy year begins, or as the projection does: the lives
    that decrement during the year are paid ``av_pp_at(k, AFT_GUAR)``, which includes it.
    """
    return guar_int_pp(k) * pols_if_y(k)


def av_at(k, timing):
    """The account at fund level at an instant of policy year k: ``av_pp_at(k, timing) x
    pols_if_y(k)``.

    On one population at every instant, so that the difference between two is a movement of
    the balance alone; the exits' part is :func:`av_released`.
    """
    return av_pp_at(k, timing) * pols_if_y(k)


def av(k):
    """The *Deckungskapital* at fund level at time k: ``A(k) x pols_if_y(k)``.

    Zero at ``k = proj_len_y()``, the surviving cohort having matured.  A **balance**, not a
    cash flow: published in :func:`result_index`, and not summed into ``net_cf``.
    """
    return av_pp(k) * pols_if_y(k)


def av_released(k):
    """The account the exits of policy year k carry **out of the fund**.

    Deaths and surrenders take ``av_pp_at(k, AFT_GUAR)``, the balance before the year's
    credits, whatever month of the year they fall in; maturities take ``av_pp(k + 1)``,
    after them.  This is **not** what the exits are paid: the floor on the death benefit
    pays more, the *Stornoabzug* less, and the guarantee at *Rentenbeginn* more.  Those
    differences are insurer money, and belong in ``net_cf``.
    """
    return (av_pp_at(k, AFT_GUAR)                                    # noqa: F821
            * (pols_death_year(k) + pols_lapse_year(k))
            + av_pp(k + 1) * pols_maturity(t_year(k + 1) - 1))


# ==========================================================================
# The § 169 Abs. 3 shadow account


def av_min_pp(k):
    """The shadow *Deckungskapital* on the statutory five-year acquisition-cost spread.

    The recursion of :func:`av_pp` with :func:`prem_charge_acq_min_pp` in place of the
    tariff's charge; the credits are the same.  It exists to produce :func:`min_surr_pp`,
    the floor under the surrender value, and touches no death or maturity benefit.  A policy
    in force opens it at its own balance, :func:`av_min_pp_init`.
    """
    if k < k_start() or k > proj_len_y():
        return 0.0
    if k == k_start():
        return av_min_pp_init()
    return av_min_pp_at(k - 1, AFT_CREDIT)                           # noqa: F821


def av_min_pp_at(k, timing):
    """The shadow account at an instant of policy year k; the timings are
    :func:`av_pp_at`'s."""
    if timing == BEF_PREM:                                           # noqa: F821
        return av_min_pp(k)
    elif timing == AFT_PREM:                                         # noqa: F821
        return (av_min_pp(k) + prem_gross_pp(k) - prem_charge_acq_min_pp(k)
                - prem_charge_adm_pp(k))
    elif timing == AFT_CHARGE:                                       # noqa: F821
        if is_opening_year_y(k):
            return av_min_pp_at(k, AFT_PREM)                         # noqa: F821
        return av_min_pp_at(k, AFT_PREM) * (1.0 - exp_av_rate)       # noqa: F821
    elif timing == AFT_GUAR:                                         # noqa: F821
        return av_min_pp_at(k, AFT_CHARGE) * (1.0 + guar_rate())     # noqa: F821
    elif timing == AFT_CREDIT:                                       # noqa: F821
        return (av_min_pp_at(k, AFT_GUAR)                            # noqa: F821
                + index_credit_pp(k) + surplus_credit_pp(k))
    else:
        raise ValueError("invalid timing")


# ==========================================================================
# The Hoechststandsicherung ledger and the guarantee


def credit_cum_pp(k):
    """``K(k)``: the *Höchststandsicherung* ledger at time k, every credit ever made.

    :func:`guar_locked_init` at :func:`k_start`, then ``K(k - 1) + X(k - 1) + U(k - 1)``:
    the credits of both arms are guaranteed from the moment they are made.  Monotone, the
    credits being non-negative.
    """
    if k <= k_start():
        return guar_locked_init()
    return credit_cum_pp(k - 1) + index_credit_pp(k - 1) + surplus_credit_pp(k - 1)


def guar_floor_pp(k):
    """The *Beitragsgarantie* accrued to time k: ``guar_level() x prem_paid_pp(k)``.

    A fraction of the premiums **actually paid so far**, complete once the last one is in.
    """
    return guar_level() * prem_paid_pp(k)


def guar_cap_pp(k):
    """``Gamma(k)``: the guaranteed capital, ``guar_floor_pp(k) + credit_cum_pp(k)``.

    **Owed at *Rentenbeginn* and at no earlier date**: a model that lets it into a death or
    surrender benefit overstates the guarantee.  ``av_pp(k) < guar_cap_pp(k)`` before
    *Rentenbeginn* is ordinary.
    """
    return guar_floor_pp(k) + credit_cum_pp(k)


# ==========================================================================
# Decrements


def mort_rate(t):
    """``q_d(t)``: the **annual** death rate at the attained age of month t.

    Read from *mort_table.csv* at the policy's sex and :func:`age`, a **[std]** proxy.  A
    **timing** assumption: the death benefit is the account with a floor, not a sum at risk,
    so the rate decides when capital leaves and hardly at all how much.  Zero outside the
    *Aufschubphase*.  An age the table does not give is refused, naming the point.
    """
    if not is_active(t):
        return 0.0
    x = age(t)
    if x < data.mort_age_first() or x > data.mort_age_last():        # noqa: F821
        raise ValueError(f"point_id {point_id()}: mort_table.csv has no rate at age {x}")
    s = data.sex_code()[idx]                                         # noqa: F821
    return float(data.mort_table_array()[s, x])                      # noqa: F821


def mort_rate_mth(t):
    """``q^m_d(t)``: the **monthly** death rate, ``1 - (1 - q_d(t))^(1/12)``.

    A **geometric** twelfth and never ``q_d(t) / 12``: twelve of it compound back to the
    year's rate exactly.  A rate of 1 falls whole in the last month of the policy year.
    """
    q = mort_rate(t)
    if q >= 1.0:
        return 1.0 if is_anniv(t) else 0.0
    return 1.0 - (1.0 - q) ** (1.0 / 12.0)


def lapse_rate_base(t):
    """The table surrender rate of month t, **before** the override of the final policy
    year.

    Read from *lapse_table.csv* at :func:`duration`: 5 % in the first two policy years, 3 %
    to the eleventh, **6 % in the twelfth**, 2 % from the thirteenth **[std]**.  The step in
    the twelfth is the § 20 Abs. 1 Nr. 6 EStG threshold, the strongest single driver of
    German surrender behaviour.  Zero outside the *Aufschubphase*.  A policy year the table
    does not give is refused, naming the point.
    """
    if not is_active(t):
        return 0.0
    k = duration(t)
    if k > data.lapse_last_year():                                   # noqa: F821
        raise ValueError(f"point_id {point_id()}: lapse_table.csv has no rate at t = {k}")
    return float(data.lapse_rate_array()[k])                         # noqa: F821


def lapse_rate(t):
    """``w_l(t)``: the annual surrender rate applied in month t.

    :func:`lapse_rate_base`, and **0 through the whole final policy year** **[std]**: that
    year ends at *Rentenbeginn*, where the whole surviving cohort is booked as a maturity.
    The two pay different amounts here, the maturity with neither *Stornoabzug* nor a
    forfeited *Indexjahr* and with the guarantee, so the convention moves real money.
    """
    if duration(t) == proj_len_y() - 1:
        return 0.0
    return lapse_rate_base(t)


def lapse_rate_mth(t):
    """``w^m_l(t)``: the **monthly** surrender rate, ``1 - (1 - w_l(t))^(1/12)``.

    A geometric twelfth, as :func:`mort_rate_mth` is, and a rate of 1 falls whole in the
    last month of the policy year.
    """
    w = lapse_rate(t)
    if w >= 1.0:
        return 1.0 if is_anniv(t) else 0.0
    return 1.0 - (1.0 - w) ** (1.0 / 12.0)


def pols_if(t):
    """``l(t)``: the policies in force at the **start** of month t, the weight on every cash
    flow of row t.

    ``pols_if_at(t, BEF_DECR)``: the count carried in from month t - 1 plus month t's new
    business, before month t's decrements.  On a point issued at ``t = 0`` that is exactly
    ``Index_DE_S``'s ``pols_if``.  Zero outside the *Aufschubphase*, from *Rentenbeginn* on
    too, where the survivors have left as :func:`pols_maturity`.
    """
    return pols_if_at(t, BEF_DECR)                                   # noqa: F821


def pols_if_at(t, timing):
    """The number of policies in force in month t, at the instant ``timing`` names.

    ``BEF_NB``
        The count carried in from month t - 1, before month t's new business.  At
        :func:`t_entry`, the first month on the books, it is :func:`pols_if_init`, the count
        in force at the valuation date.  Zero outside the *Aufschubphase*.

    ``BEF_DECR``
        That count plus :func:`pols_new_biz`: what weights month t, :func:`pols_if`.

    ``AFT_DEATH``
        After the month's deaths, before its surrenders, which are taken from the survivors
        of them **[std]**.

    ``AFT_LAPSE``
        After both, before any maturity.  In the last month of a policy year it is
        :func:`pols_surv_year_end`, the population the year's credits are given to.

    ``BEF_NB`` takes month t - 1's decrements off itself, as ``Index_DE_S`` subtracts them,
    deaths and then surrenders, so that the chain of calls from month t back to
    :func:`t_entry` is one cell a month: a compiled model runs that chain on the C stack.
    """
    if timing == BEF_NB:                                             # noqa: F821
        if not is_active(t):
            return 0.0
        if t == t_entry():
            return pols_if_init()
        n = pols_if_at(t - 1, BEF_NB) + pols_new_biz(t - 1)          # noqa: F821
        n = n - n * mort_rate_mth(t - 1)
        return n - n * lapse_rate_mth(t - 1)
    elif timing == BEF_DECR:                                         # noqa: F821
        return pols_if_at(t, BEF_NB) + pols_new_biz(t)               # noqa: F821
    elif timing == AFT_DEATH:                                        # noqa: F821
        return pols_if(t) - pols_death(t)
    elif timing == AFT_LAPSE:                                        # noqa: F821
        return pols_if_at(t, AFT_DEATH) - pols_lapse(t)              # noqa: F821
    else:
        raise ValueError("invalid timing")


def pols_new_biz(t):
    """The number of policies issued in month t: ``policy_count()`` where
    ``duration_mth(t)`` is 0.

    ``t = 0`` for a point issued at the valuation date, ``t = k`` for one issued ``k``
    months later.  A point already in force at the valuation date has none.
    """
    return policy_count() if is_active(t) and duration_mth(t) == 0 else 0.0


def pols_death(t):
    """``l(t) q^m_d(t)``: expected deaths in month t, claimed at the end of it."""
    return pols_if(t) * mort_rate_mth(t)


def pols_lapse(t):
    """Expected surrenders in month t, taken from the survivors of the month's deaths.

    Zero through the final policy year.  A surrender in any month of policy year k is paid
    ``cv_pp(k)`` and forfeits that year's *Indexgutschrift*, which exists only at the end of
    the *Indexjahr*.
    """
    return pols_if_at(t, AFT_DEATH) * lapse_rate_mth(t)              # noqa: F821


def pols_maturity(t):
    """The cohort reaching *Rentenbeginn*: the survivors of both decrements in the last
    month, ``duration_mth(t)`` one below :func:`end_mth`; zero in every other."""
    if duration_mth(t) != end_mth() - 1:
        return 0.0
    return pols_if_at(t, AFT_LAPSE)                                  # noqa: F821


def pols_if_y(k):
    """The policies in force as policy year k begins, ``pols_if(t_year(k))``: the weight of
    what the year moves at fund level.

    In the policy year under way at the valuation date, the policies in force at that date;
    zero at ``k = proj_len_y()``.
    """
    return pols_if(t_year(k))


def pols_death_year(k):
    """Expected deaths over **policy year** k: the sum of its months in the projection.

    The fund-level roll-forward needs the year's exits, the account they carry out being
    defined once a policy year.  :func:`pols_death` is the month's.
    """
    total = 0.0
    for t in range(t_year(k), t_year(k + 1)):
        total += pols_death(t)
    return total


def pols_lapse_year(k):
    """Expected surrenders over **policy year** k: the sum of its months in the
    projection."""
    total = 0.0
    for t in range(t_year(k), t_year(k + 1)):
        total += pols_lapse(t)
    return total


def pols_surv_year_end(k):
    """The population the credits of policy year k are given to: ``pols_if_at`` at
    ``AFT_LAPSE`` in the year's last month.

    Alive and not surrendered when the *Indexjahr* closes, and in the final policy year
    before the maturity, whose benefit includes that year's credits.
    """
    return pols_if_at(t_year(k + 1) - 1, AFT_LAPSE)                  # noqa: F821


# ==========================================================================
# Benefits


def db_pp(k):
    """``D(k)``: the death benefit per policy in policy year k.

    ``max(av_pp_at(k, AFT_GUAR), death_min_rate() x BS)``: the account **before** the year's
    credits, floored at the *Mindesttodesfallschutz*.  It is not a sum at risk, the
    *Todesfallleistung* of the *Aufschubphase* being a return of the capital, and it carries
    **no pro-rata index credit** **[std]**: a death in month 7 forfeits the *Indexjahr*.
    """
    return max(av_pp_at(k, AFT_GUAR), death_min_rate() * prem_sum())  # noqa: F821


def min_surr_pp(k):
    """The § 169 Abs. 3 VVG *Mindestrückkaufswert* per policy in policy year k.

    ``av_min_pp_at(k, AFT_GUAR)``: the account with the acquisition cost spread evenly over
    the first five years, so that a front-loaded charge cannot extinguish an early surrender
    value.  A floor under the tariff's value; at ``zill_years = 5`` the two coincide on a
    policy written at that spread.
    """
    return av_min_pp_at(k, AFT_GUAR)                                 # noqa: F821


def surr_charge_pp(k):
    """The *Stornoabzug* deducted from the surrender value in policy year k.

    2 % of the floored base **[std]**, where the model point carries ``surr_charge_on = 1``.
    It is effective only if the contract agrees and quantifies it.
    """
    return (storno_rate * surr_charge_on()                           # noqa: F821
            * max(av_pp_at(k, AFT_GUAR), min_surr_pp(k)))            # noqa: F821


def cv_pp(k):
    """``V(k)``: the surrender value per policy in policy year k.

    ``max(av_pp_at(k, AFT_GUAR), min_surr_pp(k)) - surr_charge_pp(k)``, a **general-account
    reserve** and not a unit value.  Credits locked in are inside it, being guaranteed
    capital by then; the running *Indexjahr* is not, its payoff being struck at its end.
    """
    return max(av_pp_at(k, AFT_GUAR), min_surr_pp(k)) - surr_charge_pp(k)  # noqa: F821


def mat_pp(k):
    """``M(n - 1)``: the benefit per policy at *Rentenbeginn*, in the last policy year; zero
    in every other.

    ``max(av_pp(n), guar_cap_pp(n))``: the account **with** the last *Indexjahr*'s credits,
    floored at the *Beitragsgarantie* plus the whole ledger.  The one date the guarantee is
    owed, and the only benefit that sees it; paid in the last **month**.
    """
    n = proj_len_y()
    if k != n - 1:
        return 0.0
    return max(av_pp(n), guar_cap_pp(n))


def claims(t, kind):
    """Benefit outgo in month t, by kind.

    The **counts are monthly and the amounts are annual**: a claim is recognised in the
    month it happens, and is paid the policy year's own amount.

    ``DEATH``
        ``D(k) x pols_death(t)``, the account before the year's credits with its floor.

    ``LAPSE``
        ``V(k) x pols_lapse(t)``, the floored reserve less the *Stornoabzug*.  Zero through
        the final policy year.

    ``MATURITY``
        ``M(n - 1) x pols_maturity(t)``, the capital falling due at *Rentenbeginn*, in the
        last month alone.

    ``ALL``
        the three together, ``Index_DE_S``'s ``claims(t)``.

    All fall at the **end** of the month, and are zero outside the *Aufschubphase*, where no
    policy year is asked for an amount.
    """
    if kind == ALL:                                                  # noqa: F821
        return claims(t, DEATH) + claims(t, LAPSE) + claims(t, MATURITY)  # noqa: F821
    elif kind == DEATH:                                              # noqa: F821
        return db_pp(duration(t)) * pols_death(t) if is_active(t) else 0.0
    elif kind == LAPSE:                                              # noqa: F821
        return cv_pp(duration(t)) * pols_lapse(t) if is_active(t) else 0.0
    elif kind == MATURITY:                                           # noqa: F821
        return mat_pp(duration(t)) * pols_maturity(t) if is_active(t) else 0.0
    else:
        raise ValueError("invalid kind")


def rentenfaktor():
    """The *Rentenfaktor* applied at *Rentenbeginn*: the **greater** of the guaranteed and
    the current one.

    A guarantee with upside, the chassis rule of the German deferred annuity.  The two are
    set equal in the base run **[std]**.
    """
    return max(rentenfaktor_guar, rentenfaktor_curr)                 # noqa: F821


def ann_monthly_pp():
    """The monthly *Leibrente* the terminal capital buys, per policy; **reported, not
    paid**.

    ``M(n - 1) / 10,000 x rentenfaktor()``, and 0.00 where the *Kapitalwahlrecht* is
    exercised.  The *Rentenphase* is a separate contract state and a separate model.
    **Neither this number nor the factor behind it is authoritative**: the real basis, DAV
    2004 R, is generational, and the factor here is **[std]**.
    """
    proj_len()
    if data.is_annuity()[idx] == 0:                                  # noqa: F821
        return 0.0
    return mat_pp(proj_len_y() - 1) / 10000.0 * rentenfaktor()


# ==========================================================================
# Expenses and the cash flow statement


def exp_acq_pp(t):
    """The insurer's acquisition expense per policy: 2.5 % of ``BS`` in the month of issue
    **[std]**, and zero in every other.

    Never on a policy in force at the valuation date, which has borne it.  This is the
    *Zillmer* strain: the insurer pays it at once and recovers it through
    :func:`prem_charge_acq_pp` over five years.
    """
    if not (is_active(t) and duration_mth(t) == 0):
        return 0.0
    return acq_expense_rate * prem_sum()                             # noqa: F821


def inflation_factor(t):
    """Expense inflation to month t: ``(1 + exp_infl) ** (t // 12)``.

    On the **valuation** clock: ``t`` counts months from the valuation date, so the expense
    is in valuation-date euros whatever the policy's age, and every point of a block
    inflates alike, stepping each year after that date.  ``Index_DE_S`` inflates by policy
    year from issue; on a point issued at ``t = 0`` the two are the same.
    """
    return (1.0 + exp_infl) ** (t // 12)                             # noqa: F821


def exp_maint_pp(t):
    """Maintenance expense per policy at the prices of month t, **a year's amount**: 36.00
    EUR **[std]**, inflated by :func:`inflation_factor`.

    *Stückkosten*; :func:`expenses` charges a twelfth of it each month.
    """
    return exp_fixed_pp * inflation_factor(t)                        # noqa: F821


def expenses(t):
    """Total insurer expense outgo in month t, at the start of it.

    ``(exp_acq_pp(t) + exp_maint_pp(t) / 12) x l(t)``: the acquisition expense on the
    policies issued in the month, and a twelfth of the year's maintenance on every policy in
    force, so that a policy leaving mid-year bears it only for the months it was there.  An
    **expense**, not a charge: the deductions from the policyholder's account appear nowhere
    in it.
    """
    return (exp_acq_pp(t) + exp_maint_pp(t) / 12.0) * pols_if(t)


def net_cf(t):
    """The net liability cash flow of month t, **income positive** and undiscounted.

    Premiums less death, surrender and *Rentenbeginn* benefits less expenses.  The interest,
    the two credits and the account are reported beside it and are **not** in it: they are
    movements of the policyholder's account, and reach the insurer's cash flow later,
    through a benefit.
    """
    return (premiums(t) - claims(t, DEATH) - claims(t, LAPSE)        # noqa: F821
            - claims(t, MATURITY) - expenses(t))                     # noqa: F821


def liability_cf(t):
    """The same stream, outgo positive: ``-net_cf(t)`` exactly, the orientation a valuation
    layer consumes."""
    return -net_cf(t)


# ==========================================================================
# The published check_* identities


def check_net_cf_resid(t):
    """The cash flow statement's residual in month t; zero everywhere.

    ``net_cf(t) - (premiums(t) - claims(t, ALL) - expenses(t))``.  :func:`net_cf` names the
    three kinds of claim one by one while this takes the total, so a kind added to
    :func:`claims` and forgotten in the statement shows here, and so does a movement of the
    account booked as cash.
    """
    return net_cf(t) - (premiums(t) - claims(t, ALL) - expenses(t))  # noqa: F821


def check_net_cf():
    """True when the cash flow statement reconciles in every projected month.

    Within ``roll_fwd_tol`` of the month's largest flow; :func:`check_net_cf_resid` gives
    the residual of the month that failed.
    """
    n = proj_len()
    for t in range(n):
        tol = roll_fwd_tol * max(abs(premiums(t)), abs(claims(t, ALL)),  # noqa: F821
                                 abs(expenses(t)), 1.0)
        if not abs(check_net_cf_resid(t)) <= tol:
            return False
    return True


def check_av_roll_fwd_resid(k):
    """The account roll-forward residual at fund level in policy **year** k; zero
    everywhere.

    ``av(k + 1) - [ av(k) + prem_to_av(k) - av_charge(k) + guar_int(k) + surplus_credit(k)
    + index_credit(k) - av_released(k) ]``.  Every term is struck on its own population: the
    premium, the charge and the interest on the policies the year opens with, the two
    credits on the survivors of both decrements, and the release on the exits.  Give the
    *Indexjahr* to the leavers and the residual is exactly what they should not have had.

    In the policy year under way at the valuation date it runs from the opening account,
    which holds the year's premium and charges, to the year's end.
    """
    return av(k + 1) - (av(k) + prem_to_av(k) - av_charge(k) + guar_int(k)
                        + surplus_credit(k) + index_credit(k) - av_released(k))


def check_av_roll_fwd():
    """True when the account rolls forward in every policy year of the projection.

    Within ``roll_fwd_tol`` of the balance, and of 1 EUR for each policy the point stands
    for.
    """
    proj_len()
    for k in range(k_start(), proj_len_y()):
        tol = roll_fwd_tol * max(abs(av(k)), policy_count(), 1.0)    # noqa: F821
        if not abs(check_av_roll_fwd_resid(k)) <= tol:
            return False
    return True


def check_pols_roll_fwd_resid(t):
    """The in-force roll-forward residual in month t; zero everywhere.

    ``pols_if(t)`` less the count carried into month t + 1, ``pols_if_at(t + 1, BEF_NB)``,
    less the month's deaths, surrenders and maturities.  ``pols_if(t + 1)`` adds
    ``pols_new_biz(t + 1)`` to the count carried.
    """
    return (pols_if(t) - pols_if_at(t + 1, BEF_NB)                   # noqa: F821
            - pols_death(t) - pols_lapse(t) - pols_maturity(t))


def check_pols_roll_fwd():
    """True when the in-force roll-forward closes in every projected month.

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


def check_surplus_alloc_resid(k):
    """The surplus-allocation residual in policy **year** k; zero everywhere.

    ``opt_budget_pp(k) + surplus_credit_pp(k) - surplus_rate(k) x index_base_pp(k)``.  The
    product's economics in one line: the year's declared surplus is either spent on options
    or credited as interest, never both and never neither.
    """
    return (opt_budget_pp(k) + surplus_credit_pp(k)
            - surplus_rate(k) * index_base_pp(k))


def check_surplus_alloc():
    """True when the declared surplus is allocated exactly once in every policy year of the
    projection."""
    proj_len()
    for k in range(k_start(), proj_len_y()):
        tol = roll_fwd_tol * max(abs(index_base_pp(k)), 1.0)         # noqa: F821
        if not abs(check_surplus_alloc_resid(k)) <= tol:
            return False
    return True


def check_lock_in_resid(k):
    """The *Höchststandsicherung* violation in policy **year** k; zero while the ratchet
    holds.

    The sum of three one-sided terms, each zero unless it is breached: the fall in
    ``guar_cap_pp`` from ``k`` to ``k + 1``, a negative *Indexgutschrift* and a negative
    safe-arm credit.  Not a statement about the account: it is the **credits** that ratchet,
    and the balance may fall in a year that credits nothing.
    """
    return (min(guar_cap_pp(k + 1) - guar_cap_pp(k), 0.0)
            + min(index_credit_pp(k), 0.0) + min(surplus_credit_pp(k), 0.0))


def check_lock_in():
    """True when the guaranteed capital never falls and no credit is negative."""
    proj_len()
    for k in range(k_start(), proj_len_y()):
        tol = roll_fwd_tol * max(abs(guar_cap_pp(k)), 1.0)           # noqa: F821
        if not abs(check_lock_in_resid(k)) <= tol:
            return False
    return True


def check_index_credit_resid(k):
    """The payoff-bound violation in policy **year** k; zero while the *Indexrendite* is in
    range.

    ``0 <= rho(k) <= 12 C(k)`` in the Cap design and ``0 <= rho(k) <= q(k) max(Y(k), 0)`` in
    the *Partizipationsquote* design: the sum of the two one-sided breaches, negative where
    either bound is broken.  In the *Indexjahr* under way at the valuation date the Cap
    bounds the months ahead, and the months behind have given :func:`index_sum_init`.
    """
    if data.is_quote()[idx] == 1:                                    # noqa: F821
        upper = index_quote(k) * max(index_return_year(k), 0.0)
    else:
        behind = index_sum_init() if is_opening_year_y(k) else 0.0
        upper = max(behind + (t_year(k + 1) - t_year(k)) * index_cap(k), 0.0)
    rate = index_credit_rate(k)
    return min(rate, 0.0) + min(upper - rate, 0.0)


def check_index_credit():
    """True when the *Indexrendite* is inside its contractual bounds in every policy year of
    the projection."""
    proj_len()
    for k in range(k_start(), proj_len_y()):
        if not abs(check_index_credit_resid(k)) <= roll_fwd_tol:     # noqa: F821
            return False
    return True


# ==========================================================================
# Result frames


def result_cf():
    """Result table of cash flows, one row per month ``t = 0 .. proj_len() - 1``.

    Row 0 is the valuation month for every model point, so the frames of a block line up and
    sum row by row.  A point issued after the valuation date has zeros until its issue
    month.  The columns are ``Index_DE_S``'s: ``premiums``, the three claims and
    ``expenses`` sum to ``net_cf``, and ``liability_cf`` is ``net_cf`` outgo-positive.

    **The movements of the account are not here.**  They fall once a policy year, and are
    credits to the policyholder and no cash of the insurer: :func:`result_index` has them.
    """
    ts = list(range(proj_len()))
    return pd.DataFrame(                                             # noqa: F821
        {
            "pols_if": [pols_if(t) for t in ts],
            "premiums": [premiums(t) for t in ts],
            "claims_death": [claims(t, DEATH) for t in ts],          # noqa: F821
            "claims_lapse": [claims(t, LAPSE) for t in ts],          # noqa: F821
            "claims_maturity": [claims(t, MATURITY) for t in ts],    # noqa: F821
            "expenses": [expenses(t) for t in ts],
            "liability_cf": [liability_cf(t) for t in ts],
            "net_cf": [net_cf(t) for t in ts],
        },
        index=pd.Index(ts, name="t"),                                # noqa: F821
    )


def result_cf_annual():
    """:func:`result_cf` summed into policy years, indexed by the 1-based ``policy_year``.

    Every cash flow column is the total of the year's months in the frame, and ``pols_if``
    is the count in its first month in the frame.  The months before issue belong to no
    policy year and are left out.  On a point issued at ``t = 0`` every year is whole and
    the table is ``Index_DE_S``'s; a point in force may open part-way through a policy year,
    and its first row then holds the rest of that year only.
    """
    df = result_cf()
    df = df.loc[[t for t in df.index if is_active(t)]]
    years = pd.Index([policy_year(t) for t in df.index], name="policy_year")  # noqa: F821
    out = df.drop(columns="pols_if").groupby(years).sum()
    out.insert(0, "pols_if", df["pols_if"].groupby(years).first())
    return out


def result_index():
    """The **annual** state behind the monthly cash flows, indexed by the 1-based policy
    year.

    Everything that happens once a year: the *Indexjahr* with its Cap, the sum of its capped
    returns, its raw compounded return and the *Indexrendite*; the option budget and the
    credits; the account, the ledger and the guaranteed capital; and the two amounts an exit
    is paid.  The columns are ``Index_DE_S``'s.

    The first row of a policy valued part-way through a policy year is that whole
    *Indexjahr*, on the policies in force at the valuation date.  Its ``av_pp`` and ``av``
    are the balance the projection opens on, after the year's premium and charges, and its
    ``guar_cap_pp`` holds that premium.  Its ``index_cap``, ``index_sum``,
    ``index_return_year``, ``opt_budget_pp`` and ``cv_pp`` stand on the model point's
    opening columns.  A point may leave blank those no cash flow of its own reads, and in
    that row what is struck on a blank says nothing.
    """
    proj_len()
    ks = list(range(k_start(), proj_len_y()))
    return pd.DataFrame(                                             # noqa: F821
        {
            "pols_if": [pols_if_y(k) for k in ks],
            "index_cap": [index_cap(k) for k in ks],
            "index_sum": [index_sum(k) for k in ks],
            "index_return_year": [index_return_year(k) for k in ks],
            "index_credit_rate": [index_credit_rate(k) for k in ks],
            "opt_budget_pp": [opt_budget_pp(k) for k in ks],
            "index_credit_pp": [index_credit_pp(k) for k in ks],
            "surplus_credit_pp": [surplus_credit_pp(k) for k in ks],
            "guar_int": [guar_int(k) for k in ks],
            "surplus_credit": [surplus_credit(k) for k in ks],
            "index_credit": [index_credit(k) for k in ks],
            "av_pp": [av_pp(k) for k in ks],
            "av": [av(k) for k in ks],
            "credit_cum_pp": [credit_cum_pp(k) for k in ks],
            "guar_cap_pp": [guar_cap_pp(k) for k in ks],
            "db_pp": [db_pp(k) for k in ks],
            "cv_pp": [cv_pp(k) for k in ks],
        },
        index=pd.Index([k + 1 for k in ks], name="policy_year"),     # noqa: F821
    )


# ---------------------------------------------------------------------------
# References

data = ("Interface", ("..", "Data"), "auto")

idx = 0

BEF_NB = 0

BEF_DECR = 1

AFT_DEATH = 2

AFT_LAPSE = 3

DEATH = 0

LAPSE = 1

MATURITY = 2

ALL = 3

BEF_PREM = 0

AFT_PREM = 1

AFT_CHARGE = 2

AFT_GUAR = 3

AFT_CREDIT = 4

entry_age_min = 25

entry_age_max = 55

ann_start_age_min = 62

ann_start_age_max = 70

proj_len_y_min = 12

proj_len_y_max = 40

acq_cost_rate = 0.025

acq_expense_rate = 0.025

zill_years = 5.0

zill_cap_rate = 0.025

exp_prem_rate = 0.03

exp_av_rate = 0.0025

exp_fixed_pp = 36.0

exp_infl = 0.015

storno_rate = 0.02

rentenfaktor_guar = 25.0

rentenfaktor_curr = 25.0

roll_fwd_tol = 1e-08

pd = ("Module", "pandas")
