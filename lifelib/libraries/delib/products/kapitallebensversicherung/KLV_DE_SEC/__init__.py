# modelx: pseudo-python
# This file is part of a modelx model.
# It can be imported as a Python module, but functions defined herein
# are model formulas and may not be executable as standard Python.

"""In-force reference liability cash flow model for the German kapitalbildende
Lebensversicherung.

:mod:`~.KLV_DE_SEC` projects the policy :mod:`~.KLV_DE_S` projects — the classic German
endowment, the *gemischte Versicherung auf den Todes- und Erlebensfall*, which pays a
guaranteed *Erlebensfallleistung* at the *Ablauf* if the insured is then alive and a
guaranteed *Todesfallleistung* on earlier death, both increased by the
*Überschussbeteiligung*, and a *Rückkaufswert* on a surrender — from a **valuation date**
rather than from issue. A model point may be a policy already in force at that date, one
issued at it, or one to be issued in the ten years after it, as in lifelib's
``basiclife/BasicTerm_SE``, which extends ``basiclife/BasicTerm_S`` the same way. Its
formulas are the executable counterpart of
``products/kapitallebensversicherung/technical-notes.md``, and
``products/kapitallebensversicherung/model-sec.md`` explains what running in force changes.
What makes this the German model — a surplus rate that is a total and multiplies a reserve,
three reserves of which the customer gets the greatest, a paid-up conversion that is no
lapse and can fail — is :mod:`~.KLV_DE_S`'s, and is argued there.

**Spaces.** The model contains two:

:mod:`~.KLV_DE_SEC.Data`
    Reads the six assumption CSVs it shares with :mod:`~.KLV_DE_S` and its own model point
    table, and holds their filename References. It takes no parameters, so each file is read
    **once per model**. It hands the projection what the files hold as numpy vectors and
    arrays of numbers, one element per model point or per key.

:mod:`~.KLV_DE_SEC.Projection`
    The by-policy projection, parameterized by ``idx``, the position of a model point in
    the ``Data`` vectors, as ``basiclife.BasicTerm_SC`` is: ``Projection[0]`` is an
    ItemSpace projecting the table's first row, model point 1, and its ``point_id()`` is
    that label. It reaches the inputs through its ``data`` Reference, which resolves to
    the single :mod:`~.KLV_DE_SEC.Data` Space.

The split matters for more than tidiness. Because ``Projection`` is parameterized, every
``Projection[N]`` is a separate ItemSpace with its own cells cache; readers placed there
would re-read every file for every policy. In ``Data`` they are evaluated once, however
many policies are projected.

Input data is **external**: CSVs in the model folder's parent directory, read at run time
rather than stored inside the model. The model folder itself holds no data, so the model
and its inputs must travel together.

**Compiled.** The model compiles under modelx-cython into C-typed code, as
``basiclife/BasicTerm_SC`` does, from the two inputs beside it: ``sample_sec.py``, the run
that types each cell, and ``spec_sec.py``, the length of each cell's cache. modelx reads and
runs the same formulas, and computes the same numbers. ``model-sec.md`` says how to compile
and run it, and what the compiled model does not do as modelx does: it clears no cache when
a Reference is set, so every Reference is set on a model just imported.

**Projection basis.** Monthly steps, over an annual product, on two clocks. ``t`` counts
months from the valuation date, 0-based, as ``basiclife/BasicTerm_SE`` counts them:
``t = 0`` is the valuation month for every model point, however old the policy, and the
frame runs ``t = 0, 1, ..., proj_len() - 1``, where ``proj_len()`` counts the months from
the valuation date to the *Ablauf*. ``duration_mth(t)`` counts policy months from issue,
``duration_mth_init() + t`` from the model point's ``duration_mth``, the policy months begun
before the valuation date, and the contract runs on it. The product's annual account takes
``k``, the 0-based policy year from issue, as in :mod:`~.KLV_DE_S`: the first-order pricing,
the reserves, the § 169 value, the paid-up purchase and the surplus balances.
``duration(t) = duration_mth(t) // 12`` is the policy year of month t, and ``anniv_mth(k)``
the month that closes policy year k.

Two inputs are dated by the valuation date instead. Expenses inflate with ``t``, so the
maintenance expense is in valuation-date euros. And the surplus declaration is a calendar
fact, not a policy's: the rates of ``surplus_rate_table.csv`` are read at the year, counted
from the valuation date, of the month the credit falls in, so two policies of different ages
are credited one declaration.

What a policy in force brings with it is read from its model point: the guaranteed
*Bruttobeitrag*, the *Ratenzahlungszuschlag* on it and the blend of the two sexes'
first-order rates its tariff was struck on; the *Überschussguthaben*, the bonus sum and the
*Schlussüberschussanteil* it has been credited, and the credit its bills are net of; and the
*beitragsfreie Versicherungssumme* where it is already paid up. Today's tariff prices new
business and moves no guarantee already given; today's declaration reaches every policy at
its next anniversary.

**What is sourced and what is not.** The contractual mechanics are sourced, as
:mod:`~.KLV_DE_S` cites them, and **every behavioural and experience assumption is a
standardization**: no German insurer publishes a mortality basis, an expense loading, a
commission scale, a terminal-bonus rate or a lapse rate for this product, and the DAV 2008 T
tables are cited by name rather than redistributed. **This model is a mechanics
demonstration, not a pricing or reserving result.** Replace the decrement, surplus and
expense tables with company data before drawing any conclusion from the output.

**Model points.** ``model_point_table_sec.csv`` is generated from :mod:`~.KLV_DE_S` and its
model point table, and the tests regenerate it and compare, so no row is typed by hand.
Points 1 to 14 are the twins of :mod:`~.KLV_DE_S`'s fourteen points, thirteen issued at the
valuation date and one fourteen years in force; points 15 to 25 are S points restated in
force at a later month, each opened with the state S carries into that month; and points 26
and 27 are S points issued three and seven months after the valuation date.

**Verification.** On the thirteen new-business twins every cell this model shares with
:mod:`~.KLV_DE_S` agrees with it in every month and every policy year of the frame, so the
twenty-five-year worked example ``tests/test_kapitallebensversicherung_de.py`` asserts holds
here too, with no number restated. ``tests/test_kapitallebensversicherung_de_sec.py``
splices: an S point restated in force at month ``d``, with expenses held level and the
declaration's path moved to the valuation date, continues the S projection from ``d`` on,
cell by cell; and a point issued ``k`` months late is the S projection ``k`` months on.

Example:

    >>> import modelx as mx
    >>> model = mx.read_model("products/kapitallebensversicherung/KLV_DE_SEC")
    >>> model.Projection[9].result_cf()      # the tenth row: model point 10, in force
    >>> model.Projection[9].result_surplus()
"""

from modelx.serialize.jsonvalues import *

_name = "KLV_DE_SEC"

_allow_none = False

_spaces = [
    "Data",
    "Projection"
]
