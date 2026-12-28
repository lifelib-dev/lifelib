# modelx: pseudo-python
# This file is part of a modelx model.
# It can be imported as a Python module, but functions defined herein
# are model formulas and may not be executable as standard Python.

"""In-force reference liability cash flow model for the German Pflegerentenversicherung.

:mod:`~.Pflege_DE_SEC` projects the policy :mod:`~.Pflege_DE_S` projects — a German private
long-term-care annuity: a *Pflegerente* graded by the five *Pflegegrade* of §§ 14, 15 SGB
XI, with a full *Beitragsbefreiung* while it is paid, to a terminal age of 110 — from a
**valuation date** at which the policies of a model point may be in every state the contract
has. A model point may be a group of policies already in force at that date, one issued at
it, or one to be issued in the ten years after it, as in lifelib's
``basiclife/BasicTerm_SE``, which extends ``basiclife/BasicTerm_S`` the same way. Its
formulas are the executable counterpart of
``products/pflegerentenversicherung/technical-notes.md``, and
``products/pflegerentenversicherung/model-sec.md`` explains what running in force changes.
What makes this the *Pflegerente* model — a benefit weighted grade by grade on a multi-state
ledger, mortality that rises with the grade that pays most, and a premium struck on
first-order bases the projection does not use — is :mod:`~.Pflege_DE_S`'s, and is argued
there.

**Spaces.** The model contains two:

:mod:`~.Pflege_DE_SEC.Data`
    Reads the eight assumption CSVs it shares with :mod:`~.Pflege_DE_S`, its own model point
    table and the companion that holds the policies in force inside the *Karenzzeit*, and
    holds their filename References. It takes no parameters, so each file is read **once per
    model**. It hands the projection what the files hold as numpy vectors and arrays of
    numbers, one element per model point or per key.

:mod:`~.Pflege_DE_SEC.Projection`
    The by-policy projection, parameterized by ``idx``, the position of a model point in
    the ``Data`` vectors, as ``basiclife.BasicTerm_SC`` is: ``Projection[0]`` is an
    ItemSpace projecting the table's first row, model point 1, and its ``point_id()`` is
    that label. It reaches the inputs through its ``data`` Reference, which resolves to
    the single :mod:`~.Pflege_DE_SEC.Data` Space.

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
proj_len() - 1``, where ``proj_len()`` counts the months from the valuation date to the
terminal age. ``duration_mth(t)`` counts the months the policy has been in force,
``duration_mth_init() + t`` from the model point's ``duration_mth``, and the contract runs
on it: ``policy_year(t) = duration_mth(t) // 12 + 1`` and ``age(t) = age_at_entry() +
duration_mth(t) // 12``, and through them every rate, the end of the premium term and the
end of cover, with the *Wartezeit*, the instalment cycle and the premiums paid to date. The
*Beitrag*, the *Pflegerente* and the expenses fall at the **start** of the month;
transitions act over it; surrender and death benefits fall at its **end**. Expense inflation
alone runs on ``t``, so the administration and claims costs are in valuation-date euros.

What the policies in force bring with them is read from the inputs: the guaranteed *Beitrag*
and the *Beiträge* paid so far; and where they are, the share that is active, the share paid
at each *Pflegegrad* with what the *Leistungsdynamik* has made of its annuity, and the share
in each month of the *Karenzzeit*. Today's basis strikes the tariff of new business; it
moves no guaranteed premium already written.

**What is sourced and what is not.** The contractual mechanics are sourced, as
:mod:`~.Pflege_DE_S` cites them, and **every biometric rate, every charge, every lapse rate
and the premium itself is a standardization**: DAV 2008 P, the German market's multi-state
*Pflegetafel*, is the property of the Deutsche Aktuarvereinigung and is cited by name rather
than redistributed. **This model is a mechanics demonstration, not a pricing or reserving
result.** Replace the decrement, expense and surrender tables with company data before
drawing any conclusion from the output.

**Model points.** ``model_point_table_sec.csv`` and its companion,
``inforce_karenz_sec.csv``, are generated from :mod:`~.Pflege_DE_S` and its model point
table, and the tests regenerate them and compare, so no row is typed by hand. Points 1 to 14
are the twins of :mod:`~.Pflege_DE_S`'s fourteen points, twelve issued at the valuation
date, one twenty years in force and one in claim; points 15 to 23 are S points restated in
force at a later month, each opened with the state S carries into that month; and points 24
and 25 are S points issued three and five months after the valuation date.

**Verification.** On the twelve new-business twins every cell this model shares with
:mod:`~.Pflege_DE_S` agrees with it at every argument the S model evaluates in its sweep, so
the worked example ``tests/test_pflegerentenversicherung_de.py`` asserts holds here too,
with no number restated. ``tests/test_pflegerentenversicherung_de_sec.py`` splices: an S
point restated in force at month ``d`` continues the S projection from ``d`` on, cell by
cell; and a point issued ``k`` months late is the S projection ``k`` months on.

Example:

    >>> import modelx as mx
    >>> model = mx.read_model("products/pflegerentenversicherung/Pflege_DE_SEC")
    >>> model.Projection[11].result_cf()     # the twelfth row: model point 12, in claim
    >>> model.Projection[11].result_states()
"""

from modelx.serialize.jsonvalues import *

_name = "Pflege_DE_SEC"

_allow_none = False

_spaces = [
    "Data",
    "Projection"
]
