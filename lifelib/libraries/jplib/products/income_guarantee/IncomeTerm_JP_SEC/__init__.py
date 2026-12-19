# modelx: pseudo-python
# This file is part of a modelx model.
# It can be imported as a Python module, but functions defined herein
# are model formulas and may not be executable as standard Python.

"""In-force reference liability cash flow model for Japanese 収入保障保険 (survivor income term).

:mod:`~.IncomeTerm_JP_SEC` projects the policy :mod:`~.IncomeTerm_JP_S` projects — 収入保障保険
(*shūnyū hoshō hoken*), a death benefit paid as a level monthly income from the insured
event to a fixed expiry date, floored by the 最低支払保証期間 (*saitei shiharai hoshō
kikan*, minimum payment guarantee period), with 高度障害 inside the death decrement — from
a **valuation date** rather than from issue.  A model point may be a policy already in
force at that date, at any month of its term or of the run-off of its claims past the
expiry date, one issued at it, or one to be issued in the ten years after it, as in
lifelib's ``basiclife/BasicTerm_SE``, which extends ``basiclife/BasicTerm_S`` the same way.
Its formulas are the executable counterpart of ``products/income_guarantee/technical-notes.md``,
and ``products/income_guarantee/model-sec.md`` explains what running in force changes.

**This is a death product.**  The insured event is death, or the contractual 高度障害状態
treated as its accelerated equivalent and carried inside the same decrement.  It is **not**
income protection in ``uklib``'s sense, where ``IP_UK_S`` insures disability.

**Spaces.** The model contains two:

:mod:`~.IncomeTerm_JP_SEC.Data`
    Reads the three assumption CSVs it shares with :mod:`~.IncomeTerm_JP_S`, its own model
    point table and its two companions, the streams in payment past expiry and the 復活
    pipeline, and holds their filename References.  It takes no parameters, so each file is
    read **once per model**.  It checks each table before a value of it is read, and hands
    the projection what the files hold as numpy vectors and arrays of numbers, one element
    per model point or per key.

:mod:`~.IncomeTerm_JP_SEC.Projection`
    The by-policy projection, parameterized by ``idx``, the position of a model point in
    the ``Data`` vectors, as ``basiclife.BasicTerm_SC`` is: ``Projection[0]`` is an
    ItemSpace projecting the table's first row, model point 1, and its ``point_id()`` is
    that label.  It reaches the inputs through its ``data`` Reference, which resolves to
    the single :mod:`~.IncomeTerm_JP_SEC.Data` Space.

The split matters for more than tidiness.  Because ``Projection`` is parameterized, every
``Projection[N]`` is a separate ItemSpace with its own cells cache; readers placed there
would re-read every file for every policy.  In ``Data`` they are evaluated once, however
many policies are projected.

Input data is **external**: CSVs in the model folder's parent directory, read at run time
rather than stored inside the model.  The model folder itself holds no data, so the model
and its inputs must travel together.

**Compiled.**  The model compiles under modelx-cython into C-typed code, as
``basiclife/BasicTerm_SC`` does, from the two inputs beside it: ``sample_sec.py``, the run
that types each cell, and ``spec_sec.py``, the length of each cell's cache.
``Projection``'s cells read every model point attribute a projection cell uses as a C
number from a ``Data`` vector at ``idx``, and every table as an array indexed by integers;
a timing or a kind is an int code; a text column is decoded into the number a formula
branches on; each sum Python's ``sum`` took is written out as the loop it runs; and every
cell but the two reports, ``model_point`` and the three label accessors, returns a C
``bint``, ``long long`` or ``double``, the seven checks among them, cached as a single
value or in a C array sized from the contract.  modelx reads and runs the same formulas,
and computes the same numbers.  ``products/income_guarantee/model-sec.md`` says how to
compile and run it, and what the compiled model does not do as modelx does: it clears no
cache when a Reference is set, so every Reference is set on a model just imported.

**Projection basis.** Monthly steps on two clocks.  ``t`` counts months from the valuation
date, 0-based, as ``basiclife/BasicTerm_SE`` counts them: ``t = 0`` is the valuation month
for every model point, however old the policy, and the frame runs ``t = 0, 1, ...,
proj_len() - 1``, where ``proj_len()`` counts the months from the valuation date to the end
of the frame, the last instalment any claim can make, ``guar_m() - 1`` months past the
expiry date.  ``duration_mth(t)`` counts the months the policy has been in force,
``duration_mth_init() + t`` from the model point's ``duration_mth`` at ``t = 0``, and the
contract runs on it: the contractual 1-based ``policy_year(t) = 1 + duration_mth(t) //
12``, the lapse table's key, the attained age ``issue_age() + duration_mth(t) // 12``, the
mortality table's, the months a premium falls due in, renewal commission from the second
policy year, the living-needs bar in the final year, the claim month a lump sum is valued
at, and the two ends, cover and the frame.  Expense inflation alone runs on ``t``,
stepping on each anniversary of the valuation date, so the maintenance charge is in
valuation-date yen; acquisition and the initial commission are charged per policy issued,
in the issue month, uninflated, as in ``basiclife/BasicTerm_SE``.  On a point issued at
``t = 0`` the two clocks coincide, and the model computes what :mod:`~.IncomeTerm_JP_S`
computes, except that ``pols_if_init()`` is the count already in force at the valuation
date, 0 for such a point, whose policies enter as new business at ``t = 0``.

**The opening state.**  A point in force carries, beside its count in cover and its months
in force, the streams in payment, history: those of the claims whose instalments end at
the expiry date, one column, and in the companion ``annuities_guar_sec.csv`` those the
guarantee carries past it, one row for each month past expiry a stream ends; the share of
its policies whose premium is waived; the share of the issued cohort in cover, which loads
mortality under selective lapsation; and, on a reinstatement point, in the companion
``reinst_pipeline_sec.csv``, the lapses of its last six months, yet to return, counted as
the policies are and, beside them, per policy issued.  Each is measured at the valuation
instant, the start of month 0, before any month-0 event: a lapse returning in the
valuation month returns at today's rate.  The streams and the lapses are counted as the
policies are, never as a share of them: a point in cover whose policies have all claimed
or lapsed counts none, and still holds its streams and, on a reinstatement point, the
lapses that come back into cover.

**What is sourced and what is not.**  As in :mod:`~.IncomeTerm_JP_S`: the contractual
mechanics are sourced — the instalment count ``max(N - m, G)``, the guarantee as a term
extension past expiry, the absence of any survival condition on the instalments or of any
解約返戻金 — and the anchor cell's ¥2,565 monthly premium is a published rate.  Everything
else is a standardization.  **This model is a mechanics demonstration, not a pricing or
reserving result.**  Replace the assumption tables with company data before drawing any
conclusion from the output.

**Model points.**  ``model_point_table_sec.csv`` and its two companions are generated from
:mod:`~.IncomeTerm_JP_S` and its table by ``tools/gen_sec_points.py``, no row typed by
hand: the twin of each of :mod:`~.IncomeTerm_JP_S`'s nine points, issued at the valuation
date; eleven of them restated in force at months that show the opening state, among them
the anchor cell mid-term, at the first stream past expiry, in its last covered month, at
the expiry date and in the last month of its frame, the reinstatement point with its
pipeline full and past expiry, the waiver point mid-year, the five-year guarantee's first
stream past expiry, the living-needs bar and the commutation point; and the waiver point
issued 13 months after the valuation date.

**Verification.**  ``tests/test_model_conventions_jp.py`` holds every twin to
:mod:`~.IncomeTerm_JP_S` cell by cell, so the worked example of
``tests/test_income_guarantee_jp.py`` holds on this model with no number copied;
``tests/test_income_guarantee_jp_sec.py`` holds the rest: each S point restated in force at
months that straddle the product's events continues its S projection from there, in every
cell, and future new business is S's projection moved on.  Compiled, every cell computes
what modelx computes (``tests/test_compiled_conventions_jp.py`` and the compiled section
of ``tests/test_income_guarantee_jp_sec.py``).

Example:

    >>> import modelx as mx
    >>> model = mx.read_model("products/income_guarantee/IncomeTerm_JP_SEC")
    >>> model.Projection[9].result_cf()      # point 10: the anchor cell in force 130 months
"""

from modelx.serialize.jsonvalues import *

_name = "IncomeTerm_JP_SEC"

_allow_none = False

_spaces = [
    "Data",
    "Projection"
]
