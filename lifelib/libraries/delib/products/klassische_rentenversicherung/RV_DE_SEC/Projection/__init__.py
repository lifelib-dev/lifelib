# modelx: pseudo-python
# This file is part of a modelx model.
# It can be imported as a Python module, but functions defined herein
# are model formulas and may not be executable as standard Python.

"""The by-policy projection of the :mod:`~.RV_DE_SEC` model; holds all formulas.

The Space is parameterized by ``idx``, the position of a model point in the table and in
every :mod:`~.RV_DE_SEC.Data` vector, as ``basiclife.BasicTerm_SC`` is: ``Projection[5]`` is
an ItemSpace projecting the table's sixth row, model point 6, twenty years in force at the
valuation date, and :func:`point_id` is its label::

    >>> Projection[5].result_cf()          # one row per month from the valuation date
    >>> Projection[5].result_pols()        # the annual account behind it, by policy year
    >>> Projection[5].point_id()           # 6, the row's point_id

This is :mod:`~.RV_DE_S` taught to run in force at a valuation date, as lifelib's
``basiclife.BasicTerm_SE`` extends ``basiclife.BasicTerm_S``, and then made to compile, as
``basiclife.BasicTerm_SC`` is made from ``basiclife.BasicTerm_S``. A formula of
:mod:`~.RV_DE_S` is rewritten where it depends on where the projection starts, where it must
answer for a month outside cover, or where C cannot run what it holds; every other is
:mod:`~.RV_DE_S`'s own. ``products/klassische_rentenversicherung/model-sec.md`` lists the
rewritten cells with the reason for each, and :mod:`~.RV_DE_S`'s docstrings argue the
product: the declared rate that contains the guarantee, the within-year order of premium,
charges and interest, the § 169 floor carried as a difference, the two branches of § 165 and
the *Rentengarantiezeit* that is paid to the dead.

.. rubric:: Input data

Inputs are **external files**: plain CSVs living in the model folder's parent directory,
``products/klassische_rentenversicherung/``, read at run time rather than stored inside the
model. The model folder therefore holds nothing but formulas — no ``_data/``, no IOSpec, no
embedded values — so a diff of the model shows logic changes only, and an input can be
edited or swapped without rewriting the model. The consequence worth knowing: **the model is
not portable on its own.** Copying the ``RV_DE_SEC`` folder without its parent's CSVs
produces a model that reads and then fails on first evaluation.

No cell here but :func:`model_point`, a reporting cell, reads a DataFrame. Every other reads
:mod:`~.RV_DE_SEC.Data`'s vectors and arrays, one element at a time: a model point's
attribute at its position, ``data.issue_age()[idx]``, a table at the integers that key it.
``Data``'s docstring lists the files, the vectors and what is checked.

.. rubric:: Naming

Cells names follow lifelib's ``basiclife.BasicTerm_S`` and :mod:`~.RV_DE_S`. What running in
force adds is named as ``basiclife.BasicTerm_SE`` names it: ``policy_count``,
``pols_new_biz``, ``pols_if_at`` with its ``BEF_NB`` timing, and ``is_active``;
:func:`duration_mth_init`, :func:`t_entry` and :func:`end_mth` are this library's. An amount
carried into the valuation date ends ``_init``. The annual account takes the 0-based policy
year ``k``, as :mod:`~.RV_DE_S`'s does; where :mod:`~.RV_DE_S` reads a monthly cell at the
policy month ``12 k``, there is a cell of the policy year beside it, whose name carries
``_y``: :func:`mort_rate_y`, :func:`lapse_rate_y`, :func:`pols_if_y`.

.. rubric:: Two clocks

``t`` counts months from the **valuation date**, 0-based: ``t = 0`` is the valuation month
for every model point, however old the policy, period ``t`` runs from time ``t`` to time
``t + 1``, and the frame is ``t = 0 .. proj_len() - 1``. Row ``t`` is the same month for
every point, so the frames of a block line up and sum row by row.

``duration_mth(t)`` counts **policy months** from issue: ``duration_mth_init() + t``, where
:func:`duration_mth_init`, read from the model point, is the policy months begun before the
valuation date, so that month 0 is the first to begin on it or after it. It is 120 for a
policy whose tenth anniversary is the valuation date or comes within a month after it, 121
for one whose tenth anniversary was two weeks before it, 0 for one issued on it and ``-k``
for one issued ``k`` months later. The clock is :mod:`~.RV_DE_S`'s ``t``, and everything
contractual reads it: the policy year :func:`duration` and through it the annual account,
the *Dynamik* and the surrender table; the *Rentenbeginn*, policy month :func:`rb_mth`, with
the last month before it, which converts and commutes; the *Rentengarantiezeit*; and the
last month of a policy year, in which a death rate of 1 and the cash-out of § 165 fall.

The calendar of the contract stays with it too: policy year ``k`` is the calendar year
``issue_year + k``, at which the declared rate and the mortality trend are read. So the year
under way at the valuation date is credited at the declaration of the year it began in, and
a new declaration reaches a policy at its next anniversary.

One input reads the valuation clock instead: expense inflation, :func:`inflation_factor`,
``(1 + expense_infl()) ** (t // 12)``, so that the administration cost is in valuation-date
euros for every point alike. :mod:`~.RV_DE_S` inflates it from issue. On a point issued at
``t = 0`` the two are the same, and there every cell the two models share agrees.

.. rubric:: Counts

``pols_if(t)`` is the count that weights row ``t``: ``pols_if_at(t, BEF_DECR)``, the count
carried in from ``t - 1`` (``BEF_NB``) plus the month's new business, :func:`pols_new_biz`,
before the month's decrements. A point in force at the valuation date opens with
:func:`pols_if_init`, its ``policy_count``; one issued at or after it opens with none, and
takes its ``policy_count`` as new business in its issue month. Nothing is counted outside
cover (:func:`is_active`): before issue every count, and so every cash flow, is zero.

The annuity is paid on a second count, :func:`pols_annuity`. In the *Rentengarantiezeit* it
is the annuities begun, :func:`pols_annuitized`, whether the annuitant is alive or not, so a
point in force there brings that count with it, ``pols_annuity_init``; after it, it is
``pols_if(t)``. A year's movement of an account is weighted with :func:`pols_if_y`, the
count at the year's anniversary, or at the valuation date in the year under way then.

.. rubric:: What a policy in force brings with it

**The accounts.** :func:`av_pp`, :func:`av_sur_pp`, :func:`prem_cum_pp`,
:func:`alpha_cum_pp` and :func:`spread_diff_pp` open at the first projected policy year,
:func:`k_start`, on a column of the model point. The premium and the charges of a policy
year fall at its start and its interest and surplus credit at its end. So where month 0 lies
inside a policy year (:func:`is_opening_year_y`) the premium and the charges of that year
are behind it: the columns hold the balances after them, :func:`prem_pp` and the charges are
0 in that year, and the year's credits, its surrender value and its death benefit follow as
in any other. Where month 0 opens a policy year, ``duration_mth_init()`` a multiple of 12,
the columns hold the balances it opens on, the credits of the year before among them, and
the premium and the charges are month 0's.

**What it was written on.** :func:`freq_load` is the *Ratenzahlungszuschlag* the premium was
written with, whatever today's table charges, and :func:`alpha_total_pp` the acquisition
charge struck at issue, whatever has become of the premium since.

**A Beitragsfreistellung behind the valuation date** is history. The account was reset to
the § 165 value then, and the policy was not cashed out, or it would not be in force; so
:func:`pup_value_pp` is 0 and :func:`pup_cashout` False, and neither is rebuilt from today's
charges. One still ahead (:func:`pup_ahead`) is the projection's own.

**The annuity in payment** (:func:`in_payment`). :func:`annuity_guar_mth_pp` is the
guaranteed annuity struck at the *Rentenbeginn*: no *Rentenfaktor* of today's is read, and
the capital, the *Bewertungsreserven* and the count behind that conversion are 0. The
*Überschussrente* comes in two parts, since what has been granted is the policy's and what
is declared next is today's, and the *teildynamische Rente* has one of each. The **level
part**, :func:`annuity_sur_level_mth_pp`, holds as last paid to the end of the policy year
under way, and is today's scale from the next anniversary on: a level *Überschussrente* is
declared anew each year and can fall. The **growing part**,
:func:`annuity_sur_dyn_mth_pp`, is never taken back: from each anniversary the guaranteed
annuity and the growth granted so far rise together, by today's rate.

**Today's basis** reaches a policy in force through the first-order mortality of the years
ahead, which its *Risikobeitrag* is struck on, and which, loaded, is its best-estimate
mortality to the terminal age; through the declared rates, the surrender rates and the
expenses but that of acquisition; at a conversion still ahead through the *aktueller
Rentenfaktor* and the *Bewertungsreserven* rate; and in payment through the surplus scale,
from the next anniversary on. The charges are the contract's own, by its ``charge_id``.

.. rubric:: Codes

What :mod:`~.RV_DE_S` spells as text, a timing, a kind, a form or a system, and the names of
the items it reads from *param_table.csv*, are here int References named as the text they
replace, so that every cell takes and returns C numbers. A call site reads as it did, less
the quotes: ``claims(t, DEATH)``.

==================  =====  =========================================================
Reference           Value  Meaning
==================  =====  =========================================================
BEF_NB              0      :func:`pols_if_at`: the count carried in from month t - 1
BEF_DECR            1      :func:`pols_if_at`: that count plus month t's new business
BEF_LAPSE           2      :func:`pols_if_at`: after the month's deaths, before its
                           surrenders
AFT_DECR            3      :func:`pols_if_at`: after deaths, surrenders and, at the
                           *Rentenbeginn*, the commutations
DEATH               0      :func:`claims`: the *Todesfallleistung*
LAPSE               1      :func:`claims`: the *Rückkaufswert*
COMMUTATION         2      :func:`claims`: the *Kapitalabfindung*
ALL                 3      :func:`claims`: the three together, ``RV_DE_S``'s
                           ``claims(t)``
BEF_PREM            0      :func:`av_pp_at` and its like: at the start of the policy
                           year
AFT_PREM            1      the same: after its premium and charges
AFT_INT             2      the same: after its interest and surplus credit
PREM_REFUND         0      ``Data.db_form_code``: the premiums paid
DECKUNGSKAPITAL     1      the same: the *Deckungskapital*
MAX                 2      the same: the greater of the two
KONSTANT            0      ``Data.payout_system_code``: a level *Überschussrente*
TEILDYNAMISCH       1      the same: a level part and a growing one
VOLLDYNAMISCH       2      the same: a growing one alone
EXPENSE_ACQ_PP      0      ``Data.param_array``: the acquisition expense a policy
EXPENSE_MAINT_PP    1      the same: maintenance a year, in the *Aufschubzeit*
EXPENSE_ANNUITY_PP  2      the same: administration a year, in payment
EXPENSE_CLAIM_PP    3      the same: settlement, a death, surrender or commutation
EXPENSE_INFL        4      the same: expense inflation a year
MORT_BE_FACTOR      5      the same: the loading to the best-estimate mortality
VAL_RESERVE_RATE    6      the same: the *Bewertungsreserven*, a share of the capital
SUR_ANN_RATE        7      the same: the level *Überschussrente*, a share of the
                           guaranteed annuity
SUR_ANN_GROWTH      8      the same: the yearly growth of a dynamic one
SUR_ANN_THETA       9      the same: the split of the *teildynamische Rente*
ROLL_FWD_TOL        10     the same: the relative tolerance of the checks
==================  =====  =========================================================

.. rubric:: Reporting cells

:func:`model_point` and the reports :func:`result_cf`, :func:`result_cf_annual` and
:func:`result_pols` return Python values, for a reader and for the comparison with
:mod:`~.RV_DE_S`. No cell but these calls them, so they stay Python when the model compiles,
and every other cell returns a C ``bint``, ``long long`` or ``double``.

.. rubric:: Symbols

==========================  ================================  ===========================
Notes symbol                Cells                             Meaning
==========================  ================================  ===========================
(none)                      point_id()                        The model point's label
(none)                      policy_count()                    Policies the point stands
                                                              for
(none)                      issue_age(), issue_year()         Age and calendar year at
                                                              issue
(none)                      duration_mth_init()               Policy months begun before
                                                              the valuation date
t                           duration_mth(t)                   The notes' month index
12 N                        end_mth()                         Policy month of the
                                                              terminal age
N = omega - issue_age       proj_len_y()                      Number of policy years
(frame)                     proj_len()                        Months from the valuation
                                                              date to the terminal age
(none)                      t_entry()                         First month on the books
(none)                      is_active(t)                      Whether t is inside cover
k0                          k_start()                         First projected policy year
(none)                      is_opening_year_y(k)              Whether year k began before
                                                              the valuation date
k(t)                        duration(t)                       0-based policy year of
                                                              month t
t + 1 (contractual)         policy_year(t)                    1-based policy year label
(none)                      is_anniv(t)                       Last month of a policy year
x(k), x(t)                  age_y(k), age(t)                  Attained age
tau(k), tau(t)              calendar_year_y(k),               Calendar year of the policy
                            calendar_year(t)                  year
omega                       omega_age()                       Terminal age
n                           aufschub_y()                      Aufschubzeit, years
12 n                        rb_mth()                          Policy month of the
                                                              Rentenbeginn
(none)                      in_payment()                      Whether the annuity was in
                                                              payment at the valuation
                                                              date
m                           rgz_years()                       Rentengarantiezeit, years
kappa                       kapitalwahl_rate()                Commutation take-up
l(t)                        pols_if(t), pols_if_y(k)          In force weighting month t,
                                                              and policy year k
(none)                      pols_if_at(t, timing)             The count at four instants
(l(0))                      pols_if_init()                    In force at the valuation
                                                              date
(none)                      pols_new_biz(t)                   Policies issued in month t
a(t)                        pols_annuity(t)                   Count the instalment is
                                                              paid on
(none)                      pols_annuitized(),                Annuities the guarantee
                            pols_annuity_init()               pays, and as given in force
(none)                      pols_exit_cum(t)                  Exits up to and in month t
P(k)                        prem_pp(k)                        Gross premium of policy
                                                              year k still to come
P_sched(k)                  prem_pp_sched(k)                  The premium as written
(none)                      prem_term_y()                     Beitragszahlungsdauer,
                                                              years
(none)                      prem_due(t)                       Whether P falls due in
                                                              month t
phi                         freq_load(), freq_load_init()     Ratenzahlungszuschlag, and
                                                              as fixed at issue
(sum of P_sched)            beitragssumme_pp()                Zillmer base
alpha_total                 alpha_total_pp(),                 Total acquisition charge,
                            alpha_total_pp_init()             and as struck at issue
alpha(k)                    charge_acq_pp(k)                  Zillmered acquisition
                                                              charge
(sum of alpha)              alpha_cum_pp(k),                  The part of it met, and at
                            alpha_amort_pp_init()             the valuation date
alpha~(k)                   charge_acq_spread_pp(k)           Evenly spread acquisition
                                                              charge
beta(k)                     charge_prem_pp(k)                 Premium charge
gamma(k)                    charge_admin_pp(k)                Reserve-based charge
rho(k)                      charge_risk_pp(k)                 Risikobeitrag
S(k)                        prem_to_av_pp(k)                  Sparbeitrag
C(k)                        charge_from_av_pp(k)              Charge met from the account
V(k)                        av_pp(k), av_pp_init()            Deckungskapital per policy,
                                                              and at the valuation date
A(k)                        av_sur_pp(k), av_sur_pp_init()    Ansammlungsguthaben,
                                                              likewise
(sum of P)                  prem_cum_pp(k),                   Premiums paid, likewise
                            prem_cum_pp_init()
Delta(k)                    spread_diff_pp(k),                Vtilde(k) - V(k), likewise
                            spread_diff_pp_init()
Vtilde(k)                   av_spread_pp(k)                   Sec. 169(3) account
i                           int_rate_guar()                   Rechnungszins
d(k)                        decl_rate(k)                      Declared laufende
                                                              Verzinsung
b(k)                        bonus_rate(k)                     max(0, d(k) - i)
q*(k), q*(t)                mort_rate_guar_y(k),              First-order mortality,
                            mort_rate_guar(t)                 annual
q(k), q(t)                  mort_rate_y(k), mort_rate(t)      Best-estimate mortality,
                                                              annual
q^m(t)                      mort_rate_mth(t)                  The monthly rate applied
w(k), w(t)                  lapse_rate_y(k), lapse_rate(t)    Surrender rate, annual
w^m(t)                      lapse_rate_mth(t)                 The monthly rate applied
Dcheck(k)                   db_base_pp(k)                     Start-of-year death measure
D(k)                        db_pp(k)                          Death benefit
R(k)                        cv_pp(k)                          Surrender value paid
(none)                      pup_year(), pup_ahead()           Paid-up policy year, and
                                                              whether it lies ahead
K                           capital_conv_pp()                 Conversion capital
(none)                      guar_capital_pp()                 Its guaranteed minimum
f_g, f_c, f                 annuity_rate_guar(),              Rentenfaktor guaranteed,
                            annuity_rate_curr(),              current and applied
                            annuity_rate_appl()
G                           annuity_guar_mth_pp(),            Garantierte Rente, monthly,
                            annuity_guar_mth_pp_init()        and as struck in the past
U(k)                        annuity_sur_mth_pp(k)             Ueberschussrente, monthly
(its level part)            annuity_sur_level_mth_pp(k),      Declared anew each year,
                            annuity_sur_level_mth_pp_init()   and as last paid
(its growing part)          annuity_sur_dyn_mth_pp(k),        The growth granted, and as
                            annuity_sur_dyn_mth_pp_init()     last paid
G + U(k)                    annuity_pp(t)                     The instalment of month t
(1 + pi)^(t // 12)          inflation_factor(t)               Expense inflation, on the
                                                              valuation clock
net_cf(t)                   net_cf(t)                         Net cash flow, income
                                                              positive
liability_cf(t)             liability_cf(t)                   The same, outgo positive
==========================  ================================  ===========================

.. rubric:: Sign convention

:func:`net_cf` is **income positive** — premiums in, benefits, annuity instalments and
expenses out — the library-wide sign, and :func:`liability_cf` publishes the same stream
outgo-positive. The account movements, the *Sparbeitrag* and the two credits, move money
inside the contract and are in no cash flow, as in :mod:`~.RV_DE_S`.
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


def issue_age():
    """The *Eintrittsalter*: the age at issue, not at the valuation date."""
    return int(data.issue_age()[idx])                                # noqa: F821


def issue_year():
    """The calendar year the policy was or will be issued in."""
    return int(data.issue_year()[idx])                               # noqa: F821


def aufschub_y():
    """n: the *Aufschubzeit* in whole years from issue; the *Rentenbeginn* ends it."""
    return int(data.aufschub_y()[idx])                               # noqa: F821


def rgz_years():
    """m: the *Rentengarantiezeit* in years from the *Rentenbeginn*, 0 for none.

    ``12 m`` guaranteed monthly instalments.
    """
    return int(data.rgz_years()[idx])                                # noqa: F821


def prem_term_y():
    """The *Beitragszahlungsdauer* in whole years from issue; 1 on an *Einmalbeitrag*."""
    return int(data.prem_term_y()[idx])                              # noqa: F821


def pup_year():
    """The policy year the contract is *beitragsfrei* from, 1-based, 0 for never.

    A deterministic election of the model point, not a rate (:func:`paid_up`).
    """
    return int(data.pup_year()[idx])                                 # noqa: F821


def kapitalwahl_rate():
    """kappa: the share that takes the *Kapitalabfindung* at the *Rentenbeginn*."""
    return float(data.kapitalwahl_rate()[idx])                       # noqa: F821


def guar_capital_pp():
    """The least conversion capital the contract guarantees, 0 for none.

    As in ``RV_DE_S``, a *Beitragsfreistellung* does not reduce it.
    """
    return float(data.guar_capital_pp()[idx])                        # noqa: F821


def int_rate_guar():
    """i: the contract's *Rechnungszins*, **read from the model point**.

    Not a global assumption: the *Höchstrechnungszins* applies to contracts concluded while
    it is in force, and an existing contract keeps the rate it was written on.
    """
    return float(data.int_rate_guar()[idx])                          # noqa: F821


def omega_age():
    """The terminal age, from *param_table.csv*: 121 **[std]**.

    The death rate is 1 at the age before it, so the projection ends with no survivors.
    """
    return int(data.omega_age())                                     # noqa: F821


def mort_be_factor():
    """The loading from the first-order table to the best estimate, from *param_table.csv*.

    1.15 **[std]**, and **above one on purpose**.  For an annuity, prudence means assuming
    mortality *lower* than expected, so the first-order table sits below best estimate and
    the second-order rate is the tariff rate loaded upward.
    """
    return float(data.param_array()[MORT_BE_FACTOR])                 # noqa: F821


def roll_fwd_tol():
    """The relative tolerance the ``check_*`` identities close to, from *param_table.csv*.

    1e-9, scaled by the size of what is compared: a float comparison tolerance, not an
    actuarial assumption.
    """
    return float(data.param_array()[ROLL_FWD_TOL])                   # noqa: F821


# ==========================================================================
# What a policy in force brings with it


def av_pp_init():
    """The *Deckungskapital* per policy the projection opens on; 0 where not in force.

    After the premium and the charges of the policy year under way, before its interest;
    where month 0 opens a policy year, before that year's premium and charges and after the
    interest of the year before.
    """
    return float(data.av_pp_init()[idx])                             # noqa: F821


def av_sur_pp_init():
    """The *Ansammlungsguthaben* per policy the projection opens on; 0 where not in force.
    """
    return float(data.av_sur_pp_init()[idx])                         # noqa: F821


def prem_cum_pp_init():
    """The premiums per policy of the policy years begun before the valuation date, each a
    whole year's; 0 where not in force."""
    return float(data.prem_cum_pp_init()[idx])                       # noqa: F821


def alpha_amort_pp_init():
    """The acquisition charge those premiums have met, per policy; 0 where not in force."""
    return float(data.alpha_amort_pp_init()[idx])                    # noqa: F821


def spread_diff_pp_init():
    """The § 169 Abs. 3 account less the *Deckungskapital*, per policy, at the instant
    :func:`av_pp_init` is measured at; 0 where not in force."""
    return float(data.spread_diff_pp_init()[idx])                    # noqa: F821


def alpha_total_pp_init():
    """The whole acquisition charge a policy in force was written with, per policy; 0 on any
    other."""
    return float(data.alpha_total_pp_init()[idx])                    # noqa: F821


def freq_load_init():
    """The *Ratenzahlungszuschlag* multiplier a policy in force was written with; 0 on any
    other."""
    return float(data.freq_load_init()[idx])                         # noqa: F821


def annuity_guar_mth_pp_init():
    """The guaranteed monthly annuity in payment at the valuation date, struck at the
    *Rentenbeginn*; 0 where none was."""
    return float(data.annuity_guar_mth_pp_init()[idx])               # noqa: F821


def annuity_sur_level_mth_pp_init():
    """The level part of the *Überschussrente* last paid before the valuation date, a month;
    0 where none was."""
    return float(data.annuity_sur_level_mth_pp_init()[idx])          # noqa: F821


def annuity_sur_dyn_mth_pp_init():
    """The growing part of the *Überschussrente* last paid before the valuation date, a
    month; 0 where none was."""
    return float(data.annuity_sur_dyn_mth_pp_init()[idx])            # noqa: F821


def pols_annuity_init():
    """The annuities the *Rentengarantiezeit* running at the valuation date pays; 0 where
    none runs.

    The count annuitized at the *Rentenbeginn*, which outlives the lives: absolute, like
    :func:`policy_count`, and no share of it.
    """
    return float(data.pols_annuity_init()[idx])                      # noqa: F821


# ==========================================================================
# The two clocks


def proj_len_y():
    """N: the **number** of policy years from issue to the terminal age, ``omega_age() -
    issue_age()``.

    A life annuity has no term, so the horizon is the age at which the annuitant cannot
    survive further: 71 on the anchor cell, whose last policy year ends at age 121.
    """
    return omega_age() - issue_age()


def end_mth():
    """The policy month at which the projection ends, ``12 * proj_len_y()``.

    ``RV_DE_S``'s frame length, counted from issue; :func:`proj_len` counts from the
    valuation date instead.  The last covered month is ``end_mth() - 1``.
    """
    return 12 * proj_len_y()


def proj_len():
    """The number of months from the valuation date to the terminal age.

    ``end_mth() - duration_mth_init()``: 852 for the anchor cell issued at ``t = 0``, 708
    for model point 6, twenty years into its contract, and 925 for model point 25, issued at
    45 thirteen months after the valuation date.  The frame is ``t = 0, 1, ..., proj_len() -
    1``; ``proj_len()`` is its exclusive end and the row count of :func:`result_cf`.

    It refuses, raising ``ValueError`` and naming the point:

    * one at or past the terminal age at the valuation date, which an in-force extract
      should not carry;
    * one the contract does not issue: an *Eintrittsalter* below ``issue_age_min``, 18, the
      first age *mort_table.csv* gives, or a *Rentenbeginn* at the terminal age or after it;
    * a terminal age above ``omega_age_max``, 121.

    The two bounds and ``Data.future_horizon_mth`` are the contract the compiled model's
    caches are sized from (``spec_sec.py``).  Lowering ``issue_age_min``, or raising
    ``omega_age_max`` or the horizon, needs the spec's sizes raised and the model rebuilt.
    """
    n = end_mth() - duration_mth_init()
    if n <= 0:
        raise ValueError(f"point_id {point_id()}: duration_mth {duration_mth_init()} is at "
                         f"or past the terminal age, policy month {end_mth()}")
    if issue_age() < issue_age_min:                                  # noqa: F821
        raise ValueError(f"point_id {point_id()}: issue_age {issue_age()} is below "
                         f"issue_age_min, {issue_age_min}")          # noqa: F821
    if omega_age() > omega_age_max:                                  # noqa: F821
        raise ValueError(f"point_id {point_id()}: omega_age {omega_age()} is above "
                         f"omega_age_max, {omega_age_max}")          # noqa: F821
    if aufschub_y() >= proj_len_y():
        raise ValueError(f"point_id {point_id()}: the Rentenbeginn falls at age "
                         f"{issue_age() + aufschub_y()}, not before omega_age, "
                         f"{omega_age()}")
    return n


def duration_mth_init():
    """The policy months begun before the valuation date, the ``duration_mth`` column.

    240 for a policy issued twenty years to the day before the valuation date, whose
    twenty-first annual premium is month 0's, and 241 for one issued two weeks earlier,
    which has paid it; 0 for one issued on it; and -3 for one to be issued three months
    after it, which ``Data`` admits up to ``future_horizon_mth`` months ahead.
    """
    return int(data.duration_mth()[idx])                             # noqa: F821


def duration_mth(t):
    """Policy months from issue to the start of month t, the **policy** clock.

    ``duration_mth_init() + t``.  Negative before issue.  Everything contractual reads this
    clock, most of it through :func:`duration`.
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

    False before issue, from the terminal age on, and before the valuation date, which is no
    part of the projection.  Outside cover every count is zero, and so every cash flow, and
    no table is read at a policy year or an age the policy does not have.
    """
    return t >= t_entry() and duration_mth(t) < end_mth()


def duration(t):
    """k(t): the **0-based policy year** month t falls in, ``duration_mth(t) // 12``.

    Negative before issue.  The bridge between the months and the annual account: every
    annual cell takes this ``k``.
    """
    return duration_mth(t) // 12


def policy_year(t):
    """The **contractual, 1-based** policy year of month t: ``duration(t) + 1``."""
    return duration(t) + 1


def is_anniv(t):
    """Whether month t is the **last** month of its policy year, inside cover.

    ``duration_mth(t) % 12 == 11``.  Two decrements are certainties rather than rates, the
    § 165 cash-out and the terminal death rate of 1, and a certainty cannot be spread over
    twelve months without emptying the cohort eleven months early: both fall here.
    """
    return is_active(t) and duration_mth(t) % 12 == 11


def k_start():
    """The first projected policy year: the one month 0 lies in, or opens; 0 for a policy
    issued at the valuation date or later.

    The annual account opens here on the model point's columns.
    """
    return max(duration_mth_init(), 0) // 12


def is_opening_year_y(k):
    """Whether policy year k began **before** the valuation date: ``12 k <
    duration_mth_init()``.

    True in the year under way then, whose premium, charges and annuity step are behind the
    valuation date and in the opening columns.  False in a year that opens on the valuation
    date or after it, whose events are the projection's own.
    """
    return 12 * k < duration_mth_init()


def age_y(k):
    """x(k): the attained age at the start of policy year k, ``issue_age() + k``."""
    return issue_age() + k


def age(t):
    """x(t): the attained age in month t, ``issue_age() + duration(t)``.

    Steps on the policy anniversary, the age basis the tariff is written on, not monthly.
    """
    return issue_age() + duration(t)


def calendar_year_y(k):
    """tau(k): the calendar year of policy year k, ``issue_year() + k``.

    The second index of the generational mortality and of the declared-rate path: the
    contract's own calendar, whatever the valuation date, so one surface and one path serve
    a book of mixed vintages.  It steps on the **anniversary**, like the age.
    """
    return issue_year() + k


def calendar_year(t):
    """tau(t): the calendar year of month t's policy year, ``issue_year() + duration(t)``.
    """
    return issue_year() + duration(t)


def rb_mth():
    """The policy month the *Rentenbeginn* falls at, ``12 * aufschub_y()``.

    The first instalment falls in it; the *Kapitalabfindung* in the month before.
    """
    return 12 * aufschub_y()


def in_payment():
    """Whether the annuity is in payment from month 0 on, its first instalment paid before
    it or in it.

    ``duration_mth_init() >= rb_mth()``.  The conversion, which falls in the month before
    the first instalment, is then history: what it struck is in the opening columns, and
    nothing of it is rebuilt on today's basis.
    """
    return duration_mth_init() >= rb_mth()


# ==========================================================================
# The premium and the Beitragssumme


def freq_load():
    """phi: the *Ratenzahlungszuschlag* multiplier of this policy's *Zahlweise* **[std]**.

    Part of the premium the policy was written at: a policy in force keeps its own,
    :func:`freq_load_init`, and *freq_load_table.csv* prices new business.

    The loading is what a sub-annual *Zahlweise* costs, and the whole of what this model
    takes from it: the *Versicherungsperiode* of the tariff is the year (§ 12 Abs. 1 VVG),
    so the year's premium falls due in one sum at its start.
    """
    if duration_mth_init() > 0:
        return freq_load_init()
    return float(data.freq_load()[idx])                              # noqa: F821


def prem_pp_sched(k):
    """P_sched(k): the premium schedule **as written at inception**, per policy.

    Zero from the *Rentenbeginn* and after the paying term; the *Einmalbeitrag* in the first
    year on the ``einmal`` form; otherwise the loaded gross premium of the first year grown
    by the *Dynamik*, ``prem_gross_pp x phi x (1 + dynamik_rate) ** k``.

    It ignores any later *Beitragsfreistellung* on purpose: the § 4 DeckRV zillmer base is
    the sum of the premiums payable **as written**, which is why :func:`beitragssumme_pp`
    sums this cell and not :func:`prem_pp`.
    """
    if k < 0 or k >= aufschub_y() or k >= prem_term_y():
        return 0.0
    if data.is_single()[idx] == 1:                                   # noqa: F821
        return float(data.premium_single_pp()[idx]) if k == 0 else 0.0  # noqa: F821
    return (float(data.prem_gross_pp()[idx]) * freq_load()           # noqa: F821
            * (1.0 + float(data.dynamik_rate()[idx])) ** k)          # noqa: F821


def prem_pp(k):
    """P(k): the gross premium charged per policy in year k, at the **start** of it.

    The schedule, switched off from the paid-up year on.  Zero in the year under way at the
    valuation date, whose premium is behind it (:func:`is_opening_year_y`).
    """
    if paid_up(k) or is_opening_year_y(k):
        return 0.0
    return prem_pp_sched(k)


def beitragssumme_pp():
    """The *Beitragssumme*: the sum of the premiums payable under the contract as written.

    ``P_sched(u)`` over ``u = 0 .. min(prem_term_y, aufschub_y) - 1``, the frequency loading
    inside it.  The § 4 DeckRV base the acquisition charge is struck on, fixed at inception:
    a later *Beitragsfreistellung* does not shrink it.  No cell reads it on a policy in
    force, whose premium may have been changed since: its charge is
    :func:`alpha_total_pp_init`.
    """
    total = 0.0
    for u in range(min(prem_term_y(), aufschub_y())):
        total += prem_pp_sched(u)
    return total


def alpha_total_pp():
    """The total acquisition charge: ``alpha_rate x beitragssumme_pp()``, struck at issue.

    The *Höchstzillmersatz* is 25 ‰ of the *Beitragssumme* for contracts concluded from
    1 January 2015 and 40 ‰ before, the rate at conclusion applying for the whole term: it
    comes from the contract's own ``charge_id``.  A policy in force keeps the charge it was
    written with, :func:`alpha_total_pp_init`.
    """
    if duration_mth_init() > 0:
        return alpha_total_pp_init()
    c = data.charge_no()[idx]                                        # noqa: F821
    return float(data.alpha_rate()[c]) * beitragssumme_pp()          # noqa: F821


def alpha_cum_pp(k):
    """The acquisition charge already met at the **start** of policy year k.

    :func:`alpha_amort_pp_init` in the first projected year, that year's own charge included
    where it is behind the valuation date; then a running total of :func:`charge_acq_pp`.
    """
    if k <= k_start():
        return alpha_amort_pp_init()
    return alpha_cum_pp(k - 1) + charge_acq_pp(k - 1)


def prem_cum_pp(k):
    """The premiums paid per policy before the **start** of policy year k.

    :func:`prem_cum_pp_init` in the first projected year, that year's own premium included
    where it is behind the valuation date; then a running total of :func:`prem_pp`.  The
    *Beitragsrückgewähr* pays ``prem_cum_pp(k) + prem_pp(k)``: in the year under way the
    second is 0 and the first holds both.
    """
    if k <= k_start():
        return prem_cum_pp_init()
    return prem_cum_pp(k - 1) + prem_pp(k - 1)


def prem_due(t):
    """Whether a policy year opens in month t, and with it the year's premium falls due.

    ``duration_mth(t) % 12 == 0`` inside cover: the first month of each policy year and no
    other.  The *Versicherungsperiode* of this tariff is the year, and the *Beitrag* is
    payable in advance for it.
    """
    return is_active(t) and duration_mth(t) % 12 == 0


def premiums(t):
    """Premium income in month t, an inflow: ``prem_pp(duration(t)) x pols_if(t)``, or zero.

    Non-zero only where :func:`prem_due` makes the year's premium payable, on the in-force
    at the **start of the policy year**.
    """
    return prem_pp(duration(t)) * pols_if(t) if prem_due(t) else 0.0


# ==========================================================================
# The premium decomposition


def charge_acq_pp(k):
    """alpha(k): the **zillmered** acquisition charge taken in policy year k.

    ``min(P(k), max(0, alpha_total_pp() - alpha_cum_pp(k)))``: as much of the outstanding
    charge as the year's premium can meet, and no more, which is what *Zillmerung* means and
    why the first year's *Sparbeitrag* is thin.  Zero, as the premium is, in the year under
    way at the valuation date.
    """
    return min(prem_pp(k), max(alpha_total_pp() - alpha_cum_pp(k), 0.0))


def charge_acq_spread_pp(k):
    """alpha~(k): the same charge spread **evenly over the first five policy years**.

    ``alpha_total_pp() / alpha_spread_years`` in each, zero after: the § 169 Abs. 3 VVG
    treatment.  It enters no account of its own and drives :func:`spread_diff_pp`.  Zero in
    a year of the *Aufschubzeit* under way at the valuation date, whose charge is in
    :func:`spread_diff_pp_init`.  As in ``RV_DE_S``, a *Beitragsfreistellung* inside the
    five years does not end it.
    """
    c = data.charge_no()[idx]                                        # noqa: F821
    years = data.alpha_spread_years()[c]                             # noqa: F821
    if k >= years or (k < aufschub_y() and is_opening_year_y(k)):
        return 0.0
    return alpha_total_pp() / float(years)


def charge_prem_pp(k):
    """beta(k): the premium charge, ``beta_rate x P(k)`` **[std]**.

    An internal deduction, not an expense: it reduces the *Sparbeitrag* and produces no cash
    flow.
    """
    c = data.charge_no()[idx]                                        # noqa: F821
    return float(data.beta_rate()[c]) * prem_pp(k)                   # noqa: F821


def charge_admin_pp(k):
    """gamma(k): the reserve-based administration charge on the **start-of-year** balance.

    ``gamma_rate x av_pp(k)`` while premiums are being paid and ``gamma_pup_rate x
    av_pp(k)`` while the contract is premium-free **[std]**, which is what makes
    *Beitragsfreistellung* cost something.  Zero in the year under way at the valuation
    date, whose charge has been taken.
    """
    if is_opening_year_y(k):
        return 0.0
    c = data.charge_no()[idx]                                        # noqa: F821
    if paid_up(k):
        return float(data.gamma_pup_rate()[c]) * av_pp(k)            # noqa: F821
    return float(data.gamma_rate()[c]) * av_pp(k)                    # noqa: F821


def nar_pp(k):
    """The net amount at risk at the start of policy year k: ``max(0, db_base_pp - av_pp)``.

    What the insurer would have to find out of its own funds if the policyholder died.
    Identically zero on the ``deckungskapital`` form, whose benefit *is* the reserve.
    """
    return max(db_base_pp(k) - av_pp(k), 0.0)


def charge_risk_pp(k):
    """rho(k): the *Risikobeitrag*, ``mort_rate_guar_y(k) x nar_pp(k)``, in the
    *Aufschubzeit*.

    On the **first-order** basis, not the best estimate.  Zero from the *Rentenbeginn*,
    where no death benefit is payable, and in the year under way at the valuation date,
    whose charge has been taken.
    """
    if k >= aufschub_y() or is_opening_year_y(k):
        return 0.0
    return mort_rate_guar_y(k) * nar_pp(k)


def charge_due_pp(k):
    """The total charge falling due in policy year k: ``alpha + beta + gamma + rho``.

    What the tariff deducts, before asking where it comes from.
    """
    return (charge_acq_pp(k) + charge_prem_pp(k)
            + charge_admin_pp(k) + charge_risk_pp(k))


def charge_from_prem_pp(k):
    """The part of the year's charge the premium meets: ``min(P(k), charge_due_pp(k))``."""
    return min(prem_pp(k), charge_due_pp(k))


def charge_from_av_pp(k):
    """C(k): the part of the year's charge the premium could not meet, taken from the
    account.

    The whole of :func:`charge_due_pp` once the contract is premium-free, which is how a
    paid-up contract pays for its own administration **[std]**.
    """
    return charge_due_pp(k) - charge_from_prem_pp(k)


def prem_to_av_pp(k):
    """S(k): the *Sparbeitrag*, the premium net of what the charges took from it."""
    return prem_pp(k) - charge_from_prem_pp(k)


def prem_to_av(k):
    """The *Sparbeitrag* for the model point as a whole: ``prem_to_av_pp(k) x
    pols_if_y(k)``.

    A **state movement, not a cash flow**: it moves money from the premium into the account
    and never crosses the contract boundary.
    """
    return prem_to_av_pp(k) * pols_if_y(k)


# ==========================================================================
# The Deckungskapital


def av_pp(k):
    """V(k): the *Deckungskapital* per policy at the **start** of policy year k.

    :func:`av_pp_init` in the first projected year, then :func:`av_pp_at` at ``AFT_INT`` of
    the year before, with two exceptions.  In the paid-up year of a conversion still ahead
    the balance is **reset** to :func:`pup_value_pp`, the § 165 value.  And from the
    *Rentenbeginn* it is **zero**: the balance has been converted or paid out.
    """
    if k >= aufschub_y():
        return 0.0
    if k <= k_start():
        return av_pp_init()
    if k == pup_year() - 1 and not pup_cashout():
        return pup_value_pp()
    return av_pp_at(k - 1, AFT_INT)                                  # noqa: F821


def av_pp_at(k, timing):
    """The *Deckungskapital* per policy at a point inside policy year k.

    ``BEF_PREM``
        V(k), the opening balance; the same number as :func:`av_pp`.

    ``AFT_PREM``
        after the premium has been credited and the charges taken:
        ``av_pp(k) + prem_to_av_pp(k) - charge_from_av_pp(k)``, the base of the
        *Rechnungszins* and of the interest surplus.  In the year under way at the
        valuation date the opening column is this balance already.

    ``AFT_INT``
        the end-of-year balance, after the *Rechnungszins*: what a death claim and a
        surrender are measured on, what rolls into V(k+1), and in the last year of the
        *Aufschubzeit* half of the conversion capital.

    The order premium, then charges, then interest on what is left is a **standardization**.
    """
    if timing == BEF_PREM:                                           # noqa: F821
        return av_pp(k)
    if timing == AFT_PREM:                                           # noqa: F821
        return av_pp(k) + prem_to_av_pp(k) - charge_from_av_pp(k)
    if timing == AFT_INT:                                            # noqa: F821
        return av_pp_at(k, AFT_PREM) + int_credited_pp(k)            # noqa: F821
    raise ValueError("invalid timing")


def int_credited_pp(k):
    """The *Rechnungszins* credited per policy: ``int_rate_guar() x av_pp_at(k,
    AFT_PREM)``.

    The **guaranteed** part of the year's crediting, a whole year's in the year under way
    too: it falls at the year's end.
    """
    return int_rate_guar() * av_pp_at(k, AFT_PREM)                   # noqa: F821


def int_credited(k):
    """The *Rechnungszins* for the model point as a whole, a **state movement** not a cash
    flow."""
    return int_credited_pp(k) * pols_if_y(k)


def av(k):
    """The *Deckungskapital* for the model point as a whole at the start of policy year k.

    ``av_pp(k) x pols_if_y(k)``.  The account is an **annual** construction, and the months
    in between move the population, not the balance.
    """
    return av_pp(k) * pols_if_y(k)


def av_at(k, timing):
    """The fund-level *Deckungskapital* inside policy year k: ``av_pp_at x pols_if_y(k)``.
    """
    return av_pp_at(k, timing) * pols_if_y(k)


def av_release(k):
    """The *Deckungskapital* leaving the fund at the end of policy year k.

    The end-of-year balance carried out by the policies that leave, deaths and surrenders,
    over the whole year or over what is left of the one under way at the valuation date; and
    in the last year of the *Aufschubzeit* **the whole balance**, converted into the annuity
    or paid out.  Zero after it.  Read by :func:`check_av_roll_fwd` alone.
    """
    if k >= aufschub_y():
        return 0.0
    if k == aufschub_y() - 1:
        return av_pp_at(k, AFT_INT) * pols_if_y(k)                   # noqa: F821
    return av_pp_at(k, AFT_INT) * (pols_if_y(k) - pols_if_y(k + 1))  # noqa: F821


# ==========================================================================
# The Ansammlungsguthaben


def av_sur_pp(k):
    """A(k): the *Ansammlungsguthaben* per policy at the **start** of policy year k.

    The *verzinsliche Ansammlung*: a **second, parallel** balance holding the declared
    surplus, with its own credited rate.  :func:`av_sur_pp_init` in the first projected
    year; zero from the *Rentenbeginn*, the balance having gone into the conversion capital.
    A *Beitragsfreistellung* leaves it untouched.
    """
    if k >= aufschub_y():
        return 0.0
    if k <= k_start():
        return av_sur_pp_init()
    return av_sur_pp_at(k - 1, AFT_INT)                              # noqa: F821


def av_sur_pp_at(k, timing):
    """The *Ansammlungsguthaben* per policy at a point inside policy year k.

    ``BEF_PREM`` and ``AFT_PREM`` are both the opening balance, no premium being credited to
    this account; ``AFT_INT`` is the balance after the year's surplus credit.
    """
    if timing == BEF_PREM or timing == AFT_PREM:                     # noqa: F821
        return av_sur_pp(k)
    if timing == AFT_INT:                                            # noqa: F821
        return av_sur_pp(k) + bonus_credited_pp(k)
    raise ValueError("invalid timing")


def bonus_credited_pp(k):
    """The surplus credited per policy at the end of policy year k.

    ``bonus_rate(k) x av_pp_at(k, AFT_PREM) + decl_rate(k) x av_sur_pp(k)``: the interest
    surplus on the *Deckungskapital*'s post-premium base, plus the **full declared rate** on
    the side account's own balance **[std]**.  The guarantee and the surplus together
    deliver the declared *laufende Verzinsung* on the *Deckungskapital*, and the guarantee
    alone delivers more where it is the higher, as model point 6's is.
    """
    if k >= aufschub_y():
        return 0.0
    return (bonus_rate(k) * av_pp_at(k, AFT_PREM)                    # noqa: F821
            + decl_rate(k) * av_sur_pp(k))


def bonus_credited(k):
    """The surplus credit for the model point as a whole, a **state movement** not a cash
    flow."""
    return bonus_credited_pp(k) * pols_if_y(k)


def av_sur(k):
    """The *Ansammlungsguthaben* for the model point as a whole at the start of policy year
    k."""
    return av_sur_pp(k) * pols_if_y(k)


def av_sur_at(k, timing):
    """The fund-level *Ansammlungsguthaben* inside policy year k: ``av_sur_pp_at x
    pols_if_y(k)``."""
    return av_sur_pp_at(k, timing) * pols_if_y(k)


def av_sur_release(k):
    """The *Ansammlungsguthaben* leaving the fund at the end of policy year k.

    The same shape as :func:`av_release`.  Read by :func:`check_av_sur_roll_fwd` alone.
    """
    if k >= aufschub_y():
        return 0.0
    if k == aufschub_y() - 1:
        return av_sur_pp_at(k, AFT_INT) * pols_if_y(k)               # noqa: F821
    return av_sur_pp_at(k, AFT_INT) * (pols_if_y(k) - pols_if_y(k + 1))  # noqa: F821


# ==========================================================================
# The Sec. 169(3) parallel account, carried as a difference


def spread_diff_pp(k):
    """Delta(k): ``av_spread_pp(k) - av_pp(k)`` at the start of policy year k.

    The two accounts differ **only** in the acquisition charge, so the model carries the
    difference rather than a second full recursion, with ``gamma`` and ``rho`` taken at the
    same amount in both **[std]**.

    :func:`spread_diff_pp_init` in the first projected year: a policy in force brings the
    difference it has reached, where ``RV_DE_S`` opens its own in-force points at 0 and
    discards the interest the spread account has earned.  Zero from the *Rentenbeginn*, and
    zero in the paid-up year of a conversion still ahead, the two accounts having merged at
    the paid-up value.
    """
    if k >= aufschub_y():
        return 0.0
    if k <= k_start():
        return spread_diff_pp_init()
    if k == pup_year() - 1 and not pup_cashout():
        return 0.0
    return spread_diff_pp_at(k - 1, AFT_INT)                         # noqa: F821


def spread_diff_pp_at(k, timing):
    """The difference recursion inside policy year k.

    ``AFT_INT`` is ``(Delta(k) + alpha(k) - alpha~(k)) x (1 + i)``: the year's excess of the
    zillmered charge over the evenly spread one, added to the running difference and rolled
    forward at the *Rechnungszins*.  ``BEF_PREM`` and ``AFT_PREM`` are the opening
    difference.

    Large in the first five years, the difference **never returns to zero** at a
    *Rechnungszins* above 0, because the spread account earns interest on what has not yet
    been deducted.
    """
    if timing == BEF_PREM or timing == AFT_PREM:                     # noqa: F821
        return spread_diff_pp(k)
    if timing == AFT_INT:                                            # noqa: F821
        return ((spread_diff_pp(k) + charge_acq_pp(k) - charge_acq_spread_pp(k))
                * (1.0 + int_rate_guar()))
    raise ValueError("invalid timing")


def av_spread_pp(k):
    """Vtilde(k): the § 169 Abs. 3 *Deckungskapital* per policy at the start of policy year
    k."""
    return av_pp(k) + spread_diff_pp(k)


def av_spread_pp_at(k, timing):
    """The § 169 Abs. 3 *Deckungskapital* inside policy year k: ``av_pp_at +
    spread_diff_pp_at``."""
    return av_pp_at(k, timing) + spread_diff_pp_at(k, timing)


# ==========================================================================
# Rates


def mort_rate_at_age(x):
    """The first-order base-year death rate at attained age x, for the point's sex.

    ``q_base`` from *mort_table.csv*, a **[std]** Gompertz proxy anchored at
    ``q_base(M, 50) = 0.002000``.  The real basis is DAV 2004 R, which is the property of
    the Deutsche Aktuarvereinigung, is not public and is not redistributed here.  An age the
    table does not give is refused, naming the point.
    """
    if x < data.mort_age_first() or x > data.mort_age_last():        # noqa: F821
        raise ValueError(f"point_id {point_id()}: mort_table.csv has no rate at age {x}")
    s = data.sex_code()[idx]                                         # noqa: F821
    return float(data.mort_rate_array()[s, x])                       # noqa: F821


def improve_rate(x):
    """The annual mortality improvement rate at attained age x, from *mort_table.csv*.

    1,5 % below age 60, grading linearly to 0,5 % at 100 and to zero at 110 **[std]**, a
    deliberate simplification of the *Starttrend* / *Zieltrend* structure the German
    construction uses.  An age the table does not give is refused, naming the point.
    """
    if x < data.mort_age_first() or x > data.mort_age_last():        # noqa: F821
        raise ValueError(f"point_id {point_id()}: mort_table.csv has no rate at age {x}")
    s = data.sex_code()[idx]                                         # noqa: F821
    return float(data.improve_rate_array()[s, x])                    # noqa: F821


def mort_rate_guar_y(k):
    """q*(k): the **first-order** annual death rate of policy year k, on the generational
    surface.

    ``q_base(sex, x(k)) x (1 - improve(x(k))) ** (tau(k) - mort_base_year)``, capped at 1.

    DAV 2004 R is a *Generationentafel*: mortality is indexed by birth cohort and the
    expected future improvement is built into the table.  That is why this reads
    :func:`calendar_year_y` as well as :func:`age_y`, and why the valuation date is in
    neither: the calendar is the contract's.

    The basis the *Risikobeitrag* and the guaranteed benefits are struck on, and **not** the
    basis the projection's decrements run on.
    """
    x = age_y(k)
    return min(mort_rate_at_age(x) * (1.0 - improve_rate(x))
               ** (calendar_year_y(k) - data.mort_base_year()), 1.0)  # noqa: F821


def mort_rate_guar(t):
    """q*(t): the first-order annual rate of month t's policy year,
    :func:`mort_rate_guar_y`; zero outside cover.

    Flat across the twelve months of a policy year, because both the attained age and the
    calendar year step on the anniversary.
    """
    return mort_rate_guar_y(duration(t)) if is_active(t) else 0.0


def mort_rate_y(k):
    """q(k): the **best-estimate annual** death rate of policy year k.

    ``mort_rate_guar_y(k) x mort_be_factor()``, capped at 1: the second-order basis, which
    drives every decrement.  1 at attained age ``omega_age() - 1``, which is what ends the
    projection with no survivors.
    """
    return min(mort_rate_guar_y(k) * mort_be_factor(), 1.0)


def mort_rate(t):
    """q(t): the best-estimate annual rate of month t's policy year, :func:`mort_rate_y`;
    zero outside cover."""
    return mort_rate_y(duration(t)) if is_active(t) else 0.0


def mort_rate_mth(t):
    """q^m(t): the **monthly** death rate, ``1 - (1 - q(t)) ** (1/12)``.

    A **geometric** twelfth and never ``q(t) / 12``: twelve of it compound back to the
    year's annual rate exactly.

    An annual rate of 1 is the table's closure, a certainty and not a rate: twelfth-rooting
    it would kill the whole cohort in the first month of the policy year and stop the
    annuity eleven months early.  It falls in the year's last month, :func:`is_anniv`, so
    the survivors are paid the table's last full year of annuity and then die.
    """
    q = mort_rate(t)
    if q >= 1.0:
        return 1.0 if is_anniv(t) else 0.0
    return 1.0 - (1.0 - q) ** (1.0 / 12.0)


def decl_rate(k):
    """d(k): the declared *laufende Verzinsung* credited at the end of policy year k.

    *decl_rate_table.csv* at the point's scenario and ``calendar_year_y(k)``, held flat
    before the scenario's first year and after its last.  2,55 % level on the ``base`` path,
    1,50 % on ``low`` **[std]**.

    **The declared rate contains the guarantee.**  It is the *Garantieverzinsung* plus the
    *laufende Zinsüberschussbeteiligung*, never a surplus on top of the guarantee.
    """
    s = data.decl_scenario_no()[idx]                                 # noqa: F821
    y = max(calendar_year_y(k), data.decl_first_year()[s])           # noqa: F821
    y = min(y, data.decl_last_year()[s])                             # noqa: F821
    return float(data.decl_rate_array()[s, y])                       # noqa: F821


def bonus_rate(k):
    """b(k): the interest-surplus rate, ``max(0, decl_rate(k) - int_rate_guar())``.

    1,55 % on the anchor cell's 1,00 % vintage against a 2,55 % declaration; **zero** on
    point 6's 2,75 % vintage against the same declaration, because a contract already
    guaranteed more than the declared rate receives no interest surplus.
    """
    return max(decl_rate(k) - int_rate_guar(), 0.0)


def lapse_rate_y(k):
    """w(k): the annual surrender rate of policy year k.

    *lapse_table.csv* at the contractual policy year ``k + 1``, holding the last row for
    durations beyond the table.  **Zero from the Rentenbeginn**: there is no surrender in
    the payout phase.  The one shaped feature is the **duration-12 step**, at the
    twelve-year threshold § 20 Abs. 1 Nr. 6 EStG puts on the halving of the taxable gain.

    It also carries the § 165 cash-out: where a *Beitragsfreistellung* still ahead would
    leave a paid-up annuity below the *Mindestversicherungsleistung*, the rate is 1 in the
    policy year before the paid-up one and the whole surviving cohort leaves at the
    surrender value.
    """
    if k >= aufschub_y():
        return 0.0
    if k == pup_year() - 2 and pup_cashout():
        return 1.0
    y = min(k + 1, data.lapse_last_year())                           # noqa: F821
    return float(data.lapse_rate_array()[y])                         # noqa: F821


def lapse_rate(t):
    """w(t): the annual surrender rate of month t's policy year, :func:`lapse_rate_y`; zero
    outside cover."""
    return lapse_rate_y(duration(t)) if is_active(t) else 0.0


def lapse_rate_mth(t):
    """w^m(t): the **monthly** surrender rate, ``1 - (1 - w(t)) ** (1/12)``.

    A geometric twelfth, for the same reason as :func:`mort_rate_mth`.  **The § 165 cash-out
    is the exception**: § 165 VVG has the contract cashed out at the end of the
    *Versicherungsperiode* in which the election would have fallen, so an annual rate of 1
    falls whole in the year's last month, :func:`is_anniv`.
    """
    w = lapse_rate(t)
    if w >= 1.0:
        return 1.0 if is_anniv(t) else 0.0
    return 1.0 - (1.0 - w) ** (1.0 / 12.0)


# ==========================================================================
# Benefits, values and the Beitragsfreistellung


def db_base_pp(k):
    """Dcheck(k): the death benefit measured on **start-of-year** balances.

    Used for one thing only, striking the *Risikobeitrag* through :func:`nar_pp`.  A risk
    charge computed on the post-premium, post-charge balance would make the recursion
    circular, since that balance depends on the charge.  Compare :func:`db_pp`, which is
    what a claim actually pays.
    """
    paid = prem_cum_pp(k) + prem_pp(k)
    form = data.db_form_code()[idx]                                  # noqa: F821
    if form == PREM_REFUND:                                          # noqa: F821
        return paid
    if form == DECKUNGSKAPITAL:                                      # noqa: F821
        return av_pp(k)
    return max(paid, av_pp(k))


def db_pp(k):
    """D(k): the death benefit per policy actually paid on a death in policy year k.

    Three documented designs, on **end-of-year** balances: *Beitragsrückgewähr* (the
    premiums paid, including the year's), the accumulated *Deckungskapital*, or the larger
    of the two; plus the *Ansammlungsguthaben* where ``db_incl_surplus`` is set.

    **Zero after the Rentenbeginn.**  *Beitragsrückgewähr in der Rentenbezugsphase* was not
    established by any source in this product's corpus, so it is not asserted; what a death
    then leaves is the *Rentengarantiezeit*, :func:`pols_annuity`.

    **No floor of 0**, as in ``RV_DE_S``.  Where the charges take more than the first
    premium the account ends the year below 0, and a benefit that is the account with it:
    model point 12's in its first policy year.
    """
    if k >= aufschub_y():
        return 0.0
    paid = prem_cum_pp(k) + prem_pp(k)
    form = data.db_form_code()[idx]                                  # noqa: F821
    if form == PREM_REFUND:                                          # noqa: F821
        base = paid
    elif form == DECKUNGSKAPITAL:                                    # noqa: F821
        base = av_pp_at(k, AFT_INT)                                  # noqa: F821
    else:
        base = max(paid, av_pp_at(k, AFT_INT))                       # noqa: F821
    if data.db_incl_surplus()[idx] == 1:                             # noqa: F821
        base = base + av_sur_pp_at(k, AFT_INT)                       # noqa: F821
    return base


def surr_charge_pp(k):
    """The *Stornoabzug*: ``stornoabzug_rate x (av_pp_at + av_sur_pp_at)`` at ``AFT_INT``.

    A **flat percentage of the pre-deduction value with no duration term**, which is the
    shape § 169 Abs. 5 VVG allows: a deduction in respect of acquisition costs not yet
    amortised is void.  2,0 % on ``zillmer_25`` and nil on ``zillmer_40`` **[std]**;
    whatever it is set to, :func:`cv_pp` cannot fall below :func:`cv_floor_pp`.
    """
    c = data.charge_no()[idx]                                        # noqa: F821
    return (float(data.stornoabzug_rate()[c])                        # noqa: F821
            * (av_pp_at(k, AFT_INT) + av_sur_pp_at(k, AFT_INT)))     # noqa: F821


def cv_tariff_pp(k):
    """Rbar(k): the tariff surrender value, both accounts net of the *Stornoabzug*."""
    return (av_pp_at(k, AFT_INT) + av_sur_pp_at(k, AFT_INT)          # noqa: F821
            - surr_charge_pp(k))


def cv_floor_pp(k):
    """Runder(k): the § 169 Abs. 3 VVG floor, the five-year-spread *Deckungskapital*.

    ``av_spread_pp_at(k, AFT_INT)``, and the *Deckungskapital* **alone**: § 169 Abs. 3
    speaks of the reserve, and profit shares sit on top of the statutory minimum rather than
    inside it.
    """
    return av_spread_pp_at(k, AFT_INT)                               # noqa: F821


def cv_pp(k):
    """R(k): the surrender value per policy, ``max(cv_tariff_pp(k), cv_floor_pp(k))``.

    § 169 Abs. 3 VVG strikes it *zum Schluss der laufenden Versicherungsperiode*, so a
    surrender in any month of policy year k is paid the year's closing balances.  On the
    anchor cell the **floor binds through k = 3**, while the zillmered account has not yet
    caught up with the evenly spread one.
    """
    return max(cv_tariff_pp(k), cv_floor_pp(k))


def paid_up(k):
    """Whether the contract is premium-free in policy year k, by its ``pup_year``.

    ``pup_year`` is 1-based and 0 means never, so the paid-up year is ``k = pup_year - 1``
    and the contract is premium-free from there on.

    A **deterministic election** on the model point, not a decrement rate: a scalar
    per-policy account cannot carry two sub-populations with different *Deckungskapital*,
    and no source establishes a rate.
    """
    return pup_year() > 0 and k >= pup_year() - 1


def pup_ahead():
    """Whether a *Beitragsfreistellung* is still ahead at the valuation date.

    ``duration_mth_init() < 12 * (pup_year() - 1)``.  False where none is elected, and where
    the paid-up year opens in month 0 or opened before it: the account was reset then,
    :func:`av_pp_init` is what it was reset to and earned since, and the policy was not
    cashed out, or it would not be in force.
    """
    return pup_year() > 0 and duration_mth_init() < 12 * (pup_year() - 1)


def pup_value_pp():
    """The § 165 paid-up value of a conversion still ahead: the § 169 Abs. 3–5 value at the
    end of policy year ``k = pup_year - 2``.

    ``max(av_pp_at, av_spread_pp_at)`` at ``AFT_INT`` of that year: the premium-free benefit
    is calculated **on the basis of the surrender value under § 169 paragraphs 3 to 5**.  No
    *Stornoabzug* is taken on this route **[std]**: Abs. 5 is drafted for a payout on
    *Kündigung*, and here the contract continues.  0 where no conversion lies ahead.
    """
    if not pup_ahead():
        return 0.0
    k = pup_year() - 2
    return max(av_pp_at(k, AFT_INT), av_spread_pp_at(k, AFT_INT))    # noqa: F821


def pup_cashout():
    """Whether a conversion still ahead would leave a paid-up annuity below the
    *Mindestversicherungsleistung*, and the contract is cashed out instead.

    ``pup_value_pp() / 10 000 x annuity_rate_guar() < min_annuity_mth``: the monthly annuity
    the paid-up value would buy at the **guaranteed** factor, against 30,00 € **[std]**.
    § 165 VVG gives the conversion right only where the agreed minimum is reached; below it
    the insurer pays the surrender value, **including profit shares**, under § 169.  True on
    model point 8, whose paid-up value buys 5,45 € a month.
    """
    if not pup_ahead():
        return False
    c = data.charge_no()[idx]                                        # noqa: F821
    return (pup_value_pp() / 10000.0 * annuity_rate_guar()
            < float(data.min_annuity_mth()[c]))                      # noqa: F821


def pup_uplift(k):
    """The *Deckungskapital* credited by the paid-up reset, booked in the year before it.

    ``(pup_value_pp() - av_pp_at(k, AFT_INT)) x pols_if_y(k + 1)`` in the transition year
    ``k = pup_year - 2`` of a conversion still ahead, and zero everywhere else.  It is the
    step between the zillmered end-of-year balance and the § 169 Abs. 3–5 paid-up value the
    contract restarts from, and **real money**: without it the fund-level roll-forward of
    :func:`check_av_roll_fwd` would not close at that ``k``.
    """
    if not pup_ahead() or k != pup_year() - 2 or pup_cashout():
        return 0.0
    return (pup_value_pp() - av_pp_at(k, AFT_INT)) * pols_if_y(k + 1)  # noqa: F821


# ==========================================================================
# Decrements and the in-force recursion


def pols_if(t):
    """l(t): the number of policies in force at time t, the count that weights row t.

    ``pols_if_at(t, BEF_DECR)``: the count carried in from month t - 1 plus month t's new
    business, before month t's decrements.  On a point issued at ``t = 0`` that is exactly
    ``RV_DE_S``'s ``pols_if``, the count at the start of the month.  The annuity is weighted
    by :func:`pols_annuity` instead, which differs inside the *Rentengarantiezeit*.

    Zero before issue, and zero at ``proj_len()``, one past the frame's last row, because
    the death rate is 1 in the policy year at attained age ``omega_age() - 1``.
    """
    return pols_if_at(t, BEF_DECR)                                   # noqa: F821


def pols_if_at(t, timing):
    """The number of policies in force in month t, at the instant ``timing`` names.

    ``BEF_NB``
        The count carried in from month t - 1, before month t's new business.  At
        :func:`t_entry`, the first month on the books, it is :func:`pols_if_init`, the count
        in force at the valuation date.  Zero before it.  At ``proj_len()`` it is what the
        last month leaves, which :func:`check_decrement_closure` asks to be nothing.

    ``BEF_DECR``
        That count plus :func:`pols_new_biz`: what weights month t, :func:`pols_if`.

    ``BEF_LAPSE``
        After the month's deaths, the population its surrenders are taken from **[std
        order]**.

    ``AFT_DECR``
        After deaths, surrenders and, in the last month of the *Aufschubzeit*, the
        commutations.

    ``BEF_NB`` takes month t - 1's decrements off itself, in ``RV_DE_S``'s order, so that
    the chain of calls from month t back to :func:`t_entry` is one cell a month: a compiled
    model runs that chain on the C stack.
    """
    if timing == BEF_NB:                                             # noqa: F821
        if t < t_entry() or duration_mth(t) > end_mth():
            return 0.0
        if t == t_entry():
            return pols_if_init()
        n = pols_if_at(t - 1, BEF_NB) + pols_new_biz(t - 1)          # noqa: F821
        d = n * mort_rate_mth(t - 1)
        s = n - d - (n - d) * lapse_rate_mth(t - 1)
        if duration_mth(t) == rb_mth():
            s = s - kapitalwahl_rate() * s
        return s
    if timing == BEF_DECR:                                           # noqa: F821
        return pols_if_at(t, BEF_NB) + pols_new_biz(t)               # noqa: F821
    if timing == BEF_LAPSE:                                          # noqa: F821
        return pols_if(t) - pols_death(t)
    if timing == AFT_DECR:                                           # noqa: F821
        return (pols_if(t) - pols_death(t) - pols_lapse(t)
                - pols_commutation(t))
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


def pols_new_biz(t):
    """Number of policies issued in month t: ``policy_count()`` where ``duration_mth(t)`` is
    0.

    ``t = 0`` for a point issued at the valuation date, ``t = k`` for one issued ``k``
    months later.  A point already in force at the valuation date has none.
    """
    return policy_count() if is_active(t) and duration_mth(t) == 0 else 0.0


def pols_death(t):
    """l(t) q^m(t): expected deaths in month t, at the end of it.

    On the **second-order** basis, at the monthly rate.  Deaths continue through the payout
    phase and move :func:`pols_if`, but pay nothing: :func:`db_pp` is zero after the
    *Rentenbeginn*.
    """
    return pols_if(t) * mort_rate_mth(t)


def pols_lapse(t):
    """Surrenders at the end of month t, taken from the survivors of the month's deaths.

    Zero in the payout phase, where :func:`lapse_rate` is zero.  A *Beitragsfreistellung* is
    **not** counted here: it is an election that keeps the contract alive, not a decrement.
    """
    return pols_if_at(t, BEF_LAPSE) * lapse_rate_mth(t)              # noqa: F821


def pols_surv_rb():
    """The policies surviving to a *Rentenbeginn* still ahead: ``l - deaths - surrenders``
    in the last month of the *Aufschubzeit*.

    The population the *Kapitalwahlrecht* splits, struck after that month's decrements and
    before the commutation.  0 on an annuity already in payment, whose split is history.
    """
    if in_payment():
        return 0.0
    t = rb_mth() - 1 - duration_mth_init()
    return pols_if(t) - pols_death(t) - pols_lapse(t)


def pols_commutation(t):
    """The policies taking the *Kapitalabfindung* at the *Rentenbeginn*.

    ``kapitalwahl_rate() x pols_surv_rb()`` in the last month of the *Aufschubzeit*,
    ``duration_mth(t) == rb_mth() - 1``, and zero in every other.  The rate is a
    **model-point attribute, not a behavioural formula**: the annuitise-or-commute decision
    is a tax comparison, and this model computes no tax.
    """
    if not is_active(t) or duration_mth(t) != rb_mth() - 1:
        return 0.0
    return kapitalwahl_rate() * pols_surv_rb()


def pols_annuitization(t):
    """The policies converting to the annuity at the *Rentenbeginn*.

    ``(1 - kapitalwahl_rate()) x pols_surv_rb()`` in the last month of the *Aufschubzeit*,
    and zero in every other: the count the *Rentengarantiezeit* is paid on however many
    annuitants are still alive.
    """
    if not is_active(t) or duration_mth(t) != rb_mth() - 1:
        return 0.0
    return (1.0 - kapitalwahl_rate()) * pols_surv_rb()


def pols_annuitized():
    """The annuities the *Rentengarantiezeit* pays: those begun at the *Rentenbeginn*.

    :func:`pols_annuity_init` on an annuity already in payment, whose *Rentenbeginn* is
    history; :func:`pols_annuitization` in the month before a *Rentenbeginn* still ahead.
    """
    if in_payment():
        return pols_annuity_init()
    return pols_annuitization(rb_mth() - 1 - duration_mth_init())


def pols_annuity(t):
    """a(t): the count the annuity instalment is **paid on** in month t.

    Zero before the *Rentenbeginn*; the **annuitised** count, :func:`pols_annuitized`,
    inside the *Rentengarantiezeit*, the ``12 m`` policy months from it, because there the
    instalment is due whether or not the annuitant is alive; the survivors after it.  On the
    anchor cell the two differ over policy months 204 to 323 and coincide from 324.
    """
    if not is_active(t) or duration_mth(t) < rb_mth():
        return 0.0
    if duration_mth(t) < rb_mth() + 12 * rgz_years():
        return pols_annuitized()
    return pols_if(t)


def pols_exit_cum(t):
    """The policies that have left by the end of month t: deaths, surrenders and
    commutations since :func:`t_entry`.

    The running sum behind :func:`check_decrement_closure_resid`; ``RV_DE_S`` sums the exits
    afresh in every month.  Zero outside cover.
    """
    if not is_active(t):
        return 0.0
    before = pols_exit_cum(t - 1) if t > t_entry() else 0.0
    return before + (pols_death(t) + pols_lapse(t) + pols_commutation(t))


# ==========================================================================
# The Rentenbeginn and the annuity in payment


def capital_gross_pp():
    """The accumulated value per policy at a *Rentenbeginn* still ahead, before the
    *Bewertungsreserven*.

    ``av_pp_at + av_sur_pp_at`` at ``AFT_INT`` of the last policy year of the
    *Aufschubzeit*: both accounts, after that year's crediting.  0 on an annuity already in
    payment, whose capital was converted then.
    """
    if in_payment():
        return 0.0
    k = aufschub_y() - 1
    return av_pp_at(k, AFT_INT) + av_sur_pp_at(k, AFT_INT)           # noqa: F821


def val_reserve_pp():
    """The *Bewertungsreserven* crystallised at a *Rentenbeginn* still ahead, per policy.

    ``val_reserve_rate x capital_gross_pp()``, 1,5 % **[std]**.  Participation in the
    *Bewertungsreserven* is *hälftig* under § 153 Abs. 3 VVG and the transition to annuity
    payment is a key point for it; **no amount, ratio or reserve level was established
    anywhere**, so the rate is a placeholder.  The participation that continues during the
    payout phase is not modelled.
    """
    return float(data.param_array()[VAL_RESERVE_RATE]) * capital_gross_pp()  # noqa: F821


def capital_conv_pp():
    """K: the conversion capital per policy, ``max(guar_capital_pp, capital_gross +
    val_reserve)``.

    **Subject to a minimum guaranteed contract value**, which binds on point 13.  The
    commuting policyholders receive this same amount.  0 on an annuity already in payment,
    whose capital was converted then: :func:`annuity_guar_mth_pp_init` is what it bought.
    """
    if in_payment():
        return 0.0
    return max(guar_capital_pp(), capital_gross_pp() + val_reserve_pp())


def annuity_rate_guar():
    """f_g: the *garantierter Rentenfaktor*, in euro a month per 10 000 € of capital.

    Fixed **at inception** on the tariff bases: a model-point attribute, because it is a
    property of the contract's vintage and not of the projection.  It is a floor, not the
    applied factor.
    """
    return float(data.annuity_rate_guar()[idx])                      # noqa: F821


def annuity_rate_curr():
    """f_c: the *aktueller Rentenfaktor* at the annuitant's attained age at *Rentenbeginn*.

    *rentenfaktor_table.csv* at the point's scenario and ``issue_age + aufschub_y``; an age
    the scenario gives no factor for is refused, naming the point.  Every level is
    **[std]**: no market factor was established for any carrier in any year.  Today's
    factors reach a *Rentenbeginn* still ahead: no cash flow of an annuity already in
    payment reads this.
    """
    s = data.rentenfaktor_no()[idx]                                  # noqa: F821
    x = age_y(aufschub_y())
    if (x < data.rentenfaktor_age_first()[s]                         # noqa: F821
            or x > data.rentenfaktor_age_last()[s]):                 # noqa: F821
        raise ValueError(f"point_id {point_id()}: rentenfaktor_table.csv has no factor at "
                         f"age {x}")
    return float(data.rentenfaktor_array()[s, x])                    # noqa: F821


def annuity_rate_appl():
    """f: the applied *Rentenfaktor*, ``max(annuity_rate_guar(), annuity_rate_curr())``.

    At the start of annuity payments a second *Rentenfaktor* is compared with the guaranteed
    one and **the higher of the two is guaranteed for the annuity payment period**.  That
    ``max`` is a written option on the insurer's own future annuity tariff, and the
    deterministic path does not price it.  Both branches ship: 32,00 € on the anchor cell,
    where the current factor wins over a guaranteed 28,00 €, and the guarantee binding on
    point 13.
    """
    return max(annuity_rate_guar(), annuity_rate_curr())


def annuity_guar_mth_pp():
    """G: the *garantierte Rente*, monthly, per policy.

    ``capital_conv_pp() / 10 000 x annuity_rate_appl()``, struck once, at the
    *Rentenbeginn*, and level for life thereafter; :func:`annuity_guar_mth_pp_init` on an
    annuity already in payment, whatever today's *Rentenfaktoren* are.  Only this part is
    guaranteed, the *Überschussrente* beside it is not.
    """
    if in_payment():
        return annuity_guar_mth_pp_init()
    return capital_conv_pp() / 10000.0 * annuity_rate_appl()


def annuity_sur_level_mth_pp(k):
    """The **level part** of the *Überschussrente* in policy year k, monthly, per policy.

    ``sur_ann_rate x G`` under ``konstant``, ``theta x sur_ann_rate x G`` under
    ``teildynamisch`` and nil under ``volldynamisch``, from the *Rentenbeginn* on.

    Declared anew each year and guaranteed for none, so today's scale sets it from the next
    anniversary on, on a policy in force as on any other; in the policy year under way at
    the valuation date it is what that year was declared,
    :func:`annuity_sur_level_mth_pp_init`.
    """
    if k < aufschub_y():
        return 0.0
    if is_opening_year_y(k):
        return annuity_sur_level_mth_pp_init()
    system = data.payout_system_code()[idx]                          # noqa: F821
    rate = float(data.param_array()[SUR_ANN_RATE])                   # noqa: F821
    if system == KONSTANT:                                           # noqa: F821
        return rate * annuity_guar_mth_pp()
    if system == TEILDYNAMISCH:                                      # noqa: F821
        return (float(data.param_array()[SUR_ANN_THETA]) * rate      # noqa: F821
                * annuity_guar_mth_pp())
    return 0.0


def annuity_sur_dyn_mth_pp(k):
    """The **growing part** of the *Überschussrente* in policy year k, monthly, per policy.

    From the second payout year on, the guaranteed annuity and the growth granted so far
    rise together at each anniversary, by ``sur_ann_growth`` under ``volldynamisch`` and
    ``theta x sur_ann_growth`` under ``teildynamisch``.  With ``g`` that rate, ``D`` the
    growth granted by policy year ``k0`` and ``j = k - k0``::

        D(k) = D (1 + g)^j + G ((1 + g)^j - 1)

    ``k0`` is the first payout year and ``D`` is 0 where the *Rentenbeginn* is ahead, which
    is ``RV_DE_S``'s formula.  On an annuity already in payment ``k0`` is the policy year of
    the last instalment before the valuation date and ``D`` is
    :func:`annuity_sur_dyn_mth_pp_init`: a rise once granted is not taken back, and today's
    rate moves the rises to come.
    """
    if k < aufschub_y():
        return 0.0
    growth = float(data.param_array()[SUR_ANN_GROWTH])               # noqa: F821
    system = data.payout_system_code()[idx]                          # noqa: F821
    if system == KONSTANT:                                           # noqa: F821
        return 0.0
    if system == TEILDYNAMISCH:                                      # noqa: F821
        growth = float(data.param_array()[SUR_ANN_THETA]) * growth   # noqa: F821
    since = max((duration_mth_init() - 1) // 12, aufschub_y())
    rise = (1.0 + growth) ** (k - since)
    return annuity_sur_dyn_mth_pp_init() * rise + annuity_guar_mth_pp() * (rise - 1.0)


def annuity_sur_mth_pp(k):
    """U(k): the *Überschussrente*, monthly, per policy, by *Überschussverwendung*.

    The level part, :func:`annuity_sur_level_mth_pp`, plus the growing one,
    :func:`annuity_sur_dyn_mth_pp`.  The argument is the **policy year**, because all three
    systems step on the anniversary: ``konstant`` is level, ``volldynamisch`` nil in the
    first payout year and rising, ``teildynamisch`` a stated combination of the two.

    The three systems and their *directions* are established; **no level, rate or split was
    established for any of them**, so all three parameters are **[std]**.
    """
    return annuity_sur_level_mth_pp(k) + annuity_sur_dyn_mth_pp(k)


def annuity_pp(t):
    """The annuity instalment per policy in month t: ``G + U(k)``, zero before the
    *Rentenbeginn* and outside cover.

    The *Rente* is monthly and is paid monthly, **in advance**, at the beginning of the
    month, on the count :func:`pols_annuity` gives.  ``U`` steps once a year, on the
    anniversary.

    No administration charge is deducted.  ``annuity_admin_rate`` ships in the charge table
    and is **not applied**: the *Rentenfaktor* is exogenous here and already carries the
    tariff's payout loading, so deducting again would charge it twice.
    """
    if not is_active(t) or duration_mth(t) < rb_mth():
        return 0.0
    return annuity_guar_mth_pp() + annuity_sur_mth_pp(duration(t))


def annuity_payments(t):
    """The annuity outgo in month t: ``annuity_pp(t) x pols_annuity(t)``."""
    return annuity_pp(t) * pols_annuity(t)


def annuity_due_factor():
    """A **diagnostic**: the annuity-due factor on the shipped proxy at the guarantee basis.

    ``sum over the payout months of v^(s/12) x s/12 p_x`` with
    ``v = 1 / (1 + int_rate_guar())`` and survivorship from :func:`mort_rate_y`, twelve
    geometric monthly rates a policy year and a rate of 1 in the year's last month, from the
    *Rentenbeginn* to the terminal age.  Undiscounted on an annuity in payment whose extract
    gives no *Rechnungszins*.  **No cash flow reads it.**

    It exists because this model publishes a **[std]** *Rentenfaktor* and a **[std]**
    annuity table, and those two are **not calibrated to each other**.  The implied
    *Rentenfaktor* is ``10 000 / annuity_due_factor()``.  Anyone substituting a real DAV
    2004 R must re-strike the *Rentenfaktoren* with it or accept an inconsistency the model
    will not flag.
    """
    disc = (1.0 / (1.0 + int_rate_guar())) ** (1.0 / 12.0)
    surv = 1.0
    total = 0.0
    for k in range(aufschub_y(), proj_len_y()):
        q = mort_rate_y(k)
        for m in range(12):
            total += surv * disc ** (12 * (k - aufschub_y()) + m)
            if q < 1.0:
                surv = surv * (1.0 - (1.0 - (1.0 - q) ** (1.0 / 12.0)))
            elif m == 11:
                surv = 0.0
    return total


# ==========================================================================
# Claims, expenses and the cash flow statement


def claims(t, kind):
    """Benefit outgo in **month** t, of the kind named; zero outside cover.

    The **counts are monthly and the amounts are annual**: a claim is recognised in the
    month it happens, and what it is paid is the value struck at the end of that
    *Versicherungsperiode*, § 169 Abs. 3 VVG's *zum Schluss der laufenden
    Versicherungsperiode*.

    ``DEATH``
        ``db_pp(duration(t)) x pols_death(t)``.  **Zero after the Rentenbeginn.**

    ``LAPSE``
        ``cv_pp(duration(t)) x pols_lapse(t)``, the surrender value on the survivors of the
        month's deaths.  Zero in the payout phase, where there is no surrender.

    ``COMMUTATION``
        ``capital_conv_pp() x pols_commutation(t)``, the *Kapitalabfindung* under the
        *Kapitalwahlrecht*, paid in the last month of the *Aufschubzeit* and in no other.

    ``ALL``
        The three together, ``RV_DE_S``'s ``claims(t)``.

    The annuity itself is **not** a claim kind: it is a recurring benefit with its own
    weighting rule and is published as :func:`annuity_payments`.
    """
    if kind == ALL:                                                  # noqa: F821
        return (claims(t, DEATH) + claims(t, LAPSE)                  # noqa: F821
                + claims(t, COMMUTATION))                            # noqa: F821
    if kind == DEATH:                                                # noqa: F821
        return db_pp(duration(t)) * pols_death(t) if is_active(t) else 0.0
    if kind == LAPSE:                                                # noqa: F821
        return cv_pp(duration(t)) * pols_lapse(t) if is_active(t) else 0.0
    if kind == COMMUTATION:                                          # noqa: F821
        if not is_active(t) or duration_mth(t) != rb_mth() - 1:
            return 0.0
        return capital_conv_pp() * pols_commutation(t)
    raise ValueError("invalid kind")


def expense_acq_pp():
    """The acquisition expense per policy at issue, from *param_table.csv*: 400,00 €
    **[std]**."""
    return float(data.param_array()[EXPENSE_ACQ_PP])                 # noqa: F821


def expense_maint_pp():
    """The maintenance expense per policy per year in the *Aufschubzeit*: 45,00 €
    **[std]**."""
    return float(data.param_array()[EXPENSE_MAINT_PP])               # noqa: F821


def expense_annuity_pp():
    """The administration expense per policy per year in the payout phase: 30,00 €
    **[std]**."""
    return float(data.param_array()[EXPENSE_ANNUITY_PP])             # noqa: F821


def expense_claim_pp():
    """The settlement expense per death, surrender or commutation event: 120,00 €
    **[std]**."""
    return float(data.param_array()[EXPENSE_CLAIM_PP])               # noqa: F821


def expense_infl():
    """The annual expense inflation rate: 2,0 % p.a. **[std]**."""
    return float(data.param_array()[EXPENSE_INFL])                   # noqa: F821


def inflation_factor(t):
    """Expense inflation on the administration expense, ``(1 + expense_infl()) ** (t //
    12)``.

    On the **valuation** clock: ``t`` counts months from the valuation date, so the expense
    is in valuation-date euros whatever the policy's age, and every point of a block
    inflates alike, stepping each year after the valuation date.  ``RV_DE_S`` inflates from
    issue; on a point issued at ``t = 0`` the two are the same.
    """
    return (1.0 + expense_infl()) ** (t // 12)


def expenses_pp(t):
    """The per-policy administration expense in **month** t, inflated: a twelfth of the
    year's.

    :func:`expense_maint_pp` in the *Aufschubzeit* and :func:`expense_annuity_pp` from the
    *Rentenbeginn*, **divided by twelve**, times :func:`inflation_factor`.  Zero outside
    cover.
    """
    if not is_active(t):
        return 0.0
    level = expense_maint_pp() if duration_mth(t) < rb_mth() else expense_annuity_pp()
    return level / 12.0 * inflation_factor(t)


def expenses(t):
    """The insurer's own outgo in month t: acquisition, administration and settlement.

    Acquisition falls on the policies issued in the month, :func:`pols_new_biz`: on a policy
    in force it was incurred before the valuation date.  Administration is per policy per
    month, on ``pols_if(t)`` in the *Aufschubzeit* and on ``pols_annuity(t)`` once the
    annuity is in payment.  Settlement falls on every death, surrender and commutation, in
    the month it happens.

    **These are expenses, not charges.**  The *Kostenbeiträge* the tariff deducts,
    :func:`charge_acq_pp`, :func:`charge_prem_pp`, :func:`charge_admin_pp` and
    :func:`charge_risk_pp`, move money inside the contract and are not here.
    """
    exposed = pols_if(t) if duration_mth(t) < rb_mth() else pols_annuity(t)
    return (expense_acq_pp() * pols_new_biz(t) + expenses_pp(t) * exposed
            + expense_claim_pp() * (pols_death(t) + pols_lapse(t)
                                    + pols_commutation(t)))


def net_cf(t):
    """The net liability cash flow of month t, **income positive** and undiscounted.

    ``premiums - claims_death - claims_lapse - claims_commutation - annuity_payments -
    expenses``: exactly the six components that cross the contract boundary.

    The shape to expect on the anchor cell is strongly positive in the first month of each
    accumulation year and mildly negative in the other eleven, a large negative spike in the
    last month of the *Aufschubzeit*, where the *Kapitalabfindung* falls, and a long
    negative annuity tail thereafter.
    """
    return (premiums(t) - claims(t, DEATH) - claims(t, LAPSE)        # noqa: F821
            - claims(t, COMMUTATION) - annuity_payments(t) - expenses(t))  # noqa: F821


def liability_cf(t):
    """The same stream as :func:`net_cf`, outgo positive: ``-net_cf(t)`` exactly.

    The orientation a valuation layer consumes: a Solvency II best estimate is
    ``sum v(t) liability_cf(t)`` over the relevant risk-free term structure, plus a risk
    margin.
    """
    return -net_cf(t)


# ==========================================================================
# The published check_* identities


def check_net_cf_resid(t):
    """The cash-flow-statement residual in month t; zero everywhere.

    :func:`net_cf`, which takes the claims kind by kind, less the statement rebuilt from
    their total: a kind that is in the cash flow and not in the total, or the other way
    round, shows here.  ``RV_DE_S`` rebuilds it from :func:`result_cf`'s row; a compiled
    cell cannot read a report, so this reads the cells the report prints, and a test holds
    the two together.
    """
    return net_cf(t) - (premiums(t) - claims(t, ALL)                 # noqa: F821
                        - annuity_payments(t) - expenses(t))


def check_net_cf():
    """True when the cash flow statement reconciles in every projected month.

    Within ``roll_fwd_tol()`` of the month's flows.  It also asserts
    ``liability_cf(t) == -net_cf(t)``, the library-wide sign convention.
    """
    n = proj_len()
    for t in range(n):
        flows = (abs(premiums(t)) + abs(claims(t, ALL))              # noqa: F821
                 + abs(annuity_payments(t)) + abs(expenses(t)))
        tol = roll_fwd_tol() * max(flows, 1.0)
        if not abs(check_net_cf_resid(t)) <= tol:
            return False
        if not abs(liability_cf(t) + net_cf(t)) <= tol:
            return False
    return True


def check_pols_roll_fwd_resid(t):
    """The in-force roll-forward residual in month t; zero everywhere.

    ``pols_if(t)`` less the count carried into month t + 1, ``pols_if_at(t + 1, BEF_NB)``,
    less the month's deaths, surrenders and commutations.  The recursion and the three exits
    are formed separately, so they agree by algebra when, and only when, every one of them
    is read at the same ``t``.
    """
    return (pols_if(t) - pols_if_at(t + 1, BEF_NB)                   # noqa: F821
            - pols_death(t) - pols_lapse(t) - pols_commutation(t))


def check_pols_roll_fwd():
    """True when the in-force roll-forward closes in every projected month and ``pols_if``
    stays non-negative."""
    n = proj_len()
    tol = roll_fwd_tol() * max(policy_count(), 1.0)
    for t in range(n):
        if not abs(check_pols_roll_fwd_resid(t)) <= tol:
            return False
        if not pols_if(t) >= -tol:
            return False
    return True


def check_decrement_closure_resid(t):
    """The cumulative decrement-closure residual at the end of month t; zero.

    Deaths, surrenders and commutations up to ``t``, :func:`pols_exit_cum`, plus the
    survivors carried into ``t + 1``, less the policies that have entered: all of them from
    :func:`t_entry` on.  Built by **direct summation over the exit cells**, which is what
    makes it more than the telescope of :func:`check_pols_roll_fwd`: it catches a wrong
    starting cohort, an exit counted in two places, and a policy that commutes at the
    *Rentenbeginn* and reappears in the annuity.
    """
    entered = policy_count() if is_active(t) else 0.0
    return pols_exit_cum(t) + pols_if_at(t + 1, BEF_NB) - entered    # noqa: F821


def check_decrement_closure():
    """True when exits and survivors account for the whole cohort in every projected month,
    and none is left at the terminal age.

    The last fails a projection whose final death rate is not 1, on a terminal age below the
    death table's last or a best-estimate loading below 1: it would end with annuitants
    alive and drop the rest of their annuity.
    """
    n = proj_len()
    tol = roll_fwd_tol() * max(policy_count(), 1.0)
    for t in range(n):
        if not abs(check_decrement_closure_resid(t)) <= tol:
            return False
    return abs(pols_if_at(n, BEF_NB)) <= tol                         # noqa: F821


def check_av_roll_fwd_resid(k):
    """The *Deckungskapital* roll-forward residual in policy **year** k; zero everywhere.

    ``av(k) + prem_to_av(k) - charge_from_av(k) + int_credited(k) + pup_uplift(k) -
    av_release(k) - av(k + 1)``, at fund level.

    It ties the account to the cash flow statement: the *Sparbeitrag* that left the premium
    must arrive here, the charge the premium could not meet must leave here, and the balance
    the leavers took with them must equal what the death and surrender claims paid out.  It
    closes across the *Beitragsfreistellung* only because :func:`pup_uplift` is published,
    and across the *Rentenbeginn* only because the whole balance is released there.
    """
    return (av(k) + prem_to_av(k) - charge_from_av_pp(k) * pols_if_y(k)
            + int_credited(k) + pup_uplift(k) - av_release(k) - av(k + 1))


def check_av_roll_fwd():
    """True when the *Deckungskapital* rolls forward in every projected policy year."""
    proj_len()
    for k in range(k_start(), proj_len_y()):
        size = (abs(av_pp(k)) + prem_pp(k) + abs(av_pp_at(k, AFT_INT))  # noqa: F821
                + abs(av_pp(k + 1)))
        tol = roll_fwd_tol() * max(size * pols_if_y(k), 1.0)
        if not abs(check_av_roll_fwd_resid(k)) <= tol:
            return False
    return True


def check_av_sur_roll_fwd_resid(k):
    """The *Ansammlungsguthaben* roll-forward residual in policy **year** k; zero
    everywhere.

    ``av_sur(k) + bonus_credited(k) - av_sur_release(k) - av_sur(k + 1)``.  Nothing else
    touches the side account: a model that credited the declared rate to the
    *Deckungskapital* as well as here would leave a residual at every k.
    """
    return (av_sur(k) + bonus_credited(k) - av_sur_release(k)
            - av_sur(k + 1))


def check_av_sur_roll_fwd():
    """True when the *Ansammlungsguthaben* rolls forward in every projected policy year."""
    proj_len()
    for k in range(k_start(), proj_len_y()):
        size = (abs(av_sur_pp(k)) + abs(av_sur_pp_at(k, AFT_INT))    # noqa: F821
                + abs(av_sur_pp(k + 1)))
        tol = roll_fwd_tol() * max(size * pols_if_y(k), 1.0)
        if not abs(check_av_sur_roll_fwd_resid(k)) <= tol:
            return False
    return True


def check_prem_split_resid(k):
    """The premium-decomposition residual in policy **year** k; zero everywhere.

    Two identities in one number, the larger in absolute value being returned:
    ``prem_pp = prem_to_av_pp + charge_from_prem_pp``, every euro of premium is either saved
    or spent on a charge, and ``charge_due_pp = charge_from_prem_pp + charge_from_av_pp``,
    every euro of charge is met either from the premium or from the account.
    """
    a = prem_pp(k) - prem_to_av_pp(k) - charge_from_prem_pp(k)
    b = charge_due_pp(k) - charge_from_prem_pp(k) - charge_from_av_pp(k)
    return a if abs(a) >= abs(b) else b


def check_prem_split():
    """True when the premium and the charge both decompose exactly in every projected policy
    year."""
    proj_len()
    for k in range(k_start(), proj_len_y()):
        tol = roll_fwd_tol() * max(prem_pp(k) + abs(charge_due_pp(k)), 1.0)
        if not abs(check_prem_split_resid(k)) <= tol:
            return False
    return True


def check_cv_floor_resid(k):
    """The surrender-value residual in policy year k: ``cv_pp - max(cv_tariff_pp,
    cv_floor_pp)``.

    Zero everywhere by construction; what the companion :func:`check_cv_floor` adds is the
    one-sided assertion that the value never falls below the § 169 Abs. 3 floor however
    large the *Stornoabzug* is set.
    """
    return cv_pp(k) - max(cv_tariff_pp(k), cv_floor_pp(k))


def check_cv_floor():
    """True when the surrender value is the floored tariff value in every projected policy
    year."""
    proj_len()
    for k in range(k_start(), proj_len_y()):
        tol = roll_fwd_tol() * max(abs(cv_pp(k)), 1.0)
        if not abs(check_cv_floor_resid(k)) <= tol:
            return False
        if not cv_pp(k) >= cv_floor_pp(k) - tol:
            return False
    return True


def check_annuity_conv_resid(t):
    """The conversion residual: ``annuity_guar_mth_pp x 10 000 - capital_conv_pp x f``.

    A scalar identity, the conversion being struck once: the argument gives it the shape of
    the other checks.  ``f`` is rebuilt here as ``max(annuity_rate_guar(),
    annuity_rate_curr())`` rather than read from :func:`annuity_rate_appl`, so the check is
    independent of the cell it checks.  0 on an annuity already in payment, which was
    converted before the valuation date.
    """
    if in_payment():
        return 0.0
    return (annuity_guar_mth_pp() * 10000.0
            - capital_conv_pp() * max(annuity_rate_guar(), annuity_rate_curr()))


def check_annuity_conv():
    """True when a *Rentenbeginn* still ahead obeys all three of its conversion rules.

    The conversion arithmetic itself; that the applied *Rentenfaktor* is never below the
    guaranteed one; and that the conversion capital is never below the minimum the contract
    guarantees.  True on an annuity already in payment.
    """
    proj_len()
    if in_payment():
        return True
    tol = roll_fwd_tol() * max(abs(capital_conv_pp()), 1.0)
    if not abs(check_annuity_conv_resid(0)) <= 10000.0 * tol:
        return False
    if not annuity_rate_appl() >= annuity_rate_guar() - roll_fwd_tol():
        return False
    return capital_conv_pp() >= guar_capital_pp() - tol


def check_annuity_guarantee_resid(t):
    """The *Rentengarantiezeit* weighting residual in month t; zero everywhere.

    ``pols_annuity(t)`` less ``max(pols_if(t), pols_annuitized())`` inside the
    *Rentengarantiezeit* and less ``pols_if(t)`` after it; :func:`pols_annuity` itself
    before the *Rentenbeginn*.  Stating the identity with the ``max`` is what makes it
    independent of the definition it checks: a model that weighted the guaranteed months by
    survivors would fail here at every ``t`` inside the window where a death has occurred.
    """
    if not is_active(t) or duration_mth(t) < rb_mth():
        return pols_annuity(t)
    if duration_mth(t) < rb_mth() + 12 * rgz_years():
        return pols_annuity(t) - max(pols_if(t), pols_annuitized())
    return pols_annuity(t) - pols_if(t)


def check_annuity_guarantee():
    """True when the annuity is weighted by the annuitised count inside the guarantee
    period, in every projected month."""
    n = proj_len()
    tol = roll_fwd_tol() * max(policy_count(), 1.0)
    for t in range(n):
        if not abs(check_annuity_guarantee_resid(t)) <= tol:
            return False
    return True


# ==========================================================================
# Result frames


def result_cf():
    """Result table of cash flows, one row per month ``t = 0 .. proj_len() - 1``.

    Row 0 is the valuation month for every model point, so the frames of a block line up and
    sum row by row.  A point issued after the valuation date has zeros until its issue
    month.  The columns are ``RV_DE_S``'s: ``pols_if`` is the start-of-month count and
    ``pols_annuity`` the count the annuity instalment is paid on; the six that cross the
    contract boundary are ``premiums``, the three ``claims_*``, ``annuity_payments`` and
    ``expenses``, which is what :func:`check_net_cf` reconciles; ``liability_cf`` is
    ``net_cf`` outgo-positive.

    The account movements are not here: they move once a policy year and live in
    :func:`result_pols`.
    """
    ts = list(range(proj_len()))
    return pd.DataFrame(                                             # noqa: F821
        {
            "pols_if": [pols_if(t) for t in ts],
            "pols_annuity": [pols_annuity(t) for t in ts],
            "premiums": [premiums(t) for t in ts],
            "claims_death": [claims(t, DEATH) for t in ts],          # noqa: F821
            "claims_lapse": [claims(t, LAPSE) for t in ts],          # noqa: F821
            "claims_commutation": [claims(t, COMMUTATION) for t in ts],  # noqa: F821
            "annuity_payments": [annuity_payments(t) for t in ts],
            "expenses": [expenses(t) for t in ts],
            "liability_cf": [liability_cf(t) for t in ts],
            "net_cf": [net_cf(t) for t in ts],
        },
        index=pd.Index(ts, name="t"),                                # noqa: F821
    )


def result_cf_annual():
    """:func:`result_cf` summed into policy years, indexed by the 1-based ``policy_year``.

    Every cash flow column is the total of the year's months in the frame, and ``pols_if``
    and ``pols_annuity`` are the counts in its first month in the frame.  The months before
    issue belong to no policy year and are left out.  On a point issued at ``t = 0`` every
    year is whole and the table is ``RV_DE_S``'s; a point in force may open part-way through
    a policy year, and its first row then holds the rest of that year only.
    """
    df = result_cf()
    df = df.loc[[t for t in df.index if is_active(t)]]
    years = pd.Index([policy_year(t) for t in df.index], name="policy_year")  # noqa: F821
    counts = ["pols_if", "pols_annuity"]
    out = df.drop(columns=counts).groupby(years).sum()
    for i, column in enumerate(counts):
        out.insert(i, column, df[column].groupby(years).first())
    return out


def result_pols():
    """The **annual** state behind the monthly cash flows, indexed by the 1-based
    ``policy_year``.

    A row a policy year from the one under way at the valuation date, :func:`k_start`: the
    two mortality bases, the surrender rate, the premium and its decomposition, the three
    accounts per policy and at fund level, the year's credits, the surrender value with its
    two branches, the death benefit and the monthly annuity instalment.  In a year under way
    at the valuation date the premium and the charges are 0 and the balances are those after
    them.  Nothing here is a monthly quantity: the rates are the annual ones, and the
    account movements are weighted with the counts of :func:`pols_if_y`.
    """
    proj_len()
    ks = list(range(k_start(), proj_len_y()))
    return pd.DataFrame(                                             # noqa: F821
        {
            "pols_if": [pols_if_y(k) for k in ks],
            "mort_rate_guar": [mort_rate_guar_y(k) for k in ks],
            "mort_rate": [mort_rate_y(k) for k in ks],
            "lapse_rate": [lapse_rate_y(k) for k in ks],
            "prem_pp": [prem_pp(k) for k in ks],
            "charge_due_pp": [charge_due_pp(k) for k in ks],
            "prem_to_av_pp": [prem_to_av_pp(k) for k in ks],
            "av_pp": [av_pp(k) for k in ks],
            "av_sur_pp": [av_sur_pp(k) for k in ks],
            "av_spread_pp": [av_spread_pp(k) for k in ks],
            "av": [av(k) for k in ks],
            "av_sur": [av_sur(k) for k in ks],
            "prem_to_av": [prem_to_av(k) for k in ks],
            "int_credited": [int_credited(k) for k in ks],
            "bonus_credited": [bonus_credited(k) for k in ks],
            "cv_tariff_pp": [cv_tariff_pp(k) for k in ks],
            "cv_floor_pp": [cv_floor_pp(k) for k in ks],
            "cv_pp": [cv_pp(k) for k in ks],
            "db_pp": [db_pp(k) for k in ks],
            "annuity_pp": [annuity_pp(max(12 * k - duration_mth_init(), 0)) for k in ks],
        },
        index=pd.Index([k + 1 for k in ks], name="policy_year"),     # noqa: F821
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

COMMUTATION = 2

ALL = 3

BEF_PREM = 0

AFT_PREM = 1

AFT_INT = 2

PREM_REFUND = 0

DECKUNGSKAPITAL = 1

MAX = 2

KONSTANT = 0

TEILDYNAMISCH = 1

VOLLDYNAMISCH = 2

EXPENSE_ACQ_PP = 0

EXPENSE_MAINT_PP = 1

EXPENSE_ANNUITY_PP = 2

EXPENSE_CLAIM_PP = 3

EXPENSE_INFL = 4

MORT_BE_FACTOR = 5

VAL_RESERVE_RATE = 6

SUR_ANN_RATE = 7

SUR_ANN_GROWTH = 8

SUR_ANN_THETA = 9

ROLL_FWD_TOL = 10

issue_age_min = 18

omega_age_max = 121

pd = ("Module", "pandas")
