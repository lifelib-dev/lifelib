# modelx: pseudo-python
# This file is part of a modelx model.
# It can be imported as a Python module, but functions defined herein
# are model formulas and may not be executable as standard Python.

"""In-force reference liability cash flow model for the German Riester-Rentenversicherung.

:mod:`~.Riester_DE_SEC` projects the policy :mod:`~.Riester_DE_S` projects — a certified
*Altersvorsorgevertrag* under the AltZertG: a *Deckungskapital* with *Überschussbeteiligung*
built out of the saver's own contributions and the state's *Zulagen*, converted at the
*Rentenbeginn* into a lifelong monthly annuity, with the contributions guaranteed at that
one moment — from a **valuation date**. A model point may be a policy already in force at
that date, inside its accumulation or past its *Rentenbeginn*, one issued at it, or one to
be issued in the ten years after it, as in lifelib's ``basiclife/BasicTerm_SE``, which
extends ``basiclife/BasicTerm_S`` the same way. Its formulas are the executable counterpart
of ``products/riester_rente/technical-notes.md``, and
``products/riester_rente/model-sec.md`` explains what running in force changes. What makes
this the Riester model — a subsidy that is a cash flow of its own with two different lags, a
guarantee that is tested exactly once, and a payout phase that is part of the liability — is
:mod:`~.Riester_DE_S`'s, and is argued there.

**Spaces.** The model contains two:

:mod:`~.Riester_DE_SEC.Data`
    Reads the seven assumption CSVs it shares with :mod:`~.Riester_DE_S` and its own model
    point table, and holds their filename References. It takes no parameters, so each file
    is read **once per model**. It hands the projection what the files hold as numpy
    vectors and arrays of numbers, one element per model point or per key.

:mod:`~.Riester_DE_SEC.Projection`
    The by-policy projection, parameterized by ``idx``, the position of a model point in
    the ``Data`` vectors, as ``basiclife.BasicTerm_SC`` is: ``Projection[0]`` is an
    ItemSpace projecting the table's first row, model point 1, and its ``point_id()`` is
    that label. It reaches the inputs through its ``data`` Reference, which resolves to
    the single :mod:`~.Riester_DE_SEC.Data` Space.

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
of the mortality table. ``duration_mth(t)`` counts the months the policy has been in force,
``duration_mth_init() + t`` from the model point's ``duration_mth``, and the contract runs
on it: ``duration(t) = duration_mth(t) // 12`` and ``age(t) = issue_age() + duration(t)``,
and through them the contribution year and its charges, the *Beitragsfreistellung*, the
credit of interest, the lapse table, the *Rentenbeginn* and the *Rentengarantiezeit*. What
the contract does once a year is a cell of the policy year ``y``, counted from issue, where
:mod:`~.Riester_DE_S` counts its years from the valuation date. The saver's earnings, the
*Zulage* drivers, the declared rate, the improvement of the annuitants' mortality and
expense inflation are dated by the calendar, and are read by the years since the valuation
date.

What a policy in force brings with it is read from its model point: its two account
balances, the contributions guaranteed so far, the *Zulage* the last contribution year has
earned, which is paid a year in arrear, the *Ratenzuschlag* of its own tariff, and past its
*Rentenbeginn* the monthly annuity fixed there with the count of the policies converted with
it, which a running *Rentengarantiezeit* pays. Today's basis converts a policy that is still
saving, and moves no annuity in payment.

**What is sourced and what is not.** The statutory mechanics are cited, as
:mod:`~.Riester_DE_S` cites them, and **no carrier-specific parameter was established for
any German Riester product**, so every charge, every declared rate, every *Rentenfaktor*,
every behavioural rate and both decrement tables are standardizations. The DAV tables are
cited by name and stood in for by proxies. **This model is a mechanics demonstration, not a
pricing or reserving result.** Replace the decrement, charge and surplus tables with company
data before drawing any conclusion from the output.

**Model points.** ``model_point_table_sec.csv`` is generated from :mod:`~.Riester_DE_S` and
its model point table, and the tests regenerate it and compare, so no row is typed by hand.
Points 1 to 13 are the twins of :mod:`~.Riester_DE_S`'s thirteen points, twelve in force on
a policy anniversary and one, point 2, issued at the valuation date; points 14 to 23 are S
points restated in force at a later month, one of each state a policy can be in, each opened
with the state S carries into that month; and points 24 and 25 are point 2 issued three and
fifteen months after the valuation date. The product is closed to new business from 1
January 2027, the valuation date as shipped: points 2, 24 and 25 show the mechanics, and a
book holds no such policy.

**Verification.** On the new-business twin every cell this model shares with
:mod:`~.Riester_DE_S` agrees with it at every argument the S model evaluates in its sweep.
``tests/test_riester_rente_de_sec.py`` splices the rest: an S point restated in force at
month ``d`` continues the S projection from ``d`` on, cell by cell, whether ``d`` is a
policy anniversary, a month inside a policy year or a month of the annuity in payment; and a
point issued ``k`` months late is the S projection ``k`` months on. The six ``check_*``
identities of :mod:`~.Riester_DE_S` hold on every point.

Example:

    >>> import modelx as mx
    >>> model = mx.read_model("products/riester_rente/Riester_DE_SEC")
    >>> model.Projection[0].result_cf()      # the first row: model point 1, in force
    >>> model.Projection[0].result_acct()
"""

from modelx.serialize.jsonvalues import *

_name = "Riester_DE_SEC"

_allow_none = False

_spaces = [
    "Data",
    "Projection"
]
