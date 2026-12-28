# modelx: pseudo-python
# This file is part of a modelx model.
# It can be imported as a Python module, but functions defined herein
# are model formulas and may not be executable as standard Python.

"""In-force reference liability cash flow model for the Berufsunfaehigkeitsversicherung.

:mod:`~.BU_DE_SEC` projects the policy :mod:`~.BU_DE_S` projects — a German standalone
occupational-disability contract: a monthly *BU-Rente* while the insured is
*berufsunfaehig*, a *Beitragsbefreiung* for the same period, and nothing at all otherwise —
from a **valuation date** at which the policies of a model point may be in every state the
contract has. A model point may be a group of policies already in force at that date, one
issued at it, or one to be issued in the ten years after it, as in lifelib's
``basiclife/BasicTerm_SE``, which extends ``basiclife/BasicTerm_S`` the same way. Its
formulas are the executable counterpart of
``products/berufsunfaehigkeit/technical-notes.md``, and
``products/berufsunfaehigkeit/model-sec.md`` explains what running in force changes. What
makes this the German BU model — a multi-state chain with a return arc three months long, a
premium quoted as two numbers, and a premium weighted by those who pay it — is
:mod:`~.BU_DE_S`'s, and is argued there.

**Spaces.** The model contains two:

:mod:`~.BU_DE_SEC.Data`
    Reads the six assumption CSVs it shares with :mod:`~.BU_DE_S`, its own model point
    table and the two companions that hold the claims of the policies in force, and holds
    their filename References. It takes no parameters, so each file is read **once per
    model**. It hands the projection what the files hold as numpy vectors and arrays of
    numbers, one element per model point or per key.

:mod:`~.BU_DE_SEC.Projection`
    The by-policy projection, parameterized by ``idx``, the position of a model point in
    the ``Data`` vectors, as ``basiclife.BasicTerm_SC`` is: ``Projection[0]`` is an
    ItemSpace projecting the table's first row, model point 1, and its ``point_id()`` is
    that label. It reaches the inputs through its ``data`` Reference, which resolves to
    the single :mod:`~.BU_DE_SEC.Data` Space.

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
proj_len() - 1``, where ``proj_len()`` counts the months from the valuation date to the end
of the *Versicherungsdauer*. ``duration_mth(t)`` counts the months the policy has been in
force, ``duration_mth_init() + t`` from the model point's ``duration_mth``, and the contract
runs on it: ``policy_year(t) = duration_mth(t) // 12 + 1`` and ``age(t) = entry_age() +
duration_mth(t) // 12``, and through them the *Beitragsdynamik*, every decrement, the
*Leistungsendalter* and the end of cover, and the instalment cycle. Premium, the surplus
credit, administration expense, the *BU-Rente* and the claim-maintenance cost fall at the
**start** of the month; every state transition and the claim-assessment cost at the **end**
of it.

What the policies in force bring with them is read from the inputs: the guaranteed
*Bruttobeitrag* struck when they were written, the *Ratenzahlungszuschlag* on it and the
share of it the policy year under way is billed; and where they are, the share that is
*aktiv*, the share in claim at each claim duration and the share in each month of the § 174
run-off, each with the *BU-Rente* it is on. Today's basis strikes the tariff of new business
and moves no premium already guaranteed; its *Beitragsverrechnung* reaches a policy in force
at its next anniversary; and its rates and its costs project every policy, in force as new.

**What is sourced and what is not.** The contractual mechanics are sourced, as
:mod:`~.BU_DE_S` cites them, and **every level is a standardization**: the DAV 1997 tables
and DAV 2008 T are the property of the Deutsche Aktuarvereinigung and are cited by name
rather than redistributed, and no German insurer publishes a BU charge structure, lapse rate
or rate card. **This model is a mechanics demonstration, not a pricing or reserving
result.** Replace the decrement, charge and premium bases with company data before drawing
any conclusion from the output.

**Model points.** ``model_point_table_sec.csv`` and the two companions,
``inforce_claims_sec.csv`` and ``inforce_runoff_sec.csv``, are generated from
:mod:`~.BU_DE_S` and its model point table, and the tests regenerate them and compare, so no
row is typed by hand. Points 1 to 13 are the twins of :mod:`~.BU_DE_S`'s thirteen points,
eleven issued at the valuation date, one fifteen years in force and one in claim; points 14
to 22 are S points restated in force at a later month, each opened with the state S carries
into that month; and points 23 and 24 are S points issued three and seven months after the
valuation date.

**Verification.** On the eleven new-business twins every cell this model shares with
:mod:`~.BU_DE_S` agrees with it in every month of the frame and every month of the pricing
run, so the worked example ``tests/test_berufsunfaehigkeit_de.py`` asserts holds here too,
with no number restated. ``tests/test_berufsunfaehigkeit_de_sec.py`` splices: an S point
restated in force at month ``d`` continues the S projection from ``d`` on, cell by cell; and
a point issued ``k`` months late is the S projection ``k`` months on.

Example:

    >>> import modelx as mx
    >>> model = mx.read_model("products/berufsunfaehigkeit/BU_DE_SEC")
    >>> model.Projection[6].result_cf()      # the seventh row: model point 7, in claim
    >>> model.Projection[6].result_states()
"""

from modelx.serialize.jsonvalues import *

_name = "BU_DE_SEC"

_allow_none = False

_spaces = [
    "Data",
    "Projection"
]
