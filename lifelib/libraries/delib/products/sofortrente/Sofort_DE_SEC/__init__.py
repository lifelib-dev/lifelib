# modelx: pseudo-python
# This file is part of a modelx model.
# It can be imported as a Python module, but functions defined herein
# are model formulas and may not be executable as standard Python.

"""In-force reference liability cash flow model for the German Sofortrente.

:mod:`~.Sofort_DE_SEC` projects the contract :mod:`~.Sofort_DE_S` projects — a German
*sofortbeginnende private Rentenversicherung*: one *Einmalbeitrag* in, and a *garantierte
Rente* out until death, floored by a *Rentengarantiezeit* or a *Kapitalrückgewähr*, lifted
by a declared *Überschussrente*, and extended past the annuitant's death by a
*Hinterbliebenenrente* where one was bought — from a **valuation date** rather than from
*Vertragsbeginn*. A model point may be a contract already in force at that date, one issued
at it, or one to be issued in the ten years after it, as in lifelib's
``basiclife/BasicTerm_SE``, which extends ``basiclife/BasicTerm_S`` the same way. Its
formulas are the executable counterpart of ``products/sofortrente/technical-notes.md``, and
``products/sofortrente/model-sec.md`` explains what running in force changes. What makes
this the payout model — no behaviour to assume, a guarantee period that is a certain floor
and not a second stream, a generational mortality surface under a unisex tariff — is
:mod:`~.Sofort_DE_S`'s, and is argued there.

**Spaces.** The model contains two:

:mod:`~.Sofort_DE_SEC.Data`
    Reads the four assumption CSVs it shares with :mod:`~.Sofort_DE_S` and its own model
    point table, and holds their filename References. It takes no parameters, so each file
    is read **once per model**. It hands the projection what the files hold as numpy
    vectors and arrays of numbers, one element per model point or per key.

:mod:`~.Sofort_DE_SEC.Projection`
    The by-policy projection, parameterized by ``idx``, the position of a model point in
    the ``Data`` vectors, as ``basiclife.BasicTerm_SC`` is: ``Projection[0]`` is an
    ItemSpace projecting the table's first row, model point 1, and its ``point_id()`` is
    that label. It reaches the inputs through its ``data`` Reference, which resolves to
    the single :mod:`~.Sofort_DE_SEC.Data` Space.

The split matters for more than tidiness. Because ``Projection`` is parameterized, every
``Projection[N]`` is a separate ItemSpace with its own cells cache; readers placed there
would re-read every file for every contract. In ``Data`` they are evaluated once, however
many contracts are projected.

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
for every model point, however old the contract, and the frame runs ``t = 0, 1, ...,
proj_len() - 1``, where ``proj_len()`` counts the months from the valuation date to the
contract's last: the end of the annuitant's horizon, of the guarantee period or of the
second life's horizon, whichever is latest. ``duration_mth(t)`` is the policy month whose
events month ``t`` holds, ``duration_mth_init() + t`` from the model point's
``duration_mth``, the policy months begun before the valuation date; and the contract runs
on it: the *Aufschubzeit*, the instalment calendar, the *Rentengarantiezeit*, the
instalments already paid, the anniversaries the *Überschussrente* steps at, and the attained
ages that key the mortality surface. Expense inflation alone runs on ``t``, and inflates the
maintenance and the payment run from the valuation date.

What a contract in force brings with it is read from its model point: the *garantierte
Rente* it was written at, the *Überschussrente* it has been granted, and the survival of
each of its lives. Today's tariff strikes the annuity of new business alone, and today's
scale sets the surplus declared from the next policy anniversary on: neither moves an
annuity already written or granted. The second-order mortality and the expenses are today's
on every contract.

**What is sourced and what is not.** The mechanics are sourced, as :mod:`~.Sofort_DE_S`
cites them, and **every level is a standardization**: no annuity rate, charge, surplus
declaration or portfolio mix was established at any insurer, and the DAV 2004 R tables are
cited by name rather than redistributed. **This model is a mechanics demonstration, not a
pricing or reserving result.** Replace the decrement, charge and surplus tables with company
data before drawing any conclusion from the output.

**Model points.** ``model_point_table_sec.csv`` is generated from :mod:`~.Sofort_DE_S` and
its model point table, and the tests regenerate it and compare, so no row is typed by hand.
Points 1 to 14 are the twins of :mod:`~.Sofort_DE_S`'s fourteen points, thirteen issued at
the valuation date and one thirteen years in force; points 15 to 23 are S points restated in
force at a later month, each opened with the state S carries into that month; and points 24
and 25 are S points issued four and seven months after the valuation date.

**Verification.** On the thirteen new-business twins every cell this model shares with
:mod:`~.Sofort_DE_S` agrees with it in every month of the frame, so the worked example
``tests/test_sofortrente_de.py`` asserts holds here too, with no number restated.
``tests/test_sofortrente_de_sec.py`` splices: with expense inflation switched off, which
the two models count from different dates, an S point restated in force at month ``d``
continues the S projection from ``d`` on, cell by cell, and a point issued ``k`` months late
is the S projection ``k`` months on.

Example:

    >>> import modelx as mx
    >>> model = mx.read_model("products/sofortrente/Sofort_DE_SEC")
    >>> model.Projection[9].result_cf()      # the tenth row: model point 10, in force
    >>> model.Projection[9].result_pols()
"""

from modelx.serialize.jsonvalues import *

_name = "Sofort_DE_SEC"

_allow_none = False

_spaces = [
    "Data",
    "Projection"
]
