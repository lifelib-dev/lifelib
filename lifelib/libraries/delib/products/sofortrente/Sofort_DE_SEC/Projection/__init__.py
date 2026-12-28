# modelx: pseudo-python
# This file is part of a modelx model.
# It can be imported as a Python module, but functions defined herein
# are model formulas and may not be executable as standard Python.

"""The by-policy projection of the :mod:`~.Sofort_DE_SEC` model; holds all formulas.

The Space is parameterized by ``idx``, the position of a model point in the table and in
every :mod:`~.Sofort_DE_SEC.Data` vector, as ``basiclife.BasicTerm_SC`` is:
``Projection[9]`` is an ItemSpace projecting the table's tenth row, model point 10, thirteen
years in force at the valuation date, and :func:`point_id` is its label::

    >>> Projection[9].result_cf()          # one row per month from the valuation date
    >>> Projection[9].result_pols()        # the survival and the amounts behind it
    >>> Projection[9].point_id()           # 10, the row's point_id

This is :mod:`~.Sofort_DE_S` taught to run in force at a valuation date, as lifelib's
``basiclife.BasicTerm_SE`` extends ``basiclife.BasicTerm_S``, and then made to compile, as
``basiclife.BasicTerm_SC`` is made from ``basiclife.BasicTerm_S``. A formula of
:mod:`~.Sofort_DE_S` is rewritten where it depends on where the projection starts, where it
must answer for a month outside the contract, or where C cannot run what it holds; every
other is :mod:`~.Sofort_DE_S`'s own. ``products/sofortrente/model-sec.md`` lists the
rewritten cells with the reason for each, and :mod:`~.Sofort_DE_S`'s docstrings argue the
product: the certain floor that is a ``max`` and not a sum, the generational surface, the
annuity that is solved and not evaluated where a refund is bought, the two mortality bases,
and the behaviour there is none of.

.. rubric:: Input data

Inputs are **external files**: plain CSVs living in the model folder's parent directory,
``products/sofortrente/``, read at run time rather than stored inside the model. The model
folder therefore holds nothing but formulas — no ``_data/``, no IOSpec, no embedded values —
so a diff of the model shows logic changes only, and an input can be edited or swapped
without rewriting the model. The consequence worth knowing: **the model is not portable on
its own.** Copying the ``Sofort_DE_SEC`` folder without its parent's CSVs produces a model
that reads and then fails on first evaluation.

No cell here but :func:`model_point`, a reporting cell, reads a DataFrame, and the label
accessors read through it. Every other reads :mod:`~.Sofort_DE_SEC.Data`'s vectors and
arrays, one element at a time: a model point's attribute at its position,
``data.single_prem()[idx]``, a table at the integers that key it. ``Data``'s docstring lists
the files, the vectors and what is checked.

.. rubric:: Naming

Cells names follow lifelib's ``basiclife.BasicTerm_S`` and :mod:`~.Sofort_DE_S`. What
running in force adds is named as ``basiclife.BasicTerm_SE`` names it: ``policy_count``,
``pols_new_biz``, ``pols_if_at`` with its ``BEF_NB`` timing, and ``is_active``;
:func:`duration_mth_init`, :func:`t_entry` and :func:`end_mth` are this library's. A
quantity carried into the valuation date ends ``_init``. A cell of a **policy month** takes
``k``, the months since *Vertragsbeginn*, as :mod:`~.Sofort_DE_S`'s ``tariff_lives(k,
life)`` does, and ends ``_pm`` where a cell of ``t`` has its name. A cell of a policy
**year** ends ``_y`` and takes the year 0-based: the completed policy years ``y``, the
contractual policy year ``y + 1``.

.. rubric:: Two clocks

``t`` counts months from the **valuation date**, 0-based: ``t = 0`` is the valuation month
for every model point, however old the contract, period ``t`` runs from time ``t`` to time
``t + 1``, and the frame is ``t = 0 .. proj_len() - 1``. Row ``t`` is the same month for
every point, so the frames of a block line up and sum row by row.

``duration_mth(t)`` is the **policy month** whose events month ``t`` holds, counted from 0
at *Vertragsbeginn*: ``duration_mth_init() + t``. :func:`duration_mth_init` is read from the
model point and is the number of policy months **begun before the valuation date**. What
falls at the start of one of them is behind the contract, and month 0 holds the events of
the next. So it is 1 for a contract concluded two weeks before the date, whose
*Einmalbeitrag* and acquisition cost are behind it; 120 for one whose tenth anniversary is
the date, that anniversary's instalment being month 0's; 121 for one whose tenth anniversary
was two weeks ago, whose next annual instalment falls at ``t = 11``; 0 for one issued on the
date, and ``-k`` for one issued ``k`` months after it.

``duration_mth(t)`` is :mod:`~.Sofort_DE_S`'s ``t``, and everything contractual reads it:
the *Aufschubzeit*, the instalment calendar and the instalments already paid, the
*Rentengarantiezeit*, the refund they run off, and through :func:`duration` the
anniversaries the *Überschussrente* steps at and the attained ages. The calendar the
mortality surface is read on is the policy's too: a life attains age ``x`` in the year
``birth_year(life) + x``, whatever the valuation date.

One input reads the valuation clock instead: expense inflation, :func:`infl_factor`,
``(1 + expense_infl) ** (t // 12)``. It inflates the maintenance and the payment run, whose
two References are therefore in valuation-date euros for every point alike;
:mod:`~.Sofort_DE_S` inflates them from *Vertragsbeginn*. The acquisition cost is not
inflated, of a contract issued later as of any other. On a point issued at ``t = 0`` the two
clocks are the same, and there every cell the two models share agrees in every month of the
frame.

.. rubric:: Counts

The count on the books is the number of contracts the point stands for,
:func:`policy_count`, in every month of the frame. In force, with its lives given as 1 or 0,
those are the contracts that still owe something at the valuation date; with shares, the
contracts as concluded, whose deaths by then are in the shares. Death decrements each
life's survival, :func:`lives_if`, and never the count: a contract inside its
*Rentengarantiezeit* pays with nobody alive, and the two lives of a *Hinterbliebenenrente*
are independent, so their two probabilities are the whole survival state, and every cash
flow is the count times an amount per contract weighted by them, as :mod:`~.Sofort_DE_S`
weights its flows by the constant ``pols_if_init``. ``pols_if_at(t, BEF_NB)`` is what month
``t - 1`` carried in, and ``pols_if_at(t, BEF_DECR)``, which weights row ``t``, adds the
contracts issued in the month, :func:`pols_new_biz`. A point in force at the valuation date
opens with :func:`pols_if_init`, its ``policy_count``; one issued at or after it opens with
none, and takes its ``policy_count`` as new business in its issue month, which alone brings
the *Einmalbeitrag* and the acquisition expense. Outside the contract (:func:`is_active`)
every count is zero, and so is every cash flow.

:func:`pols_if` keeps :mod:`~.Sofort_DE_S`'s meaning, the contracts on which a payment
obligation remains, on that count. It is what the maintenance expense is carried on, and not
the count before decrements: it falls below ``pols_if_at(t, BEF_DECR)`` as the lives die.
The registry marks the model ``closing_pols_if`` for that reason.

.. rubric:: What a contract in force brings with it

Four quantities a contract in force carries into the valuation date are read from its model
point, because today's References would give them wrong. The two annuities are the
annuitant's instalment in full, whoever is alive: a survivor is paid :func:`surv_pct` of it.

:func:`annuity_pp_init` is the *garantierte Rente*, :mod:`~.Sofort_DE_S`'s own column:
struck at *Vertragsbeginn* on the tariff of that day and unchanged for life, so a new
*Rechnungszins*, a new charge or a new first-order table strikes the annuity of new business
and moves no contract in force. ``Data`` refuses a contract in force without one, where
:mod:`~.Sofort_DE_S` would strike it on today's basis.

:func:`annuity_surp_pp_init` is the *Überschussrente* as it stands in the last policy month
begun before the valuation date. What has been granted is not taken back, it holds for the
rest of the policy year whatever today's scale says, and what is declared next is today's:
:func:`annuity_surp_pp` carries the amount and steps it at each policy anniversary from
month 0 on by today's ``surplus_growth``. Month 0 is an anniversary's where ``duration_mth``
is a multiple of 12, on the valuation date or less than a month after it, and the column is
then the annuity before that step. The opening share, ``surplus_init_pct``, is granted once,
at *Rentenbeginn*, so today's reaches a contract whose *Rentenbezug* has not begun and no
other: one paid in arrears and still waiting for its first instalment has its grant already.

:func:`lives_if_init` is each life's survival. A record says 1 or 0; a point restated from
:mod:`~.Sofort_DE_S` carries a share of the contracts concluded. Two shares are multiplied
as independent, so a group of running contracts on two lives is one row for each state of
their lives. Both may be 0 while the *Rentengarantiezeit* runs, and after it such a contract
projects zeros, as :mod:`~.Sofort_DE_S`'s own tail does.

The instalments already paid need no column. The guaranteed annuity has never changed and
the instalment calendar is the contract's, so :func:`cum_annuity_guar_pp` opens on the
annuity times the instalments fallen due, and :func:`refund_pp` and the
*Rentengarantiezeit* follow from the policy clock. Where § 163 VVG did change the annuity of
a contract with a refund, ``single_prem`` is entered as what the contract still owes of it
plus the annuity as it now stands times the instalments already fallen due.

The rest of the basis is today's on every contract, from month 0 on: the second-order
mortality with its improvement, and the cost of keeping a contract and of paying an
instalment, with its inflation.

:func:`annuity_factor`, :func:`annuity_pp_derived` and :func:`refund_pv` are the tariff's
cells. On a contract in force they say what its *Einmalbeitrag* would buy at its own
*Rechnungszins* on today's first-order table, where the point gives both, and enter nothing.

.. rubric:: Codes

What :mod:`~.Sofort_DE_S` spells as text, a timing, a kind, a sex or a basis, is an int
here, a Reference named as the text it replaces, so that every cell takes and returns C
numbers. A call site reads as it did, less the quotes: ``claims(t, REFUND)``. The four kinds
have four codes, so that :func:`claims` refuses a kind of :func:`annuity_payments`, and the
other way.

==========  =====  =================================================================
Reference   Value  Meaning
==========  =====  =================================================================
BEF_NB      0      :func:`pols_if_at`: the count carried in from month t - 1
BEF_DECR    1      :func:`pols_if_at`: that count plus month t's new business
ANNUITANT   0      :func:`annuity_payments`: the instalment paid to the annuitant
SURVIVOR    1      :func:`annuity_payments`: the *Hinterbliebenenrente*
GUARANTEE   2      :func:`claims`: the instalment paid to the beneficiaries
REFUND      3      :func:`claims`: the *Kapitalrückgewähr*
ALL         4      either: its two kinds together, ``Sofort_DE_S``'s ``kind=None``
M, F        0, 1   :func:`mort_rate_at_age`: the sex of the table row
U           2      :func:`mort_rate_at_age`: the unisex blend of the two
FIRST       0      :func:`mort_rate_gen`: the tariff's first-order basis
SECOND      1      :func:`mort_rate_gen`: the projection's second-order basis
==========  =====  =================================================================

``life`` is a number in :mod:`~.Sofort_DE_S` already: 1 the annuitant, 2 the second life.

.. rubric:: Reporting cells

:func:`model_point`, the label accessors, which return the model point's text as the table
spells it, and the reports :func:`result_cf` and :func:`result_pols` return Python values,
for a reader and for the comparison with :mod:`~.Sofort_DE_S`. No cell but these calls them,
so they stay Python when the model compiles, and every other cell returns a C ``bint``,
``long long`` or ``double``.

.. rubric:: Symbols

===============  =================================  ===================================
Notes symbol     Cells                              Meaning
===============  =================================  ===================================
(none)           point_id()                         The model point's label
(none)           policy_count()                     Contracts the point stands for
(none)           duration_mth_init()                Policy months begun before the
                                                    valuation date
t                duration_mth(t)                    The notes' month index
n                end_mth()                          Policy month the contract ends at
(frame)          proj_len()                         Months from the valuation date to it
(none)           t_entry()                          First month on the books
(none)           is_active(t)                       Whether t is inside the contract
(none)           basis_ok()                         Whether the References can be run on
(none)           horizon_mths(life)                 12 (omega_age - entry age)
(none)           duration(t)                        Completed policy years
(none)           policy_year(t)                     Contractual policy year
x_a(t), x_s(t)   age(t, life)                       Attained age of each life
(none)           entry_age(life), birth_year(life)  Age at Vertragsbeginn, cohort
(none)           sex_code(life)                     The table sex of each life
(none)           calendar_year(t)                   Calendar year of month t
SP, SP_net       single_prem(), net_single_prem()   Einmalbeitrag, gross and net of alpha
i, (cap)         tariff_int_rate(),                 Tariff Rechnungszins, and the cap of
                 max_tariff_int_rate()              its vintage
m, p             payment_freq(), pay_period_mths()  Instalments a year, months between
D                defer_mths()                       Aufschubzeit in months
(none)           first_pay_mth()                    Policy month of the first instalment
G                guar_years()                       Rentengarantiezeit in years
(none)           guar_end_mth()                     First policy month after it
gamma(t)         certain_floor(t),                  1 inside the guarantee, else 0
                 certain_floor_pm(k)
(none)           is_payment_mth(t),                 Whether an instalment falls due
                 is_payment_pm(k)
n(t)             instalments_paid_pm(k)             Instalments fallen due by then
(none)           has_refund()                       Whether the refund was bought
delta            surv_pct()                         Hinterbliebenenrente percentage
(table)          mort_rate_at_age(x, s, b)          Table rate; s = M, F or U
lambda(x)        improve_rate_at_age(x, b)          Improvement rate at age x
q(x, s, g, b)    mort_rate_gen(x, s, life, b)       The generational surface, at the
                                                    life's own cohort
q2(t)            mort_rate(t, life),                Second-order rate, annual and
                 mort_rate_mth(t, life)             monthly
q1(t)            mort_rate_tariff(t, life),         First-order unisex rate, annual and
                 mort_rate_tariff_mth(t, life)      monthly
(none)           mort_rate_tariff_y(y, life),       The same, of a policy year
                 mort_rate_tariff_mth_y(y, life)
l_a(t), l_s(t)   lives_if(t, life),                 Second-order survival to the start of
                 lives_if_init(life)                t, and at the valuation date
d_a(t), d_s(t)   lives_death(t, life)               Deaths during month t
l~(k)            tariff_lives(k, life)              First-order survival, pricing only
v^(k/12) d~_a    tariff_death_pv(k)                 First-order deaths, discounted
a-double-dot     annuity_factor()                   Value at inception of one unit of
                                                    instalment
(refund leg)     refund_pv()                        PV of the Kapitalrueckgewaehr
R                annuity_guar_pp(t),                The garantierte Rente, as struck by
                 annuity_pp_derived(),              equivalence and as given
                 annuity_pp_init()
u0, psi          surplus_init_pct(),                Today's surplus scale: opening share
                 surplus_growth()                   and yearly growth
U(t)             annuity_surp_pp(t),                The Ueberschussrente, and as it
                 annuity_surp_pp_init()             stands at the valuation date
A(t)             annuity_pp(t)                      Total instalment, R + U(t)
C(t)             cum_annuity_guar_pp(t)             Guaranteed instalments paid to t
K(t)             refund_pp(t)                       max(SP - C(t), 0)
F(t)             payment_factor(t)                  Expected instalments payable at t
(none)           pols_if(t)                         Contracts an obligation remains on
(none)           pols_if_at(t, timing)              Contracts on the books
(none)           pols_if_init()                     In force at the valuation date
(none)           pols_new_biz(t)                    Contracts issued in month t
(none)           premiums(t)                        Einmalbeitrag, in the issue month
(none)           annuity_payments(t, kind)          Instalments to a living payee
(none)           claims(t, kind)                    Death outgo
(none)           infl_factor(t)                     Expense inflation, on the valuation
                                                    clock
c_e, c_p, pi     expenses(t)                        Maintenance, per-instalment,
                                                    acquisition
liability_cf(t)  liability_cf(t)                    The stream, outgo positive
net_cf(t)        net_cf(t)                          The same stream, income positive
===============  =================================  ===================================

.. rubric:: Sign convention

:func:`net_cf` is **income positive** — the *Einmalbeitrag* in; instalments, death benefits
and expenses out — the library-wide sign, and :func:`liability_cf` publishes the same stream
outgo-positive, the orientation a valuation layer consumes. A contract in force has no
*Einmalbeitrag* in its frame, so its ``net_cf`` is never above 0.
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


def single_prem():
    """SP: the *Einmalbeitrag*, in euros — the contract's whole consideration.

    Paid once, at the start of the contract's first month.  On a contract in force it was
    paid before the valuation date, and is still what the *Kapitalrückgewähr* is measured
    from; one without a refund may leave it blank, and it is 0.
    """
    return float(data.single_prem()[idx])                            # noqa: F821


def entry_age(life):
    """Age last birthday at *Vertragsbeginn*: the annuitant's, or the second life's.

    ``life = 1`` is the annuitant and ``life = 2`` the *mitversicherte Person* of a
    *Hinterbliebenenrente*, whose columns are not read where :func:`surv_pct` is 0.  The age
    at *Vertragsbeginn*, not at the valuation date: ``age(0, life)`` is the attained age
    then.
    """
    if life == 1:
        return int(data.entry_age()[idx])                            # noqa: F821
    if life == 2:
        return int(data.surv_age()[idx])                             # noqa: F821
    raise ValueError("invalid life")


def birth_year(life):
    """The *Geburtsjahr* of each life, its cohort: the key into the generational surface.

    Its own model point attribute, **never derived from the projection year** nor from the
    valuation date: two contracts at the same attained age read different mortality where
    their lives were born in different years.
    """
    if life == 1:
        return int(data.birth_year()[idx])                           # noqa: F821
    if life == 2:
        return int(data.surv_birth_year()[idx])                      # noqa: F821
    raise ValueError("invalid life")


def sex(life):
    """The sex of each life, as the table spells it: **decrement only**, never pricing.

    A reporting cell: the projection reads :func:`sex_code`.
    """
    if life == 1:
        return model_point()["sex"]
    if life == 2:
        return model_point()["surv_sex"]
    raise ValueError("invalid life")


def sex_code(life):
    """The sex of each life as its table row, ``M`` or ``F``.  **It must not enter the
    tariff**, which is struck on the unisex blend (:func:`mort_rate_tariff_y`)."""
    if life == 1:
        return int(data.sex_code()[idx])                             # noqa: F821
    if life == 2:
        return int(data.surv_sex_code()[idx])                        # noqa: F821
    raise ValueError("invalid life")


def entry_year():
    """The calendar year of *Vertragsbeginn*, which selects the contract's own
    *Höchstrechnungszins*: the policy's calendar, not the valuation's.  It reaches no cash
    flow, and is 0 where the annuity is given and the year left blank."""
    return int(data.entry_year()[idx])                               # noqa: F821


def defer_mths():
    """D: the *Aufschubzeit* in months, 0 for a pure *Sofortrente*, from
    *Vertragsbeginn*."""
    return 12 * int(data.defer_years()[idx])                         # noqa: F821


def guar_years():
    """G: the *Rentengarantiezeit* in years from *Rentenbeginn*, 0 for none."""
    return int(data.guar_years()[idx])                               # noqa: F821


def refund_form():
    """The *Kapital-* / *Beitragsrückgewähr* election, ``none`` or ``full``, as the table
    spells it.

    A reporting cell: the projection reads :func:`has_refund`.
    """
    return model_point()["refund_form"]


def has_refund():
    """Whether the *Kapitalrückgewähr* was bought: the *Einmalbeitrag* less the
    **guaranteed** instalments already paid, floored at zero, on the annuitant's death
    **[std]**."""
    return bool(data.has_refund()[idx] == 1)                         # noqa: F821


def surv_pct():
    """delta: the *Hinterbliebenenrente* as a fraction of the annuitant's instalment.

    0 where none was bought, and the second life's columns are then never read.
    """
    return float(data.surv_pct()[idx])                               # noqa: F821


def payment_freq():
    """m: instalments per year, one of 12, 4, 2 or 1."""
    return int(data.payment_freq()[idx])                             # noqa: F821


def payment_timing():
    """*vorschüssig*, ``advance``, or *nachschüssig*, ``arrears``, as the table spells it.

    A reporting cell: :func:`first_pay_mth` reads ``Data.is_arrears``.
    """
    return model_point()["payment_timing"]


def tariff_int_rate():
    """i: the *Rechnungszins* of the contract's own tariff.

    It reaches the projection **only** through :func:`annuity_factor` and :func:`refund_pv`,
    and so only where the annuity is struck here: on a contract in force it moves no cash
    flow, and is 0 where left blank.  The published flows are undiscounted.
    """
    return float(data.tariff_int_rate()[idx])                        # noqa: F821


def surplus_form():
    """The *Überschussverwendung*: ``none``, ``konstant``, ``teildynamisch`` or
    ``volldynamisch``, as the table spells it.

    A reporting cell: the projection reads :func:`surplus_init_pct` and
    :func:`surplus_growth`, the scale's row for it.
    """
    return model_point()["surplus_form"]


def policy_count():
    """The number of contracts the model point stands for, its ``policy_count`` column.

    A point in force at the valuation date counts the contracts that still owe something,
    where :func:`lives_if_init` says 1 or 0 of each life, and the contracts as concluded,
    those ended since among them, where it is a share; any other point counts the contracts
    it issues.  Either way the count enters the projection once: as :func:`pols_if_init` for
    the first, as :func:`pols_new_biz` in the issue month for the second.
    """
    return float(data.policy_count()[idx])                           # noqa: F821


def pols_if_init():
    """Contracts in force at the valuation date, before any month-0 event.

    ``policy_count()`` for a point already in force at ``t = 0``, and 0 for one issued at or
    after it, whose contracts enter through :func:`pols_new_biz`, as in
    ``basiclife.BasicTerm_SE``.
    """
    return policy_count() if duration_mth_init() > 0 else 0.0


def annuity_pp_init():
    """The *garantierte Rente* per instalment the model point is given.

    What a contract in force was written at, on a tariff this model does not reproduce, and
    never 0 there: the annuitant's instalment in full, also where a survivor is paid
    :func:`surv_pct` of it.  On any other, 0 has :func:`annuity_pp_derived` strike it, and a
    value above 0 is a quoted annuity, taken as given, as in ``Sofort_DE_S``.
    """
    return float(data.annuity_pp_init()[idx])                        # noqa: F821


def annuity_surp_pp_init():
    """The *Überschussrente* per instalment in the last policy month begun before the
    valuation date.

    What was granted at *Rentenbeginn* and the declarations since have come to, whether an
    instalment has been paid of it or not: the annuitant's in full, as
    :func:`annuity_pp_init` is, and before the step of an anniversary in month 0.  0 where
    the *Rentenbezug* had not begun by then, which ``Data`` checks, and on a contract not in
    force.
    """
    return float(data.annuity_surp_pp_init()[idx])                   # noqa: F821


def lives_if_init(life):
    """l at the valuation date: the probability that ``life`` is alive then.

    The ``lives_if_init_1`` or ``lives_if_init_2`` column, before any month-0 death.  1 or 0
    where an insurer's record says which, so a contract may carry one life already dead, or
    both; a share of the contracts concluded on a point that stands for a cohort, as one
    restated from ``Sofort_DE_S`` does.  0 on a contract not in force, whose lives
    :func:`lives_if` opens at 1 in the issue month.
    """
    if life == 1:
        return float(data.lives_if_init_1()[idx])                    # noqa: F821
    if life == 2:
        return float(data.lives_if_init_2()[idx])                    # noqa: F821
    raise ValueError("invalid life")


# ==========================================================================
# The two clocks


def basis_ok():
    """True once every float Reference holds a number the formulas can run on.

    One that does not is refused by name, on every point alike, before anything is
    projected: :func:`proj_len` reads this first, and every report and check reads
    :func:`proj_len` first.  A NaN would otherwise pass through every flow, and a blend past
    1 or a loading past it would strike an annuity on a negative weight.
    """
    if not (expense_load_alpha >= 0.0 and expense_load_alpha <= 1.0):  # noqa: F821
        raise ValueError(f"expense_load_alpha must be a number from 0 to 1, not "
                         f"{float(expense_load_alpha)}")             # noqa: F821
    if not (expense_load_beta >= 0.0                                 # noqa: F821
            and expense_load_beta - expense_load_beta == 0.0):       # noqa: F821
        raise ValueError(f"expense_load_beta must be a number, 0 or more, not "
                         f"{float(expense_load_beta)}")              # noqa: F821
    if not (expense_acq_rate >= 0.0 and expense_acq_rate <= 1.0):    # noqa: F821
        raise ValueError(f"expense_acq_rate must be a number from 0 to 1, not "
                         f"{float(expense_acq_rate)}")               # noqa: F821
    if not (expense_acq_fixed >= 0.0                                 # noqa: F821
            and expense_acq_fixed - expense_acq_fixed == 0.0):       # noqa: F821
        raise ValueError(f"expense_acq_fixed must be a number, 0 or more, not "
                         f"{float(expense_acq_fixed)}")              # noqa: F821
    if not (expense_maint_pp >= 0.0                                  # noqa: F821
            and expense_maint_pp - expense_maint_pp == 0.0):         # noqa: F821
        raise ValueError(f"expense_maint_pp must be a number, 0 or more, not "
                         f"{float(expense_maint_pp)}")               # noqa: F821
    if not (expense_pay_pp >= 0.0                                    # noqa: F821
            and expense_pay_pp - expense_pay_pp == 0.0):             # noqa: F821
        raise ValueError(f"expense_pay_pp must be a number, 0 or more, not "
                         f"{float(expense_pay_pp)}")                 # noqa: F821
    if not (expense_infl >= -1.0 and expense_infl <= 1.0):           # noqa: F821
        raise ValueError(f"expense_infl must be a number from -1 to 1, not "
                         f"{float(expense_infl)}")                   # noqa: F821
    if not (mix_male >= 0.0 and mix_male <= 1.0):                    # noqa: F821
        raise ValueError(f"mix_male must be a number from 0 to 1, not "
                         f"{float(mix_male)}")                       # noqa: F821
    if not (mort_base_year >= 1900.0 and mort_base_year <= 2200.0):  # noqa: F821
        raise ValueError(f"mort_base_year must be a number from 1900 to 2200, not "
                         f"{float(mort_base_year)}")                 # noqa: F821
    if not (roll_fwd_tol >= 0.0 and roll_fwd_tol <= 1.0):            # noqa: F821
        raise ValueError(f"roll_fwd_tol must be a number from 0 to 1, not "
                         f"{float(roll_fwd_tol)}")                   # noqa: F821
    if not (solve_tol >= 0.0 and solve_tol - solve_tol == 0.0):      # noqa: F821
        raise ValueError(f"solve_tol must be a number, 0 or more, not "
                         f"{float(solve_tol)}")                      # noqa: F821
    return True


def horizon_mths(life):
    """``12 (omega_age - entry_age(life))``: the policy month at which that life's survival
    ends.

    With ``q = 1`` at attained age 120 in every series and ``omega_age = 121``, the survival
    path reaches zero inside this horizon and stays there.
    """
    return 12 * (omega_age - entry_age(life))                        # noqa: F821


def end_mth():
    """n: the policy month at which the contract's frame ends, exclusive.

    ``Sofort_DE_S``'s ``proj_len()``, counted from *Vertragsbeginn*; :func:`proj_len` counts
    from the valuation date instead.  The latest of three ends: the annuitant's horizon, the
    end of the *Rentengarantiezeit*, and, where a *Hinterbliebenenrente* was bought, the
    second life's horizon, which a younger survivor's tail runs to.
    """
    n = max(horizon_mths(1), guar_end_mth())
    if surv_pct() > 0.0:
        n = max(n, horizon_mths(2))
    return n


def proj_len():
    """The number of months from the valuation date to the end of the contract's frame.

    ``end_mth() - duration_mth_init()``: 672 for the anchor cell issued at ``t = 0``, 516
    for model point 10, 156 months into the same 672, and 676 for a copy of the anchor
    issued four months after the valuation date.  The frame is ``t = 0, 1, ..., proj_len()
    - 1``; ``proj_len()`` is its exclusive end and the row count of :func:`result_cf`.

    It refuses, raising ``ValueError``, a Reference the formulas cannot run on
    (:func:`basis_ok`) and, naming the point:

    * an *Eintrittsalter* of either life not below ``omega_age``, 121, at which nobody is
      alive; or an *Aufschubzeit* and a *Rentengarantiezeit* that together run past the
      longest horizon a life has, ``12 omega_age`` months from birth;
    * one whose frame ended at or before the valuation date, which an in-force extract
      should not carry.

    A contract that owes nothing any more, its guarantee over and its lives gone, is not
    refused: it projects zeros to the end of its frame, as ``Sofort_DE_S``'s tail does.

    ``omega_age`` and ``Data.future_horizon_mth`` are what the compiled model's caches are
    sized from (``spec_sec.py``).  Raising either needs the spec's sizes raised and the
    model rebuilt.
    """
    basis_ok()
    if entry_age(1) >= omega_age:                                    # noqa: F821
        raise ValueError(f"point_id {point_id()}: entry_age {entry_age(1)} is not below "
                         f"omega_age, {omega_age}")                  # noqa: F821
    if surv_pct() > 0.0 and entry_age(2) >= omega_age:               # noqa: F821
        raise ValueError(f"point_id {point_id()}: surv_age {entry_age(2)} is not below "
                         f"omega_age, {omega_age}")                  # noqa: F821
    if end_mth() > 12 * omega_age:                                   # noqa: F821
        raise ValueError(f"point_id {point_id()}: the Aufschubzeit and the guarantee run "
                         f"to policy month {end_mth()}, past the longest horizon, "
                         f"{12 * omega_age}")                        # noqa: F821
    n = end_mth() - duration_mth_init()
    if n <= 0:
        raise ValueError(f"point_id {point_id()}: duration_mth {duration_mth_init()} is at "
                         f"or past the end of the contract, policy month {end_mth()}")
    return n


def duration_mth_init():
    """The policy months begun before the valuation date, the ``duration_mth`` column.

    Month 0 holds the events of policy month ``duration_mth_init()``, the first to begin on
    the date or after it: 156 for a contract whose thirteenth anniversary is the date, 157
    where that anniversary was two weeks ago and its instalment is paid, 0 for one issued on
    the date, and -4 for one to be issued four months after it, which ``Data`` admits up to
    ``future_horizon_mth`` months ahead.
    """
    return int(data.duration_mth()[idx])                             # noqa: F821


def duration_mth(t):
    """The policy month whose events month t holds, from 0 at *Vertragsbeginn*: the
    **policy** clock.

    ``duration_mth_init() + t``, ``Sofort_DE_S``'s ``t``.  Negative before issue.
    Everything contractual reads this clock: the instalment calendar and the guarantee
    directly, and the anniversaries and the attained ages through :func:`duration`.
    """
    return duration_mth_init() + t


def t_entry():
    """The first month the contract is on the books: ``max(0, -duration_mth_init())``.

    0 for a point in force at the valuation date or issued at it, ``k`` for one issued ``k``
    months later: the base of :func:`lives_if`'s recursion and of
    :func:`cum_annuity_guar_pp`'s.
    """
    return max(0, -duration_mth_init())


def is_active(t):
    """Whether month t is inside the contract's frame: ``t >= t_entry()`` and
    ``duration_mth(t) < end_mth()``.

    False before issue, before the valuation date on a contract in force, whose past is not
    projected again, and from the month the frame has ended.  Outside it every count is
    zero, and so every cash flow, and no table is read at an age the contract does not have.
    """
    return t >= t_entry() and duration_mth(t) < end_mth()


def duration(t):
    """Completed policy **years** as month t's policy month begins, ``duration_mth(t) //
    12``.

    Negative before issue.  The *Überschussrente* and the attained ages step with it, on the
    policy anniversary; nothing happens on 31 December.
    """
    return duration_mth(t) // 12


def policy_year(t):
    """The contractual **1-based** policy year of month t, ``duration(t) + 1``."""
    return duration(t) + 1


def age(t, life):
    """The attained age of a life at month t: ``entry_age(life) + duration(t)``.

    Age last birthday at *Vertragsbeginn*, stepping at each policy anniversary.
    """
    return entry_age(life) + duration(t)


def calendar_year(t):
    """The calendar year of month t on the policy's own calendar, ``entry_year() +
    duration(t)``.

    Reporting, and the cross-check on the cohort exponent: it equals ``birth_year(life) +
    age(t, life)`` where ``entry_year = birth_year + entry_age``, as on every shipped point.
    """
    return entry_year() + duration(t)


# ==========================================================================
# Mortality: the shipped tables, and the generational surface built from them


def mort_rate_at_age(x, table_sex, basis):
    """The table's annual death rate at attained age ``x``.

    ``table_sex`` is ``M``, ``F`` or ``U``; ``basis`` is ``FIRST`` or ``SECOND``.  ``U`` is
    **computed** as ``mix_male q_M + (1 - mix_male) q_F`` and is never a row of the table.
    The one cell that reads *mort_table.csv*.

    Ages outside the table are clamped to its ends, as in ``Sofort_DE_S``.  The upper clamp
    is the one that matters: on a joint-life point the frame runs to the *second* life's
    horizon, so the annuitant's attained age passes the closing row while their survival is
    already zero.  The lower gives a life under 50, a young second life, the rate of age 50
    until it reaches it: a block of them wants a table that begins earlier.
    """
    if basis != FIRST and basis != SECOND:                           # noqa: F821
        raise ValueError("invalid basis")
    if table_sex == U:                                               # noqa: F821
        return (mix_male * mort_rate_at_age(x, M, basis)             # noqa: F821
                + (1.0 - mix_male) * mort_rate_at_age(x, F, basis))  # noqa: F821
    if table_sex != M and table_sex != F:                            # noqa: F821
        raise ValueError("invalid table_sex")
    row = 2 * basis + table_sex
    xx = min(max(x, data.mort_age_first()), data.mort_age_last())    # noqa: F821
    return float(data.mort_rate_array()[row, xx])                    # noqa: F821


def improve_rate_at_age(x, basis):
    """lambda(x): the annual mortality improvement rate at attained age ``x``.

    The *Trendfunktion* of the generational surface, a **[std]** proxy that improves 25 %
    faster on the first-order basis.  The one cell that reads *improvement_table.csv*; ages
    outside it are clamped to its ends.
    """
    if basis != FIRST and basis != SECOND:                           # noqa: F821
        raise ValueError("invalid basis")
    xx = min(max(x, data.improve_age_first()), data.improve_age_last())  # noqa: F821
    return float(data.improve_rate_array()[basis, xx])               # noqa: F821


def mort_rate_gen(x, table_sex, life, basis):
    """The generational surface, at the cohort of ``life``.

    ``q_table(x) (1 - lambda(x))^(birth_year(life) + x - mort_base_year)``, capped at 1.
    ``birth_year(life) + x`` is the calendar year in which the life attains age ``x``, so
    the shipped tables are the period tables of 2025, whenever the valuation date falls.
    The exponent may be **negative** and is not floored; the cap is what keeps ``q`` a
    probability in the last two or three years of the table.

    ``Sofort_DE_S`` takes the cohort itself as its third argument.  A point has two cohorts
    at most, its lives', so this takes the life, whose range sizes a cache.
    """
    return min(mort_rate_at_age(x, table_sex, basis)
               * (1.0 - improve_rate_at_age(x, basis))
               ** (birth_year(life) + x - mort_base_year),           # noqa: F821
               1.0)


def mort_rate(t, life):
    """q2(t): the **annual** second-order death rate of a life in month t.

    Read from the generational surface at that life's own attained age, birth cohort and
    sex: the best-estimate basis, which drives the projected decrement.  Zero outside the
    contract, and for the second life where no *Hinterbliebenenrente* was bought.
    """
    if not is_active(t):
        return 0.0
    if life == 2 and surv_pct() == 0.0:
        return 0.0
    return mort_rate_gen(age(t, life), sex_code(life), life, SECOND)  # noqa: F821


def mort_rate_mth(t, life):
    """The monthly equivalent of :func:`mort_rate`: ``1 - (1 - q)^(1/12)`` **[std]**."""
    return 1.0 - (1.0 - mort_rate(t, life)) ** (1.0 / 12.0)


def lives_if(t, life):
    """l(t): the second-order probability a life is alive at the **start** of month t.

    At :func:`t_entry`, the first month on the books, it is :func:`lives_if_init` for a
    contract in force at the valuation date and 1 for one issued at or after it; from there
    it rolls forward monthly by ``l(t) = l(t - 1) (1 - mort_rate_mth(t - 1))``, one cell a
    month, to :func:`proj_len`, the end of the last month.  Zero before the contract is on
    the books, and throughout for the second life where no *Hinterbliebenenrente* was
    bought.
    """
    if life != 1 and life != 2:
        raise ValueError("invalid life")
    if life == 2 and surv_pct() == 0.0:
        return 0.0
    if t < t_entry():
        return 0.0
    if t == t_entry():
        return lives_if_init(life) if duration_mth_init() > 0 else 1.0
    return lives_if(t - 1, life) * (1.0 - mort_rate_mth(t - 1, life))


def lives_death(t, life):
    """d(t): deaths **during** month t, ``lives_if(t) - lives_if(t + 1)``; zero outside the
    contract.

    A life dying in month t has already received the instalment due at the start of that
    month, so the *Kapitalrückgewähr* settled against this decrement is net of it.
    """
    if not is_active(t):
        return 0.0
    return lives_if(t, life) - lives_if(t + 1, life)


# ==========================================================================
# The instalment calendar, on the policy clock


def pay_period_mths():
    """p: months between instalments, ``12 // payment_freq()``."""
    return 12 // payment_freq()


def first_pay_mth():
    """The **policy month** the first instalment falls due.

    ``defer_mths()`` under *vorschüssig*, ``defer_mths() + pay_period_mths()`` under
    *nachschüssig*.  An instalment is paid at the start of its month under both, and
    requires the payee to be alive then.
    """
    if data.is_arrears()[idx] == 1:                                  # noqa: F821
        return defer_mths() + pay_period_mths()
    return defer_mths()


def guar_end_mth():
    """The first **policy month** after the *Rentengarantiezeit*, ``first_pay_mth() + 12
    G``.

    A G-year guarantee covers ``12 G / p`` instalments at every frequency and under both
    timings, those paid before the valuation date among them.
    """
    return first_pay_mth() + 12 * guar_years()


def is_payment_pm(k):
    """Whether an instalment falls due at the start of policy month ``k``.

    The contract's calendar: :func:`first_pay_mth` and every :func:`pay_period_mths` months
    after it.
    """
    if k < first_pay_mth():
        return False
    return (k - first_pay_mth()) % pay_period_mths() == 0


def is_payment_mth(t):
    """Whether an instalment falls due at the start of month t: :func:`is_payment_pm` of its
    policy month; never outside the contract."""
    return is_active(t) and is_payment_pm(duration_mth(t))


def instalments_paid_pm(k):
    """n(k): the instalments fallen due by policy month ``k``, its own among them.

    A closed form of the calendar, so a contract in force needs no record of them.
    """
    if k < first_pay_mth():
        return 0
    return (k - first_pay_mth()) // pay_period_mths() + 1


def certain_floor_pm(k):
    """gamma: 1 in a policy month inside the *Rentengarantiezeit*, 0 in any other."""
    if first_pay_mth() <= k < guar_end_mth():
        return 1.0
    return 0.0


def certain_floor(t):
    """gamma(t): 1 while the *Rentengarantiezeit* runs, 0 otherwise.

    Inside it the instalment is payable **whether the annuitant is alive or not**, which is
    why it enters :func:`payment_factor` through a ``max`` and not a sum.
    """
    return certain_floor_pm(duration_mth(t)) if is_active(t) else 0.0


# ==========================================================================
# The tariff: what an Einmalbeitrag buys on today's References


def mort_rate_tariff_y(y, life):
    """q1: the **first-order** death rate on the **unisex** blend, after ``y`` completed
    policy years; it strikes an annuity and enters nothing else.

    Lighter than :func:`mort_rate`, because prudence for an annuity means assuming
    annuitants live longer, and read at ``U`` rather than at the life's own sex, because a
    German tariff written since 21 December 2012 may not differentiate.
    """
    if life == 2 and surv_pct() == 0.0:
        return 0.0
    return mort_rate_gen(entry_age(life) + y, U, life, FIRST)        # noqa: F821


def mort_rate_tariff_mth_y(y, life):
    """The monthly equivalent of :func:`mort_rate_tariff_y`: ``1 - (1 - q)^(1/12)``
    **[std]**."""
    return 1.0 - (1.0 - mort_rate_tariff_y(y, life)) ** (1.0 / 12.0)


def mort_rate_tariff(t, life):
    """q1(t): the first-order rate of month t's policy year, :func:`mort_rate_tariff_y`;
    zero outside the contract."""
    return mort_rate_tariff_y(duration(t), life) if is_active(t) else 0.0


def mort_rate_tariff_mth(t, life):
    """The monthly equivalent of :func:`mort_rate_tariff`, :func:`mort_rate_tariff_mth_y`;
    zero outside the contract."""
    return mort_rate_tariff_mth_y(duration(t), life) if is_active(t) else 0.0


def tariff_lives(k, life):
    """l~(k): first-order survival to the start of policy month ``k``, used only in the
    pricing sums.

    Rolled forward from 1 at *Vertragsbeginn* whatever the valuation date, because an
    annuity is struck at *Vertragsbeginn*.  A contract in force does not use it.
    """
    if life != 1 and life != 2:
        raise ValueError("invalid life")
    if life == 2 and surv_pct() == 0.0:
        return 0.0
    if k <= 0:
        return 1.0
    return tariff_lives(k - 1, life) * (1.0 - mort_rate_tariff_mth_y((k - 1) // 12, life))


def tariff_death_pv(k):
    """The value at *Vertragsbeginn* of 1 paid on the annuitant's death in policy month
    ``k``, on the tariff basis: ``v^(k/12) (l~(k) - l~(k + 1))``.

    What the *Kapitalrückgewähr* is priced with; zero in a month nobody dies in.
    """
    d = tariff_lives(k, 1) - tariff_lives(k + 1, 1)
    if d <= 0.0:
        return 0.0
    v = 1.0 / (1.0 + tariff_int_rate())
    return v ** (k / 12.0) * d


def net_single_prem():
    """SP_net: the *Nettoeinmalbeitrag*, ``single_prem() (1 - expense_load_alpha)``."""
    return single_prem() * (1.0 - expense_load_alpha)                # noqa: F821


def annuity_factor():
    """ä: the value at *Vertragsbeginn* of one unit of instalment, on the tariff basis.

    ``sum over payment months k of v^(k/12) F~(k)``, where ``F~`` is :func:`payment_factor`
    on the **first-order** survival :func:`tariff_lives`, and ``v = 1 / (1 + i)``.  It is
    dimensionless and it is **not** the market's ``a12``, which is ``annuity_factor() /
    payment_freq()``.  Over the whole contract, from *Vertragsbeginn*, on every point.
    """
    v = 1.0 / (1.0 + tariff_int_rate())
    d = surv_pct()
    total = 0.0
    for k in range(end_mth()):
        la = tariff_lives(k, 1)
        ls = tariff_lives(k, 2)
        if is_payment_pm(k):
            g = certain_floor_pm(k)
            f = max(la, g) + d * (1.0 - la) * ls * (1.0 - g)
            total += v ** (k / 12.0) * f
    return total


def annuity_pp_derived():
    """R: the *garantierte Rente* per instalment today's tariff strikes by equivalence.

    Without a refund it is explicit, ``net_single_prem() / (annuity_factor() x (1 +
    expense_load_beta))``.  With one it is **implicit**, because a smaller annuity runs the
    refund off more slowly::

        g(R) = R ä (1 + beta) + sum_k v^(k/12) d~_a(k) max(SP - n(k) R, 0) = SP_net

    increases in ``R`` on ``(0, R_max]``, and bisection on that interval, to ``solve_tol``
    in at most ``solve_max_iter`` steps, converges where ``g(0) < SP_net``, that is on a
    *Rechnungszins* high enough to earn the refund's cost.

    Refused, naming the point: a tariff on which no instalment is ever paid, such as an
    *Aufschubzeit* past every survivor, where ``Sofort_DE_S`` divides by zero; and one on
    which the loadings and the refund of the whole *Einmalbeitrag* leave nothing to pay an
    annuity from, ``g(0) >= SP_net``, where ``Sofort_DE_S`` strikes one of 0.
    """
    a = annuity_factor()
    if not a > 0.0:
        raise ValueError(f"point_id {point_id()}: no instalment is ever paid on the tariff "
                         f"basis, so no annuity can be struck")
    load = 1.0 + expense_load_beta                                   # noqa: F821
    sp = single_prem()
    target = net_single_prem()
    refund = 0.0
    if has_refund():
        for k in range(end_mth()):
            refund += tariff_death_pv(k) * sp
    if not refund < target:
        raise ValueError(f"point_id {point_id()}: the loadings and the refund leave "
                         f"nothing of the Einmalbeitrag on the tariff basis, so no annuity "
                         f"can be struck")
    r_max = target / (a * load)
    if not has_refund():
        return r_max
    lo = 0.0
    hi = r_max
    for step in range(solve_max_iter):                               # noqa: F821
        mid = 0.5 * (lo + hi)
        g = mid * a * load
        for k in range(end_mth()):
            g += tariff_death_pv(k) * max(sp - instalments_paid_pm(k) * mid, 0.0)
        if g > target:
            hi = mid
        else:
            lo = mid
        if hi - lo <= solve_tol:                                     # noqa: F821
            break
    return 0.5 * (lo + hi)


def refund_pv():
    """The value at *Vertragsbeginn* of the *Kapitalrückgewähr* leg, on the tariff basis.

    ``sum_k v^(k/12) d~_a(k) max(SP - n(k) R, 0)`` at the struck ``R``; zero where no refund
    was bought.  Published so that the pricing identity, :func:`check_equivalence`, can be
    seen rather than only asserted.
    """
    if not has_refund():
        return 0.0
    r = annuity_pp_derived()
    sp = single_prem()
    total = 0.0
    for k in range(end_mth()):
        total += tariff_death_pv(k) * max(sp - instalments_paid_pm(k) * r, 0.0)
    return total


def max_tariff_int_rate():
    """The *Höchstrechnungszins* in force at :func:`entry_year`.

    The cap of the contract's own vintage, which stays with it for life, so a contract in
    force is checked against its year and not against the valuation date's.  Infinity where
    the annuity is given and the file has no band for the year.
    """
    return float(data.max_tariff_int_rate()[idx])                    # noqa: F821


# ==========================================================================
# The annuity per contract, and what the refund still owes


def surplus_init_pct():
    """u0: the *Überschussrente* at *Rentenbeginn*, as a fraction of the *garantierte
    Rente*, on today's scale **[std]**."""
    return float(data.surplus_init_pct()[idx])                       # noqa: F821


def surplus_growth():
    """psi: the yearly increase of the *Überschussrente* at the policy anniversary, on
    today's scale **[std]**."""
    return float(data.surplus_growth()[idx])                         # noqa: F821


def annuity_guar_pp(t):
    """R: the *garantierte Rente* per instalment in month t, level for life; zero outside
    the contract.

    :func:`annuity_pp_init` where the model point carries one, as every contract in force
    does, else :func:`annuity_pp_derived`.  It is immutable, § 163 VVG apart.
    """
    if not is_active(t):
        return 0.0
    r = annuity_pp_init()
    if r > 0.0:
        return r
    return annuity_pp_derived()


def annuity_surp_pp(t):
    """U(t): the *Überschussrente* per instalment in month t; zero before the first.

    It opens at *Rentenbeginn* at ``R u0``, today's opening share of the guaranteed annuity,
    and steps by today's ``1 + psi`` at each **policy anniversary** after it, never monthly.

    A contract whose *Rentenbezug* began before the valuation date is past that opening: it
    carries what it was granted, :func:`annuity_surp_pp_init`, to its next anniversary, and
    steps it by ``1 + psi`` there and at each one after, month 0's among them where
    ``duration_mth`` is a multiple of 12.  So today's scale reaches it through its growth
    alone, and a contract that was granted nothing, 0, stays at nothing.

    An **insurer-discretionary current** quantity and never a guaranteed cash flow.
    """
    if not is_active(t) or duration_mth(t) < first_pay_mth():
        return 0.0
    if duration_mth_init() > defer_mths():
        return (annuity_surp_pp_init()
                * (1.0 + surplus_growth())
                ** (duration(t) - (duration_mth_init() - 1) // 12))
    return (annuity_guar_pp(t) * surplus_init_pct()
            * (1.0 + surplus_growth()) ** (duration(t) - defer_mths() // 12))


def annuity_pp(t):
    """A(t): the total instalment, ``annuity_guar_pp(t) + annuity_surp_pp(t)``.

    Only the first term is a promise.
    """
    return annuity_guar_pp(t) + annuity_surp_pp(t)


def cum_annuity_guar_pp(t):
    """C(t): the **guaranteed** instalments paid to and including month t, per contract.

    At :func:`t_entry` it is the guaranteed annuity times the instalments fallen due by
    then, :func:`instalments_paid_pm`, those before the valuation date among them; from
    there ``C(t) = C(t - 1) + R`` at a payment month and ``C(t - 1)`` in any other.  It
    accumulates the guaranteed annuity and not the total one **[std]**.  Zero outside the
    contract.
    """
    if not is_active(t):
        return 0.0
    if t == t_entry():
        return annuity_guar_pp(t) * instalments_paid_pm(duration_mth(t))
    if is_payment_mth(t):
        return cum_annuity_guar_pp(t - 1) + annuity_guar_pp(t)
    return cum_annuity_guar_pp(t - 1)


def refund_pp(t):
    """K(t): the *Kapitalrückgewähr* payable on a death during month t.

    ``max(single_prem() - cum_annuity_guar_pp(t), 0)`` where the refund was bought, and zero
    where it was not and outside the contract.  During an *Aufschubzeit* no instalment has
    been paid and it is the whole *Einmalbeitrag*.
    """
    if not is_active(t) or not has_refund():
        return 0.0
    return max(single_prem() - cum_annuity_guar_pp(t), 0.0)


def payment_factor(t):
    """F(t): instalments expected to be payable at t, per contract on the books.

    ``max(gamma(t), l_a(t)) + delta (1 - l_a(t)) l_s(t) (1 - gamma(t))``.  The ``max`` makes
    the *Rentengarantiezeit* a certain floor rather than a second stream, and the survivor's
    leg is gated by ``(1 - gamma(t))`` for the same reason; the two lives are independent
    **[std]**.  Defined in every month of the contract, not only in payment months, and zero
    outside it.
    """
    if not is_active(t):
        return 0.0
    g = certain_floor(t)
    la = lives_if(t, 1)
    return (max(la, g)
            + surv_pct() * (1.0 - la) * lives_if(t, 2) * (1.0 - g))


# ==========================================================================
# The count on the books, and the obligation


def pols_if(t):
    """The contracts on which a **payment obligation remains** at the start of month t.

    ::

        pols_if_at(t, BEF_DECR)
            x min(max(gamma(t), l_a(t)) + 1{delta > 0} (1 - l_a(t)) l_s(t), 1)

    Not the count on the books, and not a count before decrements: it is the whole count
    while the guarantee period runs or the annuitant is alive, and it stays above 0 after
    the annuitant's death for as long as a *Hinterbliebenenrente* can still come into
    payment.  That is the weight the maintenance expense is carried on, ``Sofort_DE_S``'s
    ``pols_if``.  On a contract in force whose guarantee is over it opens at the share its
    lives are alive in, :func:`lives_if_init`.  Zero outside the contract.
    """
    if not is_active(t):
        return 0.0
    g = certain_floor(t)
    la = lives_if(t, 1)
    x = max(la, g)
    if surv_pct() > 0.0:
        x = x + (1.0 - la) * lives_if(t, 2)
    return pols_if_at(t, BEF_DECR) * min(x, 1.0)                     # noqa: F821


def pols_if_at(t, timing):
    """The number of contracts on the books in month t, at the instant ``timing`` names.

    ``BEF_NB``
        The contracts carried in from month t - 1, before month t's new business.  At
        :func:`t_entry`, the first month on the books, it is :func:`pols_if_init`, the count
        in force at the valuation date, and after it the whole :func:`policy_count`.  Zero
        outside the contract's frame.

    ``BEF_DECR``
        That count plus :func:`pols_new_biz`: what weights every cash flow of month t.

    Never decremented: death decrements each life's survival, :func:`lives_if`, by which
    every amount per contract is weighted.  A contract whose lives are gone is on the books
    until its frame ends, owing nothing once its guarantee is over.  So this is a closed
    form, with no chain of calls back to :func:`t_entry`.
    """
    if timing == BEF_NB:                                             # noqa: F821
        if not is_active(t):
            return 0.0
        if t == t_entry():
            return pols_if_init()
        return policy_count()
    elif timing == BEF_DECR:                                         # noqa: F821
        return pols_if_at(t, BEF_NB) + pols_new_biz(t)               # noqa: F821
    else:
        raise ValueError("invalid timing")


def pols_new_biz(t):
    """Number of contracts issued in month t: ``policy_count()`` where ``duration_mth(t)``
    is 0.

    ``t = 0`` for a point issued at the valuation date, ``t = k`` for one issued ``k``
    months later.  A point already in force at the valuation date has none, and so neither
    an *Einmalbeitrag* nor an acquisition expense.
    """
    return policy_count() if is_active(t) and duration_mth(t) == 0 else 0.0


# ==========================================================================
# Cash flows


def premiums(t):
    """The *Einmalbeitrag* of the contracts issued in month t, at its start.

    ``single_prem() x pols_new_biz(t)``.  A contract in force has paid it before the
    valuation date, and collects nothing.
    """
    return single_prem() * pols_new_biz(t)


def annuity_payments(t, kind):
    """Instalments paid to a living payee in month t, by kind; zero in a month without one.

    ``ANNUITANT``
        the instalment paid to the annuitant, ``A(t) l_a(t)`` for each contract on the
        books.

    ``SURVIVOR``
        the *Hinterbliebenenrente*, ``A(t) delta (1 - l_a(t)) l_s(t)``, gated by ``(1 -
        gamma(t))`` so that it never runs on top of a guaranteed instalment.

    ``ALL``
        the two together, ``Sofort_DE_S``'s ``annuity_payments(t)``.

    Payments to a *beneficiary* inside the guarantee period are ``claims(t, GUARANTEE)``.
    """
    if kind == ALL:                                                  # noqa: F821
        return (annuity_payments(t, ANNUITANT)                       # noqa: F821
                + annuity_payments(t, SURVIVOR))                     # noqa: F821
    if kind != ANNUITANT and kind != SURVIVOR:                       # noqa: F821
        raise ValueError("invalid kind")
    if not is_payment_mth(t):
        return 0.0
    if kind == ANNUITANT:                                            # noqa: F821
        return pols_if_at(t, BEF_DECR) * annuity_pp(t) * lives_if(t, 1)  # noqa: F821
    return (pols_if_at(t, BEF_DECR) * annuity_pp(t) * surv_pct()     # noqa: F821
            * (1.0 - lives_if(t, 1)) * lives_if(t, 2)
            * (1.0 - certain_floor(t)))


def claims(t, kind):
    """Death outgo in month t, by kind.

    ``GUARANTEE``
        the instalment paid to the beneficiaries of an annuitant who has died inside the
        *Rentengarantiezeit*, ``A(t) gamma(t) (1 - l_a(t))`` for each contract on the books,
        in a payment month.  An annuitant dead at the valuation date leaves it running, and
        it is paid in full.

    ``REFUND``
        the *Kapital-* / *Beitragsrückgewähr*, ``K(t) d_a(t)``, settled on deaths **during**
        month t and already net of the instalment paid at its start.

    ``ALL``
        the two together, ``Sofort_DE_S``'s ``claims(t)``.

    There is no lapse and no surrender kind: once the *Rentenbezug* has begun the contract
    cannot be terminated.
    """
    if kind == ALL:                                                  # noqa: F821
        return claims(t, GUARANTEE) + claims(t, REFUND)              # noqa: F821
    if kind == GUARANTEE:                                            # noqa: F821
        if not is_payment_mth(t):
            return 0.0
        return (pols_if_at(t, BEF_DECR) * annuity_pp(t) * certain_floor(t)  # noqa: F821
                * (1.0 - lives_if(t, 1)))
    if kind == REFUND:                                               # noqa: F821
        return pols_if_at(t, BEF_DECR) * refund_pp(t) * lives_death(t, 1)  # noqa: F821
    raise ValueError("invalid kind")


def infl_factor(t):
    """The expense inflation factor in month t, ``(1 + expense_infl) ** (t // 12)``
    **[std]**.

    On the **valuation** clock: ``t`` counts months from the valuation date, and every point
    of a block inflates alike, stepping each year after it.  The maintenance and the payment
    run are inflated by it, and so are in valuation-date euros whatever the contract's age;
    the acquisition cost is not.  ``Sofort_DE_S`` inflates from *Vertragsbeginn*; on a point
    issued at ``t = 0`` the two are the same.
    """
    return (1.0 + expense_infl) ** (t // 12)                         # noqa: F821


def expenses(t):
    """Insurer expense in month t: acquisition, maintenance and the payment run **[std]**.

    ::

        pols_new_biz(t) (expense_acq_rate SP + expense_acq_fixed)
      + (expense_maint_pp / 12) infl_factor(t) pols_if(t)
      + 1{payment month} expense_pay_pp infl_factor(t) pols_if_at(t, BEF_DECR)
            payment_factor(t)

    Acquisition falls on the contracts issued in the month, uninflated, and on a contract in
    force it is sunk.  The per-instalment term is weighted by :func:`payment_factor` rather
    than by :func:`pols_if`: a survivor's annuity is a second payment run, which costs
    :func:`surv_pct` of ``expense_pay_pp``, as in ``Sofort_DE_S``, and inside the guarantee
    the beneficiary's instalment costs the same to pay as the annuitant's.
    """
    e = pols_new_biz(t) * (expense_acq_rate * single_prem()          # noqa: F821
                           + expense_acq_fixed)                      # noqa: F821
    e = e + (expense_maint_pp / 12.0) * infl_factor(t) * pols_if(t)  # noqa: F821
    if is_payment_mth(t):
        e = e + (expense_pay_pp * infl_factor(t)                     # noqa: F821
                 * pols_if_at(t, BEF_DECR) * payment_factor(t))      # noqa: F821
    return e


def liability_cf(t):
    """The liability cash flow of month t, **outgo positive** — the notes' orientation.

    ``annuity_payments(t, ALL) + claims(t, ALL) + expenses(t) - premiums(t)``, undiscounted.
    """
    return (annuity_payments(t, ALL) + claims(t, ALL) + expenses(t)  # noqa: F821
            - premiums(t))


def net_cf(t):
    """The same stream as :func:`liability_cf`, **income positive**: ``-liability_cf(t)``.

    The *Einmalbeitrag* in; instalments, death benefits and expenses out.
    """
    return -liability_cf(t)


# ==========================================================================
# The published check_* identities


def check_net_cf_resid(t):
    """The cash flow statement's reconciliation residual in month t; zero everywhere.

    :func:`net_cf` less ``premiums(t) - pols_if_at(t, BEF_DECR) A(t) payment_factor(t)
    - claims(t, REFUND) - expenses(t)``, the annuity term taken at payment months and zero
    elsewhere.

    **Not a restatement of the definition.**  :func:`net_cf` reaches the instalment outgo
    through its published legs, while this rebuilds it through the single ``max()`` payment
    factor: a survivor's annuity paid on top of a guaranteed instalment, or a guarantee
    counted additively, leaves a residual here.
    """
    if is_payment_mth(t):
        paid = pols_if_at(t, BEF_DECR) * annuity_pp(t) * payment_factor(t)  # noqa: F821
    else:
        paid = 0.0
    return net_cf(t) - (premiums(t) - paid - claims(t, REFUND) - expenses(t))  # noqa: F821


def check_net_cf():
    """True when the cash flow statement reconciles in every projected month.

    Within ``roll_fwd_tol`` of the flows of the month, premium, instalments, claims and
    expenses together, or of one euro where they come to less;
    :func:`check_net_cf_resid` gives the signed residual of the month that failed.
    """
    for t in range(proj_len()):
        flows = (premiums(t) + annuity_payments(t, ALL) + claims(t, ALL)  # noqa: F821
                 + expenses(t))
        if not abs(check_net_cf_resid(t)) <= roll_fwd_tol * max(flows, 1.0):  # noqa: F821
            return False
    return True


def check_lives_roll_fwd_resid(t):
    """The survival roll-forward residual at month t; zero everywhere.

    ``lives_if(t + 1, life) - lives_if(t, life) (1 - mort_rate_mth(t, life))``, taken for
    whichever life gives the larger absolute value so that two lives cannot cancel.
    """
    if not is_active(t):
        return 0.0
    a = lives_if(t + 1, 1) - lives_if(t, 1) * (1.0 - mort_rate_mth(t, 1))
    b = lives_if(t + 1, 2) - lives_if(t, 2) * (1.0 - mort_rate_mth(t, 2))
    return b if abs(b) > abs(a) else a


def check_lives_roll_fwd():
    """True when the survival path rolls forward and the decrements close, for every life.

    The second identity is the one that is more than a telescope of the first: the deaths of
    the whole frame and the survivors at its end add up to :func:`lives_if` at
    :func:`t_entry`, the survival the contract opened with.  Death is the only decrement in
    this product, so this is the whole closure.  Both are of one contract's probabilities,
    and hold within ``roll_fwd_tol`` whatever the count.
    """
    n = proj_len()
    for t in range(n):
        if not abs(check_lives_roll_fwd_resid(t)) <= roll_fwd_tol:   # noqa: F821
            return False
    for life in range(1, 3):
        deaths = 0.0
        for t in range(n):
            deaths += lives_death(t, life)
        closure = deaths + lives_if(n, life) - lives_if(t_entry(), life)
        if not abs(closure) <= roll_fwd_tol:                         # noqa: F821
            return False
    return True


def check_annuity_roll_fwd_resid(t):
    """The *Überschussrente* step residual at month t; zero everywhere.

    ``annuity_surp_pp(t)`` less the *Überschussrente* of the month before, stepped by ``1 +
    psi`` where month t opens a policy year and by nothing where it does not, once an
    instalment has fallen due.  In month 0 the month before is the last begun before the
    valuation date, whose *Überschussrente* is :func:`annuity_surp_pp_init`.
    """
    if not is_active(t) or duration_mth(t) <= first_pay_mth():
        return 0.0
    before = annuity_surp_pp_init() if t == 0 else annuity_surp_pp(t - 1)
    step = 1.0 + surplus_growth() if duration_mth(t) % 12 == 0 else 1.0
    return annuity_surp_pp(t) - before * step


def check_annuity_roll_fwd():
    """True when the *Überschussrente* steps only at anniversaries and the annuity ratchets.

    The second half is the *Bonusrente* mechanic stated arithmetically: ``annuity_pp(t) >=
    annuity_pp(t - 1)`` in every month, and in month 0 the annuity is no lower than the last
    one the contract was paid before the valuation date.  A surplus scale that takes a grant
    back fails here, in force as at issue.  Both are of one contract's instalment, and hold
    within ``roll_fwd_tol`` of it, or of one euro, whatever the count.
    """
    for t in range(proj_len()):
        tol = roll_fwd_tol * max(annuity_pp(t), 1.0)                 # noqa: F821
        if not abs(check_annuity_roll_fwd_resid(t)) <= tol:
            return False
        if t == 0 and duration_mth_init() > first_pay_mth():
            if not annuity_pp(0) >= annuity_pp_init() + annuity_surp_pp_init() - tol:
                return False
        if t > t_entry() and not annuity_pp(t) >= annuity_pp(t - 1) - tol:
            return False
    return True


def check_refund_run_off_resid(t):
    """The *Kapitalrückgewähr* run-off residual at month t; zero everywhere.

    ``refund_pp(t) - max(refund_pp(t - 1) - R 1{payment month}, 0)`` from the month after
    :func:`t_entry` on: the refund declines by exactly one **guaranteed** instalment at each
    payment month and by nothing in between.
    """
    if not is_active(t) or t == t_entry():
        return 0.0
    step = annuity_guar_pp(t) if is_payment_mth(t) else 0.0
    return refund_pp(t) - max(refund_pp(t - 1) - step, 0.0)


def check_refund_run_off():
    """True when the refund runs off one instalment at a time and reaches zero on schedule.

    Where no refund was bought, ``refund_pp(t)`` is identically zero.  Where one was: the
    recursion holds, the benefit never rises, and, independently of the recursion, it
    reaches zero at the instalment by which the guaranteed annuity has repaid the
    *Einmalbeitrag*, counted from *Vertragsbeginn*, and not one instalment earlier.  The
    last is what catches a refund measured against the *total* annuity, and, on a contract
    in force, an opening that lost count of the instalments behind it.  An annuity too small
    to repay the *Einmalbeitrag* within the frame still owes a refund after its last
    instalment.  Each is of one contract's refund, and holds within ``roll_fwd_tol`` of its
    guaranteed instalment, or of one euro, whatever the count.
    """
    n = proj_len()
    if not has_refund():
        for t in range(n):
            if not refund_pp(t) == 0.0:
                return False
        return True
    r = annuity_guar_pp(t_entry())
    tol = roll_fwd_tol * max(r, 1.0)                                 # noqa: F821
    for t in range(n):
        if not abs(check_refund_run_off_resid(t)) <= tol:
            return False
    for t in range(t_entry() + 1, n):
        if not refund_pp(t) <= refund_pp(t - 1) + tol:
            return False
    k = first_pay_mth()
    paid = 1
    while k < end_mth() and paid * r < single_prem() - tol:
        k += pay_period_mths()
        paid += 1
    if k < end_mth():
        if not refund_pp(max(k - duration_mth_init(), t_entry())) <= tol:
            return False
    k -= pay_period_mths()
    if k >= first_pay_mth() and k - duration_mth_init() >= t_entry():
        if not refund_pp(k - duration_mth_init()) > tol:
            return False
    return True


def check_payment_factor_resid(t):
    """The instalment-split residual at month t; zero everywhere.

    ``annuity_payments(t, ALL) + claims(t, GUARANTEE)`` less ``pols_if_at(t, BEF_DECR) A(t)
    payment_factor(t)`` in a payment month, and less zero in every other: the three legs —
    annuitant, survivor, guarantee beneficiary — partition the instalment exactly.
    """
    lhs = annuity_payments(t, ALL) + claims(t, GUARANTEE)            # noqa: F821
    if is_payment_mth(t):
        rhs = pols_if_at(t, BEF_DECR) * annuity_pp(t) * payment_factor(t)  # noqa: F821
    else:
        rhs = 0.0
    return lhs - rhs


def check_payment_factor():
    """True when the instalment splits exactly into its three legs in every projected
    month: within ``roll_fwd_tol`` of what the three pay in it, or of one euro where they
    pay less."""
    for t in range(proj_len()):
        paid = annuity_payments(t, ALL) + claims(t, GUARANTEE)       # noqa: F821
        tol = roll_fwd_tol * max(paid, 1.0)                          # noqa: F821
        if not abs(check_payment_factor_resid(t)) <= tol:
            return False
    return True


def check_guarantee_certain_resid(t):
    """``payment_factor(t) - 1`` at a payment month inside the *Rentengarantiezeit*; else 0.

    Inside the guarantee the instalment is **certain**, whatever ``delta`` is and whoever is
    alive.  A factor above 1 means the survivor is being paid on top; one below 1, that the
    guaranteed instalments are being decremented for survival.
    """
    if is_payment_mth(t) and first_pay_mth() <= duration_mth(t) < guar_end_mth():
        return payment_factor(t) - 1.0
    return 0.0


def check_guarantee_certain():
    """True when every instalment left inside the *Rentengarantiezeit* is certain, within
    ``roll_fwd_tol`` of one.

    Vacuously true where there is no guarantee, or none left at the valuation date.
    """
    for t in range(proj_len()):
        if not abs(check_guarantee_certain_resid(t)) <= roll_fwd_tol:  # noqa: F821
            return False
    return True


def check_equivalence_resid():
    """The pricing residual: ``net_single_prem() - (R ä (1 + beta) + refund_pv())``.

    Takes **no argument**, because the identity is struck once at *Vertragsbeginn* rather
    than holding period by period.  Zero where the annuity is given, as on every contract in
    force: there is no equivalence to assert.
    """
    if annuity_pp_init() > 0.0:
        return 0.0
    return net_single_prem() - (annuity_pp_derived() * annuity_factor()
                                * (1.0 + expense_load_beta) + refund_pv())  # noqa: F821


def check_equivalence():
    """True when the *Nettoeinmalbeitrag* buys exactly the annuity and the refund leg.

    On an annuity struck here this is the whole pricing identity, within ``roll_fwd_tol`` of
    the *Nettoeinmalbeitrag*.  Where the annuity is given, on a contract in force or as
    quoted, it is True without asserting anything, the annuity having been struck on a basis
    this model does not reproduce.
    """
    proj_len()
    if annuity_pp_init() > 0.0:
        return True
    tol = roll_fwd_tol * max(net_single_prem(), 1.0)                 # noqa: F821
    return abs(check_equivalence_resid()) <= tol


def check_death_option_xor():
    """True when at most one death-benefit family is in force on the model point.

    No refund, or neither a *Rentengarantiezeit* nor a *Hinterbliebenenrente* beside it: the
    **[std]** exclusivity, asserted rather than assumed, because the refund's pricing
    equation is written against a plain annuity leg.
    """
    proj_len()
    return not has_refund() or (guar_years() == 0 and surv_pct() == 0.0)


def check_tariff_int_rate():
    """True when the tariff *Rechnungszins* is within the cap of the contract's own vintage.

    ``tariff_int_rate() <= max_tariff_int_rate() + roll_fwd_tol``: an **inequality**,
    because a carrier may price below the cap.  Vacuously True on a contract whose annuity
    is given and whose rate is blank, or whose year has no band.
    """
    proj_len()
    return tariff_int_rate() <= max_tariff_int_rate() + roll_fwd_tol  # noqa: F821


# ==========================================================================
# Result frames


def result_cf():
    """Result table of cash flows, one row per month ``t = 0 .. proj_len() - 1``.

    Row 0 is the valuation month for every model point, so the frames of a block line up and
    sum row by row.  A point issued after the valuation date has zeros until its issue
    month.  The columns are ``Sofort_DE_S``'s: ``pols_if`` is the obligation weight the
    maintenance expense of the row is carried on, ``annuity_payments`` the ANNUITANT and
    SURVIVOR legs together, ``claims_guarantee`` the instalment paid to the beneficiaries of
    an annuitant who died inside the *Rentengarantiezeit*, ``claims_refund`` the
    *Kapitalrückgewähr*, and ``net_cf`` the negative of ``liability_cf``.
    """
    ts = list(range(proj_len()))
    return pd.DataFrame(                                             # noqa: F821
        {
            "pols_if": [pols_if(t) for t in ts],
            "premiums": [premiums(t) for t in ts],
            "annuity_payments": [annuity_payments(t, ALL) for t in ts],  # noqa: F821
            "claims_guarantee": [claims(t, GUARANTEE) for t in ts],  # noqa: F821
            "claims_refund": [claims(t, REFUND) for t in ts],        # noqa: F821
            "expenses": [expenses(t) for t in ts],
            "liability_cf": [liability_cf(t) for t in ts],
            "net_cf": [net_cf(t) for t in ts],
        },
        index=pd.Index(ts, name="t"),                                # noqa: F821
    )


def result_pols():
    """The survival, instalments and amounts per contract, one row per month of the frame.

    ``Sofort_DE_S``'s columns, and ``pols_new_biz``, the contracts issued in the month, at
    the end: the two survival paths at the start of the month, the certain floor and the
    payment factor built from them, the split of the instalment into its guaranteed and its
    surplus part, and the refund's run-off against the guaranteed instalments paid.
    """
    ts = list(range(proj_len()))
    return pd.DataFrame(                                             # noqa: F821
        {
            "lives_if_1": [lives_if(t, 1) for t in ts],
            "lives_if_2": [lives_if(t, 2) for t in ts],
            "certain_floor": [certain_floor(t) for t in ts],
            "payment_factor": [payment_factor(t) for t in ts],
            "annuity_guar_pp": [annuity_guar_pp(t) for t in ts],
            "annuity_surp_pp": [annuity_surp_pp(t) for t in ts],
            "annuity_pp": [annuity_pp(t) for t in ts],
            "refund_pp": [refund_pp(t) for t in ts],
            "cum_annuity_guar_pp": [cum_annuity_guar_pp(t) for t in ts],
            "pols_if": [pols_if(t) for t in ts],
            "pols_new_biz": [pols_new_biz(t) for t in ts],
        },
        index=pd.Index(ts, name="t"),                                # noqa: F821
    )


# ---------------------------------------------------------------------------
# References

data = ("Interface", ("..", "Data"), "auto")

idx = 0

BEF_NB = 0

BEF_DECR = 1

ANNUITANT = 0

SURVIVOR = 1

GUARANTEE = 2

REFUND = 3

ALL = 4

M = 0

F = 1

U = 2

FIRST = 0

SECOND = 1

omega_age = 121

expense_load_alpha = 0.025

expense_load_beta = 0.02

expense_acq_rate = 0.02

expense_acq_fixed = 200.0

expense_maint_pp = 60.0

expense_pay_pp = 1.5

expense_infl = 0.015

mix_male = 0.45

mort_base_year = 2025.0

roll_fwd_tol = 1e-08

solve_tol = 1e-10

solve_max_iter = 200

pd = ("Module", "pandas")
