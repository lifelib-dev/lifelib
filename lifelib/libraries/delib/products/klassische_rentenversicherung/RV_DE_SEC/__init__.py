# modelx: pseudo-python
# This file is part of a modelx model.
# It can be imported as a Python module, but functions defined herein
# are model formulas and may not be executable as standard Python.

"""In-force reference liability cash flow model for the klassische aufgeschobene private
Rentenversicherung.

:mod:`~.RV_DE_SEC` projects the policy :mod:`~.RV_DE_S` projects — the German Schicht-3
deferred annuity written on the general account, whose premiums accumulate in a
*Deckungskapital* at the contract's own *Rechnungszins* with a declared
*Überschussbeteiligung* beside it, and whose capital converts at the *Rentenbeginn* into a
lifelong monthly *Rente* or is taken as a lump sum — from a **valuation date** rather than
from issue. A model point may be a policy already in force at that date, in its
*Aufschubzeit*, paid up, or with its annuity in payment; one issued at it; or one to be
issued in the ten years after it, as in lifelib's ``basiclife/BasicTerm_SE``, which extends
``basiclife/BasicTerm_S`` the same way. Its formulas are the executable counterpart of
``products/klassische_rentenversicherung/technical-notes.md``, and
``products/klassische_rentenversicherung/model-sec.md`` explains what running in force
changes. What makes this the German model — a declared rate that contains the guarantee, a
*Rechnungszins* that is the contract's own, a conversion at the higher of two
*Rentenfaktoren* and a *Rentengarantiezeit* that is paid to the dead — is
:mod:`~.RV_DE_S`'s, and is argued there.

**Spaces.** The model contains two:

:mod:`~.RV_DE_SEC.Data`
    Reads the seven assumption CSVs it shares with :mod:`~.RV_DE_S` and its own model point
    table, and holds their filename References. It takes no parameters, so each file is read
    **once per model**. It hands the projection what the files hold as numpy vectors and
    arrays of numbers, one element per model point or per key.

:mod:`~.RV_DE_SEC.Projection`
    The by-policy projection, parameterized by ``idx``, the position of a model point in
    the ``Data`` vectors, as ``basiclife.BasicTerm_SC`` is: ``Projection[0]`` is an
    ItemSpace projecting the table's first row, model point 1, and its ``point_id()`` is
    that label. It reaches the inputs through its ``data`` Reference, which resolves to
    the single :mod:`~.RV_DE_SEC.Data` Space.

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

**Projection basis.** Monthly steps over an annual product, on two clocks. ``t`` counts
months from the valuation date, 0-based, as ``basiclife/BasicTerm_SE`` counts them:
``t = 0`` is the valuation month for every model point, however old the policy, and the
frame runs ``t = 0, 1, ..., proj_len() - 1``, where ``proj_len()`` counts the months from
the valuation date to the terminal age. ``duration_mth(t)`` counts policy months from issue,
``duration_mth_init() + t`` from the model point's ``duration_mth``, and the contract runs
on it: the *Rentenbeginn* at policy month ``12 aufschub_y``, the *Rentengarantiezeit* after
it, and the policy year ``duration(t) = duration_mth(t) // 12``. The annual account takes
``k``, that 0-based policy year from issue, as in :mod:`~.RV_DE_S`: the premium and its
charges, the two accounts, the § 169 value, the surrender value, the death benefit and the
*Überschussrente*. The declared rate and the improving mortality are read at the calendar
year ``issue_year + k``, which is the contract's own calendar. Expense inflation alone runs
on ``t``, so the administration cost is in valuation-date euros.

What a policy in force brings with it is read from its model point: its two accounts, the
premiums paid, the acquisition charge met and the § 169 difference; the acquisition charge
and the *Ratenzahlungszuschlag* it was written with; and, once the annuity is in payment,
the guaranteed annuity struck at the *Rentenbeginn*, the *Überschussrente* granted beside it
in its two parts, and the number of annuities the *Rentengarantiezeit* pays. Today's
*Rentenfaktor* converts the policies still waiting and moves no annuity already struck;
today's surplus scale reaches an annuity in payment at its next anniversary.

**What is sourced and what is not.** The contractual mechanics are sourced, as
:mod:`~.RV_DE_S` cites them, and **every level is a standardization**: no
*Rentenfaktor*, declared rate, charge, expense or behavioural rate was established for this
product at any German carrier, and the DAV 2004 R tables are cited by name rather than
redistributed. **This model is a mechanics demonstration, not a pricing or reserving
result.** Replace the decrement, charge and rate tables with company data before drawing any
conclusion from the output.

**Model points.** ``model_point_table_sec.csv`` is generated from :mod:`~.RV_DE_S` and its
model point table, and the tests regenerate it and compare, so no row is typed by hand.
Points 1 to 14 are the twins of :mod:`~.RV_DE_S`'s fourteen points, twelve issued at the
valuation date and two in force, twenty and eight years old; points 15 to 23 are S points
restated in force at a later month, six in their *Aufschubzeit* and three with the annuity
in payment, each opened with the state S carries into that month; and points 24 and 25 are S
points issued five and thirteen months after the valuation date.

**Verification.** On the twelve new-business twins every cell this model shares with
:mod:`~.RV_DE_S` agrees with it in every month and policy year of the frame, so the worked
example ``tests/test_klassische_rentenversicherung_de.py`` asserts holds here too, with no
number restated. ``tests/test_klassische_rentenversicherung_de_sec.py`` splices: an S point
restated in force at month ``d`` continues the S projection from ``d`` on, cell by cell; and
a point issued ``k`` months late is the S projection ``k`` months on.

Example:

    >>> import modelx as mx
    >>> model = mx.read_model("products/klassische_rentenversicherung/RV_DE_SEC")
    >>> model.Projection[5].result_cf()      # the sixth row: model point 6, in force
    >>> model.Projection[5].result_pols()    # its accounts, by policy year
"""

from modelx.serialize.jsonvalues import *

_name = "RV_DE_SEC"

_allow_none = False

_spaces = [
    "Data",
    "Projection"
]
