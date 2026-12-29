# modelx: pseudo-python
# This file is part of a modelx model.
# It can be imported as a Python module, but functions defined herein
# are model formulas and may not be executable as standard Python.

"""The by-policy projection of the :mod:`~.BU_DE_SEC` model; holds all formulas.

The Space is parameterized by ``idx``, the position of a model point in the table and in
every :mod:`~.BU_DE_SEC.Data` vector, as ``basiclife.BasicTerm_SC`` is: ``Projection[6]``
is an ItemSpace projecting the table's seventh row, model point 7, in claim at the valuation
date, and :func:`point_id` is its label::

    >>> Projection[6].result_cf()          # one row per month from the valuation date
    >>> Projection[6].result_states()      # the transitions, rates and amounts behind it
    >>> Projection[6].point_id()           # 7, the row's point_id

This is :mod:`~.BU_DE_S` taught to run a group of policies in force at a valuation date, as
lifelib's ``basiclife.BasicTerm_SE`` extends ``basiclife.BasicTerm_S``, and then made to
compile, as ``basiclife.BasicTerm_SC`` is made from ``basiclife.BasicTerm_S``.
:mod:`~.BU_DE_S` can open a policy part-way through its term already, all of it active or
all of it in one claim; here a point in force opens with a share of its policies in every
state, and a policy may also be issued after the valuation date. A formula of
:mod:`~.BU_DE_S` is rewritten where it depends on where the projection starts, where it must
answer for a month outside cover, or where C cannot run what it holds, its lists of claims
above all; every other is :mod:`~.BU_DE_S`'s own.
``products/berufsunfaehigkeit/model-sec.md`` lists the rewritten cells with the reason for
each, and :mod:`~.BU_DE_S`'s docstrings argue the product: the premium derived from a stated
first-order basis, the ledgers and the order of a month's events, the § 174 run-off, the
unisex tariff, what the contract does not pay and the modules that are off.

.. rubric:: Input data

Inputs are **external files**: plain CSVs living in the model folder's parent directory,
``products/berufsunfaehigkeit/``, read at run time rather than stored inside the model. The
model folder therefore holds nothing but formulas — no ``_data/``, no IOSpec, no embedded
values — so a diff of the model shows logic changes only, and an input can be edited or
swapped without rewriting the model. The consequence worth knowing: **the model is not
portable on its own.** Copying the ``BU_DE_SEC`` folder without its parent's CSVs produces a
model that reads and then fails on first evaluation.

No cell here but :func:`model_point`, a reporting cell, reads a DataFrame, and the label
accessors read through it. Every other reads :mod:`~.BU_DE_SEC.Data`'s vectors and arrays,
one element at a time: a model point's attribute at its position,
``data.entry_age()[idx]``, a table at the integers that key it. ``Data``'s docstring lists
the files, the vectors and what is checked.

.. rubric:: Naming

Cells names follow lifelib's ``basiclife.BasicTerm_S`` and :mod:`~.BU_DE_S`. What running
in force adds is named as ``basiclife.BasicTerm_SE`` names it: ``policy_count``,
``pols_new_biz``, ``pols_if_at`` with its ``BEF_NB`` timing, and ``is_active``;
:func:`duration_mth_init`, :func:`t_entry` and :func:`end_mth` are this library's. What is
carried into the valuation date ends ``_init``. The first-order pricing run keeps
:mod:`~.BU_DE_S`'s ``_first``. A cell of the claims says which of them it holds: ``_coh``
those of one onset, ``_year`` those in one claim year, ``_paid`` those past the
*Karenzzeit*. ``pols_dis`` counts lives, and ``dis_val`` is those lives times the monthly
*BU-Rente* each is on, as :func:`runoff_val` is for the run-off.

``occ_factor`` and ``risk_factor`` are **not two spellings of the same thing**:
:func:`occ_factor` loads the *inception rate*, and so moves every claim and every decrement;
:func:`risk_factor` loads the *Bruttobeitrag* alone. And ``pols_prem`` is not ``pols_if``:
a life in claim past the *Karenzzeit* pays no premium.

.. rubric:: Two clocks

``t`` counts months from the **valuation date**, 0-based: ``t = 0`` is the valuation month
for every model point, however old the policy, period ``t`` runs from time ``t`` to time
``t + 1``, and the frame is ``t = 0 .. proj_len() - 1``. Row ``t`` is the same month for
every point, so the frames of a block line up and sum row by row.

``duration_mth(t)`` counts **policy months** from issue: ``duration_mth_init() + t``, where
:func:`duration_mth_init`, read from the model point, is the policy months begun before the
valuation date, so that month 0 is the first to begin on it or after it. It is 120 for a
policy whose tenth anniversary is the valuation date or less than a month ahead, 121 for one
whose tenth anniversary was two weeks before it, 0 for one issued on it and ``-k`` for one
issued ``k`` months later. Everything contractual reads this clock: :func:`age` and
:func:`policy_year`, and through them every rate, the *Beitragsdynamik*, the
*Leistungsendalter* and the end of cover; the instalment cycle of the payment frequency,
which starts at issue; and the claims, whose ``onset`` is a policy month. The first-order
pricing run knows the policy month alone, ``s``, and starts at issue. Nothing in this
product inflates or follows a calendar, so no rate and no amount reads ``t`` itself.

.. rubric:: Counts

``pols_if(t)`` is the count that weights row ``t``: ``pols_if_at(t, BEF_DECR)``, the count
carried in from ``t - 1`` (``BEF_NB``) plus the month's new business, :func:`pols_new_biz`,
before the month's decrements. A point in force at the valuation date opens with
:func:`pols_if_init`, its ``policy_count``; one issued at or after it opens with none, and
takes its ``policy_count`` as new business in its issue month, every policy active. Three
ledgers hold where the policies are: :func:`pols_actv`, *aktiv*; :func:`pols_dis`, in claim;
and :func:`pols_runoff`, in the three months a claim is still paid after it has ended.
Nothing is counted outside cover (:func:`is_active`): before issue every count, and so every
cash flow, is zero, and the survivors of the last covered month leave each ledger as
:func:`pols_maturity`, paid nothing.

Death and lapse are the **only** exits before that. Inception, recovery and reactivation are
transfers between the ledgers and do not appear in the count's own roll-forward, which is
why :func:`pols_if` is built from the exits and :func:`check_states` then compares it with
the three ledgers.

.. rubric:: What a policy in force brings with it

Today's basis would give wrong what a policy in force carries into the valuation date, so
it is read from the inputs. :func:`gross_prem_ann` is its guaranteed *Bruttobeitrag*, struck
at issue on the basis of that day: a new *Rechnungszins*, a new first-order load or a new
table reprices new business and moves no premium already guaranteed, and no cell of the
first-order run is read for a policy in force. :func:`freq_load` is the
*Ratenzahlungszuschlag* it was written with. Both that premium and :func:`bu_rente_mth` are
given before the increases of the *Beitragsdynamik*, which :func:`dyn_factor` counts from
issue.

What of that premium is billed is a declaration, and holds for a policy year:
:func:`prem_zahl_ratio` is :func:`beitragsverrechnung_init` to the end of the year under way
at the valuation date (:func:`is_opening_year`) and :func:`beitragsverrechnung`, today's,
from the next anniversary on. What is to come besides a policy in force meets as a new one
does, at today's rates and costs.

The rest is where its policies are. A group of policies part-way through their term is not
all active: some are in claim, since different months and on different *BU-Renten*, and some
have recovered and are still paid. :func:`pols_actv_init` is the active share,
*inforce_claims_sec.csv* gives the share in claim at each claim duration, and
*inforce_runoff_sec.csv* the share in each month of the run-off, each with the *BU-Rente* it
is paid. They are shares of one count and sum to 1; a single policy whose state is known is
a share of 1. ``policy_count`` alone scales them.

.. rubric:: The claims, by onset and claim year

How a claim runs off depends on how long it has run: the reactivation rate and the
disabled-lives mortality are select on the claim year, and the *BU-Rente* rises on each
anniversary of the onset. :mod:`~.BU_DE_S` carries a list of the claims by duration and
shifts it every month. Here a group of claims is found by two numbers that do not change
from month to month: ``onset``, the policy month at whose end it began, and ``cy``, the
claim year it is in. :func:`pols_dis_coh` is its count as it enters that claim year.
:func:`pols_dis_year` is a month's claims in one claim year, twelve onsets, each times its
survival since; in any month the twelve face one rate, so one running product serves them.

Past the tenth claim year only the anniversary still matters, for the table's eleventh row
is the ultimate. So the claims that enter their twelfth year, or a later one, are counted
with those that enter their eleventh in the same month: from there on both meet the same
rates and the same increases. The sum is exact, and it is why a *Karenzzeit* may not run
past claim year 10.

.. rubric:: Codes

What :mod:`~.BU_DE_S` spells as text, a timing or a kind, is here an int Reference, so that
every cell takes and returns C numbers. A call site reads as it did, less the quotes:
``claims(t, BU_RENTE)``.

=============  =====  ==============================================================
Reference      Value  Meaning
=============  =====  ==============================================================
BEF_NB         0      :func:`pols_if_at`: the count carried in from month t - 1
BEF_DECR       1      :func:`pols_if_at`: that count plus month t's new business,
                      ``BU_DE_S``'s ``BEG``
AFT_DECR       2      :func:`pols_if_at`: after deaths, lapses and the expiry,
                      ``BU_DE_S``'s ``END``
BU_RENTE       0      :func:`claims`: the annuity
REINTEGRATION  1      :func:`claims`: the *Wiedereingliederungshilfe*
LAPSE          2      :func:`claims`: zero, no *Rueckkaufswert* is modelled
UNPAID         0      :func:`pols_dis_year`: the claims inside the *Karenzzeit*
PAID           1      :func:`pols_dis_year`: those past it
ALL            3      :func:`claims`: the three kinds together, ``BU_DE_S``'s
                      ``claims(t)``; and :func:`pols_dis_year`: both parts
=============  =====  ==============================================================

.. rubric:: Reporting cells

:func:`model_point`, the label accessors, which return the model point's text as the table
spells it, and the two reports, :func:`result_cf` and :func:`result_states`, return Python
values, for a reader and for the comparison with :mod:`~.BU_DE_S`. No cell but these calls
them, so they stay Python when the model compiles, and every other cell returns a C
``bint``, ``long long`` or ``double``.

.. rubric:: Symbols

=========================  ================================  ============================
Notes symbol               Cells                             Meaning
=========================  ================================  ============================
(none)                     point_id()                        The model point's label
(none)                     policy_count()                    Policies the point stands for
(none)                     duration_mth_init()               Policy months begun before
                                                             the valuation date
u(t)                       duration_mth(t)                   Policy month at t
(none)                     end_mth()                         Policy month cover ends at
n                          proj_len()                        Months from the valuation
                                                             date to the end of cover
(none)                     t_entry()                         First month on the books
(none)                     is_active(t)                      Whether t is inside cover
(none)                     is_opening_year(t)                Whether t is in the policy
                                                             year under way at the
                                                             valuation date
(none)                     basis_ok()                        Whether the References can
                                                             be run on
y(t)                       policy_year(t)                    Policy year containing t
x(t)                       age(t)                            Attained age, ALB
(none)                     age_first(s),                     The same in the pricing run
                           policy_year_first(s)
z                          (the claim duration)              Months since the onset
(none)                     claim_year(z)                     Claim year containing z
k                          (the run-off slot)                Months into the § 174 run-off
R                          bu_rente_mth()                    Agreed monthly BU-Rente
R(t)                       bu_rente_pp(t)                    Insured BU-Rente at t
K                          karenz_months()                   Karenzzeit, months
g_L                        leistungsdyn_rate()               Leistungsdynamik p.a.
g_B                        beitragsdyn_rate()                Beitragsdynamik p.a.
(1 + g_B)^(y-1)            dyn_factor(t)                     Beitragsdynamik factor at t
theta                      prem_zahl_ratio(t),               Zahlbeitrag / Bruttobeitrag,
                           beitragsverrechnung(),            today's, and as the policy
                           beitragsverrechnung_init()        year under way opened on it
rho                        risk_factor()                     Risikozuschlag on the premium
phi                        freq_load(), freq_load_init()     Ratenzahlungszuschlag, and as
                                                             fixed at issue
M                          prem_mode_months()                Months between instalments
kappa                      occ_factor()                      Occupational loading
alpha                      accept_factor                     Anerkennungsquote factor
upsilon                    au_uplift()                       AU-Klausel inception uplift
P                          prem_gross_level_pp()             Level annual Bruttobeitrag
(none)                     prem_gross_ann_pp(t)              Annual Bruttobeitrag at t
(none)                     prem_due(t)                       1 in a payment month, else 0
P_b(t)                     prem_gross_pp(t)                  Bruttobeitrag instalment
P_z(t)                     prem_zahl_pp(t)                   Zahlbeitrag instalment
(1 - theta) P_b(t)         surplus_credit_pp(t)              Beitragsverrechnung instalment
BS_unit                    beitragssumme_unit()              Beitragssumme per 1 EUR p.a.
i(x)                       inc_rate_at_age(x),               Table inception rate
                           inc_rate_base(t)
i(x) kappa alpha upsilon   inc_rate(t)                       Composed annual inception rate
i_m(t)                     inc_rate_mth(t)                   The same, monthly
r(z)                       recov_rate(z)                     Annual reactivation rate
r_m(z)                     recov_rate_mth_year(cy)           The same, monthly
q^a(x)                     mort_rate(t)                      Annual active-lives mortality
q^a_m(t)                   mort_rate_mth(t)                  The same, monthly
q^i_m(t, z)                mort_rate_dis_mth_year(x, cy)     Monthly disabled-lives
                                                             mortality
w(y)                       lapse_rate(t)                     Annual Stornoquote
w_m(t)                     lapse_rate_mth(t)                 The same, monthly
lambda_i .. lambda_a       inc_load_first ..                 The four first-order loads
v^t                        disc_first(s)                     Rechnungszins discount factor
(1 - q^i_m)(1 - r_m)       dis_surv_mth(x, cy),              Survival in claim, a month
                           dis_surv_year(onset, cy)          and to the claim year's end
l_a(t)                     pols_actv(t), pols_actv_init()    Aktiv, start of month t, and
                                                             its share at t = 0
l_d(t, z)                  pols_dis_coh(onset, cy),          In claim: of one onset, as it
                           pols_dis_year(t, cy, part)        enters a claim year; in one
                                                             claim year at t
(sum over z)               pols_dis(t)                       The whole claim ledger
(sum over z > K)           pols_dis_paid(t)                  The claims in payment
l_d(t, z) R_p(t, z)        dis_val_coh(onset, cy),           The same, times the BU-Rente
                           dis_val_year(t, cy, part),        each is on
                           dis_val_paid(t)
l_r(t, k)                  pols_runoff_slot(t, k)            § 174 run-off slot k
V_r(t, k)                  runoff_val(t, k),                 The same, times its BU-Rente,
                           runoff_value_in(t)                and what enters it
(sum over k)               pols_runoff(t)                    The whole run-off ledger
L(t)                       pols_if(t)                        In force at the start of t
(none)                     pols_if_at(t, timing)             The count at three instants
(L(0))                     pols_if_init()                    In force at the valuation
                                                             date
(none)                     pols_new_biz(t)                   Policies issued in month t
L_p(t)                     pols_prem(t)                      Premium-paying count
(none)                     pols_inception(t)                 Aktiv -> in claim
(none)                     pols_recovery(t)                  Claim terminations into run-off
(none)                     pols_reactivation(t)              Run-off completions to aktiv
(none)                     pols_death(t)                     Deaths out of all three ledgers
(none)                     pols_lapse(t)                     Lapses, from pols_actv only
(none)                     pols_maturity(t),                 Survivors of the last covered
                           pols_maturity_actv(t),            month, in all and by ledger
                           pols_maturity_dis(t),
                           pols_maturity_runoff(t)
(the pricing run)          pols_actv_first(s),               The same on the first-order
                           pols_inception_first(s),          basis, by policy month from
                           pols_prem_first(s),               issue: the counts
                           pols_if_first(s),
                           pols_dis_first(s),
                           pols_dis_paid_first(s),
                           dis_val_paid_first(s)
(the pricing run)          dis_surv_first_mth(x, cy),        Its claims, by onset and by
                           dis_surv_year_first(onset, cy),   claim year
                           pols_dis_coh_first(onset, cy),
                           dis_val_coh_first(onset, cy),
                           dis_val_year_first(s, cy, part),
                           pols_dis_year_first(s, cy, part)
(the pricing run)          pols_recovery_first(s),           Its run-off
                           runoff_value_in_first(s),
                           pols_runoff_slot_first(s, k),
                           runoff_val_first(s, k)
premiums(t)                premiums(t)                       Gross Bruttobeitrag income
surplus_credit(t)          surplus_credit(t)                 Beitragsverrechnung returned
claims_bu_rente etc.       claims(t, kind)                   Benefit outgo by kind
expenses(t)                expenses(t)                       Acquisition and administration
claim_expenses(t)          claim_expenses(t)                 Leistungsbearbeitungskosten
net_cf(t)                  net_cf(t)                         Net cash flow, income positive
liability_cf(t)            liability_cf(t)                   The same, outgo positive
=========================  ================================  ============================

.. rubric:: Sign convention

:func:`net_cf` is **income positive** — the *Bruttobeitrag* in, the *Beitragsverrechnung*,
claims and expenses out — the library-wide sign, and :func:`liability_cf` publishes the same
stream outgo-positive, ``-net_cf(t)`` exactly.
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
    """The *Eintrittsalter*: age last birthday at inception, not at the valuation date.

    Age last birthday advancing at the **policy anniversary** rather than the birthday
    **[std]** — the model carries no dates, so :func:`age` steps every twelfth policy month
    from here.  An implementation on real dates carries a fractional offset of at most one
    year.
    """
    return int(data.entry_age()[idx])                                # noqa: F821


def sex():
    """The insured's sex, as the table spells it.  **Reporting only — it must not price.**

    Sex-differentiated premiums and benefits have been unlawful in Germany for contracts
    written from 21 December 2012, and the shipped decrement tables are unisex, so nothing
    in this model reads this cell.  Model points 1 and 2 differ in this attribute alone, and
    their frames are identical.
    """
    return model_point()["sex"]


def berufsgruppe():
    """The occupational rating class, BG1 - BG5, as the table spells it.

    A reporting cell: the projection reads ``Data.occ_factor``, the class's row of
    *occupation_table.csv*.
    """
    return model_point()["berufsgruppe"]


def occ_factor():
    """kappa: the occupational loading on the **inception rate**, from the table.

    BG1 1.00 (the reference class) to BG5 4.50.  It multiplies :func:`inc_rate_base` and
    therefore reaches the premium only through the equivalence — it is **not** the
    *Risikozuschlag*, which loads the premium alone and leaves the claims untouched.
    Because the flat administration and assessment costs do not scale with the risk, a
    model point three times the anchor's inception rate carries a premium slightly
    **below** three times the anchor's.
    """
    return float(data.occ_factor()[idx])                             # noqa: F821


def bu_rente_mth():
    """R: the agreed monthly *BU-Rente* at inception, in euros.

    The product's only substantive benefit, and on a policy in force too the amount before
    the increases of the *Beitragsdynamik*, which are :func:`dyn_factor`'s: where they did
    not all come, the amount insured in month 0 divided by it.  Subject in the market to an
    *Angemessenheitsgrenze* capping it at 60-70 % of gross income, which is an underwriting
    rule rather than a projection parameter and is not modelled.
    """
    return float(data.bu_rente_mth()[idx])                           # noqa: F821


def cover_end_age():
    """The *Endalter*: the attained age at which the *Versicherungsdauer* ends.

    Cover ceases here, so the last projected month is the last month of attained age
    ``cover_end_age() - 1``.  It is the market's dominant premium lever, because the
    inception rate accelerates from the mid-forties and cutting the *Endalter* removes
    the most expensive years of cover.
    """
    return int(data.cover_end_age()[idx])                            # noqa: F821


def benefit_end_age():
    """The *Leistungsendalter*: the attained age at which the *Leistungsdauer* ends.

    A **separate contractual term** from :func:`cover_end_age` and not a synonym: model
    point 9 carries cover to 67 and benefit to 63, so a claim incepting at 62 is paid for
    one year while the premium runs for five more.  From this age the *BU-Rente* and the
    claim-maintenance cost are zero and **the disabled mass is held rather than deleted**,
    so both state identities still close.
    """
    return int(data.benefit_end_age()[idx])                          # noqa: F821


def karenz_months():
    """K: the *Karenzzeit* — the agreed deferment of **payment**, in months.

    Not the six-month *Prognosezeitraum*, which is part of the *definition* of
    *Berufsunfaehigkeit*; the *Karenzzeit* defers payment on a BU already established.
    Claims at duration ``z <= K`` are *berufsunfaehig*, are **not** paid, and **still
    pay premium**, because the *Beitragsbefreiung* runs with the benefit **[std]**.
    """
    return int(data.karenz_months()[idx])                            # noqa: F821


def leistungsdyn_rate():
    """g_L: the *Leistungsdynamik* — annual escalation of the *BU-Rente* **in payment**.

    Steps on each anniversary of the **onset**, not of the policy.  Compounding 2 % over
    a claim that can run thirty years raises the final payment to about 1.70x the first.
    """
    return float(data.leistungsdyn_rate()[idx])                      # noqa: F821


def premium_form():
    """The premium form, ``level`` or ``dynamik``, as the table spells it: a reporting cell.

    ``level`` is a *Bruttobeitrag* guaranteed flat for the whole term.  ``dynamik`` is the
    *Beitragsdynamik*: premium and insured *BU-Rente* escalate together at
    :func:`beitragsdyn_rate` on each policy anniversary, and the whole escalating stream
    is priced by one equivalence at inception.  That is internally consistent but is
    **not** the German market's practice, which prices each increment at the attained age
    reached, so a given increase buys less than proportional cover; the direction is
    recorded rather than corrected.  ``Data.beitragsdyn_rate`` checks it.
    """
    return model_point()["premium_form"]


def beitragsdyn_rate():
    """g_B: the **effective** *Beitragsdynamik* rate, net of declined increases.

    Zero on the ``level`` form.  Folding take-up into an effective rate — a policyholder
    accepting two increases in three is represented by a lower rate — is the honest
    treatment of an option whose decline behaviour no source quantifies, and it keeps the
    equivalence acyclic.
    """
    return float(data.beitragsdyn_rate()[idx])                       # noqa: F821


def prem_mode():
    """The payment frequency, as the table spells it.

    A reporting cell: the projection reads ``Data.prem_mode_months`` and ``Data.freq_load``,
    the frequency's row of *freq_loading_table.csv*.
    """
    return model_point()["prem_mode"]


def prem_mode_months():
    """M: the number of months between premium instalments — 12, 6, 3 or 1.

    A premium falls in month ``t`` when ``duration_mth(t)`` is a multiple of it, so on
    the anchor cell one falls every month and on model point 4 one falls in months
    0, 12, 24, ... and is twelve times as large.  Carrying the frequency as a parameter
    rather than smoothing it is the whole reason this model runs on a monthly grid.
    """
    return int(data.prem_mode_months()[idx])                         # noqa: F821


def freq_load():
    """phi: the *Ratenzahlungszuschlag* on the tariff premium **[std]**.

    1.00 annual, 1.02 half-yearly, 1.03 quarterly, 1.05 monthly, by today's table.  It loads
    the *Bruttobeitrag* and the *Beitragsverrechnung* **together**, so
    :func:`prem_zahl_ratio` stays exactly the ratio the tariff quotes and the loading
    is invisible in the *Brutto* / *Zahl* split.  On a policy in force it is
    :func:`freq_load_init`, the one its premium was guaranteed with, whatever today's table
    charges.
    """
    if duration_mth_init() > 0:
        return freq_load_init()
    return float(data.freq_load()[idx])                              # noqa: F821


def freq_load_init():
    """The *Ratenzahlungszuschlag* multiplier a policy in force was written with; 0 on any
    other."""
    return float(data.freq_load_init()[idx])                         # noqa: F821


def gross_prem_ann():
    """The annual *Bruttobeitrag* given for the point, in euros.

    On a policy in force, **the one it is guaranteed**: struck at issue, on the basis of
    that day, before the *Risikozuschlag*, the *Ratenzahlungszuschlag* and the increases of
    the *Beitragsdynamik*.  On any other, an override of the tariff's, and **0 means derive
    by equivalence**.  A real tariff would read the premium off a rate card; no German BU
    rate card of any kind was obtained for this library, so the derivation is the default
    and the override is the exception.
    """
    return float(data.gross_prem_ann()[idx])                         # noqa: F821


def beitragsverrechnung():
    """theta: the *Zahlbeitrag* / *Bruttobeitrag* ratio declared today, held constant
    **[std]**.

    A policy in force has its share of today's surplus as a new one has, from its next
    anniversary on: a declaration holds for a policy year, and the one under way keeps
    :func:`beitragsverrechnung_init`.  0.70 on almost every shipped model point, against a
    recalled market range of 0.50 - 0.80.  This is the *Beitragsverrechnung*: the
    anticipated *Ueberschuss* credited against the premium in advance under § 153 VVG
    through § 176, with the MindZV risk-result minimum allocation behind it.  Holding it
    constant is the model's single largest discretionary assumption; the insurer may reduce
    the credit as far as the *Bruttobeitrag* and no further, and across the recalled range
    collected premium moves by more than 40 % either way.
    """
    return float(data.beitragsverrechnung()[idx])                    # noqa: F821


def beitragsverrechnung_init():
    """The *Zahlbeitrag* / *Bruttobeitrag* ratio the policy year under way at the valuation
    date is billed at; 0 on a policy not in force.

    The declaration that year opened on, whatever has been declared since.
    """
    return float(data.beitragsverrechnung_init()[idx])               # noqa: F821


def risk_factor():
    """rho: the *Risikozuschlag* — a multiplier on the *Bruttobeitrag* **and nothing else**.

    1 at the *Normaltarif*, 1.25 for a surcharge of 25 per cent.  It prices an individually
    assessed impairment that the base inception table does not carry, and which this model
    does not carry either, so the loaded contract is projected above its own modelled cost.
    Contrast :func:`occ_factor`, which loads the inception rate and so moves every claim and
    every decrement.
    """
    return float(data.risk_factor()[idx])                            # noqa: F821


def au_klausel():
    """Whether the *AU-Klausel* is elected.

    The clause pays on a certificate of six months' *Arbeitsunfaehigkeit* without a BU
    determination.  Carried as machinery whose effect runs entirely through
    :func:`au_uplift`, which ships at 1.00 everywhere, so the switch is demonstrably inert
    until a user supplies a number.
    """
    return bool(data.au_klausel()[idx] != 0)                         # noqa: F821


def au_uplift():
    """upsilon: the inception uplift when the *AU-Klausel* is on; 1.00 when it is off.

    **Shipped at 1.00 everywhere** — no source in this library's corpus quantifies what
    the clause adds to the incidence, and inventing a loading would be worse than leaving
    the machinery visibly inert.  It is one of the three multipliers composed into
    :func:`inc_rate` and the only one that can be switched off by a model point column.
    """
    uplift = float(data.au_uplift()[idx])                            # noqa: F821
    return uplift if au_klausel() else 1.0


def wiedereingliederung_months():
    """The *Wiedereingliederungshilfe*, expressed in monthly *Renten*; 0 switches it off.

    Paid on the **completion** of the run-off, so a life that dies inside the run-off
    never returns to work and is paid nothing.  Paying it on every recovery instead
    overstates it, and the difference is exactly the run-off's own mortality.
    """
    return int(data.wiedereingliederung_months()[idx])               # noqa: F821


def policy_count():
    """The number of policies the model point stands for, its ``policy_count`` column.

    A point in force at the valuation date counts the policies in force then, whatever state
    each is in, before any month-0 event; any other point counts the policies it issues.
    Either way the count enters the projection once: as :func:`pols_if_init` for the first,
    as :func:`pols_new_biz` in the issue month for the second.
    """
    return float(data.policy_count()[idx])                           # noqa: F821


def pols_if_init():
    """Policies in force at the valuation date, before any month-0 event.

    ``policy_count()`` for a point already in force at ``t = 0``, and 0 for one issued at or
    after it, whose policies enter through :func:`pols_new_biz`, as in
    ``basiclife.BasicTerm_SE``.
    """
    return policy_count() if duration_mth_init() > 0 else 0.0


def pols_actv_init():
    """The share of the policies in force at the valuation date that is *aktiv*; 0 on a
    policy not in force.

    The rest is in claim or in the § 174 run-off, by the shares of *inforce_claims_sec.csv*
    and *inforce_runoff_sec.csv*: ``Data`` refuses three that do not sum to 1.
    """
    return float(data.pols_actv_init()[idx])                         # noqa: F821


# ==========================================================================
# The two clocks


def basis_ok():
    """True once every Reference holds a number the formulas can run on.

    One that does not is refused by name, on every point alike, before anything is
    projected: :func:`proj_len` reads this first, and every report and check reads
    :func:`proj_len` first.  A NaN would otherwise run through to the cash flows without a
    word, and a check would have to find it; and so would a load or a *Rechnungszins* given
    in per cent, which the bounds of 10 and 0.2 refuse.
    """
    if not (accept_factor >= 0.0 and accept_factor <= 1.0):          # noqa: F821
        raise ValueError(f"accept_factor must be a number from 0 to 1, not "
                         f"{float(accept_factor)}")                  # noqa: F821
    if not (inc_load_first >= 0.0 and inc_load_first <= 10.0):       # noqa: F821
        raise ValueError(f"inc_load_first must be a number from 0 to 10, not "
                         f"{float(inc_load_first)}")                 # noqa: F821
    if not (recov_load_first >= 0.0 and recov_load_first <= 10.0):   # noqa: F821
        raise ValueError(f"recov_load_first must be a number from 0 to 10, not "
                         f"{float(recov_load_first)}")               # noqa: F821
    if not (mort_dis_load_first >= 0.0                               # noqa: F821
            and mort_dis_load_first <= 10.0):                        # noqa: F821
        raise ValueError(f"mort_dis_load_first must be a number from 0 to 10, not "
                         f"{float(mort_dis_load_first)}")            # noqa: F821
    if not (mort_actv_load_first >= 0.0                              # noqa: F821
            and mort_actv_load_first <= 10.0):                       # noqa: F821
        raise ValueError(f"mort_actv_load_first must be a number from 0 to 10, not "
                         f"{float(mort_actv_load_first)}")           # noqa: F821
    if not (rechnungszins >= 0.0 and rechnungszins <= 0.2):          # noqa: F821
        raise ValueError(f"rechnungszins must be a number from 0 to 0.2, not "
                         f"{float(rechnungszins)}")                  # noqa: F821
    if not (acq_rate >= 0.0 and acq_rate <= 1.0):                    # noqa: F821
        raise ValueError(f"acq_rate must be a number from 0 to 1, not "
                         f"{float(acq_rate)}")                       # noqa: F821
    if not (admin_prem_rate >= 0.0 and admin_prem_rate <= 1.0):      # noqa: F821
        raise ValueError(f"admin_prem_rate must be a number from 0 to 1, not "
                         f"{float(admin_prem_rate)}")                # noqa: F821
    if not (admin_flat_ann >= 0.0                                    # noqa: F821
            and admin_flat_ann - admin_flat_ann == 0.0):             # noqa: F821
        raise ValueError(f"admin_flat_ann must be a number, 0 or more, not "
                         f"{float(admin_flat_ann)}")                 # noqa: F821
    if not (claim_assess_cost >= 0.0                                 # noqa: F821
            and claim_assess_cost - claim_assess_cost == 0.0):       # noqa: F821
        raise ValueError(f"claim_assess_cost must be a number, 0 or more, not "
                         f"{float(claim_assess_cost)}")              # noqa: F821
    if not (claim_maint_cost_mth >= 0.0                              # noqa: F821
            and claim_maint_cost_mth - claim_maint_cost_mth == 0.0):  # noqa: F821
        raise ValueError(f"claim_maint_cost_mth must be a number, 0 or more, not "
                         f"{float(claim_maint_cost_mth)}")           # noqa: F821
    if not (roll_fwd_tol >= 0.0 and roll_fwd_tol <= 1.0):            # noqa: F821
        raise ValueError(f"roll_fwd_tol must be a number from 0 to 1, not "
                         f"{float(roll_fwd_tol)}")                   # noqa: F821
    if not (runoff_months >= 1 and runoff_months <= 11               # noqa: F821
            and runoff_months % 1 == 0):                             # noqa: F821
        raise ValueError(f"runoff_months must be a whole number of months from 1 to 11, "
                         f"not {float(runoff_months)}")              # noqa: F821
    return True


def end_mth():
    """The policy month at which cover ends, ``12 x (cover_end_age() - entry_age())``.

    ``BU_DE_S``'s ``first_len()``, the length of the first-order pricing run, and its frame
    counted from issue; :func:`proj_len` counts from the valuation date instead.  The last
    covered month is ``end_mth() - 1``, the last month of attained age
    ``cover_end_age() - 1``.
    """
    return 12 * (cover_end_age() - entry_age())


def proj_len():
    """n: the **number of projected months**, from the valuation date to the end of cover.

    ``end_mth() - duration_mth_init()``: 444 for the anchor cell issued at ``t = 0``, 264
    for model point 6, the same contract fifteen years on, and 447 for the anchor cell
    issued three months after the valuation date.  The frame is ``t = 0, 1, ...,
    proj_len() - 1``; ``proj_len()`` is its exclusive end and the row count of
    :func:`result_cf`.  Nothing is payable at the end: a claim still in payment at the
    horizon simply stops.

    It refuses, raising ``ValueError``, a Reference the formulas cannot run on
    (:func:`basis_ok`) and, naming the point:

    * one whose cover ended at or before the valuation date, which an in-force extract
      should not carry;
    * one the contract does not issue: an *Eintrittsalter* below ``entry_age_min``, 15, or
      an *Endalter* above ``cover_end_age_max``, 67 (``product-spec.md``);
    * one with policies in a month of the § 174 run-off past ``runoff_months``.

    The two bounds and ``Data.future_horizon_mth`` are the contract the compiled model's
    caches are sized from (``spec_sec.py``).  Widening any of them needs the spec's sizes
    raised and the model rebuilt.
    """
    basis_ok()
    n = end_mth() - duration_mth_init()
    if n <= 0:
        raise ValueError(f"point_id {point_id()}: duration_mth {duration_mth_init()} is at "
                         f"or past the end of cover, policy month {end_mth()}")
    if entry_age() < entry_age_min:                                  # noqa: F821
        raise ValueError(f"point_id {point_id()}: entry_age {entry_age()} is below "
                         f"entry_age_min, {entry_age_min}")          # noqa: F821
    if cover_end_age() > cover_end_age_max:                          # noqa: F821
        raise ValueError(f"point_id {point_id()}: cover_end_age {cover_end_age()} is above "
                         f"cover_end_age_max, {cover_end_age_max}")  # noqa: F821
    for k in range(runoff_months + 1, 12):                           # noqa: F821
        if data.pols_runoff_init()[idx, k] > 0.0:                    # noqa: F821
            raise ValueError(f"point_id {point_id()}: inforce_runoff_sec.csv has policies "
                             f"in month {k} of a run-off of runoff_months, "
                             f"{runoff_months}")                     # noqa: F821
    return n


def duration_mth_init():
    """The policy months begun before the valuation date, the ``duration_mth`` column.

    180 for a policy issued fifteen years to the day before the valuation date, whose
    instalment of that day is month 0's, and 181 for one issued two weeks earlier, which has
    paid it; 0 for one issued on it; and -3 for one to be issued three months after it,
    which ``Data`` admits up to ``future_horizon_mth`` months ahead.
    """
    return int(data.duration_mth()[idx])                             # noqa: F821


def duration_mth(t):
    """u(t): policy months from issue to the start of month t, the **policy** clock.

    ``duration_mth_init() + t``.  Negative before issue.  Everything contractual reads this
    clock, through :func:`policy_year` and :func:`age` or itself.
    """
    return duration_mth_init() + t


def t_entry():
    """The first month the policy is on the books: ``max(0, -duration_mth_init())``.

    0 for a point in force at the valuation date or issued at it, ``k`` for one issued ``k``
    months later: the base of every ledger's recursion.
    """
    return max(0, -duration_mth_init())


def is_active(t):
    """Whether month t is inside cover, on the books: ``t >= t_entry()`` and
    ``duration_mth(t) < end_mth()``.

    False before issue, from the month cover has ended, and before the valuation date, which
    is no part of the projection.  Outside cover every count is zero, and so every cash
    flow, and every rate and amount of a month.
    """
    return t >= t_entry() and duration_mth(t) < end_mth()


def is_opening_year(t):
    """Whether month t is in the policy year already under way at the valuation date.

    ``12 (policy_year(t) - 1) < duration_mth_init()`` inside cover: that year began before
    the valuation date, and what it opened on holds until it ends.  Never on a policy whose
    anniversary the valuation date is, nor on one issued at it or after.
    """
    return is_active(t) and 12 * (policy_year(t) - 1) < duration_mth_init()


def policy_year(t):
    """y(t): the policy year containing month t, 1-based.

    ``duration_mth(t) // 12 + 1``, floored at 1 so that a month before issue reads as policy
    year 1 rather than as a year 0 the tariff never had.
    """
    return max(duration_mth(t) // 12 + 1, 1)


def age(t):
    """x(t): the attained age at month t, age last birthday.

    ``entry_age() + duration_mth(t) // 12``, so it steps at the **policy anniversary**
    rather than at a birthday the model does not carry **[std]**.  Every rate lookup in
    the model is keyed by this age, and none is made for a month outside cover.
    """
    return entry_age() + duration_mth(t) // 12


def age_first(s):
    """The attained age at month s of the **first-order pricing run**.

    ``entry_age() + s // 12``: the run starts at issue, whatever the valuation date.
    """
    return entry_age() + max(s, 0) // 12


def policy_year_first(s):
    """The policy year containing month s of the **first-order pricing run**, 1-based."""
    return max(s, 0) // 12 + 1


def claim_year(z):
    """The claim year containing claim duration z, 1-based, up to the table's last row.

    ``(z - 1) // 12 + 1``, capped at 11: rows 1-10 of *claim_duration_table.csv* are claim
    years 1-10 and row 11 is the ultimate.  Duration ``z = 1`` is the first month a claim
    can be paid, so ``z = 1 ... 12`` is claim year 1 and ``z = 13`` opens claim year 2.
    """
    return min(max((z - 1) // 12 + 1, 1), 11)


# ==========================================================================
# The rate tables, keyed by age


def inc_rate_at_age(x):
    """i(x): the table *Invalidisierungswahrscheinlichkeit* at attained age x, per year.

    A lookup into *inception_table.csv*, clamped to the table's range, 18-66 as shipped.
    **[std]** and **gross of declinature**: ``accept_factor`` sits on top of it, and a
    replacement table already net of declinature must be used with that factor at 1.00 or
    the *Anerkennungsquote* is counted twice.
    """
    row = min(max(x, data.inc_age_first()), data.inc_age_last())     # noqa: F821
    return float(data.inc_rate_array()[row])                         # noqa: F821


def mort_rate_at_age(x):
    """q^a(x): the table active-lives mortality rate at attained age x, per year.

    A lookup into the ``mort_rate_actv`` column of *mortality_table.csv*, clamped to the
    table's range, 18-70 as shipped.  It applies to the *aktiv* ledger **and to the § 174
    run-off**, whose lives have recovered and are no longer impaired lives.
    """
    row = min(max(x, data.mort_age_first()), data.mort_age_last())   # noqa: F821
    return float(data.mort_rate_actv_array()[row])                   # noqa: F821


def mort_rate_dis_at_age(x):
    """q^i(x): the table disabled-lives mortality rate at attained age x, per year.

    The ``mort_rate_dis`` column of *mortality_table.csv*, **before** the claim-duration
    select factor, clamped to the table's range.  Four times the active rate at every
    age; with the first claim year's select factor of 3.0 that is twelve times active
    mortality in the first year of a claim, falling to 4.8x ultimate.  **Using one rate
    for both states is a numbered pitfall**, which is why the two live in separate
    columns.
    """
    row = min(max(x, data.mort_age_first()), data.mort_age_last())   # noqa: F821
    return float(data.mort_rate_dis_array()[row])                    # noqa: F821


# ==========================================================================
# The best-estimate rates as composed


def inc_rate_base(t):
    """i(x(t)): the **table** inception rate at month t, before every multiplier.

    Published separately from :func:`inc_rate` so that the composition
    ``inc_rate = inc_rate_base x occ_factor x accept_factor x au_uplift`` is visible and
    testable rather than buried in one formula.  Zero outside cover.
    """
    return inc_rate_at_age(age(t)) if is_active(t) else 0.0


def inc_rate(t):
    """The **composed** annual inception rate at month t.

    ``inc_rate_base(t) x occ_factor() x accept_factor x au_uplift()`` — and those are the
    **only three** multipliers on it.  ``risk_factor`` is deliberately not among them: it
    loads the *Bruttobeitrag* and leaves every claim untouched.  Publishing the
    composition explicitly is what makes a substituted table that is already net of
    declinature visible rather than silent.  Capped at 1, past which :func:`inc_rate_mth`
    has no real value; ``BU_DE_S`` leaves it uncapped, and no shipped point comes near.
    """
    return min(inc_rate_base(t) * occ_factor() * accept_factor       # noqa: F821
               * au_uplift(), 1.0)


def inc_rate_mth(t):
    """i_m(t): the monthly inception rate, ``1 - (1 - inc_rate(t))^(1/12)`` **[std]**."""
    return 1.0 - (1.0 - inc_rate(t)) ** (1.0 / 12.0)


def mort_rate(t):
    """q^a(x(t)): the **annual** active-lives mortality rate at month t.

    The library's convention is that ``mort_rate`` is annual and :func:`mort_rate_mth`
    monthly.  It applies to the *aktiv* ledger and to the § 174 run-off.  Zero outside
    cover.
    """
    return mort_rate_at_age(age(t)) if is_active(t) else 0.0


def mort_rate_mth(t):
    """q^a_m(t): the monthly active-lives mortality rate, ``1 - (1 - mort_rate(t))^(1/12)``.
    """
    return 1.0 - (1.0 - mort_rate(t)) ** (1.0 / 12.0)


def mort_rate_dis_mth_year(x, cy):
    """q^i_m: the **monthly** disabled-lives mortality rate at attained age x in claim year
    cy.

    ``1 - (1 - q)^(1/12)`` with ``q = mort_rate_dis_at_age(x)`` times the claim year's
    select factor, 3.0 in the first falling to 1.2 from the sixth.  Disabled-lives mortality
    is select on **claim duration**, not on attained age alone, and a model that drops the
    duration dimension understates deaths in exactly the months where the claim reserve is
    largest.  ``BU_DE_S`` holds the eleven rates of a month as one tuple.  ``q`` is capped
    at 1, certain death; ``BU_DE_S`` leaves it uncapped, and no shipped rate comes near.
    """
    q = min(mort_rate_dis_at_age(x)
            * float(data.mort_dis_sel_array()[cy]), 1.0)             # noqa: F821
    return 1.0 - (1.0 - q) ** (1.0 / 12.0)


def recov_rate(z):
    """r(z): the **annual** *Reaktivierungswahrscheinlichkeit* at claim duration z.

    0.250 in the first claim year, 0.130 in the second, and 0.006 from the eleventh.  **The
    front-loading is the point** — a claim that survives its first two years is very likely
    to run to the *Leistungsendalter* — and a flat rate is a modelling error rather than a
    simplification, worth roughly a factor of two on projected benefit in either direction.

    This one rate covers both recovery and *konkrete Verweisung*.  They end the benefit
    the same way, through the same *Nachpruefung*, with the same three-month run-off, and
    no public data separates them, so the model publishes exactly one
    claim-termination-other-than-death rate.
    """
    row = claim_year(z)
    return float(data.recov_rate_array()[row])                       # noqa: F821


def recov_rate_mth_year(cy):
    """r_m: the **monthly** reactivation rate in claim year cy, ``1 - (1 - r)^(1/12)``
    **[std]**.

    The same at every age, because the shipped reactivation basis carries no
    age-at-disablement dimension — DAV 1997 RI does, and that absence is named rather than
    hidden.  ``BU_DE_S`` holds the eleven as one tuple.
    """
    return 1.0 - (1.0 - float(data.recov_rate_array()[cy])) ** (1.0 / 12.0)  # noqa: F821


def dis_surv_mth(x, cy):
    """The probability that a claim in claim year cy at attained age x lasts the month.

    ``(1 - q^i_m)(1 - r_m)``: deaths first, then terminations on the survivors, which is the
    model's stated processing order.
    """
    return (1.0 - mort_rate_dis_mth_year(x, cy)) * (1.0 - recov_rate_mth_year(cy))


def lapse_rate(t):
    """w(y(t)): the **annual** *Stornoquote* in the policy year containing month t.

    4.0 % in the first two policy years falling to a 2.0 % ultimate from the sixth
    **[std]**, capped at the table's last row.  Low by the standards of every other delib
    product, and that is a product fact: once health has changed the cover cannot be
    replaced, so an insured with a claimable impairment cannot rationally lapse.  Lapse
    applies to :func:`pols_actv` only — a life in claim pays no premium and so cannot
    lapse for non-payment.  Zero outside cover.
    """
    if not is_active(t):
        return 0.0
    row = min(policy_year(t), data.lapse_last_year())                # noqa: F821
    return float(data.lapse_rate_array()[row])                       # noqa: F821


def lapse_rate_mth(t):
    """w_m(t): the monthly lapse rate, ``1 - (1 - lapse_rate(t))^(1/12)`` **[std]**.

    Strictly below the annual rate wherever the annual rate is positive, which is the
    library's convention for the pair.
    """
    return 1.0 - (1.0 - lapse_rate(t)) ** (1.0 / 12.0)


# ==========================================================================
# The first-order (pricing) rates


def inc_rate_first(s):
    """The **annual** first-order inception rate at month s of the pricing run.

    ``inc_rate_at_age(age_first(s)) x occ_factor() x accept_factor x au_uplift() x
    inc_load_first``, capped at 1 as :func:`inc_rate` is.  Prudence for a disability product
    means a **higher** incidence, so the load is above one: a claim that starts more often.
    """
    return min(inc_rate_at_age(age_first(s)) * occ_factor()
               * accept_factor * au_uplift() * inc_load_first, 1.0)  # noqa: F821


def inc_rate_first_mth(s):
    """The monthly first-order inception rate at month s of the pricing run."""
    return 1.0 - (1.0 - inc_rate_first(s)) ** (1.0 / 12.0)


def mort_rate_first_mth(s):
    """The monthly first-order active-lives mortality rate at month s of the pricing run.

    ``mort_rate_at_age(age_first(s)) x mort_actv_load_first``, capped at 1 before the root,
    and that load is **below** one: on this contract an active death releases a liability,
    so it is favourable to the insurer and a prudent basis does not anticipate it.  The same
    reasoning is why the first-order basis carries **no lapse at all**.
    """
    return 1.0 - (1.0 - min(mort_rate_at_age(age_first(s))
                            * mort_actv_load_first, 1.0)) ** (1.0 / 12.0)  # noqa: F821


def mort_rate_dis_first_mth_year(x, cy):
    """The monthly first-order disabled-lives mortality rate at attained age x in claim year
    cy.

    :func:`mort_rate_dis_mth_year` with the annual rate times ``mort_dis_load_first``, the
    load again **below** one so that claims run longer on the pricing basis than on the
    best-estimate one.
    """
    q = min(mort_rate_dis_at_age(x) * mort_dis_load_first            # noqa: F821
            * float(data.mort_dis_sel_array()[cy]), 1.0)             # noqa: F821
    return 1.0 - (1.0 - q) ** (1.0 / 12.0)


def recov_rate_first_mth_year(cy):
    """The monthly first-order reactivation rate in claim year cy.

    :func:`recov_rate_mth_year` with the annual rate times ``recov_load_first``, and the
    load is **below** one: prudence means a claim that ends less often and therefore lasts
    longer.
    """
    r = min(float(data.recov_rate_array()[cy]) * recov_load_first, 1.0)  # noqa: F821
    return 1.0 - (1.0 - r) ** (1.0 / 12.0)


def dis_surv_first_mth(x, cy):
    """:func:`dis_surv_mth` on the first-order basis."""
    return ((1.0 - mort_rate_dis_first_mth_year(x, cy))
            * (1.0 - recov_rate_first_mth_year(cy)))


def disc_first(s):
    """v^s: the *Rechnungszins* discount factor at month s, ``(1 + rechnungszins)^(-s/12)``.

    Used **only** inside the equivalence that fixes :func:`prem_gross_level_pp`, and never
    to discount a published cash flow: this library projects gross liability cash flows
    **undiscounted**, and the valuation layers that discount them are cited rather than
    reproduced.  The rate is the *Hoechstrechnungszins* for contracts written from
    1 January 2025, and both the figure and its effective date are ``[unverified]``.
    """
    return (1.0 + rechnungszins) ** (-s / 12.0)                      # noqa: F821


# ==========================================================================
# Benefit and premium amounts


def dyn_factor(t):
    """(1 + g_B)^(y(t) - 1): the *Beitragsdynamik* factor in the policy year containing t.

    1.0 throughout cover on the ``level`` form, and zero outside it.  It escalates the
    insured *BU-Rente* and the annual *Bruttobeitrag* **together**, on the **policy**
    anniversary — a different quantity and a different clock from the *Leistungsdynamik*,
    which raises a *BU-Rente* in payment on the anniversary of its onset.
    """
    return (1.0 + beitragsdyn_rate()) ** (policy_year(t) - 1) if is_active(t) else 0.0


def dyn_factor_first(s):
    """The *Beitragsdynamik* factor at month s of the first-order pricing run."""
    return (1.0 + beitragsdyn_rate()) ** (policy_year_first(s) - 1)


def bu_rente_pp(t):
    """R(t): the **insured** monthly *BU-Rente* at month t, in euros.

    ``bu_rente_mth() x dyn_factor(t)``, so it is constant on the ``level`` form and
    escalates on the policy anniversary on the ``dynamik`` one.  It is the amount a claim
    incepting at ``t`` comes into payment on; once in payment the amount leaves this cell
    behind and moves at ``leistungsdyn_rate`` instead.  A claim already open at the
    valuation date brings its own amount.  Zero outside cover.
    """
    return bu_rente_mth() * dyn_factor(t)


def bu_rente_pp_first(s):
    """The insured monthly *BU-Rente* at month s of the first-order pricing run."""
    return bu_rente_mth() * dyn_factor_first(s)


def beitragssumme_unit():
    """BS_unit: the *Beitragssumme* per 1 EUR p.a. of *Bruttobeitrag*.

    ``sum over y = 1 .. (cover_end_age() - entry_age()) of (1 + g_B)^(y - 1)`` — 37 on the
    anchor cell, where the *Beitragsdynamik* is off.  It is the base of the acquisition
    charge, which § 4 DeckRV caps at 25 per mille (2.5 %) of it, and it is the whole
    original term rather than the remaining one: the charge was incurred at inception.
    """
    g = 1.0 + beitragsdyn_rate()
    total = 0.0
    for y in range(1, cover_end_age() - entry_age() + 1):
        total = total + g ** (y - 1)
    return total


def prem_gross_level_pp():
    """P: the **level annual** *Bruttobeitrag* per policy, in euros.

    ``risk_factor()`` times :func:`gross_prem_ann` on a policy in force, whose premium was
    struck when it was written, and on a point that overrides the tariff's.  On any other,
    ``risk_factor()`` times the premium the equivalence produces::

        P = (pv_rente_first() + pv_wiedereingl_first() + pv_claim_cost_first()
             + pv_admin_first())
            / (pv_prem_unit_first() x (1 - admin_prem_rate)
               - acq_rate x beitragssumme_unit())

    struck on the first-order shadow ledgers, **without lapse** and **before** the
    *Risikozuschlag*.  It is linear in P because both loadings are proportional to it, and
    it is acyclic because no decrement in this model depends on the premium.  A denominator
    that is not above 0 is refused, naming the point: loadings that eat the whole premium
    leave none that would pay for the cover.

    This is the *Bruttobeitrag*: the contractually guaranteed **maximum**.  What is
    actually charged is :func:`prem_zahl_pp`, the share of it :func:`prem_zahl_ratio` gives.
    """
    if duration_mth_init() > 0 or gross_prem_ann() > 0.0:
        return risk_factor() * gross_prem_ann()
    numer = (pv_rente_first() + pv_wiedereingl_first()
             + pv_claim_cost_first() + pv_admin_first())
    denom = (pv_prem_unit_first() * (1.0 - admin_prem_rate)          # noqa: F821
             - acq_rate * beitragssumme_unit())                      # noqa: F821
    if not denom > 0.0:
        raise ValueError(f"point_id {point_id()}: no Bruttobeitrag can be struck, "
                         f"acq_rate {float(acq_rate)} and admin_prem_rate "  # noqa: F821
                         f"{float(admin_prem_rate)} taking all of it")  # noqa: F821
    return risk_factor() * numer / denom


def prem_gross_ann_pp(t):
    """The annual *Bruttobeitrag* in force in the policy year containing month t.

    ``prem_gross_level_pp() x dyn_factor(t)`` — level on the ``level`` form, growing by
    ``1 + beitragsdyn_rate()`` each policy year on the ``dynamik`` one, and zero outside
    cover.  It is an annual rate, not an instalment; :func:`prem_gross_pp` turns it into
    what is billed.
    """
    return prem_gross_level_pp() * dyn_factor(t)


def prem_due(t):
    """1 in a month a premium instalment falls due, 0 otherwise and outside cover.

    ``duration_mth(t) % prem_mode_months() == 0``, on the policy clock: the cycle starts at
    issue, so a policy in force between two instalments pays its next where its payment
    frequency puts it.  On the anchor cell that is every month; on model point 4, months 0,
    12, 24, ...; and on model point 14, that contract 126 months on, months 6, 18, 30, ...
    """
    return 1.0 if is_active(t) and duration_mth(t) % prem_mode_months() == 0 else 0.0


def prem_gross_pp(t):
    """P_b(t): the *Bruttobeitrag* **instalment** due at the start of month t, per policy.

    ``prem_due(t) x prem_gross_ann_pp(t) x freq_load() x prem_mode_months() / 12``, so it
    is zero in a month that is not a payment month and carries the whole period's premium
    in one that is.  The *Ratenzahlungszuschlag* scales it, which is why the annual
    *Bruttobeitrag* of a monthly payer buys a 5 % larger bill than the tariff amount.
    """
    return (prem_due(t) * prem_gross_ann_pp(t) * freq_load()
            * prem_mode_months() / 12.0)


def prem_zahl_ratio(t):
    """theta(t): the *Zahlbeitrag* / *Bruttobeitrag* ratio month t is billed at.

    :func:`beitragsverrechnung_init` in the policy year under way at the valuation date
    (:func:`is_opening_year`), whose bills were declared when it opened, and
    :func:`beitragsverrechnung`, today's, in every other.
    """
    if is_opening_year(t):
        return beitragsverrechnung_init()
    return beitragsverrechnung()


def prem_zahl_pp(t):
    """P_z(t): the *Zahlbeitrag* instalment actually billed at month t, per policy.

    ``prem_zahl_ratio(t) x prem_gross_pp(t)`` — the *Bruttobeitrag* less the
    *Beitragsverrechnung*.  This is the number a *Produktinformationsblatt* prints beside
    the *Bruttobeitrag*, and the one the policyholder pays; the gap between them is the
    anticipated *Ueberschuss* credited in advance, and it can be withdrawn as far as the
    *Bruttobeitrag* and no further.
    """
    return prem_zahl_ratio(t) * prem_gross_pp(t)


def surplus_credit_pp(t):
    """(1 - theta) P_b(t): the *Beitragsverrechnung* credited at month t, per policy.

    Published as its own quantity rather than netted inside the premium, so that the
    *Ueberschussbeteiligung* is a visible line of the cash flow statement.  A model
    carrying only the *Zahlbeitrag* silently assumes this credit is permanent.
    """
    return (1.0 - prem_zahl_ratio(t)) * prem_gross_pp(t)


# ==========================================================================
# The first-order shadow ledgers, by policy month from issue


def pols_actv_first(s):
    """The *aktiv* population at the start of month s of the first-order pricing run.

    Unit size at ``s = 0``, because the *Bruttobeitrag* is struck at inception on a
    new-business active life.  Thereafter ``- deaths - inceptions + reactivations``, with
    **no lapse**: a prudent German pricing basis does not anticipate a decrement that
    releases the liability.  No policy in force reads the run: its premium is given.
    """
    if s < 0 or s > end_mth():
        return 0.0
    if s == 0:
        return 1.0
    prev = pols_actv_first(s - 1)
    d = prev * mort_rate_first_mth(s - 1)
    return (prev - d - pols_inception_first(s - 1)
            + pols_reactivation_first(s - 1))


def pols_inception_first(s):
    """Transitions *aktiv* to *leistungspflichtig* at the end of month s, first-order basis.

    Taken from the survivors of the month's mortality; there is no lapse to survive.
    """
    surv = pols_actv_first(s) * (1.0 - mort_rate_first_mth(s))
    return surv * inc_rate_first_mth(s)


def dis_surv_year_first(onset, cy):
    """:func:`dis_surv_year` on the first-order basis, from the claim year's first month."""
    issue = entry_age()
    first = onset + 12 * cy - 11
    surv = 1.0
    for m in range(first, first + 12):
        surv = surv * dis_surv_first_mth(issue + m // 12, cy)
    return surv


def pols_dis_coh_first(onset, cy):
    """:func:`pols_dis_coh` on the first-order basis: the run starts with no claim open."""
    if cy == 1:
        return pols_inception_first(onset)
    n = pols_dis_coh_first(onset, cy - 1) * dis_surv_year_first(onset, cy - 1)
    if cy == 11 and onset >= 12:
        n = n + pols_dis_coh_first(onset - 12, 11) * dis_surv_year_first(onset - 12, 11)
    return n


def dis_val_coh_first(onset, cy):
    """:func:`dis_val_coh` on the first-order basis."""
    if cy == 1:
        return pols_inception_first(onset) * bu_rente_pp_first(onset)
    g = 1.0 + leistungsdyn_rate()
    v = dis_val_coh_first(onset, cy - 1) * dis_surv_year_first(onset, cy - 1) * g
    if cy == 11 and onset >= 12:
        v = v + (dis_val_coh_first(onset - 12, 11)
                 * dis_surv_year_first(onset - 12, 11) * g)
    return v


def pols_dis_year_first(s, cy, part):
    """:func:`pols_dis_year` at the start of month s of the first-order pricing run."""
    if part != UNPAID and part != PAID and part != ALL:              # noqa: F821
        raise ValueError("invalid part")
    if s < 12 * cy - 11:
        return 0.0
    karenz = karenz_months()
    now = dis_surv_first_mth(age_first(s), cy)
    before = dis_surv_first_mth(age_first(s) - 1, cy)
    total = 0.0
    surv = 1.0
    for j in range(min(s - 12 * cy + 12, 12)):
        z = 12 * cy - 11 + j
        if j > 0:
            surv = surv * (now if j <= s % 12 else before)
        if (part == ALL or (part == PAID and z > karenz)             # noqa: F821
                or (part == UNPAID and z <= karenz)):                # noqa: F821
            total = total + pols_dis_coh_first(s - z, cy) * surv
    return total


def dis_val_year_first(s, cy, part):
    """:func:`dis_val_year` at the start of month s of the first-order pricing run."""
    if part != UNPAID and part != PAID and part != ALL:              # noqa: F821
        raise ValueError("invalid part")
    if s < 12 * cy - 11:
        return 0.0
    karenz = karenz_months()
    now = dis_surv_first_mth(age_first(s), cy)
    before = dis_surv_first_mth(age_first(s) - 1, cy)
    total = 0.0
    surv = 1.0
    for j in range(min(s - 12 * cy + 12, 12)):
        z = 12 * cy - 11 + j
        if j > 0:
            surv = surv * (now if j <= s % 12 else before)
        if (part == ALL or (part == PAID and z > karenz)             # noqa: F821
                or (part == UNPAID and z <= karenz)):                # noqa: F821
            total = total + dis_val_coh_first(s - z, cy) * surv
    return total


def pols_dis_first(s):
    """The whole first-order disabled ledger at the start of month s."""
    total = 0.0
    for cy in range(1, 12):
        total = total + pols_dis_year_first(s, cy, ALL)              # noqa: F821
    return total


def pols_dis_paid_first(s):
    """The first-order claims past the *Karenzzeit*, in payment, at the start of month s."""
    total = 0.0
    for cy in range(1, 12):
        part = PAID if karenz_months() > 12 * cy - 12 else ALL       # noqa: F821
        total = total + pols_dis_year_first(s, cy, part)
    return total


def dis_val_paid_first(s):
    """Those claims times the monthly *BU-Rente* each is on."""
    total = 0.0
    for cy in range(1, 12):
        part = PAID if karenz_months() > 12 * cy - 12 else ALL       # noqa: F821
        total = total + dis_val_year_first(s, cy, part)
    return total


def pols_recovery_first(s):
    """First-order claim terminations other than death at the end of month s."""
    x = age_first(s)
    total = 0.0
    for cy in range(1, 12):
        total = total + (pols_dis_year_first(s, cy, ALL)             # noqa: F821
                         * (1.0 - mort_rate_dis_first_mth_year(x, cy))
                         * recov_rate_first_mth_year(cy))
    return total


def runoff_value_in_first(s):
    """Those terminations times the *BU-Rente* they were on, entering run-off slot 1."""
    x = age_first(s)
    total = 0.0
    for cy in range(1, 12):
        total = total + (dis_val_year_first(s, cy, ALL)              # noqa: F821
                         * (1.0 - mort_rate_dis_first_mth_year(x, cy))
                         * recov_rate_first_mth_year(cy))
    return total


def pols_runoff_slot_first(s, k):
    """The first-order § 174 run-off population k months into it, at the start of month s.

    ``runoff_months`` slots, rolled at **active-lives** mortality because these lives have
    recovered.  Slot 1 is last month's claim terminations.
    """
    if s <= 0 or k < 1 or k > runoff_months:                         # noqa: F821
        return 0.0
    if k == 1:
        return pols_recovery_first(s - 1)
    return pols_runoff_slot_first(s - 1, k - 1) * (1.0 - mort_rate_first_mth(s - 1))


def runoff_val_first(s, k):
    """The first-order run-off slot k times the monthly *BU-Rente* it is being paid."""
    if s <= 0 or k < 1 or k > runoff_months:                         # noqa: F821
        return 0.0
    if k == 1:
        return runoff_value_in_first(s - 1)
    return runoff_val_first(s - 1, k - 1) * (1.0 - mort_rate_first_mth(s - 1))


def pols_runoff_first(s):
    """The whole first-order § 174 run-off ledger at the start of month s."""
    total = 0.0
    for k in range(1, runoff_months + 1):                            # noqa: F821
        total = total + pols_runoff_slot_first(s, k)
    return total


def pols_reactivation_first(s):
    """First-order run-off completions returning to *aktiv* at the end of month s.

    The last run-off slot's survivors of the month's active-lives mortality.  Three months
    behind :func:`pols_recovery_first`, which is § 174 in arithmetic.
    """
    return (pols_runoff_slot_first(s, runoff_months)                 # noqa: F821
            * (1.0 - mort_rate_first_mth(s)))


def pols_prem_first(s):
    """The first-order **premium-paying** count at the start of month s.

    ``pols_actv_first(s)`` plus the claims still inside the *Karenzzeit*, on the same
    reading as :func:`pols_prem`: the *Beitragsbefreiung* runs with the benefit, so a life
    inside the *Karenzzeit* still pays.
    """
    total = pols_actv_first(s)
    for cy in range(1, 12):
        if karenz_months() > 12 * cy - 12:
            total = total + pols_dis_year_first(s, cy, UNPAID)       # noqa: F821
    return total


def pols_if_first(s):
    """The whole first-order in-force population at the start of month s.

    The three shadow ledgers summed.  It is the base of the flat administration charge in
    the equivalence and is read nowhere else.
    """
    return pols_actv_first(s) + pols_dis_first(s) + pols_runoff_first(s)


# ==========================================================================
# The equivalence


def pv_prem_unit_first():
    """PV_prem: the present value of 1 EUR p.a. of *Bruttobeitrag*, first-order basis.

    ``sum over s of disc_first(s) x dyn_factor_first(s) x pols_prem_first(s) / 12``:
    a twelfth of the annual premium in **every** month of the pricing run, weighted by the
    premium-paying population.  The *Ratenzahlungszuschlag* is deliberately **not** in it,
    which is what makes ``freq_load`` a genuine loading on the tariff premium rather than
    a re-expression of it.
    """
    total = 0.0
    for s in range(end_mth()):
        total = total + disc_first(s) * dyn_factor_first(s) * pols_prem_first(s) / 12.0
    return total


def pv_rente_first():
    """PV_rente: the present value of the *BU-Rente*, first-order basis.

    The claims past the *Karenzzeit* plus **every run-off slot**, each already carried as a
    population times its own *BU-Rente*, discounted at :func:`disc_first` and zero from the
    *Leistungsendalter*.  Dropping the run-off from this sum understates the premium by the
    whole of the § 174 tail.
    """
    total = 0.0
    for s in range(end_mth()):
        if age_first(s) < benefit_end_age():
            rente = dis_val_paid_first(s)
            for k in range(1, runoff_months + 1):                    # noqa: F821
                rente = rente + runoff_val_first(s, k)
            total = total + disc_first(s) * rente
    return total


def pv_wiedereingl_first():
    """PV_wgh: the present value of the *Wiedereingliederungshilfe*, first-order basis.

    ``wiedereingliederung_months()`` monthly *Renten* paid on each **completed** run-off,
    so a life that dies inside the run-off is paid nothing.  Zero on a model point with
    the benefit switched off.
    """
    if wiedereingliederung_months() == 0:
        return 0.0
    total = 0.0
    for s in range(end_mth()):
        total = total + (disc_first(s) * wiedereingliederung_months()
                         * runoff_val_first(s, runoff_months)        # noqa: F821
                         * (1.0 - mort_rate_first_mth(s)))
    return total


def pv_claim_cost_first():
    """PV_cost: the present value of the *Leistungsbearbeitungskosten*, first-order basis.

    ``claim_assess_cost`` on each inception plus ``claim_maint_cost_mth`` on each month a
    claim is in payment — the claims past the *Karenzzeit* and every run-off slot, and
    nothing at all from the *Leistungsendalter*.  These are flat euro amounts, which is why
    a heavier occupational class carries a premium slightly **below** the ratio of its
    inception rates.
    """
    total = 0.0
    for s in range(end_mth()):
        total = total + (disc_first(s) * claim_assess_cost           # noqa: F821
                         * pols_inception_first(s))
        if age_first(s) < benefit_end_age():
            total = total + (disc_first(s) * claim_maint_cost_mth    # noqa: F821
                             * (pols_dis_paid_first(s) + pols_runoff_first(s)))
    return total


def pv_admin_first():
    """PV_admin: the present value of the flat *Verwaltungskosten*, first-order basis.

    ``admin_flat_ann / 12`` on every in-force life in every month, uninflated: a German
    *Verwaltungskostenzuschlag* is fixed in the tariff at conclusion.  The *proportional*
    administration loading is not here — it is proportional to the premium, so it stays on
    the left-hand side of the equivalence and reduces the denominator instead.
    """
    total = 0.0
    for s in range(end_mth()):
        total = total + (disc_first(s) * admin_flat_ann / 12.0       # noqa: F821
                         * pols_if_first(s))
    return total


# ==========================================================================
# The best-estimate ledgers


def pols_if(t):
    """L(t): the policy count at the **start** of month t, and the weight on that row.

    ``pols_if_at(t, BEF_DECR)``: the count carried in from month t - 1 plus month t's new
    business, before month t's decrements.  On a point issued at ``t = 0`` that is exactly
    ``BU_DE_S``'s ``pols_if``.  Zero outside cover.
    """
    return pols_if_at(t, BEF_DECR)                                   # noqa: F821


def pols_if_at(t, timing):
    """The policy count in month t, at the instant ``timing`` names.

    ``BEF_NB``
        The count carried in from month t - 1, before month t's new business.  At
        :func:`t_entry`, the first month on the books, it is :func:`pols_if_init`, the count
        in force at the valuation date.  Zero outside cover, so the survivors of the last
        covered month leave as :func:`pols_maturity`.

    ``BEF_DECR``
        That count plus :func:`pols_new_biz`: what weights month t, :func:`pols_if`.

    ``AFT_DECR``
        After the month's deaths and lapses and, in the last month, the expiry.

    ``BEF_NB`` takes month t - 1's deaths and lapses off itself rather than adding the three
    ledgers up, and that is deliberate.  Death and lapse are the **only** exits before the
    expiry: inception, recovery and reactivation are transfers between the ledgers.  Built
    from the exits and compared with the ledgers in :func:`check_states`, the count makes
    that structural claim a real test in every month, where a sum of the ledgers would make
    the check a restatement of its own definition.
    """
    if timing == BEF_NB:                                             # noqa: F821
        if not is_active(t):
            return 0.0
        if t == t_entry():
            return pols_if_init()
        return (pols_if_at(t - 1, BEF_NB) + pols_new_biz(t - 1)      # noqa: F821
                - pols_death(t - 1) - pols_lapse(t - 1))
    if timing == BEF_DECR:                                           # noqa: F821
        return pols_if_at(t, BEF_NB) + pols_new_biz(t)               # noqa: F821
    if timing == AFT_DECR:                                           # noqa: F821
        return pols_if(t) - pols_death(t) - pols_lapse(t) - pols_maturity(t)
    raise ValueError("invalid timing")


def pols_new_biz(t):
    """Number of policies issued in month t: ``policy_count()`` where ``duration_mth(t)`` is
    0.

    ``t = 0`` for a point issued at the valuation date, ``t = k`` for one issued ``k``
    months later.  A point already in force at the valuation date has none.
    """
    return policy_count() if is_active(t) and duration_mth(t) == 0 else 0.0


def pols_actv(t):
    """l_a(t): the *aktiv* population at the **start** of month t.

    Premium-paying and exposed to inception, active-lives mortality and lapse.  In the first
    month on the books it is the active share of the policies in force, or the month's new
    business, all of it active.  Thereafter ``- deaths - lapses - inceptions +
    reactivations``, the last of them being the § 174 return arc three months behind the
    recovery that produced it.  Zero outside cover.
    """
    if not is_active(t):
        return 0.0
    if t == t_entry():
        return pols_if_init() * pols_actv_init() + pols_new_biz(t)
    return (pols_actv(t - 1) - pols_death_actv(t - 1) - pols_lapse(t - 1)
            - pols_inception(t - 1) + pols_reactivation(t - 1))


def pols_death_actv(t):
    """Deaths out of the *aktiv* ledger at the end of month t.

    Taken **first**, before lapses and inceptions, which is the model's stated processing
    order **[std]**.  A decrement and never a cash flow: an SBU pays nothing on death.
    """
    return pols_actv(t) * mort_rate_mth(t)


def pols_lapse(t):
    """Lapses at the end of month t, from the *aktiv* ledger only.

    Taken from the survivors of the month's mortality.  A lapse **pays nothing** here:
    § 169 VVG through § 176 gives this contract a real *Rueckkaufswert* and § 165 a real
    *beitragsfreie BU-Rente*, but both are the release of a reserve this model does not
    compute, so a lapse is a pure decrement and ``claims(t, LAPSE)`` is zero.
    """
    return (pols_actv(t) - pols_death_actv(t)) * lapse_rate_mth(t)


def pols_inception(t):
    """Transitions *aktiv* to *leistungspflichtig* at the end of month t.

    Taken from the survivors of **both** the month's mortality and its lapses, and
    weighted by the composed :func:`inc_rate_mth`, which already carries the occupational
    factor, the *Anerkennungsquote* and the *AU-Klausel* uplift.  These lives enter claim
    duration ``z = 1`` at the start of month ``t + 1``, which is when their first
    *BU-Rente* falls due if there is no *Karenzzeit*.  Each one costs
    ``claim_assess_cost``.
    """
    base = pols_actv(t) - pols_death_actv(t) - pols_lapse(t)
    return base * inc_rate_mth(t)


def dis_surv_year(onset, cy):
    """The probability that a claim of one onset lasts through claim year cy.

    ``dis_surv_mth`` over the claim year's twelve months, each at the attained age of its
    own month, for the age steps with the policy and not with the claim.  Of a claim open at
    the valuation date the months before it are behind it, and only the rest are taken.
    """
    issue = entry_age()
    first = onset + 12 * cy - 11
    surv = 1.0
    for m in range(max(first, duration_mth_init()), first + 12):
        surv = surv * dis_surv_mth(issue + m // 12, cy)
    return surv


def pols_dis_coh(onset, cy):
    """The claims of one onset as they enter claim year cy.

    ``onset`` is the policy month at whose end the claim began, so in policy month ``u`` its
    duration is ``z = u - onset`` and it enters claim year ``cy`` at ``z = 12 cy - 11``.  A
    claim open at the valuation date and in claim year ``cy`` by then stands here as it is
    on that date: the policies in force times its share.  Any other is the month's
    :func:`pols_inception` in claim year 1, and in a later one the survivors of the year
    before, :func:`dis_surv_year`.

    Claim year 11 is the ultimate, and takes one group more: the claims twelve months older,
    which have lasted a year in it.  From there on both meet the same rates and the same
    increases, so one count serves them (the Space docstring).
    """
    z = duration_mth_init() - onset
    if z > 12 * cy - 12:
        return pols_if_init() * float(data.pols_dis_init()[idx, z])  # noqa: F821
    if cy == 1:
        return pols_inception(onset - duration_mth_init())
    n = pols_dis_coh(onset, cy - 1) * dis_surv_year(onset, cy - 1)
    if cy == 11 and onset >= 12:
        n = n + pols_dis_coh(onset - 12, 11) * dis_surv_year(onset - 12, 11)
    return n


def dis_val_coh(onset, cy):
    """:func:`pols_dis_coh` times the monthly *BU-Rente* its claims are on.

    A **population times the monthly BU-Rente it is paid** rather than a population, so that
    the month's benefit is a sum rather than a lookup per claim.  A claim comes in on the
    insured amount of the month it began, :func:`bu_rente_pp`, and is raised by
    ``1 + leistungsdyn_rate()`` as it enters each later claim year, on the anniversary of
    its own **onset**; escalating it on the policy anniversary is a numbered pitfall.  A
    claim open at the valuation date brings the amount it is paid then.
    """
    z = duration_mth_init() - onset
    if z > 12 * cy - 12:
        return pols_if_init() * float(data.dis_val_init()[idx, z])   # noqa: F821
    if cy == 1:
        t = onset - duration_mth_init()
        return pols_inception(t) * bu_rente_pp(t)
    g = 1.0 + leistungsdyn_rate()
    v = dis_val_coh(onset, cy - 1) * dis_surv_year(onset, cy - 1) * g
    if cy == 11 and onset >= 12:
        v = v + dis_val_coh(onset - 12, 11) * dis_surv_year(onset - 12, 11) * g
    return v


def pols_dis_year(t, cy, part):
    """The claims in claim year cy at the start of month t: ``ALL`` of them, those ``PAID``,
    past the *Karenzzeit*, or those ``UNPAID``, still inside it.

    Their durations run from ``12 cy - 11`` to ``12 cy``, one onset each.  Each onset is its
    count on entering the claim year, or at the valuation date, :func:`pols_dis_coh`, times
    the monthly survivals since: in any month the twelve face the same rates, so one running
    product serves them, of months at the attained age and, before the last policy
    anniversary, at the age before it.  The *Karenzzeit*, ``z <= karenz_months()``, defers
    the payment and not the claim.  Zero outside cover, and in a claim year no claim of the
    policy can have reached.
    """
    if part != UNPAID and part != PAID and part != ALL:              # noqa: F821
        raise ValueError("invalid part")
    u = duration_mth(t)
    if not is_active(t) or u < 12 * cy - 11:
        return 0.0
    karenz = karenz_months()
    now = dis_surv_mth(age(t), cy)
    before = dis_surv_mth(age(t) - 1, cy)
    total = 0.0
    surv = 1.0
    for j in range(min(u - 12 * cy + 12, 12)):
        z = 12 * cy - 11 + j
        if j > 0 and j <= t:
            surv = surv * (now if j <= u % 12 else before)
        if (part == ALL or (part == PAID and z > karenz)             # noqa: F821
                or (part == UNPAID and z <= karenz)):                # noqa: F821
            total = total + pols_dis_coh(u - z, cy) * surv
    return total


def dis_val_year(t, cy, part):
    """:func:`pols_dis_year` times the monthly *BU-Rente* its claims are on."""
    if part != UNPAID and part != PAID and part != ALL:              # noqa: F821
        raise ValueError("invalid part")
    u = duration_mth(t)
    if not is_active(t) or u < 12 * cy - 11:
        return 0.0
    karenz = karenz_months()
    now = dis_surv_mth(age(t), cy)
    before = dis_surv_mth(age(t) - 1, cy)
    total = 0.0
    surv = 1.0
    for j in range(min(u - 12 * cy + 12, 12)):
        z = 12 * cy - 11 + j
        if j > 0 and j <= t:
            surv = surv * (now if j <= u % 12 else before)
        if (part == ALL or (part == PAID and z > karenz)             # noqa: F821
                or (part == UNPAID and z <= karenz)):                # noqa: F821
            total = total + dis_val_coh(u - z, cy) * surv
    return total


def pols_dis(t):
    """The whole *leistungspflichtig* ledger at the start of month t.

    Every claim year of :func:`pols_dis_year`.  It includes claims still inside the
    *Karenzzeit*, which are *berufsunfaehig*, are not yet paid and are still paying
    premium.
    """
    total = 0.0
    for cy in range(1, 12):
        total = total + pols_dis_year(t, cy, ALL)                    # noqa: F821
    return total


def pols_dis_paid(t):
    """The claims past the *Karenzzeit*, in payment, at the start of month t."""
    total = 0.0
    for cy in range(1, 12):
        part = PAID if karenz_months() > 12 * cy - 12 else ALL       # noqa: F821
        total = total + pols_dis_year(t, cy, part)
    return total


def dis_val_paid(t):
    """Those claims times the monthly *BU-Rente* each is on."""
    total = 0.0
    for cy in range(1, 12):
        part = PAID if karenz_months() > 12 * cy - 12 else ALL       # noqa: F821
        total = total + dis_val_year(t, cy, part)
    return total


def pols_death_dis(t):
    """Deaths out of the disabled ledger at the end of month t.

    At disabled-lives mortality, which is select on claim duration: twelve times the
    active rate in the first claim year, 4.8 times it ultimately.  Zero outside cover.
    """
    if not is_active(t):
        return 0.0
    x = age(t)
    total = 0.0
    for cy in range(1, 12):
        total = total + (pols_dis_year(t, cy, ALL)                   # noqa: F821
                         * mort_rate_dis_mth_year(x, cy))
    return total


def pols_recovery(t):
    """Claim terminations other than death at the end of month t, entering the run-off.

    Recovery **and** *konkrete Verweisung* together — one rate, because they end the
    benefit the same way, through the same *Nachpruefung*, with the same run-off, and no
    public data separates them.  Taken from the survivors of the month's deaths.  **These
    lives do not rejoin** :func:`pols_actv` **here**: they enter run-off slot 1 and return
    three months later as :func:`pols_reactivation`.  Zero outside cover.
    """
    if not is_active(t):
        return 0.0
    x = age(t)
    total = 0.0
    for cy in range(1, 12):
        total = total + (pols_dis_year(t, cy, ALL)                   # noqa: F821
                         * (1.0 - mort_rate_dis_mth_year(x, cy))
                         * recov_rate_mth_year(cy))
    return total


def runoff_value_in(t):
    """The recoveries at the end of month t times the *BU-Rente* they were on.

    What enters run-off slot 1 as a value.  Carried as an amount rather than recomputed
    from a count because the claims terminating in one month are on different *BU-Renten*
    — they incepted in different months and have crossed different numbers of onset
    anniversaries.  Zero outside cover.
    """
    if not is_active(t):
        return 0.0
    x = age(t)
    total = 0.0
    for cy in range(1, 12):
        total = total + (dis_val_year(t, cy, ALL)                    # noqa: F821
                         * (1.0 - mort_rate_dis_mth_year(x, cy))
                         * recov_rate_mth_year(cy))
    return total


def pols_runoff_slot(t, k):
    """l_r(t, k): the § 174 run-off population k months into the run-off, start of month t.

    ``runoff_months`` slots — three, the statutory run-off being to the end of the third
    month after the *Einstellungsmitteilung* reaches the policyholder.  Slot 1 is last
    month's claim terminations; slots 2 and 3 are the previous slots survived one month of
    **active-lives** mortality, because these lives have recovered and are no longer
    impaired lives.  In the first month on the books they are the shares the policies in
    force bring.  Zero outside cover and outside the slots.
    """
    if not is_active(t) or k < 1 or k > runoff_months:               # noqa: F821
        return 0.0
    if t == t_entry():
        return pols_if_init() * float(data.pols_runoff_init()[idx, k])  # noqa: F821
    if k == 1:
        return pols_recovery(t - 1)
    return pols_runoff_slot(t - 1, k - 1) * (1.0 - mort_rate_mth(t - 1))


def runoff_val(t, k):
    """V_r(t, k): run-off slot k times the monthly *BU-Rente* it is being paid.

    A **value** ledger rather than a count, because a claim entering the run-off keeps the
    *BU-Rente* it was on at the *Nachpruefung* date, and receives no further
    *Leistungsdynamik* **[std]**.  It is what makes the run-off's benefit and the
    *Wiedereingliederungshilfe* computable without a second duration dimension.
    """
    if not is_active(t) or k < 1 or k > runoff_months:               # noqa: F821
        return 0.0
    if t == t_entry():
        return pols_if_init() * float(data.runoff_val_init()[idx, k])  # noqa: F821
    if k == 1:
        return runoff_value_in(t - 1)
    return runoff_val(t - 1, k - 1) * (1.0 - mort_rate_mth(t - 1))


def pols_runoff(t):
    """The whole § 174 run-off ledger at the start of month t.

    The ledger a naive model omits, and omitting it is a first-order error: a recovery
    does not release the liability in the month it happens, it releases it three months
    later, and every one of those months carries a full *BU-Rente*.
    """
    total = 0.0
    for k in range(1, runoff_months + 1):                            # noqa: F821
        total = total + pols_runoff_slot(t, k)
    return total


def pols_death_runoff(t):
    """Deaths out of the § 174 run-off at the end of month t, at active-lives mortality.

    These lives have recovered, so they are no longer impaired lives.  A death here also
    extinguishes the *Wiedereingliederungshilfe* the life would have been paid on
    completing the run-off.
    """
    return pols_runoff(t) * mort_rate_mth(t)


def pols_reactivation(t):
    """Run-off completions returning to *aktiv* at the end of month t.

    The last run-off slot's survivors of the month's active-lives mortality.  The
    *Beitragsbefreiung* stops with them, the premium resumes at the same *Zahlbeitrag*,
    and a fresh BU may be claimed later — so these lives re-enter :func:`pols_actv` fully
    exposed to inception again.  They are also the population the
    *Wiedereingliederungshilfe* is paid on.
    """
    return pols_runoff_slot(t, runoff_months) * (1.0 - mort_rate_mth(t))  # noqa: F821


def pols_death(t):
    """Deaths out of all three ledgers at the end of month t.

    **A decrement and never a cash flow.**  An SBU pays nothing on death, before or during
    a claim, so there is no ``claims_death`` column for a reader arriving from a term-life
    model to find.  With :func:`pols_lapse` it is one of the only two exits before the
    expiry.
    """
    return pols_death_actv(t) + pols_death_dis(t) + pols_death_runoff(t)


def pols_maturity_actv(t):
    """The *aktiv* survivors of the **last covered month**, ``duration_mth(t)`` one below
    :func:`end_mth`; zero in every other.

    What ``BU_DE_S`` carries into the month after its frame, reactivations and all.
    """
    if duration_mth(t) != end_mth() - 1:
        return 0.0
    return (pols_actv(t) - pols_death_actv(t) - pols_lapse(t) - pols_inception(t)
            + pols_reactivation(t))


def pols_maturity_dis(t):
    """The claims open at the end of the last covered month, those that began in it among
    them; zero in every other month.

    A claim still in payment at the horizon simply stops.
    """
    if duration_mth(t) != end_mth() - 1:
        return 0.0
    x = age(t)
    total = pols_inception(t)
    for cy in range(1, 12):
        total = total + pols_dis_year(t, cy, ALL) * dis_surv_mth(x, cy)  # noqa: F821
    return total


def pols_maturity_runoff(t):
    """The policies still in the § 174 run-off at the end of the last covered month, those
    that entered it in that month among them; zero in every other month."""
    if duration_mth(t) != end_mth() - 1:
        return 0.0
    total = pols_recovery(t)
    for k in range(1, runoff_months):                                # noqa: F821
        total = total + pols_runoff_slot(t, k) * (1.0 - mort_rate_mth(t))
    return total


def pols_maturity(t):
    """The survivors whose cover runs out at the end of the last covered month, from all
    three ledgers; zero in every other month.  Nothing is paid for them."""
    return pols_maturity_actv(t) + pols_maturity_dis(t) + pols_maturity_runoff(t)


def pols_prem(t):
    """L_p(t): the **premium-paying** count at the start of month t.

    ``pols_actv(t)`` plus the claims still inside the *Karenzzeit*.  A life inside the
    *Karenzzeit* is *berufsunfaehig* but is not yet being paid, so the *Beitragsbefreiung*
    has not started **[std]**.

    **This, and not** :func:`pols_if`, **is the weight on the premium.**  Weighting the
    premium by the in-force count charges premium to lives in claim and so silently
    deletes the *Beitragsbefreiung*, which is core cover rather than an option — the
    classic German BU implementation error.  On the anchor cell, where the *Karenzzeit* is
    zero, this equals :func:`pols_actv` in every month.
    """
    total = pols_actv(t)
    for cy in range(1, 12):
        if karenz_months() > 12 * cy - 12:
            total = total + pols_dis_year(t, cy, UNPAID)             # noqa: F821
    return total


# ==========================================================================
# The cash flows


def premiums(t):
    """The **gross** *Bruttobeitrag* income at the start of month t, an inflow.

    ``prem_gross_pp(t) x pols_prem(t)``, zero in a month that is not a payment month.
    This is the gross stream; the *Beitragsverrechnung* returned out of it is
    :func:`surplus_credit`, and the cash actually collected is the difference.  Publishing
    both is what keeps the *Ueberschussbeteiligung* a visible line rather than a netting
    hidden inside the premium.
    """
    return prem_gross_pp(t) * pols_prem(t)


def surplus_credit(t):
    """The *Beitragsverrechnung* credited back at the start of month t, an outflow.

    ``surplus_credit_pp(t) x pols_prem(t)`` — 30 % of every *Bruttobeitrag* at the
    shipped ratio.  It is the *Ueberschussbeteiligung* of § 153 VVG through § 176, applied
    immediately as a reduction of the premium charged rather than accumulated, which is
    the standard *Ueberschussverwendung* in German BU and is why this model carries no
    surplus account, no RfB and no declaration mechanic.
    """
    return surplus_credit_pp(t) * pols_prem(t)


def claims(t, kind):
    """Benefit outgo at the start of month t, by kind.

    ``BU_RENTE``
        the monthly annuity, paid in advance to the claims past the *Karenzzeit* **and to
        every § 174 run-off slot**, each already carried as a population times its own
        *BU-Rente*.  Zero from the *Leistungsendalter*, where the mass is held rather than
        deleted.

    ``REINTEGRATION``
        the *Wiedereingliederungshilfe*, ``wiedereingliederung_months()`` monthly *Renten*
        on each **completed** run-off, so a life that dies inside the run-off never returns
        to work and is paid nothing.  It is not gated at the *Leistungsendalter*: a life may
        return to work after it while the cover still runs.

    ``LAPSE``
        zero, always.  § 169 VVG through § 176 gives this contract a real
        *Rueckkaufswert* and § 165 a real *beitragsfreie BU-Rente*, and this model prices
        neither, because both are the release of a reserve it deliberately does not compute.
        The kind exists so that the zero is a published scope statement rather than a
        missing column.

    ``ALL``
        the three together, ``BU_DE_S``'s ``claims(t)``.
    """
    if kind == ALL:                                                  # noqa: F821
        return (claims(t, BU_RENTE) + claims(t, REINTEGRATION)       # noqa: F821
                + claims(t, LAPSE))                                  # noqa: F821
    if kind == BU_RENTE:                                             # noqa: F821
        if age(t) >= benefit_end_age():
            return 0.0
        total = dis_val_paid(t)
        for k in range(1, runoff_months + 1):                        # noqa: F821
            total = total + runoff_val(t, k)
        return total
    if kind == REINTEGRATION:                                        # noqa: F821
        return (wiedereingliederung_months()
                * runoff_val(t, runoff_months)                       # noqa: F821
                * (1.0 - mort_rate_mth(t)))
    if kind == LAPSE:                                                # noqa: F821
        return 0.0
    raise ValueError("invalid kind")


def expenses(t):
    """Total administration expense at the start of month t **[std]**.

    Three components, all shipped as standardizations because no German insurer publishes
    a BU charge structure and a pure risk contract carries no *Effektivkosten*
    disclosure:

    * **acquisition**, ``acq_rate x prem_gross_level_pp() x beitragssumme_unit()`` on the
      policies issued in the month, :func:`pols_new_biz` — a policy in force has already
      incurred it, and charging it again at the valuation date is a numbered pitfall.  At
      2.5 % of a 37-year *Beitragssumme* it is the largest single expense item in the model
      and it dominates the :func:`net_cf` of the month of issue;
    * **proportional administration**, ``admin_prem_rate x premiums(t)``, in every month a
      premium is due;
    * **flat administration**, ``admin_flat_ann / 12`` per in-force policy per month,
      **uninflated**, because a German *Verwaltungskostenzuschlag* is fixed in the tariff
      at conclusion.

    Commission is not a separate line: it sits inside ``acq_rate``, which is the German
    taxonomy.  Claim handling is not here either — it is :func:`claim_expenses`, because
    it scales with claims rather than with policies.
    """
    acq = (acq_rate * prem_gross_level_pp()                          # noqa: F821
           * beitragssumme_unit() * pols_new_biz(t))
    admin_prop = admin_prem_rate * prem_gross_pp(t) * pols_prem(t)   # noqa: F821
    admin_flat = admin_flat_ann / 12.0 * pols_if(t)                  # noqa: F821
    return acq + admin_prop + admin_flat


def claim_expenses(t):
    """The *Leistungsbearbeitungskosten* at month t **[std]**.

    ``claim_assess_cost`` on each inception at the **end** of the month — the
    *Leistungspruefung* of a German BU claim is expensive and is incurred once, when the
    claim is decided — plus ``claim_maint_cost_mth`` on each month a claim is in payment,
    on the same population the *BU-Rente* is paid to: the claims past the *Karenzzeit* and
    every run-off slot, and nothing from the *Leistungsendalter*.

    Named separately from :func:`expenses` because it is the only expense line that scales
    with claims rather than with policies, and because both are flat euro amounts, which
    is what makes a heavier occupational class carry a premium slightly below the ratio of
    its inception rates.
    """
    assess = claim_assess_cost * pols_inception(t)                   # noqa: F821
    if age(t) >= benefit_end_age():
        return assess
    return assess + claim_maint_cost_mth * (pols_dis_paid(t) + pols_runoff(t))  # noqa: F821


def net_cf(t):
    """The net liability cash flow of month t, **income positive**.

    The gross *Bruttobeitrag* less the *Beitragsverrechnung* returned out of it, less the
    *BU-Rente*, the *Wiedereingliederungshilfe* and the (structurally zero) lapse benefit,
    less administration expense and *Leistungsbearbeitungskosten*.  The library-wide sign;
    :func:`liability_cf` publishes the same stream outgo-positive.

    The shape to expect of a policy issued in the frame is a large strain in its first
    month — the whole acquisition charge falls there — then thin positive margins that thin
    further as the inception rate accelerates from the mid-forties, and turn negative in the
    last years before the *Endalter*, which is exactly the *Deckungsrueckstellung* this
    model does not compute being run down.  A policy in force has the strain behind it.
    """
    return (premiums(t) - surplus_credit(t) - claims(t, ALL)         # noqa: F821
            - expenses(t) - claim_expenses(t))


def liability_cf(t):
    """The same stream as :func:`net_cf`, outgo positive: ``-net_cf(t)`` exactly.

    The orientation a valuation layer consumes: a Solvency II best estimate is
    ``sum v(t) liability_cf(t)`` over whatever risk-free term structure is supplied, plus
    a risk margin.  Published as a column beside :func:`net_cf` so the sign convention is
    verifiable in the frame rather than only in prose.
    """
    return -net_cf(t)


# ==========================================================================
# The published check_* identities


def check_net_cf_resid(t):
    """The cash-flow-statement residual in month t; zero everywhere.

    delib's first ruling: every model reconstructs :func:`net_cf` from its own published
    parts, so the headline number of a cash flow model is not the one quantity nothing
    checks.  The identity is

        net_cf(t) = prem_zahl_pp(t) x pols_prem(t)
                    - claims(t, BU_RENTE) - claims(t, REINTEGRATION)
                    - claims(t, LAPSE) - expenses(t) - claim_expenses(t)

    and the premium leg is deliberately rebuilt from the *Zahlbeitrag* **actually billed**
    times the premium-paying count rather than from ``premiums(t) - surplus_credit(t)``.
    That makes this a real reconciliation instead of a restatement of :func:`net_cf`'s own
    formula: it crosses the *Brutto* / *Zahl* split, and it fails if the premium is
    weighted by :func:`pols_if` instead of :func:`pols_prem` — which is this product's
    classic implementation error, and one that leaves every total in the frame looking
    plausible.
    """
    return net_cf(t) - (prem_zahl_pp(t) * pols_prem(t)
                        - claims(t, BU_RENTE)                        # noqa: F821
                        - claims(t, REINTEGRATION)                   # noqa: F821
                        - claims(t, LAPSE)                           # noqa: F821
                        - expenses(t) - claim_expenses(t))


def check_net_cf():
    """True when the cash flow statement reconciles in every projected month.

    No argument, one bool over all ``t``, the library-wide shape;
    :func:`check_net_cf_resid` gives the signed residual of the month that failed.  Within
    ``roll_fwd_tol`` of the month's *BU-Rente*, for each policy the point stands for.
    """
    n = proj_len()
    tol = roll_fwd_tol * max(policy_count(), 1.0)                    # noqa: F821
    for t in range(n):
        if not abs(check_net_cf_resid(t)) <= tol * max(bu_rente_pp(t), 1.0):
            return False
    return True


def check_states_resid(t):
    """The state-decomposition residual at the start of month t; zero everywhere.

    ``pols_if(t) - pols_actv(t) - pols_dis(t) - pols_runoff(t)``.

    **This is the model's structural check, and it is not trivially zero**, because
    :func:`pols_if` is built by its own roll-forward off the two exits rather than as the
    sum of the three ledgers.  What it catches is a life that leaves one ledger without
    arriving in another, or arrives in two: a recovery that both rejoins ``pols_actv`` and
    stays in the run-off, an inception counted in the disabled ledger and left in the
    active one, a claim that no onset or claim year finds.  At ``t = 0`` of a policy in
    force it catches an opening state that does not add up.  Every one of those is
    a first-order error in a multi-state model, and none of them shows in the cash flows
    as anything but a number that is slightly wrong.
    """
    return pols_if(t) - pols_actv(t) - pols_dis(t) - pols_runoff(t)


def check_states():
    """True when the three ledgers account for the whole in-force population in every
    projected month, and for none of it in the month after."""
    n = proj_len()
    tol = roll_fwd_tol * max(policy_count(), 1.0)                    # noqa: F821
    for t in range(n + 1):
        if not abs(check_states_resid(t)) <= tol:
            return False
    return True


def check_pols_roll_fwd_resid(t):
    """The in-force roll-forward residual in month t; zero everywhere.

    ``pols_if(t)`` less the count carried into month t + 1, ``pols_if_at(t + 1, BEF_NB)``,
    less the month's deaths, lapses and expiries.  Death and lapse are the only exits before
    the expiry, so inception, recovery and reactivation — which are transfers between the
    three ledgers — must **not** appear here.  Putting them in is how a multi-state model
    silently loses mass.

    Zero by construction in every month but the last, because :func:`pols_if_at` is defined
    by exactly this recursion; that the exits really are the only two is asserted by
    :func:`check_states`.  In the last covered month it is a test of its own: what the
    count has left must be what the three ledgers let go, :func:`pols_maturity`.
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
        exits = exits + pols_death(t) + pols_lapse(t) + pols_maturity(t)
    return abs(exits - policy_count()) <= tol


def check_dis_roll_fwd_resid(t):
    """The disabled-ledger roll-forward residual in month t; zero everywhere.

    ``pols_dis(t+1) - pols_dis(t) + pols_death_dis(t) + pols_recovery(t)
    - pols_inception(t) + pols_maturity_dis(t)``.  The disabled ledger gains the month's
    inceptions and loses its own deaths and its claim terminations and, in the last covered
    month, the claims still open; and nothing else — in particular it does **not** lose
    anything at the *Leistungsendalter*, where the benefit stops but the mass is held.  It
    is built by direct comparison of the ledger total against the flows, so an onset that a
    claim year drops or counts twice, a claim lost between two claim years, or a
    *Karenzzeit* mistakenly applied to the population rather than to the payment all fail
    here.
    """
    return (pols_dis(t + 1) - pols_dis(t) + pols_death_dis(t)
            + pols_recovery(t) - pols_inception(t) + pols_maturity_dis(t))


def check_dis_roll_fwd():
    """True when the disabled ledger rolls forward exactly in every projected month."""
    n = proj_len()
    tol = roll_fwd_tol * max(policy_count(), 1.0)                    # noqa: F821
    for t in range(n):
        if not abs(check_dis_roll_fwd_resid(t)) <= tol:
            return False
    return True


def check_runoff_roll_fwd_resid(t):
    """The § 174 run-off roll-forward residual in month t; zero everywhere.

    ``pols_runoff(t+1) - pols_runoff(t) + pols_death_runoff(t) + pols_reactivation(t)
    - pols_recovery(t) + pols_maturity_runoff(t)``.  The run-off gains the month's claim
    terminations and loses its own deaths and its completions and, in the last covered
    month, whoever is still in it; so a model that returns a recovery straight to
    ``pols_actv`` — the commonest way to forget § 174 — fails here immediately, and with
    it loses three monthly *BU-Renten* per recovery.
    """
    return (pols_runoff(t + 1) - pols_runoff(t) + pols_death_runoff(t)
            + pols_reactivation(t) - pols_recovery(t) + pols_maturity_runoff(t))


def check_runoff_roll_fwd():
    """True when the § 174 run-off ledger rolls forward exactly in every projected month."""
    n = proj_len()
    tol = roll_fwd_tol * max(policy_count(), 1.0)                    # noqa: F821
    for t in range(n):
        if not abs(check_runoff_roll_fwd_resid(t)) <= tol:
            return False
    return True


def check_prem_split_resid(t):
    """The *Brutto* / *Zahl* split residual in month t; zero everywhere.

    ``premiums(t) - surplus_credit(t) - prem_zahl_pp(t) x pols_prem(t)``.  The two premium
    columns must reconcile to the *Zahlbeitrag* actually billed, so that a reader can
    recover the cash collected from the frame without knowing the ratio.  It also fixes
    the *Ratenzahlungszuschlag*'s place: ``freq_load`` scales the *Bruttobeitrag* and the
    *Beitragsverrechnung* together, so it cancels out of this identity and
    ``prem_zahl_ratio(t)`` stays exactly the ratio the tariff quotes.
    """
    return premiums(t) - surplus_credit(t) - prem_zahl_pp(t) * pols_prem(t)


def check_prem_split():
    """True when the two premium columns reconcile to the *Zahlbeitrag* in every month."""
    n = proj_len()
    tol = roll_fwd_tol * max(policy_count(), 1.0)                    # noqa: F821
    for t in range(n):
        if not abs(check_prem_split_resid(t)) <= tol * max(prem_gross_ann_pp(t), 1.0):
            return False
    return True


def check_cover_end_resid(t):
    """The cover-cessation residual in month t; zero everywhere.

    ``claims(t, BU_RENTE)`` in every month whose attained age has reached
    ``benefit_end_age()``, plus ``premiums(t)`` in every month whose attained age has
    reached ``cover_end_age()``, and zero before both.

    The second term is vacuous by construction of :func:`proj_len`, which stops the frame
    in the last month of attained age ``cover_end_age() - 1``, and it is written anyway so
    that a change to the horizon cannot quietly extend the premium.  The first is the live
    one: on model point 9 the *Leistungsdauer* ends four years before the
    *Versicherungsdauer*, so from attained age 63 the *BU-Rente* is zero while the premium
    runs on to 67 — and the disabled mass is **held**, not deleted, so the state identities
    still close across the boundary.
    """
    resid = 0.0
    if age(t) >= benefit_end_age():
        resid = resid + claims(t, BU_RENTE)                          # noqa: F821
    if age(t) >= cover_end_age():
        resid = resid + premiums(t)
    return resid


def check_cover_end():
    """True when benefit and premium both stop exactly at their own contractual ages."""
    n = proj_len()
    tol = roll_fwd_tol * max(policy_count(), 1.0)                    # noqa: F821
    for t in range(n):
        if not abs(check_cover_end_resid(t)) <= tol:
            return False
    return True


# ==========================================================================
# The result frames


def result_cf():
    """Result table of cash flows, one row per month ``t = 0 .. proj_len() - 1``.

    Row 0 is the valuation month for every model point, so the frames of a block line up and
    sum row by row.  A point issued after the valuation date has zeros until its issue
    month.  The columns are ``BU_DE_S``'s.

    ``pols_if`` is the start-of-month count, which is the weight applied to every cash
    flow on the same row.  The three state columns beside it decompose it — *aktiv*,
    *leistungspflichtig* and the § 174 run-off — and ``pols_prem`` is the premium-paying
    count, which is **below** ``pols_if`` wherever anyone is in claim past the *Karenzzeit*.

    ``premiums`` is the **gross** *Bruttobeitrag* and ``surplus_credit`` the
    *Beitragsverrechnung* returned out of it, so the cash actually collected is the
    difference of the two.  ``claims_lapse`` is a column of zeros — there is no surrender
    or paid-up cash flow in this model — and is published rather than dropped so that the
    scope statement is made rather than inferred.  ``liability_cf`` is ``net_cf``
    outgo-positive.
    """
    ts = list(range(proj_len()))
    return pd.DataFrame(                                             # noqa: F821
        {
            "pols_if": [pols_if(t) for t in ts],
            "pols_actv": [pols_actv(t) for t in ts],
            "pols_dis": [pols_dis(t) for t in ts],
            "pols_runoff": [pols_runoff(t) for t in ts],
            "pols_prem": [pols_prem(t) for t in ts],
            "premiums": [premiums(t) for t in ts],
            "surplus_credit": [surplus_credit(t) for t in ts],
            "claims_bu_rente": [claims(t, BU_RENTE) for t in ts],    # noqa: F821
            "claims_reintegration": [claims(t, REINTEGRATION) for t in ts],  # noqa: F821
            "claims_lapse": [claims(t, LAPSE) for t in ts],          # noqa: F821
            "expenses": [expenses(t) for t in ts],
            "claim_expenses": [claim_expenses(t) for t in ts],
            "liability_cf": [liability_cf(t) for t in ts],
            "net_cf": [net_cf(t) for t in ts],
        },
        index=pd.Index(ts, name="t"),                                # noqa: F821
    )


def result_states():
    """Result table of transitions, rates and per-policy amounts, one row per month of the
    frame.

    ``BU_DE_S``'s columns.  The transitions are the flows at the **end** of month ``t``, so
    they are the difference between one :func:`result_cf` row's state columns and the next.

    ``recov_rate`` is the only column that is not a function of the policy's month:
    reactivation depends on claim duration.  What is published here is ``recov_rate(t +
    1)``, the rate faced in month ``t`` by a claim in its first month at the valuation date,
    which is exactly the duration profile laid out along ``t``.  Read it as the shape of the
    assumption, not as the rate applied in that month; the rate applied to a claim is that
    of its own claim year.
    """
    ts = list(range(proj_len()))
    return pd.DataFrame(                                             # noqa: F821
        {
            "pols_inception": [pols_inception(t) for t in ts],
            "pols_recovery": [pols_recovery(t) for t in ts],
            "pols_reactivation": [pols_reactivation(t) for t in ts],
            "pols_death": [pols_death(t) for t in ts],
            "pols_lapse": [pols_lapse(t) for t in ts],
            "inc_rate": [inc_rate(t) for t in ts],
            "recov_rate": [recov_rate(t + 1) for t in ts],
            "mort_rate": [mort_rate(t) for t in ts],
            "lapse_rate": [lapse_rate(t) for t in ts],
            "bu_rente_pp": [bu_rente_pp(t) for t in ts],
            "prem_gross_pp": [prem_gross_pp(t) for t in ts],
            "prem_zahl_pp": [prem_zahl_pp(t) for t in ts],
        },
        index=pd.Index(ts, name="t"),                                # noqa: F821
    )


# ---------------------------------------------------------------------------
# References

data = ("Interface", ("..", "Data"), "auto")

idx = 0

BEF_NB = 0

BEF_DECR = 1

AFT_DECR = 2

BU_RENTE = 0

REINTEGRATION = 1

LAPSE = 2

UNPAID = 0

PAID = 1

ALL = 3

entry_age_min = 15

cover_end_age_max = 67

accept_factor = 0.8

inc_load_first = 1.3

recov_load_first = 0.7

mort_dis_load_first = 0.8

mort_actv_load_first = 0.8

rechnungszins = 0.01

acq_rate = 0.025

admin_prem_rate = 0.09

admin_flat_ann = 18.0

claim_assess_cost = 800.0

claim_maint_cost_mth = 12.0

runoff_months = 3

roll_fwd_tol = 1e-10

pd = ("Module", "pandas")
