# modelx: pseudo-python
# This file is part of a modelx model.
# It can be imported as a Python module, but functions defined herein
# are model formulas and may not be executable as standard Python.

"""In-force reference liability cash flow model for Japanese がん保険 (cancer insurance).

:mod:`~.Cancer_JP_SEC` projects the policy :mod:`~.Cancer_JP_S` projects — a whole-of-life,
無配当・無解約払戻金型 third-sector contract paying a repeating がん診断一時金, a reduced
上皮内新生物 tier, an unlimited-day がん入院給付金, がん手術給付金, a monthly がん治療給付金
under a 60-month ledger, がん通院給付金 and a 先進医療 reimbursement, with the premium waived
from the first invasive diagnosis — from a **valuation date** rather than from issue.  A
model point may be a policy already in force at that date, in any month of its cover, one
issued at it, or one to be issued in the ten years after it, as in lifelib's
``basiclife/BasicTerm_SE``, which extends ``basiclife/BasicTerm_S`` the same way.  Its
formulas are the executable counterpart of ``products/cancer/technical-notes.md``, and
``products/cancer/model-sec.md`` explains what running in force changes.

**It builds on the third-sector chassis in force.**  :mod:`~.Medical_JP_SEC`'s machinery,
the two clocks, a share of the issued cohort held without a count, a flag beside a ledger
that stands for an event, carries over; what is the cancer product's own is a policy
already **diagnosed** at the valuation date, inside its two-year cycle or out of it.

**Spaces.** The model contains two:

:mod:`~.Cancer_JP_SEC.Data`
    Reads the six assumption CSVs it shares with :mod:`~.Cancer_JP_S`, its own model point
    table and the locked cohorts' companion, and holds their filename References.  It
    takes no parameters, so each file is read **once per model**.  It checks each table
    before a value of it is read, and hands the projection what the files hold as numpy
    vectors and arrays of numbers, one element per model point or per key.

:mod:`~.Cancer_JP_SEC.Projection`
    The by-policy projection, parameterized by ``idx``, the position of a model point in
    the ``Data`` vectors, as ``basiclife.BasicTerm_SC`` is: ``Projection[0]`` is an
    ItemSpace projecting the table's first row, model point 1, and its ``point_id()`` is
    that label.  It reaches the inputs through its ``data`` Reference, which resolves to
    the single :mod:`~.Cancer_JP_SEC.Data` Space.

The split matters for more than tidiness.  Because ``Projection`` is parameterized, every
``Projection[N]`` is a separate ItemSpace with its own cells cache; readers placed there
would re-read every file for every policy.  In ``Data`` they are evaluated once, however
many policies are projected.

Input data is **external**: CSVs in the model folder's parent directory, read at run time
rather than stored inside the model.  The model folder itself holds no data, so the model
and its inputs must travel together.

**Compiled.**  The model compiles under modelx-cython into C-typed code, as
``basiclife/BasicTerm_SC`` does, from the two inputs beside it: ``sample_sec.py``, the run
that types each cell, and ``spec_sec.py``, the length of each cell's cache and the one
return type the run does not give, ``policy_id``'s.
``Projection``'s cells read every model point attribute a projection cell uses as a C
number from a ``Data`` vector at ``idx``, the locked cohorts from an array by point and
lag, and every table as an array indexed by integers, the incidence by its band's
position with the sex limb at each band's midpoint, the stay table by basis and row; a
timing or a kind is an int code, and the claims' total a code of its own; a text column
is decoded into the number a formula branches on; each sum Python's ``sum`` took is
written out as the loop it runs; and every cell but the two reports, ``model_point``, the
six label accessors and the two engine cells of a float age, ``mort_rate_at_age`` and
``sex_factor``, which no compiled cell calls, returns a C ``bint``, ``long long`` or
``double``, the seven checks among them, cached as a single value or in a C array sized
from the contract.  modelx reads and runs the same formulas, and computes the same
numbers.  ``products/cancer/model-sec.md`` says how to compile and run it, and what the
compiled model does not do as modelx does: it clears no cache when a Reference is set, so
every Reference is set on a model just imported.

**Projection basis.** Monthly steps on two clocks.  ``t`` counts months from the valuation
date, 0-based, as ``basiclife/BasicTerm_SE`` counts them: ``t = 0`` is the valuation month
for every model point, however old the policy, and the frame runs ``t = 0, 1, ...,
proj_len() - 1``, where ``proj_len()`` counts the months from the valuation date to the end
of cover.  ``duration_mth(t)`` counts the months the policy has been in force,
``duration_mth_init() + t`` from the model point's ``duration_mth`` at ``t = 0``, and the
contract runs on it: the 90-day waiting period; the contractual 1-based
``policy_year(t)``, the lapse table's key; the attained 満年齢, which keys the mortality
table and the incidence and stay bands; the 65歳払済 premium end; the 定期 renewals and
their repricing; and renewal commission from the second policy year.  The two-year cycle
runs on neither: it counts the months since each cohort's trigger.  Expense inflation
alone runs on ``t``, stepping on each anniversary of the valuation date, so the
maintenance charge is in valuation-date yen; acquisition and the initial commission are
charged per policy issued, in the issue month, uninflated, as in
``basiclife/BasicTerm_SE``, where :mod:`~.Cancer_JP_S` charges them once a point.  On a
point issued at ``t = 0`` with one policy, the count every point of
:mod:`~.Cancer_JP_S`'s table carries, the two clocks coincide, and the model computes
what :mod:`~.Cancer_JP_S` computes, except that ``pols_if_init()`` is the count already in
force at the valuation date, 0 for such a point, whose policies enter as new business at
``t = 0``.

**The opening state.**  A point in force carries, beside its count and its months in
force, what :mod:`~.Cancer_JP_S` carries into the month it is valued at: how its count
splits between the three states, never diagnosed, diagnosed and locked in a cycle, and
diagnosed and out of it, the locked lives by the months since their trigger, so that each
cohort unlocks in the month its cycle ends; the 上皮内 allowance still available per
never-diagnosed policy; per diagnosed policy, the treatment months paid toward the cap
and the 先進医療 reimbursements paid toward the lifetime cap, with a flag beside the
latter saying whether the rider is exhausted, so that a cap raised at the valuation date
does not reopen it; the share of the issued cohort lapsed and the never-diagnosed share
still in force, which the selective-lapse loading on incidence reads; and the 定期
repricing the renewals so far have given.  Each is measured at the valuation instant, the
start of month 0, before any month-0 event.

**What is sourced and what is not.**  As in :mod:`~.Cancer_JP_S`: the contractual
mechanics are sourced, among them the 90-day waiting period as a hard zero, the two-year
repeat cycle measured from the previous payment trigger, 上皮内新生物 as a separate
once-only tier, the absence of any day limit and of any surrender value, and the premium
waiver on first invasive diagnosis.  The incidence basis is sourced, its sex split a
two-point interpolation, and the survival, relapse, treatment-month, outpatient and
先進医療 assumptions have no public source.  **This model is a mechanics demonstration, not
a pricing or reserving result.**  Replace the assumption tables with company data before
drawing any conclusion from the output.

**Model points.**  ``model_point_table_sec.csv`` and its companion
``locked_pipeline_sec.csv`` are generated from :mod:`~.Cancer_JP_S` and its table by
``tools/gen_sec_points.py``, no row typed by hand: the twin of each of
:mod:`~.Cancer_JP_S`'s eight points, issued at the valuation date; twelve restated in force
at months that show the opening state, among them the anchor cell at its first
anniversary, at the end of its first cycle and at its first repeat's, point 4 where its
treatment cap binds, the 65歳払済 points at their premium end, the 定期 point at its first
renewal and the anchor cell at its mortality cap; four read from :mod:`~.Cancer_JP_S` under
References of their own, so that the 先進医療 room binds or the rider is exhausted, or the
定期 repricing is carried; and the no-waiver point issued 13 months after the valuation
date.

**Verification.**  ``tests/test_model_conventions_jp.py`` holds every twin to
:mod:`~.Cancer_JP_S` cell by cell, so the worked example of ``tests/test_cancer_jp.py``
holds on this model with no number copied; ``tests/test_cancer_jp_sec.py`` holds the rest:
each S point restated in force at months that straddle the product's events continues its
S projection from there, in every cell, and future new business is S's projection moved
on.  Compiled, every cell computes what modelx computes
(``tests/test_compiled_conventions_jp.py`` and the compiled section of
``tests/test_cancer_jp_sec.py``).

Example:

    >>> import modelx as mx
    >>> model = mx.read_model("products/cancer/Cancer_JP_SEC")
    >>> model.Projection[9].result_cf()      # point 10: the anchor cell in force 27 months
"""

from modelx.serialize.jsonvalues import *

_name = "Cancer_JP_SEC"

_allow_none = False

_spaces = [
    "Data",
    "Projection"
]
