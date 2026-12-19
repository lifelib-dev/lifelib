# modelx: pseudo-python
# This file is part of a modelx model.
# It can be imported as a Python module, but functions defined herein
# are model formulas and may not be executable as standard Python.

"""In-force reference liability cash flow model for Japanese level term life insurance.

:mod:`~.Term_JP_SEC` projects the policy :mod:`~.Term_JP_S` projects — 定期保険
(*teiki hoken*, level term life) in the two term shapes the representative composite
offers, 年満了 (*nen manryō*, a fixed number of years, automatically **renewable** at
attained-age rates up to a ceiling) and 歳満了 (*sai manryō*, to a stated age, which never
renews), with 高度障害 inside the death decrement and **no tail states of any kind** —
from a **valuation date** rather than from issue.  A model point may be a policy already
in force at that date, in any month of any 保険期間, one issued at it, or one to be issued
in the ten years after it, as in lifelib's ``basiclife/BasicTerm_SE``, which extends
``basiclife/BasicTerm_S`` the same way.  Its formulas are the executable counterpart of
``products/term_life/technical-notes.md``, and ``products/term_life/model-sec.md`` explains
what running in force changes.

**Spaces.** The model contains two:

:mod:`~.Term_JP_SEC.Data`
    Reads the three assumption CSVs it shares with :mod:`~.Term_JP_S`, its own model point
    table and its own 復活 pool, and holds their filename References.  It takes no
    parameters, so each file is read **once per model**.  It checks each table before a
    value of it is read, and hands the projection what the files hold as numpy vectors
    and arrays of numbers, one element per model point or per key.

:mod:`~.Term_JP_SEC.Projection`
    The by-policy projection, parameterized by ``idx``, the position of a model point in
    the ``Data`` vectors, as ``basiclife.BasicTerm_SC`` is: ``Projection[0]`` is an
    ItemSpace projecting the table's first row, model point 1, and its ``point_id()`` is
    that label.  It reaches the inputs through its ``data`` Reference, which resolves to
    the single :mod:`~.Term_JP_SEC.Data` Space.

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
cell but the two reports, ``model_point`` and the four label accessors, returns a C
``bint``, ``long long`` or ``double``, the five checks among them, cached as a single
value or in a C array sized from the contract.  modelx reads and runs the same formulas, and computes
the same numbers.  ``products/term_life/model-sec.md`` says how to compile and run it,
and what the compiled model does not do as modelx does: it clears no cache when a
Reference is set, so every Reference is set on a model just imported.

**Projection basis.** Monthly steps on two clocks.  ``t`` counts months from the valuation
date, 0-based, as ``basiclife/BasicTerm_SE`` counts them: ``t = 0`` is the valuation month
for every model point, however old the policy, and the frame runs ``t = 0, 1, ...,
proj_len() - 1``, where ``proj_len()`` counts the months from the valuation date to the end
of cover.  ``duration_mth(t)`` counts the months the policy has been in force,
``duration_mth_init() + t`` from the model point's ``duration_mth`` at ``t = 0``, and the
contract runs on it: the completed policy years ``duration(t) = duration_mth(t) // 12``,
the contractual 1-based label ``policy_year(t) = duration(t) + 1``, the lapse table's key,
the attained age ``age_at_entry() + duration(t)``, the mortality table's, the term index
and through it the premium of each 保険期間, the renewal decline at a term's end, the
months a premium falls due in, renewal commission from the second policy year, the
commission at 更新 and the living-needs bar.  Expense inflation alone runs on ``t``,
stepping on each anniversary of the valuation date, so the maintenance charge is in
valuation-date yen; acquisition and the initial commission are charged per policy issued,
in the issue month, uninflated, as in ``basiclife/BasicTerm_SE``.  On a point issued at
``t = 0`` the two clocks coincide, and the model computes what :mod:`~.Term_JP_S`
computes, except that ``pols_if_init()`` is the count already in force at the valuation
date, 0 for such a point, whose policies enter as new business at ``t = 0``.

**The opening state.**  A point in force carries, beside its count and its months in
force, the premium of the 保険期間 under way, history fixed at the term's start at the scale
then in force; the share of its policies whose premium is waived; the share of the issued
cohort still in force, which loads mortality under selective lapsation; and, in the
companion ``lapse_pool_sec.csv``, the 復活 pool by vintage, the lapses still inside the
three-year window, after the reinstatements already made.  Each is measured at the
valuation instant, the start of month 0, before any month-0 event: a 更新 in the valuation
month is the projection's first event, priced at today's scale.

**What is sourced and what is not.**  As in :mod:`~.Term_JP_S`: the contractual mechanics
are sourced, among them the attained-age repricing at 更新, truncation at the ceiling, the
歳満了 shape never renewing, the absence of any 解約返戻金 and the リビング・ニーズ特約
discount and cap, and the anchor cell's ¥974 monthly premium is a published rate card's
[S2].  Everything else is a standardization.  **This model is a mechanics demonstration,
not a pricing or reserving result.**  Replace the assumption tables with company data
before drawing any conclusion from the output.

**Model points.**  ``model_point_table_sec.csv`` is generated from :mod:`~.Term_JP_S` and
its table by ``tools/gen_sec_points.py``, no row typed by hand: the twin of each of
:mod:`~.Term_JP_S`'s nine points, issued at the valuation date; eight of them restated in
force at months that show the opening state, among them the anchor cell in its second
term, its premium carried, and on its first renewal, the waiver point mid-year, the
reinstatement point after its first renewal, the truncated final term, the living-needs
bar, the current_term point mid-term and the anchor cell in its last month; and the
waiver point issued 13 months after the valuation date.

**Verification.**  ``tests/test_model_conventions_jp.py`` holds every twin to
:mod:`~.Term_JP_S` cell by cell, so the worked example of ``tests/test_term_life_jp.py``
holds on this model with no number copied; ``tests/test_term_life_jp_sec.py`` holds the
rest: each S point restated in force at months that straddle the product's events
continues its S projection from there, in every cell, and future new business is S's
projection moved on.  Compiled, every cell computes what modelx computes
(``tests/test_compiled_conventions_jp.py`` and the compiled section of
``tests/test_term_life_jp_sec.py``).

Example:

    >>> import modelx as mx
    >>> model = mx.read_model("products/term_life/Term_JP_SEC")
    >>> model.Projection[9].result_cf()      # point 10: the anchor cell in force 130 months
"""

from modelx.serialize.jsonvalues import *

_name = "Term_JP_SEC"

_allow_none = False

_spaces = [
    "Data",
    "Projection"
]
