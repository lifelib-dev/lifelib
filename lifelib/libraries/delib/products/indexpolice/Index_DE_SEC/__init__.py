# modelx: pseudo-python
# This file is part of a modelx model.
# It can be imported as a Python module, but functions defined herein
# are model formulas and may not be executable as standard Python.

"""In-force reference liability cash flow model for the German *Indexpolice*.

:mod:`~.Index_DE_SEC` projects the policy :mod:`~.Index_DE_S` projects — a deferred private
annuity whose capital sits in the insurer's *Sicherungsvermögen* under a guarantee, and
whose declared *Überschuss* the policyholder may have spent each year on one year of index
participation instead of credited as interest, up to *Rentenbeginn* — from a **valuation
date** rather than from issue. A model point may be a policy already in force at that date,
one issued at it, or one to be issued in the ten years after it, as in lifelib's
``basiclife/BasicTerm_SE``, which extends ``basiclife/BasicTerm_S`` the same way. Its
formulas are the executable counterpart of ``products/indexpolice/technical-notes.md``, and
``products/indexpolice/model-sec.md`` explains what running in force changes. What makes
this the *Indexpolice* model — capital that cannot fall with the index, a year of capped
months floored once at its end, one budget that is spent or credited, and credits that are
locked in — is :mod:`~.Index_DE_S`'s, and is argued there.

**Spaces.** The model contains two:

:mod:`~.Index_DE_SEC.Data`
    Reads the seven assumption CSVs it shares with :mod:`~.Index_DE_S` and its own model
    point table, and holds their filename References. It takes no parameters, so each file
    is read **once per model**. It hands the projection what the files hold as numpy
    vectors and arrays of numbers, one element per model point or per key.

:mod:`~.Index_DE_SEC.Projection`
    The by-policy projection, parameterized by ``idx``, the position of a model point in
    the ``Data`` vectors, as ``basiclife.BasicTerm_SC`` is: ``Projection[0]`` is an
    ItemSpace projecting the table's first row, model point 1, and its ``point_id()`` is
    that label. It reaches the inputs through its ``data`` Reference, which resolves to
    the single :mod:`~.Index_DE_SEC.Data` Space.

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

**Projection basis.** Monthly steps over an annual contract, on two clocks. ``t`` counts
months from the valuation date, 0-based, as ``basiclife/BasicTerm_SE`` counts them: ``t =
0`` is the valuation month for every model point, however old the policy, and the frame runs
``t = 0, 1, ..., proj_len() - 1``, where ``proj_len()`` counts the months from the valuation
date to *Rentenbeginn*. ``duration_mth(t)`` counts the policy months from issue,
``duration_mth_init() + t`` from the model point's ``duration_mth``, and the contract runs
on it. What the contract does once a year takes the 0-based policy year ``k``: the premium
and its charges, the account, the *Indexjahr*, the ledger of credits and the three benefits.
What happens in a month takes ``t``: the count, the decrements, the claims and the expenses.

What belongs to a date rather than to a policy runs on ``t``: the monthly index path, the
same for every policy whatever month of its *Indexjahr* it is in; the Cap, the Quote and the
*Überschussanteilsatz*, which an *Indexjahr* takes from the year after the valuation date it
begins in; and expense inflation, so that the maintenance expense is in valuation-date
euros.

What a policy in force brings with it is read from its model point: its account, the same on
the five-year spread of the acquisition cost, its ledger of credits and the premiums paid,
each as month 0 opens on it; and the *Ratenzahlungszuschlag* and the acquisition charge it
was written with. A policy valued part-way through a policy year brings the terms of the
*Indexjahr* under way too, its base, its election, its declared surplus and its Cap or
Quote, and what its months behind month 0 have given. That year's credit is then struck on
all twelve months, and what is elected or declared today reaches the policy at its next
anniversary.

**What is sourced and what is not.** The mechanics are cited to the statutes that govern
them, as :mod:`~.Index_DE_S` cites them, and **no level is sourced at all**: every Cap,
Quote, surplus rate, charge and lapse rate is **[std]** with a stated rationale, and the
DAV tables (DAV 2008 T, DAV 2004 R) are cited by name and never shipped. **This model is a
mechanics demonstration, not a pricing or reserving result.** Replace the decrement, charge
and index tables with company data before drawing any conclusion from the output.

**Model points.** ``model_point_table_sec.csv`` is generated from :mod:`~.Index_DE_S` and
its model point table, and the tests regenerate it and compare, so no row is typed by hand.
Points 1 to 13 are the twins of :mod:`~.Index_DE_S`'s thirteen points, eleven issued at the
valuation date and two in force at a policy anniversary; points 14 to 23 are S points
restated in force at a later month, nine of the ten part-way through an *Indexjahr*, each
opened with the state S carries into that month; and points 24 and 25 are S points issued
three and seven months after the valuation date.

**Verification.** On the eleven new-business twins every cell this model shares with
:mod:`~.Index_DE_S` agrees with it at every argument the S model evaluates in its sweep, so
the worked example ``tests/test_indexpolice_de.py`` asserts holds here too, with no number
restated. ``tests/test_indexpolice_de_sec.py`` splices: an S point restated in force at
month ``d`` continues the S projection from ``d`` on, cell by cell; and a point issued ``k``
months late is the S projection ``k`` months on.

Example:

    >>> import modelx as mx
    >>> model = mx.read_model("products/indexpolice/Index_DE_SEC")
    >>> model.Projection[7].result_cf()      # the eighth row: model point 8, in force
    >>> model.Projection[7].result_index()
"""

from modelx.serialize.jsonvalues import *

_name = "Index_DE_SEC"

_allow_none = False

_spaces = [
    "Data",
    "Projection"
]
