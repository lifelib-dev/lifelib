# modelx: pseudo-python
# This file is part of a modelx model.
# It can be imported as a Python module, but functions defined herein
# are model formulas and may not be executable as standard Python.

"""The by-policy projection of the :mod:`~.Pflege_DE_SEC` model; holds all formulas.

The Space is parameterized by ``idx``, the position of a model point in the table and in
every :mod:`~.Pflege_DE_SEC.Data` vector, as ``basiclife.BasicTerm_SC`` is:
``Projection[11]`` is an ItemSpace projecting the table's twelfth row, model point 12, in
claim at the valuation date, and :func:`point_id` is its label::

    >>> Projection[11].result_cf()         # one row per month from the valuation date
    >>> Projection[11].result_states()     # the ledgers, flows and rates behind it
    >>> Projection[11].point_id()          # 12, the row's point_id

This is :mod:`~.Pflege_DE_S` taught to run a group of policies in force at a valuation date,
as lifelib's ``basiclife.BasicTerm_SE`` extends ``basiclife.BasicTerm_S``, and then made to
compile, as ``basiclife.BasicTerm_SC`` is made from ``basiclife.BasicTerm_S``.
:mod:`~.Pflege_DE_S` can open a policy part-way through its life already, all of it in one
state; here a point in force opens with a share of its policies in every state, and a policy
may also be issued after the valuation date. A formula of :mod:`~.Pflege_DE_S` is rewritten
where it depends on where the projection starts, where it must answer for a month outside
cover, or where C cannot run what it holds; every other is :mod:`~.Pflege_DE_S`'s own.
``products/pflegerentenversicherung/model-sec.md`` lists the rewritten cells with the reason
for each, and :mod:`~.Pflege_DE_S`'s docstrings argue the product: the multi-state ledger,
the forces held constant over a month, mortality in care, the unisex tariff on first-order
bases, the waiver, and the modules that are off.

.. rubric:: Input data

Inputs are **external files**: plain CSVs living in the model folder's parent directory,
``products/pflegerentenversicherung/``, read at run time rather than stored inside the
model. The model folder therefore holds nothing but formulas — no ``_data/``, no IOSpec, no
embedded values — so a diff of the model shows logic changes only, and an input can be
edited or swapped without rewriting the model. The consequence worth knowing: **the model is
not portable on its own.** Copying the ``Pflege_DE_SEC`` folder without its parent's CSVs
produces a model that reads and then fails on first evaluation.

No cell here but :func:`model_point`, a reporting cell, reads a DataFrame, and the label
accessors read through it. Every other reads :mod:`~.Pflege_DE_SEC.Data`'s vectors and
arrays, one element at a time: a model point's attribute at its position,
``data.age_at_entry()[idx]``, a table at the integers that key it. ``Data``'s docstring
lists the files, the vectors and what is checked. Every assumption of this product is in a
table, none a Reference: a cell named for the parameter reads it, :func:`rechnungszins` or
:func:`admin_mth_pp`, and every other cell reads that one.

.. rubric:: Naming

Cells names follow lifelib's ``basiclife.BasicTerm_S`` and :mod:`~.Pflege_DE_S`. What
running in force adds is named as ``basiclife.BasicTerm_SE`` names it: ``policy_count``,
``pols_new_biz``, ``pols_if_at`` with its ``BEF_NB`` timing, and ``is_active``;
:func:`duration_mth_init`, :func:`t_entry` and :func:`end_mth` are this library's. What is
carried into the valuation date ends ``_init``. The first-order pricing engine keeps
:mod:`~.Pflege_DE_S`'s ``tar_``.

``pols_pg(t, g)`` and ``esc_pg(t, g)`` are the **same lives** counted two ways: by head, and
each as many times over as the *Leistungsdynamik* has raised its annuity since it began. The
annuity is paid on the second. And ``pols_waived(t)`` is **not** everyone in care: a life
inside its *Karenzzeit* is paid nothing yet and pays its *Beitrag*, and so does a life at
*Pflegegrad* 1 on a *Leistungsstaffel* that pays nothing there.

.. rubric:: Two clocks

``t`` counts months from the **valuation date**, 0-based: ``t = 0`` is the valuation month
for every model point, however old the policy, period ``t`` runs from time ``t`` to time
``t + 1``, and the frame is ``t = 0 .. proj_len() - 1``. Row ``t`` is the same month for
every point, so the frames of a block line up and sum row by row.

``duration_mth(t)`` counts **policy months** from issue: ``duration_mth_init() + t``, where
:func:`duration_mth_init`, read from the model point, is the policy months begun before the
valuation date, so that month 0 is the first to begin on it or after it. It is 120 for a
policy whose tenth anniversary is the valuation date, 121 for one whose tenth anniversary
was two weeks before it, 0 for one issued on it and ``-k`` for one issued ``k`` months
later. The clock is :mod:`~.Pflege_DE_S`'s ``t``, and everything contractual reads it:
:func:`age` and :func:`policy_year`, and through them every rate, the end of the premium
term and the end of cover; the *Wartezeit*; and the instalment cycle, which starts at issue,
and by which the premiums paid grow, on which the *Rückkaufswert* and the
*Beitragsrückgewähr* are struck. The pricing engine knows the policy's own clock alone and
starts at issue: its ledgers take the policy month ``s``, and its rates the completed policy
years ``y``, for no rate moves inside a policy year.

One input reads the valuation clock instead: expense inflation, :func:`expense_infl_factor`,
``(1 + expense_infl)**(t/12)``, so that the administration and the claims cost are in
valuation-date euros for every point alike. :mod:`~.Pflege_DE_S` inflates them from issue,
and so does the tariff here, :func:`tar_expense_infl_factor`: it knows the policy's clock
alone, and takes both costs as the table has them for the issue month, whichever that is. On
a point issued at ``t = 0`` the clocks are the same, and there every cell the two models
share agrees.

.. rubric:: Counts

``pols_if(t)`` is the count that weights row ``t``: ``pols_if_at(t, BEF_DECR)``, the count
carried in from ``t - 1`` (``BEF_NB``) plus the month's new business, :func:`pols_new_biz`,
before the month's decrements. A point in force at the valuation date opens with
:func:`pols_if_init`, its ``policy_count``; one issued at or after it opens with none, and
takes its ``policy_count`` as new business in its issue month, every policy active. Nothing
is counted outside cover (:func:`is_active`): before issue every count, and so every cash
flow, is zero.

Three ledgers hold where the policies are: :func:`pols_act`, active; :func:`pols_karenz`, in
care and inside the *Karenzzeit*; and :func:`pols_pg`, past it. A policy leaves them by
death or by surrender alone, and every move between them is internal to the count.

Cover has no maturity: it runs for life, and :mod:`~.Pflege_DE_S` closes it by a death rate
of 1 in the year before :func:`omega_age`. Held as a force and capped, that rate leaves a
tenth of the lives alive at the end of each month. Over the whole year of age 109 that is
``1e-12`` of them and nothing is lost, but a group already in that year at the valuation
date has fewer months to go: of one in its last month, a tenth reaches :func:`omega_age`.
These lives are :func:`pols_maturity`, paid nothing.

.. rubric:: What a policy in force brings with it

Today's basis would give wrong what a policy in force carries into the valuation date, so it
is read from the inputs. :func:`premium_mth` is its guaranteed *Beitrag*, struck on the
basis of the day: a new *Rechnungszins*, a new margin or a new table prices new business and
moves no policy in force, for which no cell of the pricing engine is read. And
:func:`cum_prem_max_pp_init` is what it has paid before the valuation date, on which its
*Rückkaufswert* and its *Beitragsrückgewähr* are struck: its *Beitrag* may have been another
until then, before a *Beitragsdynamik* raised it or a smaller *Pflegerente* cut it.

The rest is where its policies are. A group of policies part-way through their life is not
all active: some are paid at each *Pflegegrad*, and some are in care and inside the
*Karenzzeit*. :func:`pols_act_init` and :func:`pols_pg_init` are the shares of the first
two, and *inforce_karenz_sec.csv* gives the third by *Pflegegrad* and month of the
*Karenzzeit*, :func:`pols_karenz_init`. They are shares of one count and sum to 1; a single
policy whose state is known is a share of 1. :func:`esc_pg_init` is what the
*Leistungsdynamik* has made of the annuities already running. ``policy_count`` alone scales
them all.

.. rubric:: Codes

What :mod:`~.Pflege_DE_S` spells as text, a timing, a kind or a sex, is here an int
Reference, so that every cell takes and returns C numbers. A call site reads as it did, less
the quotes: ``claims(t, ANNUITY)``.

==========  =====  =================================================================
Reference   Value  Meaning
==========  =====  =================================================================
BEF_NB      0      :func:`pols_if_at`: the count carried in from month t - 1
BEF_DECR    1      :func:`pols_if_at`: that count plus month t's new business,
                   ``Pflege_DE_S``'s ``BEG``
AFT_DECR    2      :func:`pols_if_at`: after the month's deaths and surrenders,
                   ``Pflege_DE_S``'s ``END``
ANNUITY     0      :func:`claims`: the *Pflegerente*
LAPSE       1      :func:`claims`: the *Rückkaufswert*
DEATH       2      :func:`claims`: the *Beitragsrückgewähr*
ALL         3      :func:`claims`: the three together, ``Pflege_DE_S``'s
                   ``claims(t)``
M, F        0, 1   :func:`mort_rate_at_age` and :func:`inc_rate_at_age`: the sex of
                   the table row
==========  =====  =================================================================

.. rubric:: Reporting cells

:func:`model_point`, the label accessors, which return the model point's text as the table
spells it, and the reports :func:`result_cf` and :func:`result_states` return Python values,
for a reader and for the comparison with :mod:`~.Pflege_DE_S`. No cell but these calls them,
so they stay Python when the model compiles, and every other cell returns a C ``bint``,
``long long`` or ``double``.

.. rubric:: Symbols

==========================  ==============================  ==========================
Notes symbol                Cells                           Meaning
==========================  ==============================  ==========================
(none)                      point_id()                      The model point's label
(none)                      policy_count()                  Policies the point stands for
(none)                      duration_mth_init()             Policy months begun before
                                                            the valuation date
t                           duration_mth(t)                 Policy month at t
n = 12(omega - entry)       end_mth()                       Policy month cover ends at
(frame)                     proj_len()                      Months from the valuation
                                                            date to the end of cover
(none)                      t_entry()                       First month on the books
(none)                      is_active(t)                    Whether t is inside cover
omega                       omega_age()                     Terminal age
y(t) = t // 12 + 1          policy_year(t)                  Versicherungsjahr
x(t)                        age(t)                          Attained age in month t
R                           rente_mth()                     Vereinbarte Pflegerente, PG5
pi_g                        benefit_pct(g)                  Leistungsstaffel percentage
(none)                      waiver_flag(g)                  Is an annuity payable at g?
K                           karenz_months()                 Karenzzeit, months
d                           leistungsdynamik()              Annual rise of an annuity in
                                                            payment
m                           prem_mode_months()              1, 3, 6, 12, or 0 for single
P                           premium_mth(),                  Level monthly gross Beitrag:
                            premium_mth_pp()                the point's, and the one used
(none)                      cum_prem_max_pp_init()          Premium paid before the
                                                            valuation date
(none)                      prem_net_level_pp()             Net level premium, A / U
(table)                     mort_rate_at_age(s, x),         A shipped rate, at an age
                            inc_rate_at_age(s, x)
q_A(x)                      mort_rate(t), mort_rate_mth(t)  Active death rate, annual and
                                                            monthly
mu_A(t)                     mort_force(t)                   Active force of mortality
(table)                     mort_mult(g)                    Its multiple at grade g
q_g(x)                      mort_rate_care(t, g)            Annual death rate at grade g
mu_g(t)                     mort_force_care(t, g)           mort_mult(g) x mu_A(t)
i(x)                        inc_rate(t)                     Annual incidence into care
iota(t)                     inc_force(t)                    Force of incidence, 0 in the
                                                            Wartezeit
s_g                         inc_share(g)                    Grade first entered, entry mix
(table)                     det_rate(g)                     Annual deterioration rate
delta_g(t)                  det_force(t, g)                 Force of deterioration
(table)                     rec_rate_base(g)                Annual recovery rate, undamped
(table, damped)             rec_rate(t, g),                 Annual recovery rate, and by
                            rec_rate_at_age(x, g)           age
rho_g(t)                    rec_force(t, g)                 Force of recovery
(table)                     lapse_rate(t)                   Annual lapse, active state
w(t)                        lapse_rate_mth(t)               Monthly lapse probability
(allocation)                p_act_stay(t), p_act_death(t),  Active-state month transitions
                            p_act_care(t)
(allocation)                p_pg_stay(t, g),                Grade-g month transitions
                            p_pg_death(t, g),
                            p_pg_worse(t, g),
                            p_pg_better(t, g)
l_A(t)                      pols_act(t), pols_act_init()    Active at the start of month
                                                            t, and their share at t = 0
W_{g,z}(t)                  pols_karenz(t, g, z),           In the Karenz ledger, and the
                            pols_karenz_init(g, z)          share at t = 0
l_g(t)                      pols_pg(t, g), pols_pg_init(g)  In a paying Pflegegrad, and
                                                            the share at t = 0
E_g(t)                      esc_pg(t, g), esc_pg_init(g)    Escalation-weighted l_g, and
                                                            the units at t = 0
(none)                      pols_care(t)                    Everyone in care
l(t)                        pols_if(t)                      In force at the start of t
(none)                      pols_if_at(t, timing)           The count at three instants
(l(0))                      pols_if_init()                  In force at the valuation
                                                            date
(none)                      pols_new_biz(t)                 Policies issued in month t
(none)                      pols_in_term(t)                 In force inside the term
(none)                      pols_waived(t)                  Beitragsbefreiung population
(none)                      pols_prem(t)                    Units actually paying
(none)                      pols_entry(t, g)                Entrants into grade g
(none)                      pols_grad(t, g)                 Karenz graduations into g
(none)                      pols_reactiv(t)                 Reaktivierung to the active
                                                            state
pols_death(t)               pols_death(t)                   Deaths from every state
pols_lapse(t)               pols_lapse(t)                   Surrenders, active state only
(none)                      pols_maturity(t)                Lives that reach omega_age
(none)                      pols_dead_cum(t),               Deaths and surrenders since
                            pols_lapse_cum(t)               the point entered the books
(none)                      premium_due(t),                 Is an instalment due, in a
                            premium_due_at(s)               month and a policy month
(none)                      premium_pp(t)                   The instalment charged
(none)                      cum_prem_max_pp(t)              That, and the premium payable
                                                            since
(none)                      prem_units_at(s)                Premium payable since issue,
                                                            in units of P
premiums(t)                 premiums(t)                     Beitrag income
(none)                      rkw_pp(t)                       Rückkaufswert per policy
(none)                      brg_pp(t)                       Beitragsrückgewähr per policy
claims_annuity, _lapse,     claims(t, kind)                 Benefit outgo by kind
_death
(none)                      beitragssumme(),                The Zillmerung base, and the
                            beitragssumme_years()           years it counts
alpha x Beitragssumme       acq_expense_pp()                Acquisition charge at issue
(1 + f)^(t/12)              expense_infl_factor(t)          Expense inflation factor
expenses(t)                 expenses(t)                     Acquisition + administration
c x annuity payments        claim_expenses(t)               Per-annuity-payment cost
net_cf(t)                   net_cf(t)                       Net cash flow, income positive
-net_cf(t)                  liability_cf(t)                 The same stream, outgo positive
i                           rechnungszins()                 Technical rate, pricing only
v**t                        disc_factor(s)                  (1 + i)^(-s/12)
(first order)               tar_expense_infl_factor(s)      Inflation since issue
(first order)               tar_mort_blend(y),              Blended active q, without and
                            tar_mort_rate(y)                with its margin
(first order)               tar_mort_rate_care(y, g)        Blended, margined in-care q
(first order)               tar_inc_rate(y)                 Blended, margined incidence
(first order)               tar_det_rate(g)                 Margined deterioration
(first order)               tar_rec_rate(y, g)              Margined recovery
(first order)               tar_mort_force(y),              Their forces
                            tar_mort_force_care(y, g),
                            tar_inc_force(s),
                            tar_det_force(y, g),
                            tar_rec_force(y, g)
(first order)               tar_p_act_stay(s),              Tariff month transitions
                            tar_p_act_death(s),
                            tar_p_act_care(s),
                            tar_p_pg_stay(y, g),
                            tar_p_pg_death(y, g),
                            tar_p_pg_worse(y, g),
                            tar_p_pg_better(y, g)
(first order)               tar_pols_act(s)                 Tariff active ledger
(first order)               tar_pols_karenz(s, g, z)        Tariff Karenz ledger
(first order)               tar_pols_grad(s, g)             Tariff Karenz graduations
(first order)               tar_pols_pg(s, g)               Tariff paying ledger
(first order)               tar_esc_pg(s, g)                Tariff escalation ledger
(first order)               tar_pols_if(s)                  Tariff in force
(first order)               tar_pols_prem(s)                Tariff premium-paying units
(first order)               tar_pols_death(s)               Tariff deaths
A                           epv_benefits()                  EPV of the Pflegerente
U                           epv_prem_units()                EPV of premium, in units of P
G                           epv_admin()                     EPV of per-policy admin
C                           epv_claim_expense()             EPV of claims cost
alpha, beta, c, f           acq_permille(),                 *expense_table.csv*, an item
                            admin_prem_pct(),               a cell
                            admin_mth_pp(),
                            claim_expense_pp(),
                            expense_infl()
(bases)                     unisex_mix_male(),              *basis_table.csv*, a parameter
                            rec_age_ref(),                  a cell
                            rec_age_decay(), inc_cap(),
                            beitragssumme_cap_age(),
                            roll_fwd_tol(), inc_margin(),
                            det_margin(), rec_margin(),
                            care_mort_margin(),
                            act_mort_margin()
==========================  ==============================  ==========================

.. rubric:: Sign convention

:func:`net_cf` is **income positive** — *Beitrag* in, annuity, surrender value, death
benefit and expenses out — the library-wide sign, and :func:`liability_cf` publishes the
same stream outgo-positive, ``-net_cf(t)`` exactly.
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
    """The policy identifier of the selected model point: a reporting cell."""
    return model_point()["policy_id"]


def sex():
    """The insured's sex, as the table spells it.  **It must not reach the price.**

    Sex may not enter the premium of a contract concluded from 21 December 2012, so
    :func:`premium_mth_pp` blends the two bases, while the projection runs on the model
    point's own.  A reporting cell: the projection reads ``Data.sex_code``.
    """
    return model_point()["sex"]


def age_at_entry():
    """The *Eintrittsalter*: age last birthday at issue, not at the valuation date."""
    return int(data.age_at_entry()[idx])                             # noqa: F821


def rente_mth():
    """R: the *vereinbarte Pflegerente* at *Pflegegrad* 5, in euro per month.

    The scaling constant of the benefit schedule: a grade pays ``benefit_pct(g)`` of it.
    The amount agreed, as it stands at the valuation date; what the *Leistungsdynamik* adds
    in payment is in :func:`esc_pg`.
    """
    return float(data.rente_mth()[idx])                              # noqa: F821


def staffel_id():
    """The point's *Leistungsstaffel* in *benefit_scale_table.csv*, as the table spells it.

    A reporting cell: the projection reads ``Data.staffel_no``.
    """
    return model_point()["staffel_id"]


def prem_end_age():
    """The attained age at which the *Beitrag* ceases; ``omega_age`` means lifelong.

    Past it the contract is paid up: no premium and no lapse, and the cover runs on.  For an
    *Einmalbeitrag* it ends the lapses alone.
    """
    return int(data.prem_end_age()[idx])                             # noqa: F821


def prem_mode():
    """The payment mode, as the table spells it: monthly, quarterly, half_yearly, annual or
    single.  A reporting cell: the projection reads ``Data.prem_mode_months``."""
    return model_point()["prem_mode"]


def prem_mode_months():
    """m: the number of months one instalment covers; 0 for the *Einmalbeitrag*.

    No separate *Ratenzahlungszuschlag* is charged: the instalment loading is folded into
    ``admin_prem_pct``, a share of the premium collected in any mode.
    """
    return int(data.prem_mode_months()[idx])                         # noqa: F821


def premium_mth():
    """The *Beitrag* on the model point: a month's, or the whole *Einmalbeitrag*.

    Of a policy in force the guaranteed one, as it stands at the valuation date.  On any
    other 0, which means **derive it by equivalence**, :func:`premium_mth_pp`, or a premium
    taken as it stands.
    """
    return float(data.premium_mth()[idx])                            # noqa: F821


def cum_prem_max_pp_init():
    """The *Beiträge* paid before the valuation date, per policy; 0 on a point not in force.

    Every instalment fallen due before it, each at the *Beitrag* of its day, a waived one
    counted as paid.  So a contract whose premium has changed since issue has the
    *Rückkaufswert* and the *Beitragsrückgewähr* of what it has paid.
    """
    return float(data.cum_prem_max_pp_init()[idx])                   # noqa: F821


def rating_factor():
    """The *Risikozuschlag* multiplier on the **gross** premium; 1.00 at standard rates.

    It scales the premium the tariff derives and never the benefit; a premium the point
    brings holds it already.
    """
    return float(data.rating_factor()[idx])                          # noqa: F821


def wartezeit_months():
    """The *Wartezeit* in months from issue: care beginning inside it is not covered, so
    :func:`inc_force` is zero there."""
    return int(data.wartezeit_months()[idx])                         # noqa: F821


def karenz_months():
    """K: the *Karenzzeit* in months from the **onset**: it defers an admitted claim.

    A clock per onset, not a gate on the aggregate, which is why :func:`pols_karenz` carries
    a dimension for it.
    """
    return int(data.karenz_months()[idx])                            # noqa: F821


def leistungsdynamik():
    """d: the annual escalation of the annuity **in payment**; 0 without one."""
    return float(data.leistungsdynamik()[idx])                       # noqa: F821


def beitragsrueckgewaehr():
    """Whether death pays the premiums payable to date back, **gross** of annuity paid."""
    return bool(data.beitragsrueckgewaehr()[idx])                    # noqa: F821


def stornoabzug_rate():
    """The deduction from the *Rückkaufswert*, as a fraction of it; 0 without one."""
    return float(data.stornoabzug_rate()[idx])                       # noqa: F821


def policy_count():
    """The number of policies the model point stands for: in force, those still there at the
    valuation date; on any other point, those issued.

    Every count, and so every cash flow, is proportional to it; no rate and no per-policy
    amount depends on it.
    """
    return float(data.policy_count()[idx])                           # noqa: F821


def pols_if_init():
    """The policies in force at the valuation date, before month 0's new business.

    ``policy_count()`` for a point in force then, ``duration_mth_init() > 0``, and 0 for one
    issued at or after it, whose policies enter through :func:`pols_new_biz`.
    """
    return policy_count() if duration_mth_init() > 0 else 0.0


def pols_act_init():
    """The share of the policies in force that is active at the valuation date; 0 on a point
    not in force.

    With :func:`pols_pg_init` and :func:`pols_karenz_init` it sums to 1, as ``Data`` checks.
    """
    return float(data.pols_act_init()[idx])                          # noqa: F821


def pols_pg_init(g):
    """The share of them past the *Karenzzeit* at *Pflegegrad* ``g``; 0 on a point not in
    force."""
    return float(data.pols_pg_init()[idx, g])                        # noqa: F821


def esc_pg_init(g):
    """The escalated units of those lives at the valuation date, per policy in force: the
    share itself where there is no *Leistungsdynamik*."""
    return float(data.esc_pg_init()[idx, g])                         # noqa: F821


def pols_karenz_init(g, z):
    """The share of the policies in force at *Pflegegrad* ``g`` in month ``z`` of the
    *Karenzzeit*; 0 where *inforce_karenz_sec.csv* has no row."""
    if z > data.karenz_z_last():                                     # noqa: F821
        return 0.0
    return float(data.pols_karenz_init()[idx, g, z])                 # noqa: F821


def omega_age():
    """The terminal age, 110, from *basis_table.csv*: a **[std]** choice.

    :func:`mort_rate` is 1 in the year before it, which closes the projection.
    """
    return int(data.omega_age())                                     # noqa: F821


def beitragssumme_cap_age():
    """The age up to which the *Beitragssumme* counts the *Beitrag*, 85 **[std]**: one paid
    for life has no finite sum without a convention."""
    return int(data.beitragssumme_cap_age())                         # noqa: F821


def rechnungszins():
    """i: the technical interest rate, 1,00 % a year.

    The *Höchstrechnungszins* of the DeckRV for new business from 1 January 2025.  **Used
    only by the pricing engine**, and so by the premium of new business alone: a policy in
    force keeps the premium its own was struck with.
    """
    return float(data.basis_array()[0])                              # noqa: F821


def unisex_mix_male():
    """The male share of the blend the premium is struck on, 0.50 **[std]**."""
    return float(data.basis_array()[1])                              # noqa: F821


def rec_age_ref():
    """The attained age above which recovery is damped, 75 **[std]**."""
    return float(data.basis_array()[2])                              # noqa: F821


def rec_age_decay():
    """The decay of the recovery rate for each year above it, 0.10 **[std]**."""
    return float(data.basis_array()[3])                              # noqa: F821


def inc_cap():
    """The cap on the first-order incidence rate, 0.50: a **[std]** shape device."""
    return float(data.basis_array()[4])                              # noqa: F821


def roll_fwd_tol():
    """The tolerance of every ``check_*`` identity, 1e-10, which each scales."""
    return float(data.basis_array()[5])                              # noqa: F821


def inc_margin():
    """The first-order margin on incidence, 1.25 **[std]**: more claims."""
    return float(data.basis_array()[6])                              # noqa: F821


def det_margin():
    """The first-order margin on deterioration, 1.15 **[std]**: faster progression to the
    grades that pay most."""
    return float(data.basis_array()[7])                              # noqa: F821


def rec_margin():
    """The first-order margin on recovery, 0.80 **[std]**: longer spells in payment."""
    return float(data.basis_array()[8])                              # noqa: F821


def care_mort_margin():
    """The first-order margin on mortality in care, 0.85 **[std]**: longer annuities."""
    return float(data.basis_array()[9])                              # noqa: F821


def act_mort_margin():
    """The first-order margin on active mortality, 0.90 **[std]**: more lives survive to
    claim."""
    return float(data.basis_array()[10])                             # noqa: F821


def acq_permille():
    """The acquisition charge in per mille of the *Beitragssumme*, 25: the DeckRV § 4
    *Höchstzillmersatz*."""
    return float(data.expense_array()[0])                            # noqa: F821


def admin_prem_pct():
    """beta: the administration charge as a fraction of the *Beitrag* collected, 0.03
    **[std]**."""
    return float(data.expense_array()[1])                            # noqa: F821


def admin_mth_pp():
    """The administration cost of a policy in force, 2 EUR a month **[std]**, in the euros
    of the valuation date."""
    return float(data.expense_array()[2])                            # noqa: F821


def claim_expense_pp():
    """The claims-handling cost of one annuity payment, 1.50 EUR **[std]**, in the euros of
    the valuation date."""
    return float(data.expense_array()[3])                            # noqa: F821


def expense_infl():
    """The annual inflation of the two euro costs, 0.015 **[std]**."""
    return float(data.expense_array()[4])                            # noqa: F821


def end_mth():
    """The policy month at whose start cover ends, ``12 (omega_age - age_at_entry)``.

    Policy months 0 to ``end_mth() - 1`` are in cover: 780 on the anchor cell.  There is no
    maturity date; the cover runs for life, and :func:`omega_age` closes it.
    """
    return 12 * (omega_age() - age_at_entry())


def proj_len():
    """The number of months from the valuation date to the end of cover.

    ``end_mth() - duration_mth_init()``, the exclusive end of the 0-based frame.  A point
    issued on the valuation date has the whole cover ahead, one in force what is left of it,
    and one issued ``k`` months later the whole cover and the ``k`` months before it starts.

    Raised here, since every report and check calls it first, are the points the contract
    does not issue or the projection cannot hold, by the point's label:

    * a policy issued at the valuation date or later on a life below ``age_at_entry_min``,
      18, or above ``age_at_entry_max``, 75, the widest entry ages found for the product.
      An older tariff may have taken a life earlier or later: a policy in force is refused
      only where its life has not reached ``age_at_entry_min`` at the valuation date;
    * a *Karenzzeit* above ``karenz_months_max``, 12: a year, twice the longest found;
    * a terminal age above ``omega_age_max``, 110;
    * a point whose cover is over at the valuation date, which an in-force extract produces
      by itself.  ``Pflege_DE_S`` projects an empty frame.

    The compiled model's caches are sized by ``age_at_entry_min``, ``omega_age_max``,
    ``karenz_months_max`` and ``Data.future_horizon_mth`` (``spec_sec.py``): a contract
    outside them needs the References and the spec's sizes changed, and the model rebuilt.
    """
    n = end_mth() - duration_mth_init()
    if omega_age() > omega_age_max:                                  # noqa: F821
        raise ValueError(f"point_id {point_id()}: omega_age {omega_age()} is above "
                         f"omega_age_max, {omega_age_max}")          # noqa: F821
    if duration_mth_init() <= 0 and age_at_entry() < age_at_entry_min:  # noqa: F821
        raise ValueError(f"point_id {point_id()}: age_at_entry {age_at_entry()} is below "
                         f"age_at_entry_min, {age_at_entry_min}")    # noqa: F821
    if duration_mth_init() <= 0 and age_at_entry() > age_at_entry_max:  # noqa: F821
        raise ValueError(f"point_id {point_id()}: age_at_entry {age_at_entry()} is above "
                         f"age_at_entry_max, {age_at_entry_max}")    # noqa: F821
    if duration_mth_init() > 0 and age(0) < age_at_entry_min:        # noqa: F821
        raise ValueError(f"point_id {point_id()}: attained age {age(0)} at the valuation "
                         f"date is below age_at_entry_min, {age_at_entry_min}")  # noqa: F821
    if karenz_months() > karenz_months_max:                          # noqa: F821
        raise ValueError(f"point_id {point_id()}: karenz_months {karenz_months()} is above "
                         f"karenz_months_max, {karenz_months_max}")  # noqa: F821
    if n <= 0:
        raise ValueError(f"point_id {point_id()}: duration_mth {duration_mth_init()} is at "
                         f"or past the end of cover, policy month {end_mth()}")
    return n


def duration_mth_init():
    """The policy months begun before the valuation date: ``duration_mth(0)``.

    The model point's ``duration_mth``: 0 for a policy issued on the valuation date, 120 for
    one whose tenth anniversary it is, 121 for one whose tenth anniversary was two weeks
    before it, and ``-k`` for one issued ``k`` months later.
    """
    return int(data.duration_mth()[idx])                             # noqa: F821


def duration_mth(t):
    """The policy month at time t, ``duration_mth_init() + t``: the months since issue.

    0 in the issue month, and negative before it on a point not yet issued.
    """
    return duration_mth_init() + t


def t_entry():
    """The first month the point is on the books: ``max(0, -duration_mth_init())``.

    0 for a point in force at the valuation date or issued on it, and the issue month for
    one issued later.
    """
    return max(0, -duration_mth_init())


def is_active(t):
    """Whether month t is inside cover: from :func:`t_entry` to the end of cover.

    False before issue, from the end of cover on, and before the valuation date, which is no
    month of the projection even where the policy was then in force.
    """
    return t >= t_entry() and duration_mth(t) < end_mth()


def policy_year(t):
    """y(t): the *Versicherungsjahr*, ``duration_mth(t) // 12 + 1``, 1-based.

    The key into *lapse_table.csv* and *surrender_table.csv*, whose year 40 applies to every
    later year.
    """
    return duration_mth(t) // 12 + 1


def age(t):
    """x(t): the attained age, ``age_at_entry() + duration_mth(t) // 12``.

    It steps at the policy anniversary, not on a birthday **[std]**.
    """
    return age_at_entry() + duration_mth(t) // 12


def benefit_pct(g):
    """pi_g: the *Leistungsstaffel* percentage at *Pflegegrad* ``g``.

    The annuity paid at grade ``g`` is ``benefit_pct(g) x rente_mth()``, at home and in a
    *Pflegeheim* alike.
    """
    row = data.staffel_no()[idx]                                     # noqa: F821
    return float(data.benefit_pct_array()[row, g])                   # noqa: F821


def waiver_flag(g):
    """Whether an annuity is payable at *Pflegegrad* ``g``, and so the *Beitrag* waived.

    Waiver and benefit run on **one** trigger.  On ``delib_std`` grade 1 pays nothing, so a
    life there is in care and **keeps paying**; on ``bahr`` the same life is waived.
    """
    return benefit_pct(g) > 0.0


def mort_rate_at_age(sex_code, x):
    """The shipped **active-life** death rate for a sex, M or F, at an attained age.

    ``Data`` checks the table over the ages it has; an age outside them is refused here,
    naming the point, rather than read as another age's rate.
    """
    if x < data.mort_age_first() or x > data.mort_age_last():        # noqa: F821
        raise ValueError(f"point_id {point_id()}: mort_table.csv has no rate at age {x}")
    return float(data.mort_rate_array()[sex_code, x])                # noqa: F821


def mort_rate(t):
    """q_A(x): the annual **active-life** death rate in month t, by the point's sex.

    A **[std]** Gompertz proxy, not DAV 2008 T and not the DAV 2008 P active-life table.  1
    in the year before :func:`omega_age`.  Zero outside cover, where no table is read.
    """
    if not is_active(t):
        return 0.0
    s = data.sex_code()[idx]                                         # noqa: F821
    return mort_rate_at_age(s, age(t))


def mort_rate_mth(t):
    """The monthly active-life death rate, ``1 - (1 - mort_rate(t))**(1/12)``.

    Published to be checked against: the projection works in forces, through
    :func:`mort_force`, and ``1 - exp(-mort_force(t)/12)`` is this same number.
    """
    return 1.0 - (1.0 - mort_rate(t)) ** (1.0 / 12.0)


def mort_force(t):
    """mu_A(t): the force of active-life mortality, ``-ln(1 - mort_rate(t))``.

    Held constant over the month.  A rate of 1 has an infinite force; the rate is capped at
    ``1 - 1e-12``, a force of 27.63 a year, so that the month's exits can be allotted.
    """
    if not is_active(t):
        return 0.0
    return -float(math.log(1.0 - min(mort_rate(t), 1.0 - 1e-12)))    # noqa: F821


def mort_mult(g):
    """The multiple of *Pflegegrad* ``g`` on the **force** of active mortality."""
    return float(data.mort_mult_array()[g])                          # noqa: F821


def mort_rate_care(t, g):
    """q_g(x): the annual death rate of a life in *Pflegegrad* ``g``,
    ``1 - exp(-mort_force_care(t, g))``.

    A large multiple of an active life's, rising sharply with the grade, so **the annuity in
    payment is short** and the grade that pays most is the shortest-lived.
    """
    return 1.0 - float(math.exp(-mort_force_care(t, g)))             # noqa: F821


def mort_force_care(t, g):
    """mu_g(t): ``mort_mult(g)`` times the force of active mortality at the same age.

    On the force and not on the rate, so that the multiple means the same thing at every
    age.
    """
    return mort_mult(g) * mort_force(t)


def inc_rate_at_age(sex_code, x):
    """The shipped incidence rate for a sex, M or F, at an attained age, refused outside the
    table's ages as :func:`mort_rate_at_age` is."""
    if x < data.inc_age_first() or x > data.inc_age_last():          # noqa: F821
        raise ValueError(f"point_id {point_id()}: incidence_table.csv has no rate at age "
                         f"{x}")
    return float(data.inc_rate_array()[sex_code, x])                 # noqa: F821


def inc_rate(t):
    """i(x): the annual rate at which an active life enters **any** *Pflegegrad*.

    A **[std]** proxy by sex and attained age.  The *Wartezeit* is not applied here: it
    gates the force, in :func:`inc_force`.  Zero outside cover, where no table is read.
    """
    if not is_active(t):
        return 0.0
    s = data.sex_code()[idx]                                         # noqa: F821
    return inc_rate_at_age(s, age(t))


def inc_force(t):
    """iota(t): the force of incidence into care, **zero inside the** *Wartezeit*.

    ``-ln(1 - inc_rate(t))`` once ``duration_mth(t) >= wartezeit_months()``.  Zero also in
    the last year of age, so that every exit there is a death.
    """
    if (not is_active(t) or duration_mth(t) < wartezeit_months()
            or age(t) >= omega_age() - 1):
        return 0.0
    return -float(math.log(1.0 - min(inc_rate(t), 1.0 - 1e-12)))     # noqa: F821


def inc_share(g):
    """s_g: the share of entrants into care whose first *Pflegegrad* is ``g``.

    Deliberately not the stock distribution of *Pflegebedürftige*: entrants skew lower,
    because deterioration moves people up over a spell.
    """
    return float(data.entry_share_array()[g])                        # noqa: F821


def det_rate(g):
    """The annual rate of deterioration from *Pflegegrad* ``g`` to ``g + 1``; 0 at grade
    5."""
    return float(data.det_rate_array()[g])                           # noqa: F821


def det_force(t, g):
    """delta_g(t): the force of deterioration out of grade ``g``.

    Zero at grade 5, and in the last year of age, where every exit is a death.
    """
    if not is_active(t) or age(t) >= omega_age() - 1:
        return 0.0
    q = det_rate(g)
    if q <= 0.0:
        return 0.0
    return -float(math.log(1.0 - min(q, 1.0 - 1e-12)))               # noqa: F821


def rec_rate_base(g):
    """The shipped annual rate of recovery from *Pflegegrad* ``g``, before the age
    damping."""
    return float(data.rec_rate_array()[g])                           # noqa: F821


def rec_rate_at_age(x, g):
    """The annual rate of recovery from grade ``g`` at an attained age, damped above
    :func:`rec_age_ref`.

    ``rec_rate_base(g) x exp(-rec_age_decay x max(0, x - rec_age_ref))`` **[std]**: recovery
    is real after acute events at younger ages, and small at the ages where most claims
    arise.
    """
    return rec_rate_base(g) * float(math.exp(                        # noqa: F821
        -rec_age_decay() * max(x - rec_age_ref(), 0.0)))


def rec_rate(t, g):
    """The annual rate of recovery from grade ``g`` in month t; zero outside cover.

    Recovery from grade 1 leads to the **active** state, and a life that recovers starts
    paying its *Beitrag* again.
    """
    return rec_rate_at_age(age(t), g) if is_active(t) else 0.0


def rec_force(t, g):
    """rho_g(t): the force of recovery out of grade ``g``; zero in the last year of age."""
    if not is_active(t) or age(t) >= omega_age() - 1:
        return 0.0
    q = rec_rate(t, g)
    if q <= 0.0:
        return 0.0
    return -float(math.log(1.0 - min(q, 1.0 - 1e-12)))               # noqa: F821


def lapse_rate(t):
    """The **annual** lapse rate from the active state in policy year ``y(t)``.

    Year 40's for every later year, and **zero once the premium term has ended**: a paid-up
    contract has no premium-driven exit, and no *Beitragsfreistellung* is modelled, so every
    voluntary exit is a surrender.  Zero outside cover, where no table is read.
    """
    if not is_active(t) or age(t) >= prem_end_age():
        return 0.0
    y = min(policy_year(t), 40)
    return float(data.lapse_rate_array()[y])                         # noqa: F821


def lapse_rate_mth(t):
    """w(t): the monthly lapse probability, ``1 - (1 - lapse_rate(t))**(1/12)``.

    Applied after the insured decrements, so that a life cannot both die and lapse in a
    month.
    """
    return 1.0 - (1.0 - lapse_rate(t)) ** (1.0 / 12.0)


def p_act_stay(t):
    """The probability that an active life is still active at the end of month t.

    ``exp(-(mu_A + iota)/12)``, the constant-force survival of the two competing decrements.
    With :func:`p_act_death` and :func:`p_act_care` it sums to exactly 1.  Every transition
    probability is zero outside cover.
    """
    if not is_active(t):
        return 0.0
    return float(math.exp(-(mort_force(t) + inc_force(t)) / 12.0))   # noqa: F821


def p_act_death(t):
    """The probability that an active life dies during month t: the death force's share of
    the month's exits, ``(mu_A / (mu_A + iota)) (1 - p_stay)``."""
    if not is_active(t):
        return 0.0
    total = mort_force(t) + inc_force(t)
    return mort_force(t) / total * (1.0 - p_act_stay(t))


def p_act_care(t):
    """The probability that an active life enters care during month t.

    ``(iota / (mu_A + iota)) (1 - p_stay)``, zero inside the *Wartezeit*.  The grade entered
    is then split by :func:`inc_share`.
    """
    if not is_active(t):
        return 0.0
    total = mort_force(t) + inc_force(t)
    return inc_force(t) / total * (1.0 - p_act_stay(t))


def p_pg_stay(t, g):
    """The probability that a life in *Pflegegrad* ``g`` is still there at month end.

    ``exp(-(mu_g + delta_g + rho_g)/12)``: three forces compete out of a paying state,
    death, deterioration and recovery, and **only death is absorbing**.
    """
    if not is_active(t):
        return 0.0
    total = mort_force_care(t, g) + det_force(t, g) + rec_force(t, g)
    return float(math.exp(-total / 12.0))                            # noqa: F821


def p_pg_death(t, g):
    """The probability that a life in *Pflegegrad* ``g`` dies during month t."""
    if not is_active(t):
        return 0.0
    total = mort_force_care(t, g) + det_force(t, g) + rec_force(t, g)
    return mort_force_care(t, g) / total * (1.0 - p_pg_stay(t, g))


def p_pg_worse(t, g):
    """The probability of a *Höherstufung* from grade ``g`` to ``g + 1`` in month t; zero at
    grade 5."""
    if not is_active(t):
        return 0.0
    total = mort_force_care(t, g) + det_force(t, g) + rec_force(t, g)
    return det_force(t, g) / total * (1.0 - p_pg_stay(t, g))


def p_pg_better(t, g):
    """The probability of a *Herabstufung* from grade ``g`` to ``g - 1`` in month t.

    Out of grade 1 it leads to the **active** state, *Reaktivierung*, where the life pays
    its *Beitrag* again and can lapse once more.  Out of the lowest insured grade it stops
    the annuity and revives the premium.
    """
    if not is_active(t):
        return 0.0
    total = mort_force_care(t, g) + det_force(t, g) + rec_force(t, g)
    return rec_force(t, g) / total * (1.0 - p_pg_stay(t, g))


def pols_act(t):
    """l_A(t): lives in the **active** state at the start of month t.

    A point in force opens with ``pols_if_init() * pols_act_init()``; one issued at or after
    the valuation date has every policy here in its issue month.  Rolled forward as

        l_A(t+1) = [ l_A(t) p_act_stay(t) + pols_reactiv(t) ] (1 - w(t))

    **Lapse acts after the insured decrements and after the reactivation inflow.**  Zero
    outside cover, as every count is.
    """
    if not is_active(t):
        return 0.0
    if t == t_entry():
        return pols_if_init() * pols_act_init() + pols_new_biz(t)
    survivors = pols_act(t - 1) * p_act_stay(t - 1) + pols_reactiv(t - 1)
    return survivors * (1.0 - lapse_rate_mth(t - 1))


def pols_entry(t, g):
    """Lives entering *Pflegegrad* ``g`` from the active state during month t.

    ``pols_act(t) x p_act_care(t) x inc_share(g)``.
    """
    return pols_act(t) * p_act_care(t) * inc_share(g)


def pols_karenz(t, g, z):
    """W_{g,z}(t): lives in *Pflegegrad* ``g`` in month ``z`` of the *Karenzzeit*.

    A point in force opens with ``pols_if_init() * pols_karenz_init(g, z)``.  Entrants join
    at ``z = 1`` and advance one month at a time under the **same** transitions as a paid
    life, whose lives below :func:`pols_grad` hands on to the annuity.  A recovery out of
    grade 1 leaves for the active state and discards the clock: a relapse is a new onset.
    Empty without a *Karenzzeit*.

    A life here is in care, is counted in force, receives no annuity and **pays its**
    *Beitrag*.
    """
    if not is_active(t) or z < 1 or z > karenz_months():
        return 0.0
    if t == t_entry():
        return pols_if_init() * pols_karenz_init(g, z)
    if z == 1:
        return pols_entry(t - 1, g)
    total = 0.0
    for h in range(max(1, g - 1), min(5, g + 1) + 1):
        w = pols_karenz(t - 1, h, z - 1)
        if w == 0.0:
            continue
        if h == g:
            total += w * p_pg_stay(t - 1, h)
        elif g == h + 1:
            total += w * p_pg_worse(t - 1, h)
        else:
            total += w * p_pg_better(t - 1, h)
    return total


def pols_grad(t, g):
    """Lives whose annuity begins at *Pflegegrad* ``g`` at the end of month t.

    Without a *Karenzzeit* they are :func:`pols_entry`; with one, the lives in its last
    month, carried one month more.  Graduations fall short of entries by the deaths and
    recoveries inside the deferral.
    """
    k = karenz_months()
    if k <= 0:
        return pols_entry(t, g)
    total = 0.0
    for h in range(max(1, g - 1), min(5, g + 1) + 1):
        w = pols_karenz(t, h, k)
        if w == 0.0:
            continue
        if h == g:
            total += w * p_pg_stay(t, h)
        elif g == h + 1:
            total += w * p_pg_worse(t, h)
        else:
            total += w * p_pg_better(t, h)
    return total


def pols_reactiv(t):
    """Lives recovering out of *Pflegegrad* 1 to the **active** state during month t, from
    the paying ledger and the *Karenz* ledger alike."""
    total = pols_pg(t, 1)
    for z in range(1, karenz_months() + 1):
        total += pols_karenz(t, 1, z)
    return total * p_pg_better(t, 1)


def pols_pg(t, g):
    """l_g(t): lives in *Pflegegrad* ``g`` at the start of month t, the *Karenzzeit* served.

    The ledger the annuity is paid on.  A point in force opens with
    ``pols_if_init() * pols_pg_init(g)``.  Rolled forward as

        l_g(t+1) = l_g(t) p_stay + l_{g-1}(t) p_worse + l_{g+1}(t) p_better + grad_g(t)

    with the recovery out of grade 1 flowing to the active state and no deterioration out of
    grade 5.  Every move is internal to the count in force.
    """
    if not is_active(t):
        return 0.0
    if t == t_entry():
        return pols_if_init() * pols_pg_init(g)
    total = pols_pg(t - 1, g) * p_pg_stay(t - 1, g) + pols_grad(t - 1, g)
    if g > 1:
        total += pols_pg(t - 1, g - 1) * p_pg_worse(t - 1, g - 1)
    if g < 5:
        total += pols_pg(t - 1, g + 1) * p_pg_better(t - 1, g + 1)
    return total


def esc_pg(t, g):
    """E_g(t): the **escalation-weighted** counterpart of :func:`pols_pg`.

    The same lives, each weighted by its own escalation since its *Karenzzeit* ended, at a
    grade that pays nothing too: the identical recursion with a factor of
    ``(1 + d)**(1/12)`` on the survivors, entrants joining at weight 1.  A point in force
    opens with ``pols_if_init() * esc_pg_init(g)``.
    The annuity is weighted on **this** ledger and never on :func:`pols_pg`.
    """
    if not is_active(t):
        return 0.0
    if t == t_entry():
        return pols_if_init() * esc_pg_init(g)
    factor = (1.0 + leistungsdynamik()) ** (1.0 / 12.0)
    carried = esc_pg(t - 1, g) * p_pg_stay(t - 1, g)
    if g > 1:
        carried += esc_pg(t - 1, g - 1) * p_pg_worse(t - 1, g - 1)
    if g < 5:
        carried += esc_pg(t - 1, g + 1) * p_pg_better(t - 1, g + 1)
    return factor * carried + pols_grad(t - 1, g)


def pols_care(t):
    """Everyone in care at the start of month t: the *Karenz* and paying ledgers.

    Not the lives receiving an annuity, and not those whose premium is waived.
    """
    total = 0.0
    for g in range(1, 6):
        total += pols_pg(t, g)
    for g in range(1, 6):
        for z in range(1, karenz_months() + 1):
            total += pols_karenz(t, g, z)
    return total


def pols_if(t):
    """l(t): the number of policies in force at time t, the count that weights row t.

    Active or in care, after month t's new business and before its decrements:
    ``pols_if_at(t, BEF_DECR)``.  Every *Pflegegrad* transition is internal to it; policies
    leave by death or by surrender.  Zero outside cover.
    """
    return pols_act(t) + pols_care(t)


def pols_if_at(t, timing):
    """The policies in force at one of three instants of month t, by the *timing* code.

    ``BEF_NB``
        before the month's new business: the count carried in from month t - 1, at ``t = 0``
        the policies in force at the valuation date.

    ``BEF_DECR``
        l(t), after new business and before any decrement; :func:`pols_if`, and
        ``Pflege_DE_S``'s ``BEG``.

    ``AFT_DECR``
        after the month's deaths and surrenders, ``Pflege_DE_S``'s ``END``: what month
        ``t + 1`` carries in, and in the last month of cover the lives that reach
        :func:`omega_age`, :func:`pols_maturity`.

    Any other code raises ``invalid timing``.  Zero outside cover at every timing.
    """
    if timing == BEF_NB:                                             # noqa: F821
        return pols_if(t) - pols_new_biz(t)
    if timing == BEF_DECR:                                           # noqa: F821
        return pols_if(t)
    if timing == AFT_DECR:                                           # noqa: F821
        if not is_active(t):
            return 0.0
        if duration_mth(t) == end_mth() - 1:
            return pols_maturity(t)
        return pols_if_at(t + 1, BEF_NB)                             # noqa: F821
    raise ValueError("invalid timing")


def pols_new_biz(t):
    """The policies issued in month t: ``policy_count()`` in the issue month,
    ``duration_mth(t) == 0``, and 0 in every other month and on a point in force."""
    return policy_count() if is_active(t) and duration_mth(t) == 0 else 0.0


def pols_in_term(t):
    """The policies in force inside the premium term: ``pols_if(t)`` while
    ``age(t) < prem_end_age()``, and zero once the contract is paid up."""
    if age(t) >= prem_end_age():
        return 0.0
    return pols_if(t)


def pols_waived(t):
    """The *Beitragsbefreiung* population: in-term policies in a **paying** *Pflegegrad*.

    ``sum_{g : waiver_flag(g)} pols_pg(t, g)``.  A life inside its *Karenzzeit* is **not**
    here, nor one at a grade the *Leistungsstaffel* pays nothing for, and a life downgraded
    out of the insured grades leaves here and pays again.
    """
    if age(t) >= prem_end_age():
        return 0.0
    total = 0.0
    for g in range(1, 6):
        if waiver_flag(g):
            total += pols_pg(t, g)
    return total


def pols_prem(t):
    """The policies that actually pay a *Beitrag*: inside the premium term, the active, the
    lives in their *Karenzzeit* and those at a grade the *Leistungsstaffel* pays nothing
    for.

    The in-term policies less the waived, to which :func:`check_waiver` holds it.  Summed
    over those who pay, for where few do, the difference of the two is their rounding.
    **Not monotone**: it rises again when a *Herabstufung* revives a premium.
    """
    if age(t) >= prem_end_age():
        return 0.0
    total = pols_act(t)
    for g in range(1, 6):
        if not waiver_flag(g):
            total += pols_pg(t, g)
        for z in range(1, karenz_months() + 1):
            total += pols_karenz(t, g, z)
    return total


def pols_death(t):
    """Deaths during month t, from **every** state: the active at :func:`p_act_death`, and
    each *Pflegegrad*, paid or inside the *Karenzzeit*, at its own :func:`p_pg_death`."""
    total = pols_act(t) * p_act_death(t)
    for g in range(1, 6):
        in_grade = pols_pg(t, g)
        for z in range(1, karenz_months() + 1):
            in_grade += pols_karenz(t, g, z)
        total += in_grade * p_pg_death(t, g)
    return total


def pols_lapse(t):
    """Surrenders during month t, from the **active state only**.

    ``[ pols_act(t) p_act_stay(t) + pols_reactiv(t) ] w(t)``: the survivors of the insured
    decrements with the month's reactivations.  Nothing in care lapses.
    """
    survivors = pols_act(t) * p_act_stay(t) + pols_reactiv(t)
    return survivors * lapse_rate_mth(t)


def pols_maturity(t):
    """The lives that reach :func:`omega_age` alive, in the last month of cover; 0 before.

    Not a maturity, for the contract has none, and not a benefit: it pays nothing.  The
    capped force of the last year of age leaves a tenth of the lives after each month, so a
    policy that had the whole year ahead ends here with ``1e-12`` of its lives, and a group
    in its last month at the valuation date with a tenth of them.  ``Pflege_DE_S`` leaves
    them in its ``pols_if(proj_len())``, past the frame.
    """
    if duration_mth(t) != end_mth() - 1:
        return 0.0
    return pols_if(t) - pols_death(t) - pols_lapse(t)


def pols_dead_cum(t):
    """Deaths before the start of month t, since the point's first month on the books.

    Those before the valuation date are no part of ``policy_count()``.
    """
    if not is_active(t) or t == t_entry():
        return 0.0
    return pols_dead_cum(t - 1) + pols_death(t - 1)


def pols_lapse_cum(t):
    """Surrenders before the start of month t, counted as :func:`pols_dead_cum` counts."""
    if not is_active(t) or t == t_entry():
        return 0.0
    return pols_lapse_cum(t - 1) + pols_lapse(t - 1)


def premium_due_at(s):
    """Whether an instalment falls due at the start of policy month ``s``.

    Every ``prem_mode_months()`` months inside the premium term, counted from issue, and for
    the *Einmalbeitrag* only at issue.
    """
    if age_at_entry() + s // 12 >= prem_end_age():
        return False
    m = prem_mode_months()
    if m == 0:
        return s == 0
    return s % m == 0


def prem_units_at(s):
    """The number of premium **units of P** payable by the end of policy month ``s`` on an
    uninterrupted path, from the contract's own terms: 12 for a year of any *Zahlweise*, 1
    for the *Einmalbeitrag*.  The tariff reads it too, before ``P`` is known."""
    m = prem_mode_months()
    if s < 0:
        return 0.0
    if m == 0:
        return 1.0
    last = min(s, 12 * (prem_end_age() - age_at_entry()) - 1)
    return float(m * (last // m + 1))


def premium_due(t):
    """Whether an instalment falls due at the start of month t.

    :func:`premium_due_at` on the policy's own clock.  A quarterly policy in force pays in
    the months it always paid in, and a waiver that begins between two due dates takes
    effect at the next.
    """
    return is_active(t) and premium_due_at(duration_mth(t))


def premium_pp(t):
    """The instalment charged per paying policy at the start of month t.

    ``premium_mth_pp() x prem_mode_months()`` in a due month and zero otherwise; for the
    *Einmalbeitrag* the whole of it, once, at issue.
    """
    if not premium_due(t):
        return 0.0
    m = prem_mode_months()
    return premium_mth_pp() * (m if m > 0 else 1)


def cum_prem_max_pp(t):
    """The *Beiträge* paid to date per policy on an **uninterrupted** path, month t's
    instalment included: the base of both the *Rückkaufswert* and the *Beitragsrückgewähr*.

    :func:`cum_prem_max_pp_init`, what a policy in force has paid before the valuation date,
    and since then, or since issue, what one that never claims, never lapses and never dies
    pays: the units payable by month t, :func:`prem_units_at`, less those behind it.
    """
    if not is_active(t):
        return 0.0
    units = prem_units_at(duration_mth(t))
    if duration_mth_init() > 0:
        units = units - prem_units_at(duration_mth_init() - 1)
    return cum_prem_max_pp_init() + premium_mth_pp() * units


def premiums(t):
    """*Beitrag* income in month t: ``premium_pp(t) x pols_prem(t)``, collected in advance
    from the policies inside the term and not waived."""
    return premium_pp(t) * pols_prem(t)


def rkw_pp(t):
    """The *Rückkaufswert* per surrendering policy at the end of month t.

    ``rkw_prem_ratio x cum_prem_max_pp(t) x (1 - stornoabzug_rate())``, the ratio of policy
    year ``y(t)``, year 40's for every later one.  The scale is today's table's for every
    point: a German contract states its *Rückkaufswerte*, and *surrender_table.csv* holds
    one scale for all of them.
    """
    if not is_active(t):
        return 0.0
    y = min(policy_year(t), 40)
    return (float(data.rkw_prem_ratio_array()[y]) * cum_prem_max_pp(t)  # noqa: F821
            * (1.0 - stornoabzug_rate()))


def brg_pp(t):
    """The *Beitragsrückgewähr* per dying policy at the end of month t.

    ``cum_prem_max_pp(t)`` where the option is on, without offset for the annuity paid, and
    0 where it is not.
    """
    if not beitragsrueckgewaehr():
        return 0.0
    return cum_prem_max_pp(t)


def claims(t, kind):
    """Benefit outgo in month t, by kind.

    ``ANNUITY``
        the *Pflegerente*, ``R sum_g pi_g E_g(t)``, paid **in advance**, grade by grade on
        the escalation ledger.  The *Karenz* ledger contributes nothing.

    ``LAPSE``
        the *Rückkaufswert*, at the end of the month, on the month's surrenders.

    ``DEATH``
        the *Beitragsrückgewähr*, at the end of the month, on the month's deaths.

    ``ALL``
        the three together, ``Pflege_DE_S``'s ``claims(t)``.
    """
    if kind == ALL:                                                  # noqa: F821
        return claims(t, ANNUITY) + claims(t, LAPSE) + claims(t, DEATH)  # noqa: F821
    if kind == ANNUITY:                                              # noqa: F821
        total = 0.0
        for g in range(1, 6):
            pct = benefit_pct(g)
            if pct > 0.0:
                total += pct * esc_pg(t, g)
        return rente_mth() * total
    if kind == LAPSE:                                                # noqa: F821
        return rkw_pp(t) * pols_lapse(t)
    if kind == DEATH:                                                # noqa: F821
        return brg_pp(t) * pols_death(t)
    raise ValueError("invalid kind")


def beitragssumme_years():
    """The years of *Beitrag* the *Beitragssumme* counts.

    From entry to the end of the premium term, or to :func:`beitragssumme_cap_age` where
    that is earlier.
    """
    return max(0, min(prem_end_age(), beitragssumme_cap_age()) - age_at_entry())


def beitragssumme():
    """The *Beitragssumme* the *Zillmerung* allowance is struck on.

    ``premium_mth_pp() x 12 x beitragssumme_years()``, and the *Einmalbeitrag* itself where
    the premium is single.
    """
    if prem_mode_months() == 0:
        return premium_mth_pp()
    return premium_mth_pp() * 12.0 * beitragssumme_years()


def acq_expense_pp():
    """The acquisition and distribution charge per policy, incurred once, at issue.

    ``acq_permille / 1000 x beitragssumme()``: on the *Beitragssumme*, not on the annual
    premium.  :func:`expenses` charges it on the policies issued in the month, so a policy
    in force never incurs it.
    """
    return acq_permille() / 1000.0 * beitragssumme()


def expense_infl_factor(t):
    """The expense inflation factor of month t, ``(1 + expense_infl)**(t/12)``, on the
    **valuation clock**.

    1 in the valuation month for every point, however old its policies, so that the two euro
    costs are quoted at the valuation date's prices.
    """
    return (1.0 + expense_infl()) ** (t / 12.0)


def expenses(t):
    """Acquisition and administration expense in month t, at the start of the month.

    The administration cost on every policy in force, inflated; a percentage of the
    *Beitrag* just collected; and the acquisition charge on the policies issued in the
    month, :func:`pols_new_biz`.  The claims-handling cost is **not** here: it is
    :func:`claim_expenses`.
    """
    total = admin_mth_pp() * expense_infl_factor(t) * pols_if(t)
    total += admin_prem_pct() * premiums(t)
    total += acq_expense_pp() * pols_new_biz(t)
    return total


def claim_expenses(t):
    """The claims-handling cost of month t, per **annuity payment made**, inflated: on the
    grades an annuity is payable at, and on nobody inside the *Karenzzeit*."""
    total = 0.0
    for g in range(1, 6):
        if waiver_flag(g):
            total += pols_pg(t, g)
    return claim_expense_pp() * expense_infl_factor(t) * total


def net_cf(t):
    """The net liability cash flow of month t, **income positive** and undiscounted.

    ``premiums(t) - claims(t, ALL) - expenses(t) - claim_expenses(t)``.
    """
    return premiums(t) - claims(t, ALL) - expenses(t) - claim_expenses(t)  # noqa: F821


def liability_cf(t):
    """The same stream as :func:`net_cf`, outgo positive: ``-net_cf(t)`` exactly."""
    return -net_cf(t)


def disc_factor(s):
    """v**s: ``(1 + rechnungszins())**(-s/12)``, the discount factor of policy month ``s``.

    **Used only by the pricing engine**, and so on the policy's own clock from issue.  The
    projection publishes undiscounted cash flows.
    """
    return (1.0 + rechnungszins()) ** (-s / 12.0)


def tar_expense_infl_factor(s):
    """The inflation of the two euro costs in the tariff, ``(1 + expense_infl)**(s/12)``.

    From **issue**, whichever month that is: a policy issued after the valuation date is
    priced as one issued on it, on the costs the table has.
    """
    return (1.0 + expense_infl()) ** (s / 12.0)


def tar_mort_blend(y):
    """The active-life death rate of policy year ``y``, completed years, blended across the
    sexes at :func:`unisex_mix_male`, before any margin."""
    x = age_at_entry() + y
    return (unisex_mix_male() * mort_rate_at_age(M, x)               # noqa: F821
            + (1.0 - unisex_mix_male()) * mort_rate_at_age(F, x))    # noqa: F821


def tar_mort_rate(y):
    """The first-order active-life death rate: the blend times ``act_mort_margin``, and 1 in
    the last year of age.

    The blend is the unisex constraint.  The margin is prudence, and it **lowers** this
    rate: a life that survives is a life that can claim.
    """
    if age_at_entry() + y >= omega_age() - 1:
        return 1.0
    return min(act_mort_margin() * tar_mort_blend(y), 1.0 - 1e-12)


def tar_mort_rate_care(y, g):
    """The first-order death rate at *Pflegegrad* ``g``: ``care_mort_margin x
    [ 1 - exp(-mort_mult(g) mu_blend) ]``, and 1 in the last year of age.

    ``mu_blend`` is the force of the **unmargined** blend, so that the two mortality
    margins, on the time before a claim and on the time in payment, do not compound.
    """
    if age_at_entry() + y >= omega_age() - 1:
        return 1.0
    mu = -float(math.log(1.0 - min(tar_mort_blend(y), 1.0 - 1e-12)))  # noqa: F821
    q = 1.0 - float(math.exp(-mort_mult(g) * mu))                    # noqa: F821
    return min(care_mort_margin() * q, 1.0 - 1e-12)


def tar_inc_rate(y):
    """The first-order incidence rate: blended across the sexes, times ``inc_margin``, and
    capped at :func:`inc_cap`."""
    x = age_at_entry() + y
    blend = (unisex_mix_male() * inc_rate_at_age(M, x)               # noqa: F821
             + (1.0 - unisex_mix_male()) * inc_rate_at_age(F, x))    # noqa: F821
    return min(inc_margin() * blend, inc_cap())


def tar_det_rate(g):
    """The first-order deterioration rate: ``det_margin x det_rate(g)``, capped below 1."""
    return min(det_margin() * det_rate(g), 1.0 - 1e-12)


def tar_rec_rate(y, g):
    """The first-order recovery rate: ``rec_margin`` times :func:`rec_rate_at_age`.

    Refused, naming the point, where it is not below 1, for it has no force there.
    ``Pflege_DE_S`` stops on it with a domain error of the logarithm.
    """
    q = rec_margin() * rec_rate_at_age(age_at_entry() + y, g)
    if q >= 1.0:
        raise ValueError(f"point_id {point_id()}: the first-order recovery rate of "
                         f"pflegegrad {g} in policy year {y + 1}, {q}, is not below 1")
    return q


def tar_mort_force(y):
    """The first-order force of active mortality, capped as :func:`mort_force` is."""
    return -float(math.log(1.0 - min(tar_mort_rate(y), 1.0 - 1e-12)))  # noqa: F821


def tar_inc_force(s):
    """The first-order force of incidence in policy month ``s``.

    Zero inside the *Wartezeit*, which ends on a month and not on an anniversary, and in the
    last year of age.
    """
    if s < wartezeit_months() or age_at_entry() + s // 12 >= omega_age() - 1:
        return 0.0
    return -float(math.log(1.0 - min(tar_inc_rate(s // 12), 1.0 - 1e-12)))  # noqa: F821


def tar_mort_force_care(y, g):
    """The first-order force of mortality at *Pflegegrad* ``g``, capped as
    :func:`mort_force` is."""
    return -float(math.log(1.0 - min(tar_mort_rate_care(y, g), 1.0 - 1e-12)))  # noqa: F821


def tar_det_force(y, g):
    """The first-order force of deterioration; zero at grade 5 and in the last year of
    age."""
    if age_at_entry() + y >= omega_age() - 1:
        return 0.0
    q = tar_det_rate(g)
    if q <= 0.0:
        return 0.0
    return -float(math.log(1.0 - q))                                 # noqa: F821


def tar_rec_force(y, g):
    """The first-order force of recovery; zero in the last year of age."""
    if age_at_entry() + y >= omega_age() - 1:
        return 0.0
    q = tar_rec_rate(y, g)
    if q <= 0.0:
        return 0.0
    return -float(math.log(1.0 - q))                                 # noqa: F821


def tar_p_act_stay(s):
    """The first-order probability that an active life is still active at the end of policy
    month ``s``.

    The step of :func:`p_act_stay` on the first-order forces.  With :func:`tar_p_act_death`
    and :func:`tar_p_act_care` it is ``Pflege_DE_S``'s tuple ``tar_p_act``, a cell a number.
    """
    total = tar_mort_force(s // 12) + tar_inc_force(s)
    return float(math.exp(-total / 12.0))                            # noqa: F821


def tar_p_act_death(s):
    """The first-order probability that an active life dies during policy month ``s``."""
    total = tar_mort_force(s // 12) + tar_inc_force(s)
    return tar_mort_force(s // 12) / total * (1.0 - tar_p_act_stay(s))


def tar_p_act_care(s):
    """The first-order probability that an active life enters care during policy month
    ``s``."""
    total = tar_mort_force(s // 12) + tar_inc_force(s)
    return tar_inc_force(s) / total * (1.0 - tar_p_act_stay(s))


def tar_p_pg_stay(y, g):
    """The first-order probability that a life in *Pflegegrad* ``g`` stays there over a
    month of policy year ``y``.

    The step of :func:`p_pg_stay` on the first-order forces.  With the three below it is
    ``Pflege_DE_S``'s tuple ``tar_p_pg``, a cell a number.
    """
    total = tar_mort_force_care(y, g) + tar_det_force(y, g) + tar_rec_force(y, g)
    return float(math.exp(-total / 12.0))                            # noqa: F821


def tar_p_pg_death(y, g):
    """The first-order monthly probability of a death in *Pflegegrad* ``g``."""
    total = tar_mort_force_care(y, g) + tar_det_force(y, g) + tar_rec_force(y, g)
    return tar_mort_force_care(y, g) / total * (1.0 - tar_p_pg_stay(y, g))


def tar_p_pg_worse(y, g):
    """The first-order monthly probability of a *Höherstufung* out of ``g``."""
    total = tar_mort_force_care(y, g) + tar_det_force(y, g) + tar_rec_force(y, g)
    return tar_det_force(y, g) / total * (1.0 - tar_p_pg_stay(y, g))


def tar_p_pg_better(y, g):
    """The first-order monthly probability of a *Herabstufung* out of ``g``."""
    total = tar_mort_force_care(y, g) + tar_det_force(y, g) + tar_rec_force(y, g)
    return tar_rec_force(y, g) / total * (1.0 - tar_p_pg_stay(y, g))


def tar_pols_act(s):
    """The first-order active ledger at the start of policy month ``s``, from one policy at
    issue.

    1 at issue whatever the point's opening state, because the premium is struck **at issue
    on an active life**, and rolled forward with **no lapse**: a price must not depend on a
    behavioural assumption.
    """
    if s <= 0:
        return 1.0
    reactiv = tar_pols_pg(s - 1, 1)
    for z in range(1, karenz_months() + 1):
        reactiv += tar_pols_karenz(s - 1, 1, z)
    return (tar_pols_act(s - 1) * tar_p_act_stay(s - 1)
            + reactiv * tar_p_pg_better((s - 1) // 12, 1))


def tar_pols_karenz(s, g, z):
    """The first-order *Karenz* ledger, rolled as :func:`pols_karenz` is and empty without a
    *Karenzzeit*."""
    if s <= 0 or z < 1 or z > karenz_months():
        return 0.0
    if z == 1:
        return tar_pols_act(s - 1) * tar_p_act_care(s - 1) * inc_share(g)
    y = (s - 1) // 12
    total = 0.0
    for h in range(max(1, g - 1), min(5, g + 1) + 1):
        w = tar_pols_karenz(s - 1, h, z - 1)
        if w == 0.0:
            continue
        if h == g:
            total += w * tar_p_pg_stay(y, h)
        elif g == h + 1:
            total += w * tar_p_pg_worse(y, h)
        else:
            total += w * tar_p_pg_better(y, h)
    return total


def tar_pols_grad(s, g):
    """First-order graduations into *Pflegegrad* ``g``; the entrants themselves without a
    *Karenzzeit*."""
    k = karenz_months()
    if k <= 0:
        return tar_pols_act(s) * tar_p_act_care(s) * inc_share(g)
    y = s // 12
    total = 0.0
    for h in range(max(1, g - 1), min(5, g + 1) + 1):
        w = tar_pols_karenz(s, h, k)
        if w == 0.0:
            continue
        if h == g:
            total += w * tar_p_pg_stay(y, h)
        elif g == h + 1:
            total += w * tar_p_pg_worse(y, h)
        else:
            total += w * tar_p_pg_better(y, h)
    return total


def tar_pols_pg(s, g):
    """The first-order paying ledger at *Pflegegrad* ``g``."""
    if s <= 0:
        return 0.0
    y = (s - 1) // 12
    total = tar_pols_pg(s - 1, g) * tar_p_pg_stay(y, g) + tar_pols_grad(s - 1, g)
    if g > 1:
        total += tar_pols_pg(s - 1, g - 1) * tar_p_pg_worse(y, g - 1)
    if g < 5:
        total += tar_pols_pg(s - 1, g + 1) * tar_p_pg_better(y, g + 1)
    return total


def tar_esc_pg(s, g):
    """The first-order **escalation** ledger, which the tariff annuity is valued on.

    Rolled as :func:`esc_pg` is.
    """
    if s <= 0:
        return 0.0
    y = (s - 1) // 12
    factor = (1.0 + leistungsdynamik()) ** (1.0 / 12.0)
    carried = tar_esc_pg(s - 1, g) * tar_p_pg_stay(y, g)
    if g > 1:
        carried += tar_esc_pg(s - 1, g - 1) * tar_p_pg_worse(y, g - 1)
    if g < 5:
        carried += tar_esc_pg(s - 1, g + 1) * tar_p_pg_better(y, g + 1)
    return factor * carried + tar_pols_grad(s - 1, g)


def tar_pols_if(s):
    """The first-order in-force count: active, deferred and paying together."""
    total = tar_pols_act(s)
    for g in range(1, 6):
        total += tar_pols_pg(s, g)
        for z in range(1, karenz_months() + 1):
            total += tar_pols_karenz(s, g, z)
    return total


def tar_pols_prem(s):
    """The first-order premium-paying units: in-term, less the waived paying grades.

    The waiver enters the **price**, not only the projection.
    """
    if age_at_entry() + s // 12 >= prem_end_age():
        return 0.0
    total = tar_pols_if(s)
    for g in range(1, 6):
        if waiver_flag(g):
            total -= tar_pols_pg(s, g)
    return total


def tar_pols_death(s):
    """First-order deaths in policy month ``s``, from every state: the *Beitragsrückgewähr*
    leg of the equivalence alone reads them."""
    y = s // 12
    total = tar_pols_act(s) * tar_p_act_death(s)
    for g in range(1, 6):
        in_grade = tar_pols_pg(s, g)
        for z in range(1, karenz_months() + 1):
            in_grade += tar_pols_karenz(s, g, z)
        total += in_grade * tar_p_pg_death(y, g)
    return total


def epv_benefits():
    """A: the expected present value of the *Pflegerente* on the first-order basis,
    ``sum_s v**s R sum_g pi_g tar_esc_pg(s, g)``."""
    total = 0.0
    for s in range(end_mth()):
        row = 0.0
        for g in range(1, 6):
            pct = benefit_pct(g)
            if pct > 0.0:
                row += pct * tar_esc_pg(s, g)
        total += disc_factor(s) * rente_mth() * row
    return total


def epv_prem_units():
    """U: the expected present value of the premium stream **in units of P**,
    ``sum v**s m tar_pols_prem(s)`` over the policy months an instalment is due in."""
    m = prem_mode_months()
    mult = m if m > 0 else 1
    total = 0.0
    for s in range(end_mth()):
        if premium_due_at(s):
            total += disc_factor(s) * mult * tar_pols_prem(s)
    return total


def epv_admin():
    """G: the expected present value of the per-policy administration cost, first order."""
    total = 0.0
    for s in range(end_mth()):
        total += (disc_factor(s) * admin_mth_pp() * tar_expense_infl_factor(s)
                  * tar_pols_if(s))
    return total


def epv_claim_expense():
    """C: the expected present value of the per-annuity-payment claims cost, first order."""
    total = 0.0
    for s in range(end_mth()):
        row = 0.0
        for g in range(1, 6):
            if waiver_flag(g):
                row += tar_pols_pg(s, g)
        total += disc_factor(s) * claim_expense_pp() * tar_expense_infl_factor(s) * row
    return total


def prem_net_level_pp():
    """The **net** level premium, ``epv_benefits() / epv_prem_units()``: benefits only.

    On today's tariff, on every point: a diagnostic, read by no cash flow.
    """
    return epv_benefits() / epv_prem_units()


def premium_mth_pp():
    """P: the level monthly gross *Beitrag* per policy, or the whole *Einmalbeitrag*.

    Of a policy in force, the guaranteed one it brings, :func:`premium_mth`: today's tariff
    is not consulted.  Of one issued at the valuation date or later, the point's own where
    it is given, and else struck by equivalence on the **first-order** bases at the
    *Rechnungszins*:

        P U = A + P D1 + P a1 + beta P U + G + C

    where ``a1`` is the *Zillmerung* allowance and ``D1`` the *Beitragsrückgewähr*, both in
    units of ``P``, so that

        P = (A + G + C) / [ U (1 - beta) - D1 - a1 ]

    times the *Risikozuschlag*.  Refused, naming the point, where the loadings and the
    *Beitragsrückgewähr* leave nothing of the premium for the benefit, where ``Pflege_DE_S``
    returns a negative one, and where the premium comes out at 0.
    """
    if duration_mth_init() > 0 or premium_mth() > 0.0:
        return premium_mth()
    permille = acq_permille() / 1000.0
    if prem_mode_months() == 0:
        a1 = permille
    else:
        a1 = permille * 12.0 * beitragssumme_years()
    d1 = 0.0
    if beitragsrueckgewaehr():
        for s in range(end_mth()):
            d1 += disc_factor(s) * prem_units_at(s) * tar_pols_death(s)
    numerator = epv_benefits() + epv_admin() + epv_claim_expense()
    denominator = epv_prem_units() * (1.0 - admin_prem_pct()) - d1 - a1
    if denominator <= 0.0:
        raise ValueError(f"point_id {point_id()}: degenerate premium equivalence: the "
                         f"loadings exceed the premium")
    p = rating_factor() * numerator / denominator
    if p <= 0.0:
        raise ValueError(f"point_id {point_id()}: the Beitrag is {p}, not above 0")
    return p


def check_net_cf_resid(t):
    """The cash flow statement's residual in month t.

    ``net_cf(t)`` less its reconstruction from the statement's own **published parts**,
    every one a column of :func:`result_cf`, the three ``claims`` kinds taken separately
    rather than from their total.  Zero everywhere.
    """
    return net_cf(t) - (premiums(t) - claims(t, ANNUITY) - claims(t, LAPSE)  # noqa: F821
                        - claims(t, DEATH) - expenses(t) - claim_expenses(t))  # noqa: F821


def check_net_cf():
    """True when the cash flow statement reconciles in every projected month.

    To ``roll_fwd_tol`` times the annuity a month of the whole point, ``policy_count() x
    R``, the size of the amounts it adds.
    """
    n = proj_len()
    tol = roll_fwd_tol() * max(policy_count() * max(rente_mth(), 1.0), 1.0)
    for t in range(n):
        if not abs(check_net_cf_resid(t)) <= tol:
            return False
    return True


def check_pols_roll_fwd_resid(t):
    """The in-force roll-forward residual in month t; zero everywhere.

    The count carried into month ``t + 1`` less what month t leaves of its own:
    ``pols_if_at(t + 1, BEF_NB) - [ pols_if(t) - deaths - lapses - pols_maturity(t) ]``.
    Lives leave **only** by death or surrender, and every move between the ledgers is
    internal; the three are rolled forward independently, so a life counted in two of them,
    or lost between two, leaves a residual here.
    """
    return pols_if_at(t + 1, BEF_NB) - (                             # noqa: F821
        pols_if(t) - pols_death(t) - pols_lapse(t) - pols_maturity(t))


def check_pols_roll_fwd():
    """True when the in-force roll-forward closes in every projected month.

    And the exits over the whole frame account for :func:`policy_count`: every policy in
    force at the valuation date, or issued after it, dies, surrenders or reaches
    :func:`omega_age`.
    """
    n = proj_len()
    tol = roll_fwd_tol() * max(policy_count(), 1.0)
    exits = 0.0
    for t in range(n):
        if not abs(check_pols_roll_fwd_resid(t)) <= tol:
            return False
        exits += pols_death(t) + pols_lapse(t) + pols_maturity(t)
    return abs(exits - policy_count()) <= tol


def check_states_resid(t):
    """The state-partition residual at the start of month t; zero everywhere.

    ``pols_act + sum_{g,z} pols_karenz + sum_g pols_pg + pols_dead_cum + pols_lapse_cum``
    less ``policy_count()``: the three ledgers and the exits since the point entered the
    books partition its policies in **every** month of cover.  Summed over the ledgers
    directly, so it catches opening shares that do not make a whole, a life counted in two
    grades and a *Karenz* cohort that graduates twice.  Zero outside cover, where nothing is
    counted.
    """
    if not is_active(t):
        return 0.0
    total = pols_act(t) + pols_dead_cum(t) + pols_lapse_cum(t)
    for g in range(1, 6):
        total += pols_pg(t, g)
        for z in range(1, karenz_months() + 1):
            total += pols_karenz(t, g, z)
    return total - policy_count()


def check_states():
    """True when the ledgers and the exits partition the point's policies in every month."""
    n = proj_len()
    tol = roll_fwd_tol() * max(policy_count(), 1.0)
    for t in range(n):
        if not abs(check_states_resid(t)) <= tol:
            return False
    return True


def check_waiver_resid(t):
    """The *Beitragsbefreiung* split residual in month t; zero everywhere.

    ``pols_prem(t) + pols_waived(t) - pols_in_term(t)``: the waiver **splits** the in-term
    policies, and neither loses one nor creates one.
    """
    return pols_prem(t) + pols_waived(t) - pols_in_term(t)


def check_waiver():
    """True when the waiver splits the in-term policies in every projected month."""
    n = proj_len()
    tol = roll_fwd_tol() * max(policy_count(), 1.0)
    for t in range(n):
        if not abs(check_waiver_resid(t)) <= tol:
            return False
    return True


def check_esc_ledger_resid(t):
    """The escalation-ledger residual in month t; zero everywhere.

    Without a *Leistungsdynamik* it is ``sum_g [ esc_pg(t, g) - pols_pg(t, g) ]``, the two
    recursions being the same.  With one it is the sum of the *negative* parts of those
    differences, for an escalated ledger can never fall below the lives it escalates.
    """
    total = 0.0
    for g in range(1, 6):
        gap = esc_pg(t, g) - pols_pg(t, g)
        if leistungsdynamik() == 0.0:
            total += gap
        else:
            total += min(gap, 0.0)
    return total


def check_esc_ledger():
    """True when the escalation ledger is no less than the head count in every projected
    month, and equal to it without a *Leistungsdynamik*."""
    n = proj_len()
    tol = roll_fwd_tol() * max(policy_count(), 1.0)
    for t in range(n):
        if not abs(check_esc_ledger_resid(t)) <= tol:
            return False
    return True


def check_prem_equiv_resid(s):
    """The discounted first-order imbalance of policy month ``s``; its **sum** is zero.

    ``v**s [ premium - benefit - expense ]`` on the tariff ledgers, both legs re-assembled
    month by month rather than taken from the closed form of :func:`premium_mth_pp`.  Single
    months are large and of both signs, so only the sum is an identity.  Zero where no
    equivalence was struck: on a policy in force, and where the point gives its premium.
    """
    if duration_mth_init() > 0 or premium_mth() > 0.0:
        return 0.0
    p0 = premium_mth_pp() / rating_factor()
    m = prem_mode_months()
    mult = m if m > 0 else 1
    prem_leg = p0 * mult * tar_pols_prem(s) if premium_due_at(s) else 0.0
    ben_leg = 0.0
    paying = 0.0
    for g in range(1, 6):
        pct = benefit_pct(g)
        if pct > 0.0:
            ben_leg += pct * tar_esc_pg(s, g)
            paying += tar_pols_pg(s, g)
    ben_leg = rente_mth() * ben_leg
    if beitragsrueckgewaehr():
        ben_leg += p0 * prem_units_at(s) * tar_pols_death(s)
    exp_leg = (admin_mth_pp() * tar_expense_infl_factor(s) * tar_pols_if(s)
               + claim_expense_pp() * tar_expense_infl_factor(s) * paying
               + admin_prem_pct() * prem_leg)
    if s == 0:
        if m == 0:
            exp_leg += p0 * (acq_permille() / 1000.0)
        else:
            exp_leg += p0 * (acq_permille() / 1000.0) * 12.0 * beitragssumme_years()
    return disc_factor(s) * (prem_leg - ben_leg - exp_leg)


def check_prem_equiv():
    """True when the gross premium closes the first-order equivalence.

    The sum of :func:`check_prem_equiv_resid` over the whole tariff horizon, to
    ``roll_fwd_tol`` times ``P U``, the size of the premium leg.  True where no equivalence
    was struck.
    """
    proj_len()
    if duration_mth_init() > 0 or premium_mth() > 0.0:
        return True
    tol = roll_fwd_tol() * max(premium_mth_pp() / rating_factor() * epv_prem_units(), 1.0)
    total = 0.0
    for s in range(end_mth()):
        total += check_prem_equiv_resid(s)
    return abs(total) <= tol


def result_cf():
    """Result table of cash flows, one row per month ``t = 0 .. proj_len() - 1``.

    Row 0 is the valuation month for every model point, so the frames of a block line up and
    sum row by row.  A point issued after the valuation date has zeros until its issue
    month.  The columns are ``Pflege_DE_S``'s: ``pols_act`` and ``pols_care`` split
    ``pols_if``, and ``pols_prem`` is the part of it that pays; ``net_cf`` is ``premiums``
    less the three ``claims`` columns, ``expenses`` and ``claim_expenses``; and
    ``liability_cf`` is its negative.
    """
    ts = list(range(proj_len()))
    return pd.DataFrame(                                             # noqa: F821
        {
            "pols_if": [pols_if(t) for t in ts],
            "pols_act": [pols_act(t) for t in ts],
            "pols_care": [pols_care(t) for t in ts],
            "pols_prem": [pols_prem(t) for t in ts],
            "premiums": [premiums(t) for t in ts],
            "claims_annuity": [claims(t, ANNUITY) for t in ts],      # noqa: F821
            "claims_lapse": [claims(t, LAPSE) for t in ts],          # noqa: F821
            "claims_death": [claims(t, DEATH) for t in ts],          # noqa: F821
            "expenses": [expenses(t) for t in ts],
            "claim_expenses": [claim_expenses(t) for t in ts],
            "net_cf": [net_cf(t) for t in ts],
            "liability_cf": [liability_cf(t) for t in ts],
        },
        index=pd.Index(ts, name="t"),                                # noqa: F821
    )


def result_states():
    """Result table of the state ledgers, flows and rates, one row per month as
    :func:`result_cf`'s are.

    ``Pflege_DE_S``'s columns: the five paying grades, the *Karenz* ledger and the flows
    between them, the two decrements out of the system, four annual rates and the
    instalment.
    """
    ts = list(range(proj_len()))
    gs = list(range(1, 6))
    zs = list(range(1, karenz_months() + 1))
    return pd.DataFrame(                                             # noqa: F821
        {
            "pols_pg1": [pols_pg(t, 1) for t in ts],
            "pols_pg2": [pols_pg(t, 2) for t in ts],
            "pols_pg3": [pols_pg(t, 3) for t in ts],
            "pols_pg4": [pols_pg(t, 4) for t in ts],
            "pols_pg5": [pols_pg(t, 5) for t in ts],
            "pols_karenz": [sum([pols_karenz(t, g, z) for g in gs for z in zs])
                            for t in ts],
            "pols_entry": [sum([pols_entry(t, g) for g in gs]) for t in ts],
            "pols_grad": [sum([pols_grad(t, g) for g in gs]) for t in ts],
            "pols_reactiv": [pols_reactiv(t) for t in ts],
            "pols_death": [pols_death(t) for t in ts],
            "pols_lapse": [pols_lapse(t) for t in ts],
            "mort_rate": [mort_rate(t) for t in ts],
            "mort_rate_care_pg5": [mort_rate_care(t, 5) for t in ts],
            "inc_rate": [inc_rate(t) for t in ts],
            "lapse_rate": [lapse_rate(t) for t in ts],
            "premium_pp": [premium_pp(t) for t in ts],
        },
        index=pd.Index(ts, name="t"),                                # noqa: F821
    )


# ---------------------------------------------------------------------------
# References

data = ("Interface", ("..", "Data"), "auto")

idx = 0

# The codes of pols_if_at's timing, claims' kind and the sex of a table row.
BEF_NB = 0

BEF_DECR = 1

AFT_DECR = 2

ANNUITY = 0

LAPSE = 1

DEATH = 2

ALL = 3

M = 0

F = 1

# The contract proj_len accepts, and the caches of the compiled model are sized by.
age_at_entry_min = 18

age_at_entry_max = 75

omega_age_max = 110

karenz_months_max = 12

math = ("Module", "math")

pd = ("Module", "pandas")
