# modelx: pseudo-python
# This file is part of a modelx model.
# It can be imported as a Python module, but functions defined herein
# are model formulas and may not be executable as standard Python.

"""In-force reference liability cash flow model for the German Basisrente, Schicht 1.

:mod:`~.Basis_DE_SEC` projects the policy :mod:`~.Basis_DE_S` projects — a certified
*Basisrentenvertrag* on the general account: a deferred lifelong annuity whose
*Aufschubphase* builds a *Deckungskapital* and whose *Rentenphase* pays a monthly annuity
struck through a *Rentenfaktor* — from a **valuation date** rather than from an anniversary
of the policy. A model point may be a block already in force at that date, in any month of
any policy year, paying, *beitragsfrei* or in payment; one issued at it; or one to be issued
in the ten years after it, as in lifelib's ``basiclife/BasicTerm_SE``, which extends
``basiclife/BasicTerm_S`` the same way. Its formulas are the executable counterpart of
``products/basisrente/technical-notes.md``, and ``products/basisrente/model-sec.md``
explains what running in force changes. What makes this the German model — the five
prohibitions and the surrender value they rule out, a *Beitragsfreistellung* that is not a
lapse, a declared rate that is the whole credited rate, a conversion on a basis that is not
the projection's — is :mod:`~.Basis_DE_S`'s, and is argued there.

**Spaces.** The model contains two:

:mod:`~.Basis_DE_SEC.Data`
    Reads the six assumption CSVs it shares with :mod:`~.Basis_DE_S` and its own model
    point table, and holds their filename References. It takes no parameters, so each file
    is read **once per model**. It hands the projection what the files hold as numpy
    vectors and arrays of numbers, one element per model point or per key.

:mod:`~.Basis_DE_SEC.Projection`
    The by-policy projection, parameterized by ``idx``, the position of a model point in
    the ``Data`` vectors, as ``basiclife.BasicTerm_SC`` is: ``Projection[0]`` is an
    ItemSpace projecting the table's first row, model point 1, and its ``point_id()`` is
    that label. It reaches the inputs through its ``data`` Reference, which resolves to
    the single :mod:`~.Basis_DE_SEC.Data` Space.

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

**Projection basis.** Monthly steps on two clocks. ``t`` counts months from the valuation
date, 0-based, as ``basiclife/BasicTerm_SE`` counts them: ``t = 0`` is the valuation month
for every model point, however old the policy, and the frame runs ``t = 0, 1, ...,
proj_len() - 1``, to the end of the mortality table. ``duration_mth(t)`` counts the months
the policy has been in force, ``duration_mth_init() + t`` from the model point's
``duration_mth``, and the contract runs on it: ``duration(t) = duration_mth(t) // 12`` and
``age(t) = entry_age() + duration(t)``. What the contract states a *Versicherungsjahr* — the
*Beitrag*, the *Zuzahlung*, the charges, the credited rate, the *Deckungskapital*, the
*Überschussrente* — takes the policy year ``y``, the policy years completed when it begins,
0 in the first. Two things run on the valuation clock instead, for every point alike:
inflation, so that the unit costs are in valuation-date euros, and the declared surplus,
whose path starts at the valuation date.

What a policy in force brings with it is read from its model point: the share of its block
that is *beitragsfrei*, the *Deckungskapital* of a paying policy and of a paid-up one, the
annuity in payment, the annuities running on in the *Rentengarantiezeit*, and the two
factors of the tariff it was written on. Today's tables strike the factors of new business
and set today's declaration; they move nothing already guaranteed.

**What is sourced and what is not.** The contractual mechanics are cited, as
:mod:`~.Basis_DE_S` cites them, and **every charge, every behavioural rate and both
*Rentenfaktoren* are standardizations**: no carrier's Basisrente terms were reached. DAV
2004 R is cited by name rather than redistributed, and ``mort_table.csv`` is a shaped proxy.
**This model is a mechanics demonstration, not a pricing or reserving result.** Replace the
decrement, charge and surplus tables with company data before drawing any conclusion from
the output.

**Model points.** ``model_point_table_sec.csv`` is generated from :mod:`~.Basis_DE_S` and
its model point table, and the tests regenerate it and compare, so no row is typed by hand.
Points 1 to 13 are the twins of :mod:`~.Basis_DE_S`'s thirteen points, ten issued at the
valuation date and three in force, one paying, one *beitragsfrei* and one in payment; points
14 to 22 are S points restated in force at a later month, each opened with the state S
carries into that month; and points 23 and 24 are S points issued three and seven months
after the valuation date.

**Verification.** On the ten new-business twins every cell this model shares with
:mod:`~.Basis_DE_S` agrees with it in every month and year of the frame, so the worked
example ``tests/test_basisrente_de.py`` asserts holds here too, with no number restated.
``tests/test_basisrente_de_sec.py`` splices: an S point restated in force at month ``d``
continues the S projection from ``d`` on, cell by cell; and a point issued ``k`` months late
is the S projection ``k`` months on.

Example:

    >>> import modelx as mx
    >>> model = mx.read_model("products/basisrente/Basis_DE_SEC")
    >>> model.Projection[13].result_cf()     # the fourteenth row: model point 14, in force
    >>> model.Projection[13].result_pols()
"""

from modelx.serialize.jsonvalues import *

_name = "Basis_DE_SEC"

_allow_none = False

_spaces = [
    "Data",
    "Projection"
]
