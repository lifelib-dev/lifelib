# modelx: pseudo-python
# This file is part of a modelx model.
# It can be imported as a Python module, but functions defined herein
# are model formulas and may not be executable as standard Python.

"""In-force reference liability cash flow model for Japanese private nursing-care insurance.

:mod:`~.LTC_JP_SEC` projects the policy :mod:`~.LTC_JP_S` projects — a whole-of-life
介護保険 (*kaigo hoken*) contract on the 公的介護保険連動型 (public-scheme-linked) design,
paying a 介護一時金 (care lump sum) on first satisfaction of a 要介護 threshold, a 介護年金
(care annuity) annually in advance from a higher threshold, capped at a stated number of
instalments, with the premium waived from a threshold *lower* than either — from a
**valuation date** rather than from issue.  A model point may be a policy already in force
at that date, in any month of its cover, one issued at it, or one to be issued in the ten
years after it, as in lifelib's ``basiclife/BasicTerm_SE``, which extends
``basiclife/BasicTerm_S`` the same way.  Its formulas are the executable counterpart of
``products/nursing_care/technical-notes.md``, and ``products/nursing_care/model-sec.md``
explains what running in force changes.

**It builds on the third-sector chassis in force.**  :mod:`~.Medical_JP_SEC`'s machinery,
the two clocks, a share of the issued cohort held without a count, history read and never
rebuilt, carries over, as :mod:`~.Cancer_JP_SEC` carries it; what is the nursing-care
product's own is a policy already **in care** at the valuation date, on waiver, paid its
lump sum, or with its 介護年金 in payment, the instalments already paid fixed by the months
since each cohort's 介護年金支払基準日.

**Spaces.** The model contains two:

:mod:`~.LTC_JP_SEC.Data`
    Reads the four assumption CSVs it shares with :mod:`~.LTC_JP_S`, its own model point
    table and the annuity cohorts' companion, and holds their filename References.  It
    takes no parameters, so each file is read **once per model**.  It checks each table
    before a value of it is read, and hands the projection what the files hold as numpy
    vectors and arrays of numbers, one element per model point or per key.

:mod:`~.LTC_JP_SEC.Projection`
    The by-policy projection, parameterized by ``idx``, the position of a model point in
    the ``Data`` vectors, as ``basiclife.BasicTerm_SC`` is: ``Projection[0]`` is an
    ItemSpace projecting the table's first row, model point 1, and its ``point_id()`` is
    that label.  It reaches the inputs through its ``data`` Reference, which resolves to
    the single :mod:`~.LTC_JP_SEC.Data` Space.

The split matters for more than tidiness.  Because ``Projection`` is parameterized, every
``Projection[N]`` is a separate ItemSpace with its own cells cache; readers placed there
would re-read every file for every policy.  In ``Data`` they are evaluated once, however
many policies are projected.

Input data is **external**: CSVs in the model folder's parent directory, read at run time
rather than stored inside the model.  The model folder itself holds no data, so the model
and its inputs must travel together.

**Compiled.**  The model compiles under modelx-cython into C-typed code, as
``basiclife/BasicTerm_SC`` does, from the two inputs beside it: ``sample_sec.py``, the run
that types each cell, and ``spec_sec.py``, the length of each cell's cache and the five
return types the run does not give, those of the labels that return ``str`` of their
column.  ``Projection``'s cells read every model point attribute a projection cell uses as
a C number from a ``Data`` vector at ``idx``, the annuity cohorts from an array by point
and ``z``, and every table as an array indexed by integers, but the prevalence, whose
logistic a cell computes at the attained age from its three parameters with Python's
``math.exp``, the one Python call a compiled cell keeps; a timing or a kind is an int
code, and the claims' total a code of its own; a text column is decoded into the number a
formula branches on or multiplies by, each grade into its share of the certified; the
care-state survival is keyed by the month and the months survived; and every cell but the
two reports, ``model_point``, the eight label accessors and the five engine cells of a
text parameter, ``prev_param``, ``grade_share``, ``prev_grade``, ``inc_rate`` and
``inc_rate_mth``, which no compiled cell calls, returns a C ``bint``, ``long long`` or
``double``, the four checks among them, cached as a single value or in a C array sized
from the contract.  modelx reads and runs the same formulas, and computes the same
numbers.  ``products/nursing_care/model-sec.md`` says how to compile and run it, and what
the compiled model does not do as modelx does: it clears no cache when a Reference is
set, so every Reference is set on a model just imported.

**Projection basis.** Monthly steps on two clocks.  ``t`` counts months from the valuation
date, 0-based, as ``basiclife/BasicTerm_SE`` counts them: ``t = 0`` is the valuation month
for every model point, however old the policy, and the frame runs ``t = 0, 1, ...,
proj_len() - 1``, where ``proj_len()`` counts the months from the valuation date to the end
of cover, the end of the mortality table's terminal age for the sex, 116 for males and
118 for females.  ``duration_mth(t)`` counts the months the policy has been in force,
``duration_mth_init() + t`` from the model point's ``duration_mth`` at ``t = 0``, and the
contract runs on it: the attained 満年齢, at which the mortality table, the certification
prevalence and the sub-65 特定疾病 gate are read; the contractual 1-based
``policy_year(t)``, the lapse table's key; the 1-year 不担保期間 and the rider's
認知症診断責任開始期; and renewal commission from the second policy year.  The annuity
cohorts run on neither: each counts the months since its 介護年金支払基準日.  Expense
inflation alone runs on ``t``, stepping on each anniversary of the valuation date, so the
maintenance charge is in valuation-date yen; acquisition and the initial commission are
charged per policy issued, in the issue month, uninflated, as in
``basiclife/BasicTerm_SE``, where :mod:`~.LTC_JP_S` charges them once a point.  On a point
issued at ``t = 0`` with one policy, the count every point of :mod:`~.LTC_JP_S`'s table
carries, the two clocks coincide, and the model computes what :mod:`~.LTC_JP_S` computes,
except that ``pols_if_init()`` is the count already in force at the valuation date, 0 for
such a point, whose policies enter as new business at ``t = 0``.

**The opening state.**  A point in force carries, beside its count and its months in
force, what :mod:`~.LTC_JP_S` carries into the month it is valued at: how its count splits
between the active lives and those on waiver; the shares already paid the lump sum and in
the annuity ledger, and, under the 認知症一時金特約, already paid the rider's benefit; the
annuity cohorts in payment, by the months since their 介護年金支払基準日, so that each is
paid on its anniversaries and extinguished at its last permitted instalment; and the
share of the issued cohort lapsed and the active share still in force, which the
selective-lapse loading on incidence reads.  Each is measured at the valuation instant,
the start of month 0, before any month-0 event.  The incidence needs no history: it is the
prevalence-to-incidence identity at the attained age.

**What is sourced and what is not.**  As in :mod:`~.LTC_JP_S`: the contractual mechanics
are sourced, among them the either/or public-certification and company-basis trigger, the
once-only lump sum that does not terminate the contract, the survival-tested annuity in
advance with its ten-instalment cap and retroactive extinction, the waiver firing one grade
below the lump sum and two below the annuity, and the outright nil surrender value.
Everything quantitative is a standardization, the incidence basis constructed in public
from the 認定率 and grade composition of 介護保険事業状況報告, and the mortality table a
**[std] construction**.  **This model is a mechanics demonstration, not a pricing or
reserving result.**  Replace the assumption tables with company data before drawing any
conclusion from the output.

**Model points.**  ``model_point_table_sec.csv`` and its companion
``ann_cohorts_sec.csv`` are generated from :mod:`~.LTC_JP_S` and its table by
``tools/gen_sec_points.py``, no row typed by hand: the twin of each of
:mod:`~.LTC_JP_S`'s eight points, issued at the valuation date; fourteen restated in force
at months that show the opening state, among them the anchor cell at its first
anniversary, with its annuity window full, at 80, at 105, where the care-state mortality
first reaches 1, and in the first month of its terminal age; the state-tested point
recovering; the rider's point with its ledger carried; the five-instalment point at its
first termination; and the selective-lapse point past its loading's reference; and the
simplified-underwriting point issued 13 months after the valuation date.

**Verification.**  ``tests/test_model_conventions_jp.py`` holds every twin to
:mod:`~.LTC_JP_S` cell by cell, so the worked example of ``tests/test_nursing_care_jp.py``
holds on this model with no number copied; ``tests/test_nursing_care_jp_sec.py`` holds the
rest: each S point restated in force at months that straddle the product's events
continues its S projection from there, in every cell, and future new business is S's
projection moved on.  Compiled, every cell computes what modelx computes
(``tests/test_compiled_conventions_jp.py`` and the compiled section of
``tests/test_nursing_care_jp_sec.py``).

Example:

    >>> import modelx as mx
    >>> model = mx.read_model("products/nursing_care/LTC_JP_SEC")
    >>> model.Projection[10].result_cf()     # point 11: the anchor cell in force 240 months
"""

from modelx.serialize.jsonvalues import *

_name = "LTC_JP_SEC"

_allow_none = False

_spaces = [
    "Data",
    "Projection"
]
