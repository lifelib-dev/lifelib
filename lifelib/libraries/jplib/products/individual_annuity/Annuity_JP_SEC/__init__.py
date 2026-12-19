# modelx: pseudo-python
# This file is part of a modelx model.
# It can be imported as a Python module, but functions defined herein
# are model formulas and may not be executable as standard Python.

"""In-force reference liability cash flow model for a Japanese fixed individual annuity.

:mod:`~.Annuity_JP_SEC` projects the policy :mod:`~.Annuity_JP_S` projects — a 定額個人年金保険
(*teigaku kojin nenkin hoken*, fixed individual annuity insurance) with the 税制適格特約
(*zeisei tekikaku tokuyaku*, tax-qualification rider) attached: a deferral phase in which a
level office premium accumulates into the 保険料積立金, an annuitisation step at the
年金支払開始日, and a payout phase of 確定年金 (*kakutei nenkin*, annuity-certain)
instalments or, with the module switched on, a 保証期間付終身年金 (a life annuity with a
guarantee period) — from a **valuation date** rather than from issue.  A model point may be
a policy already in force at that date, in any month of its deferral or its payout, one
issued at it, or one to be issued in the ten years after it, as in lifelib's
``basiclife/BasicTerm_SE``, which extends ``basiclife/BasicTerm_S`` the same way.  Its
formulas are the executable counterpart of ``products/individual_annuity/technical-notes.md``,
and ``products/individual_annuity/model-sec.md`` explains what running in force changes.

**It is the library's payout chassis in force.**  The machinery the other products run in
force, the two clocks, a count read from the model point and a share of it carried by
recursion, history read and never rebuilt, carries over; what is the annuity's own is a
policy already **past the switch**, its 基本年金額 struck at the 年金支払開始日 and paid on
each anniversary after it, the guarantee's instalments paid whether the annuitant lives or
not, and the life form's survival read as a ratio to the survival at the switch.

**Spaces.** The model contains two:

:mod:`~.Annuity_JP_SEC.Data`
    Reads the six assumption CSVs it shares with :mod:`~.Annuity_JP_S` and its own model
    point table, and holds their filename References.  It takes no parameters, so each file
    is read **once per model**.  It checks each table before a value of it is read, and
    hands the projection what the files hold as numpy vectors and arrays of numbers, one
    element per model point or per key, and as numbers.

:mod:`~.Annuity_JP_SEC.Projection`
    The by-policy projection, parameterized by ``idx``, the position of a model point in
    the ``Data`` vectors, as ``basiclife.BasicTerm_SC`` is: ``Projection[0]`` is an
    ItemSpace projecting the table's first row, model point 1, and its ``point_id()`` is
    that label.  It reaches the inputs through its ``data`` Reference, which resolves to
    the single :mod:`~.Annuity_JP_SEC.Data` Space.

The split matters for more than tidiness.  Because ``Projection`` is parameterized, every
``Projection[N]`` is a separate ItemSpace with its own cells cache; readers placed there
would re-read every file for every policy.  In ``Data`` they are evaluated once, however
many policies are projected.

Input data is **external**: CSVs in the model folder's parent directory, read at run time
rather than stored inside the model.  The model folder itself holds no data, so the model
and its inputs must travel together.

**Compiled.**  The model compiles under modelx-cython into C-typed code, as
``basiclife/BasicTerm_SC`` does, from the two inputs beside it: ``sample_sec.py``, the run
that types each cell, and ``spec_sec.py``, the length of each cell's cache.
``Projection``'s cells read every model point attribute a projection cell uses as a C
number from a ``Data`` vector at ``idx``, and every table as an array indexed by integers
or as a number, but the graduated rate the graduation check compares, whose Makeham law
and log-linear interpolation two cells compute at the age they read, with Python's
``math.log``, ``math.exp`` and ``round``, the Python calls a compiled cell keeps; a timing,
a kind or a mortality table is an int code, and the claims' total a code of its own; a
text column is decoded into the number a formula branches on, the sex into its row of the
mortality tables and the payout form into a flag; and every cell but the two reports,
``model_point``, the two label accessors and the four engine cells of a text parameter,
``pricing_basis``, ``expense_basis``, ``mort_anchor_ages`` and ``lapse_rate_mean``, which
no compiled cell calls, returns a C ``bint``, ``long long`` or ``double``, the seven checks
among them, cached as a single value or in a C array sized from the contract.  modelx
reads and runs the same formulas, and computes the same numbers.
``products/individual_annuity/model-sec.md`` says how to compile and run it, and what the
compiled model does not do as modelx does: it clears no cache when a Reference is set, so
every Reference is set on a model just imported.

**Projection basis.** Monthly steps on two clocks.  ``t`` counts months from the valuation
date, 0-based, as ``basiclife/BasicTerm_SE`` counts them: ``t = 0`` is the valuation month
for every model point, however old the policy, and the frame runs ``t = 0, 1, ...,
proj_len() - 1``, where ``proj_len()`` counts the months from the valuation date to the end
of cover: the month after the 確定年金's last instalment year, or, on the life form, the
first month of the payout table's terminal age, 122 for males and 126 for females.
``duration_mth(t)`` counts the months the policy has been in force,
``duration_mth_init() + t`` from the model point's ``duration_mth`` at ``t = 0``, and the
contract runs on it: the attained 保険年齢, which steps on the 契約応当日 and at which both
mortality tables are read; the lapse table's policy year; the 年払 premium, the 死亡給付金
and the 解約返戻金 with its 解約控除; the switch at ``n``, the 年金支払開始日, where the
mortality table, its best-estimate factor and the maintenance expense change and the
commutation is taken; the instalments on each anniversary from it; the 契約者貸付's draw;
and renewal commission from the second policy year.  The 保険料積立金 and the module
balances keep their anniversary index ``s`` in years, as in :mod:`~.Annuity_JP_S`.
Expense inflation alone runs on ``t``, stepping on each anniversary of the valuation date,
so the maintenance charge is in valuation-date yen; acquisition and the initial commission
are charged per policy issued, in the issue month, uninflated, as in
``basiclife/BasicTerm_SE``.  On a point issued at ``t = 0`` the two clocks coincide, and
the model computes what :mod:`~.Annuity_JP_S` computes, at any count, except that
``pols_if_init()`` is the count already in force at the valuation date, 0 for such a
point, whose policies enter as new business at ``t = 0``.

**The opening state.**  A point in force carries, beside its count and its months in
force, what :mod:`~.Annuity_JP_S` carries into the month it is valued at: the annuitant's
survival; the 保険料積立金 at the anniversary on or before the valuation date, before its
premium; on the module points, the 自動振替貸付 balance, the 契約者貸付 and the declared
dividends accumulated, each at that anniversary; past the switch, the 基本年金額 it struck;
and, on the life form inside its guarantee, the survival at the switch.  Each is measured
at the valuation instant, the start of month 0, before any month-0 event, and each is
present exactly where a formula reads it.  Three rates fixed at issue go with them: the
deferral and payout 予定利率 and the 契約者貸付's rate, the point's own, which today's
pricing table need not repeat.

**What is sourced and what is not.**  As in :mod:`~.Annuity_JP_S`: the contractual
mechanics are sourced, among them the death benefit as cumulative premiums, the surrender
value capped at it, the unavailability of surrender from the 年金支払開始日, the
unconditional 確定年金 instalments and the published commutation factors.  The mortality
basis is **not** a published table: ``mort_table.csv`` is a [std] construction anchored
to quoted spot rates, and its ``provenance`` column says so on every row.  The expense
loading, the surrender charge, the lapse curve, the cash expenses and the best-estimate
mortality factors are standardizations.  **This model is a mechanics demonstration, not a
pricing or reserving result.**  Replace the assumption tables with company data, and the
mortality basis with licensed tables, before drawing any conclusion from the output.

**Model points.**  ``model_point_table_sec.csv`` is generated from :mod:`~.Annuity_JP_S` and
its table by ``tools/gen_sec_points.py``, no row typed by hand: the twin of each of
:mod:`~.Annuity_JP_S`'s nine points, issued at the valuation date; twenty restated in
force at months that show the opening state, among them the anchor cell past its
surrender charge, at its last premium, at the switch, in payout with its 基本年金額
struck and a month before its last instalment; the life-form points inside and past their
guarantees and in the first month of the terminal age; the commuting point at its switch;
the 自動振替貸付 point engaged, with a balance carried, and in the month its advances
fail; and the 契約者貸付 point past its draw and in payout; and the 契約者貸付 point issued
13 months after the valuation date.

**Verification.**  ``tests/test_model_conventions_jp.py`` holds every twin to
:mod:`~.Annuity_JP_S` cell by cell, so the worked example of
``tests/test_individual_annuity_jp.py`` holds on this model with no number copied;
``tests/test_individual_annuity_jp_sec.py`` holds the rest: each S point restated in force
at months that straddle the product's events continues its S projection from there, in
every cell, and future new business is S's projection moved on.

Example:

    >>> import modelx as mx
    >>> model = mx.read_model("products/individual_annuity/Annuity_JP_SEC")
    >>> model.Projection[11].result_cf()     # point 12: the anchor cell at its switch
"""

from modelx.serialize.jsonvalues import *

_name = "Annuity_JP_SEC"

_allow_none = False

_spaces = [
    "Data",
    "Projection"
]
