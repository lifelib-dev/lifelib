# modelx: pseudo-python
# This file is part of a modelx model.
# It can be imported as a Python module, but functions defined herein
# are model formulas and may not be executable as standard Python.

"""In-force reference liability cash flow model for the German Risikolebensversicherung.

:mod:`~.RLV_DE_SEC` projects the policy :mod:`~.RLV_DE_S` projects — a German standalone
term assurance: the *Versicherungssumme* paid as a *Todesfallleistung* on death inside the
*Versicherungsdauer*, nothing at all otherwise, against a guaranteed *Bruttobeitrag* of
which the policyholder is billed the *Zahlbeitrag*, the *Bruttobeitrag* less the declared
*Beitragsverrechnung* — from a **valuation date** rather than from issue. A model point may
be a policy already in force at that date, one issued at it, or one to be issued in the ten
years after it, as in lifelib's ``basiclife/BasicTerm_SE``, which extends
``basiclife/BasicTerm_S`` the same way. Its formulas are the executable counterpart of
``products/risikolebensversicherung/technical-notes.md``, and
``products/risikolebensversicherung/model-sec.md`` explains what running in force changes.
What makes this the German model — two premium streams, a unisex tariff over a projection
that is not, and no cash value anywhere — is :mod:`~.RLV_DE_S`'s, and is argued there.

**Spaces.** The model contains two:

:mod:`~.RLV_DE_SEC.Data`
    Reads the five assumption CSVs it shares with :mod:`~.RLV_DE_S` and its own model
    point table, and holds their filename References. It takes no parameters, so each file
    is read **once per model**. It hands the projection what the files hold as numpy
    vectors and arrays of numbers, one element per model point or per key.

:mod:`~.RLV_DE_SEC.Projection`
    The by-policy projection, parameterized by ``idx``, the position of a model point in
    the ``Data`` vectors, as ``basiclife.BasicTerm_SC`` is: ``Projection[0]`` is an
    ItemSpace projecting the table's first row, model point 1, and its ``point_id()`` is
    that label. It reaches the inputs through its ``data`` Reference, which resolves to
    the single :mod:`~.RLV_DE_SEC.Data` Space.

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
runs on it: ``duration(t) = duration_mth(t) // 12``, ``policy_year(t) = duration(t) + 1``
and ``age(t) = issue_age() + duration(t)``, and through them the *Versicherungssumme*
schedule, the *Nachversicherungsgarantie*, the § 161 window, the *Beitragszahlungsdauer*,
the lapse table and the instalment cycle. Expense inflation alone runs on ``t``, so the
administration charge is in valuation-date euros.

What a policy in force brings with it is read from its model point: the guaranteed
*Bruttobeitrag* struck when it was written, the share of it the declaration can return, the
*Zahlbeitrag* it was billed before the valuation date and the lapses its cohort has already
borne. Today's References strike the tariff of new business and set today's declaration;
they move no guaranteed premium already written.

**What is sourced and what is not.** The contractual mechanics are sourced, as
:mod:`~.RLV_DE_S` cites them, and **every price, charge, margin and behavioural level is a
standardization**: no German insurer publishes them for this product, and the DAV 2008 T
tables are cited by name rather than redistributed. **This model is a mechanics
demonstration, not a pricing or reserving result.** Replace the decrement and rate tables
with company data, and the charge parameters with a real tariff's, before drawing any
conclusion from the output.

**Model points.** ``model_point_table_sec.csv`` is generated from :mod:`~.RLV_DE_S` and its
model point table, and the tests regenerate it and compare, so no row is typed by hand.
Points 1 to 14 are the twins of :mod:`~.RLV_DE_S`'s fourteen points, thirteen issued at the
valuation date and one twelve years in force; points 15 to 21 are S points restated in force
at a later month, each opened with the state S carries into that month; and points 22 and 23
are S points issued three and seven months after the valuation date.

**Verification.** On the thirteen new-business twins every cell this model shares with
:mod:`~.RLV_DE_S` agrees with it at every argument the S model evaluates in its sweep, so
the twenty-five-year worked example ``tests/test_risikolebensversicherung_de.py`` asserts
holds here too, with no number restated. ``tests/test_risikolebensversicherung_de_sec.py``
splices: an S point restated in force at month ``d`` continues the S projection from ``d``
on, cell by cell; and a point issued ``k`` months late is the S projection ``k`` months on.

Example:

    >>> import modelx as mx
    >>> model = mx.read_model("products/risikolebensversicherung/RLV_DE_SEC")
    >>> model.Projection[7].result_cf()      # the eighth row: model point 8, in force
    >>> model.Projection[7].result_pols()
"""

from modelx.serialize.jsonvalues import *

_name = "RLV_DE_SEC"

_allow_none = False

_spaces = [
    "Data",
    "Projection"
]
