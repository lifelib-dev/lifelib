# modelx: pseudo-python
# This file is part of a modelx model.
# It can be imported as a Python module, but functions defined herein
# are model formulas and may not be executable as standard Python.

"""In-force reference liability model for the German fondsgebundene Rentenversicherung.

:mod:`~.FRV_DE_SEC` projects the contract :mod:`~.FRV_DE_S` projects — a German unit-linked
deferred private annuity, Schicht 3, single life, one fund, no *Beitragsgarantie*, over the
*Aufschubzeit* only: at the end of the last month the units are cancelled, the
*Fondsguthaben* is converted at the *Rentenfaktor* and the contract leaves the model — from
a **valuation date** rather than from issue. A model point may be a policy already in force
at that date, one issued on it, or one to be issued in the ten years after it, as in
lifelib's ``basiclife/BasicTerm_SE``, which extends ``basiclife/BasicTerm_S`` the same way.
Its formulas are the executable counterpart of
``products/fondsgebundene_rentenversicherung/technical-notes.md``, and
``products/fondsgebundene_rentenversicherung/model-sec.md`` explains what running in force
changes. What makes this the unit-linked model — the insurer guarantees the number of units
and not their value, ``net_cf`` is the non-unit stream, and the *Risikobeitrag* is priced on
one mortality basis while the lives leave on another — is :mod:`~.FRV_DE_S`'s, and is argued
there.

**Spaces.** The model contains two:

:mod:`~.FRV_DE_SEC.Data`
    Reads the five assumption CSVs it shares with :mod:`~.FRV_DE_S` and its own model
    point table, and holds their filename References. It takes no parameters, so each file
    is read **once per model**. It hands the projection what the files hold as numpy
    vectors and arrays of numbers, one element per model point or per key.

:mod:`~.FRV_DE_SEC.Projection`
    The by-policy projection, parameterized by ``idx``, the position of a model point in
    the ``Data`` vectors, as ``basiclife.BasicTerm_SC`` is: ``Projection[0]`` is an
    ItemSpace projecting the table's first row, model point 1, and its ``point_id()`` is
    that label. It reaches the inputs through its ``data`` Reference, which resolves to
    the single :mod:`~.FRV_DE_SEC.Data` Space.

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
proj_len() - 1``, where ``proj_len()`` counts the months from the valuation date to
*Rentenbeginn*. ``duration_mth(t)`` counts policy months from issue, ``duration_mth_init()
+ t`` from the model point's ``duration_mth``, the policy months begun before the valuation
date, and the contract runs on it: ``policy_year(t) = duration_mth(t) // 12 + 1`` and
``age(t) = entry_age() + policy_year(t) - 1``, and through them the mortality, the lapse
table and the *Beitragsdynamik*; the premium's cycle, its term and the
*Beitragsfreistellung*; the *Zuzahlung* and the *Teilentnahme*; the sixty months the
acquisition charge is spread over; and the glide before *Rentenbeginn*. The fund's return
and expense inflation run on ``t``: the market's next year is the same for every policy of a
block, and the maintenance expense is in valuation-date euros.

What a policy in force brings with it is read from its model point: the price of a unit, the
units it holds and the premiums it has paid; and two terms of its contract, the instalment
of the acquisition charge struck at issue and the year of life its tax step waits for. Its
commission and its issue expense are spent, and of the acquisition charge it pays the
instalments its own calendar has left.

**What is sourced and what is not.** The contractual mechanics are common ground in German
practice, as :mod:`~.FRV_DE_S` cites them, and **the levels are almost entirely
standardizations**: no charge rate, no *Rentenfaktor*, no lapse rate and no expense loading
was established at any carrier, and the DAV tables are cited by name rather than
redistributed. **This model is a mechanics demonstration, not a pricing, reserving or
disclosure result.** Nothing it produces may be quoted as an *Effektivkostenquote* or
compared with a PRIIPs performance scenario, and its charge levels must be replaced with a
real tariff before any quantitative use.

**Model points.** ``model_point_table_sec.csv`` is generated from :mod:`~.FRV_DE_S` and its
model point table, and the tests regenerate it and compare, so no row is typed by hand.
Points 1 to 13 are the twins of :mod:`~.FRV_DE_S`'s thirteen points, twelve issued on the
valuation date and one eight years in force; points 14 to 22 are S points restated in force
at a later month, each opened with the state S carries into that month; and points 23 and 24
are S points issued three and fourteen months after the valuation date.

**Verification.** On the twelve new-business twins every cell this model shares with
:mod:`~.FRV_DE_S` agrees with it in every month of the frame, so the worked example
``tests/test_fondsgebundene_rentenversicherung_de.py`` asserts holds here too, with no
number restated. ``tests/test_fondsgebundene_rentenversicherung_de_sec.py`` splices: an S
point restated in force at month ``d`` continues the S projection from ``d`` on, cell by
cell; and a point issued ``k`` months late is the S projection ``k`` months on.

Example:

    >>> import modelx as mx
    >>> model = mx.read_model("products/fondsgebundene_rentenversicherung/FRV_DE_SEC")
    >>> model.Projection[5].result_cf()      # the sixth row: model point 6, in force
    >>> model.Projection[5].result_fund()
"""

from modelx.serialize.jsonvalues import *

_name = "FRV_DE_SEC"

_allow_none = False

_spaces = [
    "Data",
    "Projection"
]
