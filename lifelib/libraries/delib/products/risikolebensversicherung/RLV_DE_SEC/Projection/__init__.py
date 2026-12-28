# modelx: pseudo-python
# This file is part of a modelx model.
# It can be imported as a Python module, but functions defined herein
# are model formulas and may not be executable as standard Python.

"""The by-policy projection of the :mod:`~.RLV_DE_SEC` model; holds all formulas.

The Space is parameterized by ``idx``, the position of a model point in the table and in
every :mod:`~.RLV_DE_SEC.Data` vector, as ``basiclife.BasicTerm_SC`` is: ``Projection[7]``
is an ItemSpace projecting the table's eighth row, model point 8, twelve years in force at
the valuation date, and :func:`point_id` is its label::

    >>> Projection[7].result_cf()          # one row per month from the valuation date
    >>> Projection[7].result_pols()        # the counts, rates and amounts behind it
    >>> Projection[7].point_id()           # 8, the row's point_id

This is :mod:`~.RLV_DE_S` taught to run in force at a valuation date, as lifelib's
``basiclife.BasicTerm_SE`` extends ``basiclife.BasicTerm_S``, and then made to compile, as
``basiclife.BasicTerm_SC`` is made from ``basiclife.BasicTerm_S``. A formula of
:mod:`~.RLV_DE_S` is rewritten where it depends on where the projection starts, where it
must answer for a month outside cover, or where C cannot run what it holds; every other is
:mod:`~.RLV_DE_S`'s own. ``products/risikolebensversicherung/model-sec.md`` lists the
rewritten cells with the reason for each, and :mod:`~.RLV_DE_S`'s docstrings argue the
product: the two premium streams, the unisex tariff, the § 161 switch, the absence of any
cash value and the *Deckungskapital* there is nevertheless.

.. rubric:: Input data

Inputs are **external files**: plain CSVs living in the model folder's parent directory,
``products/risikolebensversicherung/``, read at run time rather than stored inside the
model. The model folder therefore holds nothing but formulas — no ``_data/``, no IOSpec, no
embedded values — so a diff of the model shows logic changes only, and an input can be
edited or swapped without rewriting the model. The consequence worth knowing: **the model is
not portable on its own.** Copying the ``RLV_DE_SEC`` folder without its parent's CSVs
produces a model that reads and then fails on first evaluation.

No cell here but :func:`model_point`, a reporting cell, reads a DataFrame, and the label
accessors read through it. Every other reads :mod:`~.RLV_DE_SEC.Data`'s vectors and arrays,
one element at a time: a model point's attribute at its position,
``data.issue_age()[idx]``, a table at the integers that key it. ``Data``'s docstring lists
the files, the vectors and what is checked.

.. rubric:: Naming

Cells names follow lifelib's ``basiclife.BasicTerm_S`` and :mod:`~.RLV_DE_S`. What running
in force adds is named as ``basiclife.BasicTerm_SE`` names it: ``policy_count``,
``pols_new_biz``, ``pols_if_at`` with its ``BEF_NB`` timing, and ``is_active``;
:func:`duration_mth_init`, :func:`t_entry` and :func:`end_mth` are this library's. An amount
carried into the valuation date ends ``_init``. A cell of a policy **year** rather than of a
month carries ``_y``, as :mod:`~.RLV_DE_S`'s ``sum_uplift_y`` does, and takes the year
0-based: the completed policy years ``y``, the contractual policy year ``y + 1``.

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
later. The clock is :mod:`~.RLV_DE_S`'s ``t``, and everything contractual reads it:
:func:`duration`, :func:`policy_year` and :func:`age`, and through them the
*Versicherungssumme* schedule, the *Nachversicherungsgarantie* and its § 161 windows, the
*Beitragszahlungsdauer*, the lapse table and the zero of the final policy year, the renewal
commission; and the instalment cycle of the *Zahlweise*, which starts at issue.
The first-order equivalence and the reserve are annual, on the policy year, and start at
issue whatever the valuation date.

One input reads the valuation clock instead: expense inflation, :func:`inflation_factor`,
``(1 + expense_infl) ** (t // 12)``, so that the administration charge is in valuation-date
euros for every point alike. :mod:`~.RLV_DE_S` inflates it from issue. On a point issued at
``t = 0`` the two are the same, and there every cell the two models share agrees.

.. rubric:: Counts

``pols_if(t)`` is the count that weights row ``t``: ``pols_if_at(t, BEF_DECR)``, the count
carried in from ``t - 1`` (``BEF_NB``) plus the month's new business, :func:`pols_new_biz`,
before the month's decrements. A point in force at the valuation date opens with
:func:`pols_if_init`, its ``policy_count``; one issued at or after it opens with none, and
takes its ``policy_count`` as new business in its issue month. Nothing is counted outside
cover (:func:`is_active`): before issue every count, and so every cash flow, is zero.

.. rubric:: What a policy in force brings with it

Five amounts a policy in force carries into the valuation date are read from its model
point, because today's basis would give them wrong. :func:`prem_gross_level_pp` is the
guaranteed *Bruttobeitrag*: struck at issue on the tariff of that day and unchanged for the
term, so a new *Rechnungszins* or *Sicherheitszuschlag* prices new business and moves no
policy in force; and :func:`prem_freq_load` is the *Ratenzahlungszuschlag* it was written
with, whatever today's table charges. :func:`risk_margin_rate` is the mortality margin of
that tariff as a share of that premium, fixed with it; the declaration returns
``surplus_share`` of it, scaled by ``decl_scale``, so **today's declaration reaches the
policies in force**, as § 153 VVG has it, each at its next anniversary: a *Zahlbeitrag* is a
policy year's. :func:`prem_paid_pp_init` is the bill of the year under way at the valuation
date. It holds to that year's end (:func:`is_opening_year`), and :func:`shock_lapse_factor`
compares the next year's with it: a declaration cut meanwhile raises that, and the shock
lapse answers. And :func:`lapse_cum_init` is what lapses have already taken of the issued
cohort, which :func:`sel_lapse_factor` reads.

:func:`prem_net_level_pp`, :func:`res_pp_at` and :func:`res_zill_pp_at` are diagnostics that
enter no cash flow, and are struck on today's tariff References on every point; the Zillmer
balance the last takes off is a share of the policy's own *Bruttobeitrag*.

.. rubric:: Codes

What :mod:`~.RLV_DE_S` spells as text, a timing, a kind, a sex or a smoker status, is here
an int Reference named as the text it replaces, so that every cell takes and returns C
numbers. A call site reads as it did, less the quotes: ``claims(t, DEATH)``.

==========  =====  =================================================================
Reference   Value  Meaning
==========  =====  =================================================================
BEF_NB      0      :func:`pols_if_at`: the count carried in from month t - 1
BEF_DECR    1      :func:`pols_if_at`: that count plus month t's new business
BEF_LAPSE   2      :func:`pols_if_at`: after the month's deaths, before its lapses
AFT_DECR    3      :func:`pols_if_at`: after deaths, lapses and the expiry
DEATH       0      :func:`claims`: the *Todesfallleistung*
LAPSE       1      :func:`claims`: zero, there is no *Rückkaufswert*
MATURITY    2      :func:`claims`: zero, there is no *Erlebensfallleistung*
ALL         3      :func:`claims`: the three together, ``RLV_DE_S``'s ``claims(t)``
BEF_PREM    0      :func:`res_pp_at`: before the policy year's premium
AFT_PREM    1      :func:`res_pp_at`: after it
M, F        0, 1   :func:`mort_rate_at_age`: the sex of the table row
N, R        0, 1   :func:`mort_rate_at_age`: its smoker status
==========  =====  =================================================================

.. rubric:: Reporting cells

:func:`model_point`, the label accessors, which return the model point's text as the table
spells it, and the reports :func:`result_cf`, :func:`result_cf_annual` and
:func:`result_pols` return Python values, for a reader and for the comparison with
:mod:`~.RLV_DE_S`. No cell but these calls them, so they stay Python when the model
compiles, and every other cell returns a C ``bint``, ``long long`` or ``double``.

.. rubric:: Symbols

=========================  ==============================  ==========================
Notes symbol               Cells                           Meaning
=========================  ==============================  ==========================
(none)                     point_id()                      The model point's label
(none)                     policy_count()                  Policies the point stands for
(none)                     duration_mth_init()             Policy months begun before
                                                           the valuation date
t                          duration_mth(t)                 The notes' month index
12 n                       end_mth()                       Policy month cover ends at
(frame)                    proj_len()                      Months from the valuation
                                                           date to the end of cover
(none)                     t_entry()                       First month on the books
(none)                     is_active(t)                    Whether t is inside cover
(none)                     is_opening_year(t)              Whether t is in the policy
                                                           year under way at the
                                                           valuation date
(none)                     basis_ok()                      Whether the References can
                                                           be run on
(none)                     duration(t)                     Completed policy years
y = duration(t) + 1        policy_year(t)                  Contractual policy year
x(t), x2(t)                age(t), age2(t)                 Attained ages
S0                         sum_assured()                   Initial Versicherungssumme
n                          policy_term()                   Versicherungsdauer, years
k                          prem_term()                     Beitragszahlungsdauer
f                          benefit_factor(t),              Versicherungssumme schedule
                           benefit_factor_y(y)
u                          sum_uplift(t), sum_uplift_y(y)  Cumulative NVG multiplier
B                          benefit_pp(t), benefit_pp_y(y)  Versicherungssumme
(none)                     benefit_paid_pp(t),             What a death claim pays
                           benefit_paid_pp_y(y)
sigma(t)                   suicide_factor(t)               Para 161 benefit switch
q(x) tilde                 mort_rate_at_age(s, r, x)       Shipped table rate
Q(t) tilde                 mort_rate_base(t)               Own-sex rate, first death
(unisex blend)             mort_rate_blend(t),             50/50 blend, first death
                           mort_rate_blend_y(y)
q2(t), q2m(t)              mort_rate(t), mort_rate_mth(t)  Second-order rate, annual
                                                           and monthly
q1                         mort_rate_tar(t),               First-order tariff rate
                           mort_rate_tar_y(y)
rf                         rating_factor()                 Risikozuschlag multiplier
w(t), wm(t)                lapse_rate(t),                  Lapse rate, annual and
                           lapse_rate_mth(t)               monthly
(table)                    lapse_rate_base(t)              Table lapse rate
w_cum(t)                   lapse_cum(t),                   Cumulative lapse proportion,
                           lapse_cum_init()                and at the valuation date
(none)                     lapse_surv(t)                   Its complement
M_shock(t)                 shock_lapse_factor(t)           Premium-shock multiplier
(none)                     sel_lapse_factor(t)             Loading on persisters
v^y                        disc_factor(y)                  Rechnungszins discount
p1(y)                      pols_tariff(y)                  Tariff survivorship
ae                         tariff_annuity()                Premium annuity-due
A                          tariff_claims_pv()              APV of death benefits
Gamma                      tariff_sum_pv()                 Sum-exposure annuity
G                          prem_gross_level_pp(),          Bruttobeitrag, before phi,
                           prem_gross_level_pp_init()      and as struck at issue
Gn                         prem_net_level_pp()             Actuarial Nettopraemie
(m/(1+m)) A / (G ae)       risk_margin_rate(),             Mortality margin in G, and
                           risk_margin_rate_init()         as fixed at issue
v_d                        beitragsverrechnung_rate()      Beitragsverrechnungssatz
phi                        prem_freq_load(),               Ratenzahlungszuschlag, and
                           prem_freq_load_init()           as fixed at issue
G phi                      prem_gross_pp(t)                Bruttobeitrag, annual
v_d G phi                  prem_rebate_pp(t)               Beitragsverrechnung, annual
P(t)                       prem_paid_pp(t),                Zahlbeitrag, annual, and of
                           prem_paid_pp_init()             the year before t = 0
(none)                     instalments(), prem_cycle()     Instalments a year, and the
                                                           months between them
(none)                     prem_due(t)                     Is an instalment due
(none)                     prem_gross_inst_pp(t),          The instalment, gross and
                           prem_rebate_inst_pp(t)          the rebate netted off it
P_inst(t)                  prem_inst_pp(t)                 Zahlbeitrag instalment
(reserve)                  res_pp_at(y, timing)            First-order Deckungskapital
(gezillmert)               res_zill_pp_at(y, timing)       Less the Zillmer balance
l(t)                       pols_if(t)                      In force weighting month t
(none)                     pols_if_at(t, timing)           The count at four instants
(l(0))                     pols_if_init()                  In force at the valuation
                                                           date
(none)                     pols_new_biz(t)                 Policies issued in month t
pols_death(t)              pols_death(t)                   Expected deaths
pols_lapse(t)              pols_lapse(t)                   Expected lapses
pols_maturity(t)           pols_maturity(t)                Expiring survivors
premiums(t)                premiums(t)                     Zahlbeitrag income, billed
prem_gross(t)              prem_gross(t)                   Bruttobeitrag, guaranteed
prem_rebate(t)             prem_rebate(t)                  Beitragsverrechnung
claims_death               claims(t, kind)                 Benefit outgo by kind
z k G, c0 k G              acq_cost_pp(), comm_init_pp()   Acquisition cost at issue,
                                                           and the commission in it
(1 + pi)^(t // 12)         inflation_factor(t)             Expense inflation, on the
                                                           valuation clock
maint(t)                   maint_pp(t)                     Admin plus collection cost
expenses(t)                expenses(t)                     Expense, ex commission
commissions(t)             commissions(t)                  Commission outgo
net_cf(t)                  net_cf(t)                       Net cash flow, income positive
liability_cf(t)            liability_cf(t)                 The same, outgo positive
=========================  ==============================  ==========================

.. rubric:: Sign convention

:func:`net_cf` is **income positive** — billed premiums in, claims, expenses and commission
out — the library-wide sign, and :func:`liability_cf` publishes the same stream
outgo-positive. ``expenses`` **excludes** ``commissions``, as in :mod:`~.RLV_DE_S`.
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


def issue_age():
    """The *Eintrittsalter* of the first *versicherte Person*, *Alter am Jahrestag*.

    The age at issue, not at the valuation date: ``age(0)`` is the attained age then.
    """
    return int(data.issue_age()[idx])                                # noqa: F821


def sex():
    """The first life's sex, as the table spells it: **decrement only**, never pricing.

    A reporting cell: the projection reads ``Data.sex_code``.
    """
    return model_point()["sex"]


def smoker():
    """The first life's *Raucher* / *Nichtraucher* status, as the table spells it.

    A reporting cell: the projection reads ``Data.smoker_code``.
    """
    return model_point()["smoker"]


def sum_assured():
    """S0: the initial *Versicherungssumme*, in euros."""
    return float(data.sum_assured()[idx])                            # noqa: F821


def policy_term():
    """n: the *Versicherungsdauer* in whole years, counted from issue."""
    return int(data.policy_term()[idx])                              # noqa: F821


def prem_term():
    """k: the *Beitragszahlungsdauer* in whole years from issue, at most
    :func:`policy_term`."""
    return int(data.prem_term()[idx])                                # noqa: F821


def premium_form():
    """The premium form, ``laufend`` or ``einmal``, as the table spells it.

    A reporting cell: ``Data.prem_term`` checks it, the paying term of an *Einmalbeitrag*
    being one year.
    """
    return model_point()["premium_form"]


def prem_freq():
    """The *Zahlweise*, as the table spells it.

    A reporting cell: the projection reads ``Data.instalments`` and ``Data.prem_freq_load``.
    """
    return model_point()["prem_freq"]


def benefit_schedule_id():
    """The key into *benefit_schedule.csv*, as the table spells it: a reporting cell."""
    return model_point()["benefit_schedule_id"]


def nvg_schedule_id():
    """The key into *nvg_schedule.csv*, as the table spells it: a reporting cell."""
    return model_point()["nvg_schedule_id"]


def surplus_form():
    """``beitragsverrechnung`` or ``keine``, as the table spells it.

    A reporting cell: :func:`beitragsverrechnung_rate` reads ``Data.has_surplus``.
    """
    return model_point()["surplus_form"]


def lives():
    """1 for a single life, 2 for *verbundene Leben* paying on the **first** death."""
    return int(data.lives()[idx])                                    # noqa: F821


def issue_age2():
    """The *Eintrittsalter* of the second life; 0 where ``lives = 1``."""
    return int(data.issue_age2()[idx])                               # noqa: F821


def smoker2():
    """The second life's smoker status, as the table spells it; ``-`` where ``lives = 1``.

    A reporting cell: the projection reads ``Data.smoker2_code``.
    """
    return model_point()["smoker2"]


def rating_factor():
    """rf: the *Risikozuschlag*, a multiplier on **both** mortality bases; 1.00 standard."""
    return float(data.rating_factor()[idx])                          # noqa: F821


def mort_table_id():
    """The key into *mort_table.csv*, as the table spells it: a reporting cell."""
    return model_point()["mort_table_id"]


def cover_end_age():
    """The attained age at which cover ends, ``issue_age + policy_term``."""
    return issue_age() + policy_term()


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


def prem_gross_level_pp_init():
    """The guaranteed level *Bruttobeitrag* a year of a policy in force, struck at issue.

    Before the *Ratenzahlungszuschlag*, as :func:`prem_gross_level_pp` is; 0 on a policy not
    in force.
    """
    return float(data.prem_gross_level_pp_init()[idx])               # noqa: F821


def prem_freq_load_init():
    """The *Ratenzahlungszuschlag* multiplier a policy in force was written with; 0 on any
    other."""
    return float(data.prem_freq_load_init()[idx])                    # noqa: F821


def risk_margin_rate_init():
    """The mortality margin in that *Bruttobeitrag*, fixed with it; 0 where not in force."""
    return float(data.risk_margin_rate_init()[idx])                  # noqa: F821


def prem_paid_pp_init():
    """The annual *Zahlbeitrag* of the policy year under way at the valuation date.

    ``G phi (1 - v_d)`` at the declaration that year opened on; of the year just ended where
    the valuation date is an anniversary; and 0 on a policy not in force.
    """
    return float(data.prem_paid_pp_init()[idx])                      # noqa: F821


def lapse_cum_init():
    """The share of the issued cohort lapses have taken by the valuation date, deaths left
    out; 0 where not in force."""
    return float(data.lapse_cum_init()[idx])                         # noqa: F821


# ==========================================================================
# The two clocks


def basis_ok():
    """True once every float Reference holds a number the formulas can run on.

    One that does not is refused by name, on every point alike, before anything is
    projected: :func:`proj_len` reads this first, and every report and check reads
    :func:`proj_len` first.  A NaN would otherwise read as a window that is never open or as
    a switch that is on, an infinity as certain death at a cap, and a rate past 1 would give
    :func:`mort_rate_mth` and :func:`lapse_rate_mth` no real value.  The *Rechnungszins* and
    the multiples have a bound no tariff reaches, so that one given in per cent is refused.
    """
    if not (rechnungszins >= 0.0 and rechnungszins <= 0.1):          # noqa: F821
        raise ValueError(f"rechnungszins must be a number from 0 to 0.1, not "
                         f"{float(rechnungszins)}")                  # noqa: F821
    if not (sicherheitszuschlag_m >= 0.0                             # noqa: F821
            and sicherheitszuschlag_m <= 10.0):                      # noqa: F821
        raise ValueError(f"sicherheitszuschlag_m must be a number from 0 to 10, not "
                         f"{float(sicherheitszuschlag_m)}")          # noqa: F821
    if not (sex_mix_male >= 0.0 and sex_mix_male <= 1.0):            # noqa: F821
        raise ValueError(f"sex_mix_male must be a number from 0 to 1, not "
                         f"{float(sex_mix_male)}")                   # noqa: F821
    if not (mort_be_factor >= 0.0 and mort_be_factor <= 10.0):       # noqa: F821
        raise ValueError(f"mort_be_factor must be a number from 0 to 10, not "
                         f"{float(mort_be_factor)}")                 # noqa: F821
    if not (surplus_share >= 0.0 and surplus_share <= 1.0):          # noqa: F821
        raise ValueError(f"surplus_share must be a number from 0 to 1, not "
                         f"{float(surplus_share)}")                  # noqa: F821
    if not (decl_scale >= 0.0 and decl_scale <= 10.0):               # noqa: F821
        raise ValueError(f"decl_scale must be a number from 0 to 10, not "
                         f"{float(decl_scale)}")                     # noqa: F821
    if not (v_max >= 0.0 and v_max <= 1.0):                          # noqa: F821
        raise ValueError(f"v_max must be a number from 0 to 1, not "
                         f"{float(v_max)}")                          # noqa: F821
    if not (zillmer_rate >= 0.0 and zillmer_rate <= 1.0):            # noqa: F821
        raise ValueError(f"zillmer_rate must be a number from 0 to 1, not "
                         f"{float(zillmer_rate)}")                   # noqa: F821
    if not (comm_rate_init >= 0.0 and comm_rate_init <= 1.0):        # noqa: F821
        raise ValueError(f"comm_rate_init must be a number from 0 to 1, not "
                         f"{float(comm_rate_init)}")                 # noqa: F821
    if not (beta_tariff >= 0.0 and beta_tariff <= 1.0):              # noqa: F821
        raise ValueError(f"beta_tariff must be a number from 0 to 1, not "
                         f"{float(beta_tariff)}")                    # noqa: F821
    if not (gamma_rate >= 0.0 and gamma_rate <= 1.0):                # noqa: F821
        raise ValueError(f"gamma_rate must be a number from 0 to 1, not "
                         f"{float(gamma_rate)}")                     # noqa: F821
    if not (maint_prem_pct >= 0.0 and maint_prem_pct <= 1.0):        # noqa: F821
        raise ValueError(f"maint_prem_pct must be a number from 0 to 1, not "
                         f"{float(maint_prem_pct)}")                 # noqa: F821
    if not (comm_rate_renew >= 0.0 and comm_rate_renew <= 1.0):      # noqa: F821
        raise ValueError(f"comm_rate_renew must be a number from 0 to 1, not "
                         f"{float(comm_rate_renew)}")                # noqa: F821
    if not (expense_infl >= -1.0 and expense_infl <= 1.0):           # noqa: F821
        raise ValueError(f"expense_infl must be a number from -1 to 1, not "
                         f"{float(expense_infl)}")                   # noqa: F821
    if not (claim_expense >= 0.0 and claim_expense - claim_expense == 0.0):  # noqa: F821
        raise ValueError(f"claim_expense must be a number, 0 or more, not "
                         f"{float(claim_expense)}")                  # noqa: F821
    if not (suicide_share >= 0.0 and suicide_share <= 1.0):          # noqa: F821
        raise ValueError(f"suicide_share must be a number from 0 to 1, not "
                         f"{float(suicide_share)}")                  # noqa: F821
    if not (suicide_years >= 0.0 and suicide_years - suicide_years == 0.0):  # noqa: F821
        raise ValueError(f"suicide_years must be a number, 0 or more, not "
                         f"{float(suicide_years)}")                  # noqa: F821
    if not (shock_lapse_lambda >= 0.0                                # noqa: F821
            and shock_lapse_lambda - shock_lapse_lambda == 0.0):     # noqa: F821
        raise ValueError(f"shock_lapse_lambda must be a number, 0 or more, not "
                         f"{float(shock_lapse_lambda)}")             # noqa: F821
    if not (sel_lapse_lambda >= 0.0                                  # noqa: F821
            and sel_lapse_lambda - sel_lapse_lambda == 0.0):         # noqa: F821
        raise ValueError(f"sel_lapse_lambda must be a number, 0 or more, not "
                         f"{float(sel_lapse_lambda)}")               # noqa: F821
    if not (sel_lapse_ref >= 0.0 and sel_lapse_ref <= 1.0):          # noqa: F821
        raise ValueError(f"sel_lapse_ref must be a number from 0 to 1, not "
                         f"{float(sel_lapse_ref)}")                  # noqa: F821
    if not (roll_fwd_tol >= 0.0 and roll_fwd_tol <= 1.0):            # noqa: F821
        raise ValueError(f"roll_fwd_tol must be a number from 0 to 1, not "
                         f"{float(roll_fwd_tol)}")                   # noqa: F821
    if not (val_tol >= 0.0 and val_tol <= 1.0):                      # noqa: F821
        raise ValueError(f"val_tol must be a number from 0 to 1, not "
                         f"{float(val_tol)}")                        # noqa: F821
    return True


def end_mth():
    """The policy month at which cover ends, ``12 * policy_term()``.

    ``RLV_DE_S``'s frame length, counted from issue; :func:`proj_len` counts from the
    valuation date instead.  The last covered month is ``end_mth() - 1``.
    """
    return 12 * policy_term()


def proj_len():
    """The number of months from the valuation date to the end of cover.

    ``end_mth() - duration_mth_init()``: 300 for the anchor cell issued at ``t = 0``, 216
    for model point 8, twelve years into thirty, and 303 for the anchor cell issued three
    months after the valuation date.  The frame is ``t = 0, 1, ..., proj_len() - 1``;
    ``proj_len()`` is its exclusive end and the row count of :func:`result_cf`.

    It refuses, raising ``ValueError``, a Reference the formulas cannot run on
    (:func:`basis_ok`) and, naming the point:

    * one whose cover ended at or before the valuation date, which an in-force extract
      should not carry;
    * one the contract does not issue: a *Versicherungsdauer* above ``policy_term_max``, 40
      years, an *Eintrittsalter* below ``issue_age_min``, 18, or an *Endalter* above
      ``end_age_max``, 75, on either life (``product-spec.md``).

    The three bounds and ``Data.future_horizon_mth`` are the contract the compiled model's
    caches are sized from (``spec_sec.py``).  Raising ``policy_term_max``, ``end_age_max``
    or the horizon needs the spec's sizes raised and the model rebuilt.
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
    if cover_end_age() > end_age_max:                                # noqa: F821
        raise ValueError(f"point_id {point_id()}: cover ends at attained age "
                         f"{cover_end_age()}, above end_age_max, "
                         f"{end_age_max}")                           # noqa: F821
    if lives() == 2:
        if issue_age2() < issue_age_min:                             # noqa: F821
            raise ValueError(f"point_id {point_id()}: issue_age2 {issue_age2()} is below "
                             f"issue_age_min, {issue_age_min}")      # noqa: F821
        if issue_age2() + policy_term() > end_age_max:               # noqa: F821
            raise ValueError(f"point_id {point_id()}: the second life's cover ends at "
                             f"attained age {issue_age2() + policy_term()}, above "
                             f"end_age_max, {end_age_max}")          # noqa: F821
    return n


def duration_mth_init():
    """The policy months begun before the valuation date, the ``duration_mth`` column.

    144 for a policy issued twelve years to the day before the valuation date, whose
    thirteenth annual premium is month 0's, and 145 for one issued two weeks earlier, which
    has paid it; 0 for one issued on it; and -3 for one to be issued three months after it,
    which ``Data`` admits up to ``future_horizon_mth`` months ahead.
    """
    return int(data.duration_mth()[idx])                             # noqa: F821


def duration_mth(t):
    """Policy months from issue to the start of month t, the **policy** clock.

    ``duration_mth_init() + t``.  Negative before issue.  Everything contractual reads this
    clock, through :func:`duration`, :func:`policy_year` and :func:`age`.
    """
    return duration_mth_init() + t


def t_entry():
    """The first month the policy is on the books: ``max(0, -duration_mth_init())``.

    0 for a point in force at the valuation date or issued at it, ``k`` for one issued ``k``
    months later: the base of the count's recursion and of :func:`lapse_surv`'s.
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


def is_opening_year(t):
    """Whether month t is in the policy year already under way at the valuation date.

    ``12 duration(t) < duration_mth_init()`` inside cover: that year began before the
    valuation date, and what it opened on holds until it ends.  Never on a policy whose
    anniversary the valuation date is, nor on one issued at it or after.
    """
    return is_active(t) and 12 * duration(t) < duration_mth_init()


def duration(t):
    """Completed policy **years** at the start of month t, ``duration_mth(t) // 12``.

    Negative before issue.  Every contractual schedule on this product is annual, so this is
    what the ages, the schedules, the § 161 window and the paying term are read at.
    """
    return duration_mth(t) // 12


def policy_year(t):
    """y: the contractual **1-based** policy year holding month t, ``duration(t) + 1``."""
    return duration(t) + 1


def age(t):
    """x(t): the attained age of the first life, ``issue_age + duration(t)``.

    Steps on the policy anniversary, *Alter am Jahrestag*, and not monthly.
    """
    return issue_age() + duration(t)


def age2(t):
    """x2(t): the attained age of the second life; unused where ``lives = 1``."""
    return issue_age2() + duration(t)


# ==========================================================================
# Mortality: the shipped table, and the two orders built from it


def mort_rate_at_age(sex_code, smoker_code, x):
    """q(x) tilde: the shipped second-order table rate for one life at one attained age.

    The one cell that reads *mort_table.csv*, on the point's own table; an age the table
    does not give is refused, naming the point.  Both orders and both lives are built from
    it.
    """
    if x < data.mort_age_first() or x > data.mort_age_last():        # noqa: F821
        raise ValueError(f"point_id {point_id()}: mort_table.csv has no rate at age {x}")
    row = 4 * data.mort_table_no()[idx] + 2 * sex_code + smoker_code  # noqa: F821
    return float(data.mort_table_array()[row, x])                    # noqa: F821


def mort_rate_base(t):
    """Q(t) tilde: the table rate on the policy's **own** sex, before loading or rating.

    For ``lives = 2`` the two lives are combined at table level by the first-death rule of
    independent lives, ``Q = q_A + q_B - q_A q_B`` **[std]**.  Zero outside cover.
    """
    if not is_active(t):
        return 0.0
    s = data.sex_code()[idx]                                         # noqa: F821
    q_a = mort_rate_at_age(s, data.smoker_code()[idx], age(t))       # noqa: F821
    if lives() == 1:
        return q_a
    q_b = mort_rate_at_age(s, data.smoker2_code()[idx], age2(t))     # noqa: F821
    return q_a + q_b - q_a * q_b


def mort_rate_blend_y(y):
    """The unisex blend of the sex-distinct table rates in the policy year after ``y``.

    ``sex_mix_male`` weights the male table and its complement the female one **[std]**, and
    for ``lives = 2`` the two blends are combined as :func:`mort_rate_base` combines two
    rates, again before any loading.  This is what a German tariff is priced on.
    """
    r = data.smoker_code()[idx]                                      # noqa: F821
    x = issue_age() + y
    q_a = (sex_mix_male * mort_rate_at_age(M, r, x)                  # noqa: F821
           + (1.0 - sex_mix_male) * mort_rate_at_age(F, r, x))       # noqa: F821
    if lives() == 1:
        return q_a
    r = data.smoker2_code()[idx]                                     # noqa: F821
    x = issue_age2() + y
    q_b = (sex_mix_male * mort_rate_at_age(M, r, x)                  # noqa: F821
           + (1.0 - sex_mix_male) * mort_rate_at_age(F, r, x))       # noqa: F821
    return q_a + q_b - q_a * q_b


def mort_rate_blend(t):
    """The unisex blend of month t's policy year, :func:`mort_rate_blend_y`; zero outside
    cover."""
    return mort_rate_blend_y(duration(t)) if is_active(t) else 0.0


def sel_lapse_factor(t):
    """The selective-lapse loading on persisters' mortality; 1.0 in the base run.

    ``1 + sel_lapse_lambda max(0, lapse_cum(t) - sel_lapse_ref)``.  Driven off the lapse
    rates alone and never off :func:`pols_if`, so switching it on does not make the
    projection circular.
    """
    return 1.0 + sel_lapse_lambda * max(lapse_cum(t) - sel_lapse_ref, 0.0)  # noqa: F821


def mort_rate(t):
    """q2(t): the **second-order** annual death rate actually projected.

    ``mort_be_factor x rating_factor x mort_rate_base(t) x sel_lapse_factor(t)``, the
    policy's own sex and smoker status, rated, and loaded for selective lapse where that
    module is on. The *Sicherheitszuschlag* must not appear in it.  Capped at 1, certain
    death, past which :func:`mort_rate_mth` has no real value; ``RLV_DE_S`` leaves it
    uncapped, and no shipped point comes near.
    """
    return min(mort_be_factor * rating_factor()                      # noqa: F821
               * mort_rate_base(t) * sel_lapse_factor(t), 1.0)


def mort_rate_mth(t):
    """q2m(t): the **monthly** death rate applied at the end of month t **[std]**.

    ``1 - (1 - q2(t))^(1/12)``, so that twelve months of it compound back to ``q2(t)``.
    """
    return 1.0 - (1.0 - mort_rate(t)) ** (1.0 / 12.0)


def mort_rate_tar_y(y):
    """q1: the **first-order** tariff rate of the policy year after ``y`` completed years.

    ``(1 + m) x rf x`` the unisex blend.  It prices the *Bruttobeitrag* and the first-order
    *Deckungskapital* and enters nothing else.  A rate that reaches 1 is refused, naming the
    point: no level premium can be struck on a survivorship that ends inside cover.
    """
    q = (1.0 + sicherheitszuschlag_m) * rating_factor() * mort_rate_blend_y(y)  # noqa: F821
    if q >= 1.0:
        raise ValueError(f"point_id {point_id()}: the first-order death rate of policy "
                         f"year {y + 1}, {q}, is not below 1")
    return q


def mort_rate_tar(t):
    """q1(t): the first-order rate of month t's policy year, :func:`mort_rate_tar_y`; zero
    outside cover."""
    return mort_rate_tar_y(duration(t)) if is_active(t) else 0.0


# ==========================================================================
# The Versicherungssumme, and the para 161 benefit switch


def benefit_factor_y(y):
    """f: the *Versicherungssumme* factor after ``y`` completed years.

    The one cell that reads *benefit_schedule.csv*, at the contractual policy year
    ``y + 1``; a year the schedule does not give is refused, naming the point.
    """
    s = data.benefit_schedule_no()[idx]                              # noqa: F821
    if y < 0 or y + 1 > data.benefit_last_year()[s]:                 # noqa: F821
        raise ValueError(f"point_id {point_id()}: benefit_schedule.csv has no factor for "
                         f"policy year {y + 1}")
    return float(data.benefit_schedule_array()[s, y + 1])            # noqa: F821


def benefit_factor(t):
    """f(t): the schedule factor of month t's policy year, flat across its twelve months;
    zero outside cover."""
    return benefit_factor_y(duration(t)) if is_active(t) else 0.0


def sum_uplift_y(y):
    """u(y): the cumulative *Nachversicherungsgarantie* multiplier after ``y`` completed
    years.

    The one cell that reads *nvg_schedule.csv*, at the contractual policy year ``y + 1``; a
    year the schedule does not give is refused, naming the point.
    """
    s = data.nvg_schedule_no()[idx]                                  # noqa: F821
    if y < 0 or y + 1 > data.nvg_last_year()[s]:                     # noqa: F821
        raise ValueError(f"point_id {point_id()}: nvg_schedule.csv has no multiplier for "
                         f"policy year {y + 1}")
    return float(data.nvg_schedule_array()[s, y + 1])                # noqa: F821


def sum_uplift(t):
    """u(t): the multiplier of month t's policy year, :func:`sum_uplift_y`; zero outside
    cover."""
    return sum_uplift_y(duration(t)) if is_active(t) else 0.0


def benefit_pp_y(y):
    """B: the *Versicherungssumme* after ``y`` completed years, ``S0 f u``.

    The **contractual** sum, which the tariff is struck on.  What a death claim pays is
    :func:`benefit_paid_pp`.
    """
    return sum_assured() * benefit_factor_y(y) * sum_uplift_y(y)


def benefit_pp(t):
    """B(t): the *Versicherungssumme* in force in month t, :func:`benefit_pp_y`; zero
    outside cover."""
    return benefit_pp_y(duration(t)) if is_active(t) else 0.0


def benefit_paid_pp_y(y):
    """What a death claim after ``y`` completed years pays, after the § 161 VVG switch.

    The switch runs **tranche by tranche**: the base cover's three-year window runs from
    issue, and a *Nachversicherungsgarantie* increment granted at the anniversary opening
    year ``s`` carries its own, ``s <= y < s + suicide_years``.  Inside a window
    ``suicide_share`` of the deaths, **[std]**, are paid nothing, the *Rückkaufswert* being
    nil::

        S0 f(y) sum_s (u(s) - u(s - 1)) sigma_s(y),   u(-1) = 0

    ``RLV_DE_S`` forms the sum in every month; here it is formed once a policy year.
    """
    total = 0.0
    before = 0.0
    for s in range(y + 1):
        u = sum_uplift_y(s)
        if y < s + suicide_years:                                    # noqa: F821
            total += (u - before) * (1.0 - suicide_share)            # noqa: F821
        else:
            total += u - before
        before = u
    return sum_assured() * benefit_factor_y(y) * total


def benefit_paid_pp(t):
    """What a death claim in month t pays, :func:`benefit_paid_pp_y`; zero outside cover."""
    return benefit_paid_pp_y(duration(t)) if is_active(t) else 0.0


def suicide_factor(t):
    """sigma(t): the § 161 switch as a ratio, ``benefit_paid_pp(t) / benefit_pp(t)``.

    1 where the contractual sum is 0, as it is outside cover.
    """
    b = benefit_pp(t)
    if b == 0.0:
        return 1.0
    return benefit_paid_pp(t) / b


# ==========================================================================
# Lapse


def lapse_rate_base(t):
    """The table lapse rate of month t's policy year, from *lapse_table.csv* **[std]**.

    The one cell that reads the table; a policy year it does not give is refused, naming the
    point.  Zero outside cover.
    """
    if not is_active(t):
        return 0.0
    y = policy_year(t)
    if y > data.lapse_last_year():                                   # noqa: F821
        raise ValueError(f"point_id {point_id()}: lapse_table.csv has no rate for policy "
                         f"year {y}")
    return float(data.lapse_rate_array()[y])                         # noqa: F821


def shock_lapse_factor(t):
    """M_shock(t): the premium-shock lapse multiplier; 1.0 in the base run.

    ``1 + shock_lapse_lambda max(0, P / P_12 - 1)``, the annual *Zahlbeitrag* of month t's
    policy year against that of the year before it, for the whole of the year, and 1.0
    through policy year 1, which has no preceding bill, and where that bill was nothing.
    In the first year that opens at the valuation date or after it the preceding bill is
    :func:`prem_paid_pp_init`.  Until then it is 1.0: the bill before the one under way is
    no part of the opening state, and the two are taken to be level.
    """
    if (shock_lapse_lambda == 0.0 or duration(t) <= 0                # noqa: F821
            or is_opening_year(t)):
        return 1.0
    before = prem_paid_pp(t - 12) if t >= 12 else prem_paid_pp_init()
    if before <= 0.0:
        return 1.0
    return 1.0 + shock_lapse_lambda * max(prem_paid_pp(t) / before - 1.0, 0.0)  # noqa: F821


def lapse_rate(t):
    """w(t): the annual lapse rate of month t's policy year.

    The table rate times the premium-shock multiplier, and **exactly 0 through the whole of
    the final policy year**, whose survivors leave through :func:`pols_maturity`.  Capped at
    1, past which :func:`lapse_rate_mth` has no real value; ``RLV_DE_S`` leaves it uncapped.
    """
    if duration(t) >= policy_term() - 1:
        return 0.0
    return min(lapse_rate_base(t) * shock_lapse_factor(t), 1.0)


def lapse_rate_mth(t):
    """wm(t): the lapse rate applied at the **end** of month t, after the death decrement.

    ``1 - (1 - w(t))^(1/12)`` **[std]**, so that twelve months of it compound back to
    ``w(t)``.
    """
    return 1.0 - (1.0 - lapse_rate(t)) ** (1.0 / 12.0)


def lapse_surv(t):
    """The share of the issued cohort lapses have left at the start of month t, deaths left
    out.

    ``1 - lapse_cum_init()`` at :func:`t_entry` and before, then ``(1 - wm)`` a month: one
    cell a month, where ``RLV_DE_S`` forms the product anew in every month.
    """
    if t <= t_entry():
        return 1.0 - lapse_cum_init()
    return lapse_surv(t - 1) * (1.0 - lapse_rate_mth(t - 1))


def lapse_cum(t):
    """w_cum(t): the cumulative lapse proportion entering month t, ``1 - lapse_surv(t)``.

    A proportion of the issued cohort on a **lapse-only** basis, which
    :func:`sel_lapse_factor` reads: a policy in force brings its own, so that the loading
    does not start again at the valuation date.
    """
    return 1.0 - lapse_surv(t)


# ==========================================================================
# Pricing: the Bruttobeitrag by first-order equivalence, struck once at issue


def disc_factor(y):
    """v^y: the *Rechnungszins* discount factor over ``y`` policy years.

    It appears only in the premium equivalence and the first-order *Deckungskapital*;
    nothing in this library discounts a published cash flow.
    """
    return (1.0 + rechnungszins) ** -y                               # noqa: F821


def pols_tariff(y):
    """p1(y): tariff survivorship after ``y`` policy years — **mortality only**, from issue.

    Lapse is not a German first-order basis element, which is also what keeps the premium
    free of the behavioural assumptions.
    """
    if y <= 0:
        return 1.0
    return pols_tariff(y - 1) * (1.0 - mort_rate_tar_y(y - 1))


def tariff_annuity():
    """ae: the premium annuity-due over the paying term, ``sum v^y p1(y)``, ``y < k``."""
    total = 0.0
    for y in range(prem_term()):
        total += disc_factor(y) * pols_tariff(y)
    return total


def tariff_claims_pv():
    """A: the present value of the death benefits, ``sum v^(y+1) p1(y) q1(y) B(y)``.

    Over the whole cover period, benefits paid at the end of the policy year of death: the
    tariff's convention, not the projection's.
    """
    total = 0.0
    for y in range(policy_term()):
        total += (disc_factor(y + 1) * pols_tariff(y)
                  * mort_rate_tar_y(y) * benefit_pp_y(y))
    return total


def tariff_sum_pv():
    """Gamma: the sum-exposure annuity ``sum v^y p1(y) B(y)``, over the whole cover
    period."""
    total = 0.0
    for y in range(policy_term()):
        total += disc_factor(y) * pols_tariff(y) * benefit_pp_y(y)
    return total


def prem_gross_level_pp():
    """G: the level *Bruttobeitrag* per policy, **before** the *Ratenzahlungszuschlag*.

    **The guaranteed premium.**  On a policy in force it is what the policy was written at,
    :func:`prem_gross_level_pp_init`.  On a policy issued at the valuation date or after it,
    it is struck by first-order equivalence on today's tariff References, ``RLV_DE_S``'s::

        G = ( A + gamma Gamma ) / ( (1 - beta) ae - z k )

    A tariff whose loadings exceed the annuity, and one that comes to no premium, is
    refused, naming the point.
    """
    if duration_mth_init() > 0:
        return prem_gross_level_pp_init()
    denom = ((1.0 - beta_tariff) * tariff_annuity()                  # noqa: F821
             - zillmer_rate * prem_term())                           # noqa: F821
    if denom <= 0.0:
        raise ValueError(f"point_id {point_id()}: degenerate premium equivalence: loadings "
                         f"exceed the annuity")
    g = (tariff_claims_pv() + gamma_rate * tariff_sum_pv()) / denom  # noqa: F821
    if g <= 0.0:
        raise ValueError(f"point_id {point_id()}: the Bruttobeitrag is {g}, not above 0")
    return g


def prem_net_level_pp():
    """Gn: the actuarial *Nettoprämie* ``A / ae`` — a pricing quantity, never a cash flow.

    On today's tariff References, on every point: the reserve's premium, and a diagnostic.
    """
    return tariff_claims_pv() / tariff_annuity()


def risk_margin_rate():
    """The tariff's mortality margin as a share of the *Bruttobeitrag*,
    ``(m/(1+m)) A / (G ae)``.

    The margin's present value over the premium's, both at issue.  Fixed by the tariff a
    policy was written on, so a policy in force brings its own,
    :func:`risk_margin_rate_init`.
    """
    if duration_mth_init() > 0:
        return risk_margin_rate_init()
    return (sicherheitszuschlag_m / (1.0 + sicherheitszuschlag_m)    # noqa: F821
            * tariff_claims_pv() / (prem_gross_level_pp() * tariff_annuity()))


def beitragsverrechnung_rate():
    """v_d: the declared *Beitragsverrechnungssatz*, derived and not assumed.

    ``min(v_max, decl_scale surplus_share risk_margin_rate())``: the declaration returns
    ``surplus_share`` of the tariff's mortality margin, the MindZV minimum of 90 % of the
    *Risikoergebnis*, over the paying term.  ``decl_scale`` is the stress lever, and it is
    **today's**: it reaches a policy in force, from its next anniversary, and one not yet
    issued alike, as § 153 VVG confers an entitlement to participate and not to a level.
    Zero where ``surplus_form`` is ``keine``.
    """
    if data.has_surplus()[idx] == 0:                                 # noqa: F821
        return 0.0
    return min(decl_scale * surplus_share * risk_margin_rate(), v_max)  # noqa: F821


# ==========================================================================
# What is billed


def prem_freq_load():
    """phi: the *Ratenzahlungszuschlag* multiplier of this policy's *Zahlweise* **[std]**.

    Part of the guaranteed premium: a policy in force keeps its own,
    :func:`prem_freq_load_init`, and *freq_loading_table.csv* prices new business.
    """
    if duration_mth_init() > 0:
        return prem_freq_load_init()
    return float(data.prem_freq_load()[idx])                         # noqa: F821


def instalments():
    """The number of premium instalments a year for this policy's *Zahlweise*: 1, 2, 4 or
    12."""
    return int(data.instalments()[idx])                              # noqa: F821


def prem_cycle():
    """Months between premium instalments, ``12 // instalments()``."""
    return 12 // instalments()


def prem_due(t):
    """Whether a premium instalment falls due at the **beginning** of month t.

    ``duration_mth(t) % prem_cycle() == 0``, on the policy clock: the cycle starts at issue,
    so a policy in force mid-year pays its next instalment where its *Zahlweise* puts it.
    None falls due outside cover; whether the paying term is over is
    :func:`prem_gross_pp`'s.
    """
    return is_active(t) and duration_mth(t) % prem_cycle() == 0


def prem_gross_pp(t):
    """The **annual** *Bruttobeitrag* per in-force policy in month t's policy year.

    ``G phi``, **the guaranteed stream.**  Zero outside cover and from the end of the
    *Beitragszahlungsdauer*.  It does not enter :func:`net_cf`.
    """
    if not is_active(t) or duration(t) >= prem_term():
        return 0.0
    return prem_gross_level_pp() * prem_freq_load()


def prem_rebate_pp(t):
    """The **annual** *Beitragsverrechnung* per in-force policy, ``v_d G phi``.

    In the policy year under way at the valuation date, what that year opened on: the
    *Bruttobeitrag* less :func:`prem_paid_pp_init`, and none where the bill, rounded to the
    cent, is a hair above it.  Zero where :func:`prem_gross_pp` is.
    """
    if not is_active(t) or duration(t) >= prem_term():
        return 0.0
    if is_opening_year(t):
        return max(prem_gross_pp(t) - prem_paid_pp_init(), 0.0)
    return beitragsverrechnung_rate() * prem_gross_level_pp() * prem_freq_load()


def prem_paid_pp(t):
    """P(t): the **annual** *Zahlbeitrag* per in-force policy — what the customer is billed.

    ``prem_gross_pp(t) - prem_rebate_pp(t)``.  **Not guaranteed**: a cut declaration raises
    it toward the *Bruttobeitrag* with no procedure and no remedy, at the next anniversary.
    """
    return prem_gross_pp(t) - prem_rebate_pp(t)


def prem_gross_inst_pp(t):
    """The *Bruttobeitrag* instalment falling due in month t, or zero."""
    return prem_gross_pp(t) / instalments() if prem_due(t) else 0.0


def prem_rebate_inst_pp(t):
    """The *Beitragsverrechnung* netted off month t's instalment, or zero."""
    return prem_rebate_pp(t) / instalments() if prem_due(t) else 0.0


def prem_inst_pp(t):
    """P_inst(t): the *Zahlbeitrag* instalment actually collected per policy in month t.

    ``prem_gross_inst_pp(t) - prem_rebate_inst_pp(t)``, formed as the difference so that the
    split identity holds instalment by instalment.
    """
    return prem_gross_inst_pp(t) - prem_rebate_inst_pp(t)


# ==========================================================================
# The first-order Deckungskapital — a pricing diagnostic, not a provision


def res_pp_at(y, timing):
    """The first-order **net** *Deckungskapital* per policy after ``y`` policy years.

    ``BEF_PREM``
        before the year's premium: ``sum v^(u-y+1) (p1(u)/p1(y)) q1(u) B(u)`` over
        ``u = y .. n - 1``, less ``Gn sum v^(u-y) (p1(u)/p1(y))`` over ``u = y .. k - 1``.

    ``AFT_PREM``
        the same plus ``Gn`` where a premium is due in the year.

    Zero at issue by the equivalence, zero at expiry by exhaustion, and positive in between:
    a level premium against a rising death rate overcharges early.  **A pricing diagnostic
    and not a balance-sheet provision**: it enters no cash flow, and it is struck on today's
    tariff References on every point, a policy in force among them.
    """
    if timing == AFT_PREM:                                           # noqa: F821
        return res_pp_at(y, BEF_PREM) + (                            # noqa: F821
            prem_net_level_pp() if y < prem_term() else 0.0)
    if timing != BEF_PREM:                                           # noqa: F821
        raise ValueError("invalid timing")
    if y >= policy_term():
        return 0.0
    p = pols_tariff(y)
    claims_pv = 0.0
    for u in range(y, policy_term()):
        claims_pv += (disc_factor(u - y + 1) * (pols_tariff(u) / p)
                      * mort_rate_tar_y(u) * benefit_pp_y(u))
    annuity = 0.0
    for u in range(y, prem_term()):
        annuity += disc_factor(u - y) * (pols_tariff(u) / p)
    return claims_pv - prem_net_level_pp() * annuity


def res_zill_pp_at(y, timing):
    """The *gezillmerte* companion of :func:`res_pp_at`.

    Less the unamortised Zillmer balance: ``-z k G`` at issue, negative from the first day,
    and back to zero at expiry; a diagnostic, like the reserve it adjusts.
    """
    p = pols_tariff(y) if y < policy_term() else 1.0
    remaining = 0.0
    for u in range(y, prem_term()):
        remaining += disc_factor(u - y) * (pols_tariff(u) / p)
    return (res_pp_at(y, timing) - zillmer_rate * prem_term()        # noqa: F821
            * prem_gross_level_pp() * remaining / tariff_annuity())


# ==========================================================================
# Decrements


def pols_if(t):
    """l(t): the number of policies in force at time t, the count that weights row t.

    ``pols_if_at(t, BEF_DECR)``: the count carried in from month t - 1 plus month t's new
    business, before month t's decrements.  On a point issued at ``t = 0`` that is exactly
    ``RLV_DE_S``'s ``pols_if``, the count at the start of the month.  Zero outside cover.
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

    ``BEF_LAPSE``
        After the month's deaths, the population its lapses are taken from.

    ``AFT_DECR``
        After deaths, lapses and, in the last month, the expiry.

    ``BEF_NB`` takes month t - 1's decrements off itself, as ``RLV_DE_S`` subtracts them,
    deaths and then lapses, so that the chain of calls from month t back to :func:`t_entry`
    is one cell a month: a compiled model runs that chain on the C stack.
    """
    if timing == BEF_NB:                                             # noqa: F821
        if not is_active(t):
            return 0.0
        if t == t_entry():
            return pols_if_init()
        n = pols_if_at(t - 1, BEF_NB) + pols_new_biz(t - 1)          # noqa: F821
        q = mort_rate_mth(t - 1)
        return n - n * q - n * (1.0 - q) * lapse_rate_mth(t - 1)
    elif timing == BEF_DECR:                                         # noqa: F821
        return pols_if_at(t, BEF_NB) + pols_new_biz(t)               # noqa: F821
    elif timing == BEF_LAPSE:                                        # noqa: F821
        return pols_if(t) * (1.0 - mort_rate_mth(t))
    elif timing == AFT_DECR:                                         # noqa: F821
        return pols_if(t) - pols_death(t) - pols_lapse(t) - pols_maturity(t)
    else:
        raise ValueError("invalid timing")


def pols_new_biz(t):
    """Number of policies issued in month t: ``policy_count()`` where ``duration_mth(t)`` is
    0.

    ``t = 0`` for a point issued at the valuation date, ``t = k`` for one issued ``k``
    months later.  A point already in force at the valuation date has none.
    """
    return policy_count() if is_active(t) and duration_mth(t) == 0 else 0.0


def pols_death(t):
    """l(t) q2m(t): expected deaths in month t, claimed at the end of the month."""
    return pols_if(t) * mort_rate_mth(t)


def pols_lapse(t):
    """Lapses at the end of month t, taken from the survivors of the death decrement.

    ``l(t)(1 - q2m(t)) wm(t)``.  Pays **nothing**: there is no *Rückkaufswert*.
    """
    return pols_if_at(t, BEF_LAPSE) * lapse_rate_mth(t)              # noqa: F821


def pols_maturity(t):
    """The expiring survivors, in the **last covered month**, ``duration_mth(t)`` one below
    :func:`end_mth`; zero in every other.  Nothing is paid for them."""
    if duration_mth(t) != end_mth() - 1:
        return 0.0
    return pols_if(t) * (1.0 - mort_rate_mth(t))


# ==========================================================================
# Cash flows


def premiums(t):
    """*Zahlbeitrag* income at the **beginning** of month t: ``prem_inst_pp(t) l(t)``.

    **The billed stream, and the one inside** :func:`net_cf`.
    """
    return prem_inst_pp(t) * pols_if(t)


def prem_gross(t):
    """*Bruttobeitrag* instalments on the in-force cohort — the **guaranteed** stream.

    Published beside :func:`premiums` and **not** part of :func:`net_cf`.
    """
    return prem_gross_inst_pp(t) * pols_if(t)


def prem_rebate(t):
    """The *Beitragsverrechnung* on the in-force cohort, ``prem_rebate_inst_pp(t) l(t)``."""
    return prem_rebate_inst_pp(t) * pols_if(t)


def claims(t, kind):
    """Benefit outgo in month t, by kind.

    ``DEATH``
        the *Todesfallleistung* at the end of the month of death,
        ``benefit_paid_pp(t) x pols_death(t)``, after the § 161 switch.

    ``LAPSE``, ``MATURITY``
        **zero, always**: § 169 Abs. 1 VVG gives a term assurance no *Rückkaufswert*, and a
        term contract pays nothing at expiry.  Stated rather than inferred.

    ``ALL``
        the three together, ``RLV_DE_S``'s ``claims(t)``.
    """
    if kind == ALL:                                                  # noqa: F821
        return claims(t, DEATH) + claims(t, LAPSE) + claims(t, MATURITY)  # noqa: F821
    if kind == DEATH:                                                # noqa: F821
        return benefit_paid_pp(t) * pols_death(t)
    if kind == LAPSE:                                                # noqa: F821
        return 0.0
    if kind == MATURITY:                                             # noqa: F821
        return 0.0
    raise ValueError("invalid kind")


def acq_cost_pp():
    """The total acquisition cost per policy issued, ``z k G`` **[std]**.

    25 permille of the *Beitragssumme*, of which :func:`comm_init_pp` is the initial
    *Abschlussprovision*.  Incurred on :func:`pols_new_biz` alone: on a policy in force it
    is sunk.
    """
    return zillmer_rate * prem_term() * prem_gross_level_pp()        # noqa: F821


def comm_init_pp():
    """The initial *Abschlussprovision* per policy issued, ``c0 k G`` **[std]**."""
    return comm_rate_init * prem_term() * prem_gross_level_pp()      # noqa: F821


def inflation_factor(t):
    """Expense inflation on the sum-related administration charge.

    ``(1 + pi) ** (t // 12)``, on the **valuation** clock: ``t`` counts months from the
    valuation date, so the charge is in valuation-date euros whatever the policy's age, and
    every point of a block inflates alike, stepping each year after the valuation date.
    ``RLV_DE_S`` inflates from issue; on a point issued at ``t = 0`` the two are the same.
    """
    return (1.0 + expense_infl) ** (t // 12)                         # noqa: F821


def maint_pp(t):
    """Maintenance expense per in-force policy at the beginning of month t **[std]**.

    A twelfth of ``gamma B(t)``, inflated, plus ``maint_prem_pct`` of the instalment
    actually collected.
    """
    return (gamma_rate * benefit_pp(t) * inflation_factor(t) / 12.0  # noqa: F821
            + maint_prem_pct * prem_inst_pp(t))                      # noqa: F821


def expenses(t):
    """Total expense outgo in month t, **excluding** commission.

    Acquisition cost net of the initial commission on the policies issued in the month,
    :func:`pols_new_biz`, never on a policy already in force; maintenance and collection on
    the in-force; and the claim expense on the month's deaths **[std]**.
    """
    return ((acq_cost_pp() - comm_init_pp()) * pols_new_biz(t)
            + maint_pp(t) * pols_if(t)
            + claim_expense * pols_death(t))                         # noqa: F821


def commissions(t):
    """Commission outgo in month t **[std]**.

    The initial *Abschlussprovision* on the policies issued in the month, plus the
    *Bestandspflegeprovision* on each *Zahlbeitrag* instalment from policy year 2.
    """
    renew = (comm_rate_renew * prem_inst_pp(t) * pols_if(t)          # noqa: F821
             if duration(t) >= 1 else 0.0)
    return comm_init_pp() * pols_new_biz(t) + renew


def net_cf(t):
    """Net liability cash flow in month t, **income positive** and undiscounted.

    ``premiums(t) - claims(t, ALL) - expenses(t) - commissions(t)``, the *billed* premium
    and not the guaranteed one.
    """
    return premiums(t) - claims(t, ALL) - expenses(t) - commissions(t)  # noqa: F821


def liability_cf(t):
    """The same stream, outgo positive: ``-net_cf(t)`` exactly."""
    return -net_cf(t)


# ==========================================================================
# The published check_* identities


def check_net_cf_resid(t):
    """The cash-flow-statement residual in month t; zero everywhere.

    :func:`net_cf`, which takes the claims together, less the statement rebuilt from each
    kind of claim: a kind that exists in the model and not in the total shows here.
    ``RLV_DE_S`` rebuilds it from :func:`result_cf`'s row; a compiled cell cannot read a
    report, so this reads the cells the report prints, and a test holds the two together.
    """
    return net_cf(t) - (
        premiums(t) - claims(t, DEATH) - claims(t, LAPSE)            # noqa: F821
        - claims(t, MATURITY) - expenses(t) - commissions(t))        # noqa: F821


def check_net_cf():
    """True when the cash flow statement reconciles in every projected month.

    Within ``val_tol`` of the sum insured, for each policy the point stands for.
    """
    n = proj_len()
    tol = val_tol * max(sum_assured(), 1.0) * max(policy_count(), 1.0)  # noqa: F821
    for t in range(n):
        if not abs(check_net_cf_resid(t)) <= tol:
            return False
    return True


def check_pols_roll_fwd_resid(t):
    """The in-force roll-forward residual in month t; zero everywhere.

    ``pols_if(t)`` less the count carried into month t + 1, ``pols_if_at(t + 1, BEF_NB)``,
    less the month's deaths, lapses and expiries.  ``pols_if(t + 1)`` adds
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


def check_prem_split_resid(t):
    """The premium-split residual in month t: ``Brutto - Zahl - Verrechnung``; zero."""
    return (prem_gross_inst_pp(t) - prem_inst_pp(t)
            - prem_rebate_inst_pp(t))


def check_prem_split():
    """True when the premium splits, and stays inside its domain, in every projected month.

    Where an instalment is due inside the paying term the rebate is 0 or more and below the
    gross instalment; in every other month all three instalments are exactly zero.
    """
    n = proj_len()
    tol = val_tol * max(sum_assured(), 1.0)                          # noqa: F821
    for t in range(n):
        if not abs(check_prem_split_resid(t)) <= tol:
            return False
        if not abs(prem_gross_pp(t) - prem_paid_pp(t) - prem_rebate_pp(t)) <= tol:
            return False
        if duration(t) < prem_term() and prem_due(t):
            if not 0.0 <= prem_rebate_inst_pp(t) < prem_gross_inst_pp(t):
                return False
        elif not (prem_gross_inst_pp(t) == 0.0 and prem_rebate_inst_pp(t) == 0.0
                  and prem_inst_pp(t) == 0.0):
            return False
    return True


def check_res_roll_fwd_resid(y):
    """The Thiele residual of the first-order *Deckungskapital* in the policy year after
    ``y``; zero.

    ``res_pp_at(y, AFT_PREM) (1 + i) - q1(y) B(y) - (1 - q1(y)) res_pp_at(y + 1,
    BEF_PREM)``.
    """
    q = mort_rate_tar_y(y)
    return (res_pp_at(y, AFT_PREM) * (1.0 + rechnungszins)           # noqa: F821
            - (q * benefit_pp_y(y) + (1.0 - q) * res_pp_at(y + 1, BEF_PREM)))  # noqa: F821


def check_res_roll_fwd():
    """True when the reserve rolls forward, opens at zero and closes at zero.

    Over the whole term from issue on every point: the reserve is the tariff's, not the
    projection's.
    """
    proj_len()
    tol = val_tol * max(sum_assured(), 1.0)                          # noqa: F821
    if not abs(res_pp_at(0, BEF_PREM)) <= tol:                       # noqa: F821
        return False
    if not abs(res_pp_at(policy_term(), BEF_PREM)) <= tol:           # noqa: F821
        return False
    for y in range(policy_term()):
        if not abs(check_res_roll_fwd_resid(y)) <= tol:
            return False
    return True


def check_no_cash_value_resid(t):
    """The non-death benefit residual: ``claims(t, LAPSE) + claims(t, MATURITY)``; zero.

    Zero by construction, and published because the zero is a statutory and contractual
    fact: an edit that wires a surrender value in fails here.
    """
    return claims(t, LAPSE) + claims(t, MATURITY)                    # noqa: F821


def check_no_cash_value():
    """True when a lapse and an expiry both pay nothing in every projected month."""
    n = proj_len()
    for t in range(n):
        if not abs(check_no_cash_value_resid(t)) <= val_tol:         # noqa: F821
            return False
    return True


# ==========================================================================
# Result frames


def result_cf():
    """Result table of cash flows, one row per month ``t = 0 .. proj_len() - 1``.

    Row 0 is the valuation month for every model point, so the frames of a block line up and
    sum row by row.  A point issued after the valuation date has zeros until its issue
    month. The columns are ``RLV_DE_S``'s: ``prem_gross`` and ``prem_rebate`` do **not**
    enter ``net_cf``, ``premiums`` does, and ``liability_cf`` is ``net_cf`` outgo-positive.
    """
    ts = list(range(proj_len()))
    return pd.DataFrame(                                             # noqa: F821
        {
            "pols_if": [pols_if(t) for t in ts],
            "prem_gross": [prem_gross(t) for t in ts],
            "premiums": [premiums(t) for t in ts],
            "prem_rebate": [prem_rebate(t) for t in ts],
            "claims_death": [claims(t, DEATH) for t in ts],          # noqa: F821
            "claims_lapse": [claims(t, LAPSE) for t in ts],          # noqa: F821
            "claims_maturity": [claims(t, MATURITY) for t in ts],    # noqa: F821
            "expenses": [expenses(t) for t in ts],
            "commissions": [commissions(t) for t in ts],
            "net_cf": [net_cf(t) for t in ts],
            "liability_cf": [liability_cf(t) for t in ts],
        },
        index=pd.Index(ts, name="t"),                                # noqa: F821
    )


def result_cf_annual():
    """:func:`result_cf` summed into policy years, indexed by ``policy_year``.

    Every cash flow column is the total of the year's months in the frame, and ``pols_if``
    is the count in its first month in the frame.  The months before issue belong to no
    policy year and are left out.  On a point issued at ``t = 0`` every year is whole and
    the table is ``RLV_DE_S``'s; a point in force may open part-way through a policy year,
    and its first row then holds the rest of that year only.
    """
    df = result_cf()
    df = df.loc[[t for t in df.index if is_active(t)]]
    years = pd.Index([policy_year(t) for t in df.index], name="policy_year")  # noqa: F821
    out = df.drop(columns="pols_if").groupby(years).sum()
    out.insert(0, "pols_if", df["pols_if"].groupby(years).first())
    return out


def result_pols():
    """The counts, rates and per-policy amounts, one row per month of the frame.

    ``RLV_DE_S``'s columns, and ``pols_new_biz``, the part of ``pols_if`` issued in the
    month, beside it.  Each **annual** rate is published beside the **monthly** rate derived
    from it; ``prem_*_pp`` are the policy year's annual amounts and ``prem_inst_pp`` the
    instalment collected; ``res_pp`` and ``res_zill_pp`` are the policy year's reserves,
    flat across its months and zero before issue.
    """
    ts = list(range(proj_len()))
    return pd.DataFrame(                                             # noqa: F821
        {
            "age": [age(t) for t in ts],
            "policy_year": [policy_year(t) for t in ts],
            "pols_if": [pols_if(t) for t in ts],
            "pols_new_biz": [pols_new_biz(t) for t in ts],
            "pols_death": [pols_death(t) for t in ts],
            "pols_lapse": [pols_lapse(t) for t in ts],
            "pols_maturity": [pols_maturity(t) for t in ts],
            "mort_rate": [mort_rate(t) for t in ts],
            "mort_rate_mth": [mort_rate_mth(t) for t in ts],
            "mort_rate_tar": [mort_rate_tar(t) for t in ts],
            "lapse_rate": [lapse_rate(t) for t in ts],
            "lapse_rate_mth": [lapse_rate_mth(t) for t in ts],
            "benefit_pp": [benefit_pp(t) for t in ts],
            "benefit_paid_pp": [benefit_paid_pp(t) for t in ts],
            "suicide_factor": [suicide_factor(t) for t in ts],
            "prem_gross_pp": [prem_gross_pp(t) for t in ts],
            "prem_rebate_pp": [prem_rebate_pp(t) for t in ts],
            "prem_paid_pp": [prem_paid_pp(t) for t in ts],
            "prem_inst_pp": [prem_inst_pp(t) for t in ts],
            "res_pp": [res_pp_at(duration(t), BEF_PREM)              # noqa: F821
                       if is_active(t) else 0.0 for t in ts],
            "res_zill_pp": [res_zill_pp_at(duration(t), BEF_PREM)    # noqa: F821
                            if is_active(t) else 0.0 for t in ts],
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

DEATH = 0

LAPSE = 1

MATURITY = 2

ALL = 3

BEF_PREM = 0

AFT_PREM = 1

M = 0

F = 1

N = 0

R = 1

issue_age_min = 18

end_age_max = 75

policy_term_max = 40

rechnungszins = 0.01

sicherheitszuschlag_m = 1.25

sex_mix_male = 0.5

mort_be_factor = 1.0

surplus_share = 0.9

decl_scale = 1.0

v_max = 0.95

zillmer_rate = 0.025

comm_rate_init = 0.02

beta_tariff = 0.05

gamma_rate = 0.0003

maint_prem_pct = 0.03

comm_rate_renew = 0.01

expense_infl = 0.02

claim_expense = 250.0

suicide_share = 0.03

suicide_years = 3.0

shock_lapse_lambda = 0.0

sel_lapse_lambda = 0.0

sel_lapse_ref = 0.25

roll_fwd_tol = 1e-10

val_tol = 1e-09

pd = ("Module", "pandas")
