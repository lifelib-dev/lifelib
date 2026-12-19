# modelx: pseudo-python
# This file is part of a modelx model.
# It can be imported as a Python module, but functions defined herein
# are model formulas and may not be executable as standard Python.

"""In-force reference liability cash flow model for Japanese endowment and education assurance.

:mod:`~.Endowment_JP_SEC` projects the policy :mod:`~.Endowment_JP_S` projects — the
standardized composite in its two cells, the **endowment** cell, 養老保険 (*yōrō hoken*), a
finite term whose 満期保険金 equals the death benefit, and the **education** cell, 学資保険
(*gakushi hoken*), a staged 学資金 schedule, a return-of-premiums death payment and the
保険料払込免除 on the 契約者, a second life who is not the insured, with the 自動振替貸付 (APL)
and the 契約者貸付 on both — from a **valuation date** rather than from issue.  A model point
may be a policy already in force at that date, in any month of any policy year, one issued
at it, or one to be issued in the ten years after it, as in lifelib's
``basiclife/BasicTerm_SE``, which extends ``basiclife/BasicTerm_S`` the same way.  Its
formulas are the executable counterpart of ``products/endowment/technical-notes.md``, and
``products/endowment/model-sec.md`` explains what running in force changes.

**Spaces.** The model contains two:

:mod:`~.Endowment_JP_SEC.Data`
    Reads the three assumption CSVs it shares with :mod:`~.Endowment_JP_S` and its own
    model point table, and holds their filename References.  It takes no parameters, so
    each file is read **once per model**.  It checks each table before a value of it is
    read, and hands the projection what the files hold as numpy vectors and arrays of
    numbers, one element per model point or per key.

:mod:`~.Endowment_JP_SEC.Projection`
    The by-policy projection, parameterized by ``idx``, the position of a model point in
    the ``Data`` vectors, as ``basiclife.BasicTerm_SC`` is: ``Projection[0]`` is an
    ItemSpace projecting the table's first row, model point 1, and its ``point_id()`` is
    that label.  It reaches the inputs through its ``data`` Reference, which resolves to
    the single :mod:`~.Endowment_JP_SEC.Data` Space.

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
number from a ``Data`` vector at ``idx``, and every table, the staged schedule among them,
as an array indexed by integers; a timing, a kind and a basis is an int code; a text
column is decoded into the number a formula branches on; each sum Python's ``sum`` took is
written out as the loop it runs; and every cell but the three reports, ``model_point`` and
the six label accessors returns a C ``bint``, ``long long`` or ``double``, the six checks
among them, cached as a single value or in a C array sized from the contract.  modelx
reads and runs the same formulas, and computes the same numbers.
``products/endowment/model-sec.md`` says how to compile and run it, and what the compiled
model does not do as modelx does: it clears no cache when a Reference is set, so every
Reference is set on a model just imported.

**Projection basis.** Monthly steps on two clocks.  ``t`` counts months from the valuation
date, 0-based, as ``basiclife/BasicTerm_SE`` counts them: ``t = 0`` is the valuation month
for every model point, however old the policy, and the frame runs ``t = 0, 1, ...,
proj_len() - 1``, where ``proj_len()`` counts the months from the valuation date to the
maturity date.  ``duration_mth(t)`` counts the months the policy has been in force,
``duration_mth_init() + t`` from the model point's ``duration_mth`` at ``t = 0``, and the
contract runs on it: the completed policy years ``duration(t) = duration_mth(t) // 12``,
the anniversary that keys every contractual value, the 1-based ``policy_year(t)``, the
lapse table's key, both lives' attained ages, the month each annual premium, each default
and each staged 学資金 falls in, the end of the premium term and the maturity month.  Expense
inflation alone runs on ``t``, stepping on each anniversary of the valuation date, so the
maintenance charge is in valuation-date yen; acquisition and the initial commission are
charged per policy issued, in the issue month, uninflated, as in
``basiclife/BasicTerm_SE``.  On a point issued at ``t = 0`` the two clocks coincide, and
the model computes what :mod:`~.Endowment_JP_S` computes, except that ``pols_if_init()`` is
the paying count already in force at the valuation date, 0 for such a point, whose
policies enter as new business at ``t = 0``.

**The opening state.**  A point in force carries, beside its paying count and its months
in force, the waived count, the policies whose premiums the 契約者's death has waived, a
second strand beside the paying one; the cash-value basis fixed at its issue, ``i_cv``,
``alpha`` and ``i_std``, its own; and the 契約者貸付 and APL balance at two instants, the
anniversary on or before the valuation date and the start of month 0.  Each is history,
read and never recompounded at today's loan rate.  An anniversary at the valuation date is
the projection's first event, made at today's References.

**What is sourced and what is not.**  As in :mod:`~.Endowment_JP_S`: the two anchor cells'
premiums and the 予定利率 are sourced, and every other quantitative input is a
standardization.  **This model is a mechanics demonstration, not a pricing or reserving
result.**  Replace the assumption tables and the cash-value basis with a company
算出方法書 before drawing any conclusion from the output.

**Model points.**  ``model_point_table_sec.csv`` is generated from :mod:`~.Endowment_JP_S`
and its table by ``tools/gen_sec_points.py``, no row typed by hand: the twin of each of
:mod:`~.Endowment_JP_S`'s nine points, issued at the valuation date; fourteen of them
restated in force at months that show the opening state, among them the anchor cell
mid-year, on an anniversary and in its maturity month, the education anchor mid-year with
its waived strand and on its 払込満了 anniversary, the one-payment schedule in the month its
payment falls, the refused-waiver point, the halved waived surrender point, the dynamic
point, the shortened premium term on its 払込満了 anniversary, the APL point mid-year with
the year's advance carried and on its last premium anniversary, and the loan point in its
first policy year and in its eleventh; and the education anchor issued 13 months after the
valuation date.

**Verification.**  ``tests/test_model_conventions_jp.py`` holds every twin to
:mod:`~.Endowment_JP_S` cell by cell, so the worked example of
``tests/test_endowment_jp.py`` holds on this model with no number copied;
``tests/test_endowment_jp_sec.py`` holds the rest: each S point restated in force at
months that straddle the product's events continues its S projection from there, in every
cell, and future new business is S's projection moved on.  Compiled, every cell computes
what modelx computes (``tests/test_compiled_conventions_jp.py`` and the compiled section
of ``tests/test_endowment_jp_sec.py``).

Example:

    >>> import modelx as mx
    >>> model = mx.read_model("products/endowment/Endowment_JP_SEC")
    >>> model.Projection[9].result_cf()      # point 10: the anchor cell in force 125 months
"""

from modelx.serialize.jsonvalues import *

_name = "Endowment_JP_SEC"

_allow_none = False

_spaces = [
    "Data",
    "Projection"
]
