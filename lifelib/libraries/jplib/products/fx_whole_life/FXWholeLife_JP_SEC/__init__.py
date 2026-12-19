# modelx: pseudo-python
# This file is part of a modelx model.
# It can be imported as a Python module, but functions defined herein
# are model formulas and may not be executable as standard Python.

"""In-force reference liability cash flow model for Japanese foreign-currency whole life.

:mod:`~.FXWholeLife_JP_SEC` projects the policy :mod:`~.FXWholeLife_JP_S` projects — 外貨建終身保険
(*gaika-date shūshin hoken*, foreign-currency-denominated whole life assurance) in its
積立利率変動型 form, in its two shapes, ``LEVEL``, 平準払 with a 積立利率 redeclared monthly and
floored at the contract's 予定利率, a 増加死亡保険金額 uplift and the 自動振替貸付 (APL), and
``SINGLE``, 一時払 with a rate fixed for a 15-year 積立利率適用期間, a 市場価格調整 on surrender
inside it and the 目標到達時円建終身保険移行特約 as an election — from a **valuation date**
rather than from issue.  A model point may be a policy already in force at that date, in
any month of any policy year, one issued at it, or one to be issued in the ten years after
it, as in lifelib's ``basiclife/BasicTerm_SE``, which extends ``basiclife/BasicTerm_S`` the
same way.  Its formulas are the executable counterpart of
``products/fx_whole_life/technical-notes.md``, and ``products/fx_whole_life/model-sec.md``
explains what running in force changes.

**Everything the model computes is in US dollars.** As in :mod:`~.FXWholeLife_JP_S`, the
yen columns are a *translation* of the dollar ledger at three rates — premiums at
``e + s``, benefits at ``e - s``, expenses and commission at ``e`` — and the insurer's
為替手数料 spread income is its own column, ``fx_spread_jpy``.

**Spaces.** The model contains two:

:mod:`~.FXWholeLife_JP_SEC.Data`
    Reads the three assumption CSVs it shares with :mod:`~.FXWholeLife_JP_S`, its own
    model point table and its own FX paths, and holds their filename References.  It takes
    no parameters, so each file is read **once per model**.  It checks each table before a
    value of it is read, and hands the projection what the files hold as numpy vectors and
    arrays of numbers, one element per model point or per key.

:mod:`~.FXWholeLife_JP_SEC.Projection`
    The by-policy projection, parameterized by ``idx``, the position of a model point in
    the ``Data`` vectors, as ``basiclife.BasicTerm_SC`` is: ``Projection[0]`` is an
    ItemSpace projecting the table's first row, model point 1, and its ``point_id()`` is
    that label.  It reaches the inputs through its ``data`` Reference, which resolves to
    the single :mod:`~.FXWholeLife_JP_SEC.Data` Space.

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
number from a ``Data`` vector at ``idx``, and every table as an array indexed by integers,
each FX path by path and month; a timing or a kind is an int code; a text column is
decoded into the number a formula branches on; the one sum Python's ``sum`` took is
written out as the loop it runs; and every cell but the three reports, ``model_point``,
the five label accessors and the one engine cell, ``charge_param``, returns a C ``bint``,
``long long`` or ``double``, the five checks among them, cached as a single value or in a
C array sized from the contract.  modelx reads and runs the same formulas, and computes
the same numbers.  ``products/fx_whole_life/model-sec.md`` says how to compile and run
it, and what the compiled model does not do as modelx does: it clears no cache when a
Reference is set, so every Reference is set on a model just imported.

**Projection basis.** Monthly steps on two clocks.  ``t`` counts months from the valuation
date, 0-based, as ``basiclife/BasicTerm_SE`` counts them: ``t = 0`` is the valuation month
for every model point, however old the policy, and the frame runs ``t = 0, 1, ...,
proj_len() - 1``, where ``proj_len()`` counts the months from the valuation date to the end
of cover at the terminal age.  ``duration_mth(t)`` counts the months the policy has been in
force, ``duration_mth_init() + t`` from the model point's ``duration_mth`` at ``t = 0``, and
the contract runs on it: the policy year, the lapse table's key, the attained age, the
premium charge's step, the 解約控除, the 低解約返戻金 ramp, the 特別積立金 anniversaries, the
積立利率適用期間 the 市場価格調整 counts down, the target's dead zone, the commission windows,
the end of the premium term and the end of cover.  Expense inflation and the FX path run on
``t``: inflation steps on each anniversary of the valuation date, so the maintenance
expense is in valuation-date terms, and a point on the path reads its own path of
``fx_path_sec.csv`` by month from the valuation date.  Acquisition and the initial
commission are charged per policy issued, in the issue month, uninflated, as in
``basiclife/BasicTerm_SE``.  On a point issued at ``t = 0`` the two clocks coincide, and the
model computes what :mod:`~.FXWholeLife_JP_S` computes, except that ``pols_if_init()`` is
the paying count already in force at the valuation date, 0 for such a point, whose policies
enter as new business at ``t = 0``.

**The opening state.**  A point in force carries, beside its paying count and its months in
force, the 自動振替貸付 cohort, a second strand beside the paying one, and its average
advance; the 積立金 and its 予定利率 benchmark, the fund the 特別積立金 is measured against;
the 増加死亡保険金額 of the month before, which the ratchet holds; and on the SINGLE shape
the yen paid at issue, the base of the 目標額.  The declared rate, the guaranteed floor and
the rate move the 市場価格調整 reads are the point's own.  Each is history, read and never
rebuilt from today's tables or rates.  A 特別積立金 anniversary at the valuation date is the
projection's first event, made at today's rate.

**What is sourced and what is not.**  As in :mod:`~.FXWholeLife_JP_S`: the contractual
mechanics are sourced; the charge stack is back-solved from one carrier's published
surrender-value run and the mortality basis is a **[std]** construction.  **This model is a
mechanics demonstration, not a pricing or reserving result.**  Replace the assumption
tables with company data before drawing any conclusion from the output.

**Model points.**  ``model_point_table_sec.csv`` and ``fx_path_sec.csv`` are generated from
:mod:`~.FXWholeLife_JP_S` and its tables by ``tools/gen_sec_points.py``, no row typed by
hand: the twin of each of :mod:`~.FXWholeLife_JP_S`'s eight points, issued at the valuation
date; nineteen of them restated in force at months that show the opening state, among them
the anchor cell mid-year and where its fund passes the sum assured, the 低解約返戻金 point a
year before 払込満了 and with its fund exhausted, the 終身払 point on its tenth and twentieth
anniversaries, the APL point with its cohort carried, the path point on its re-based path,
the two target points in the months before their hits and the SINGLE point without a target
from the end of its trail commission to its terminal age; and the path point issued 13
months after the valuation date, its path re-based with it.

**Verification.**  ``tests/test_model_conventions_jp.py`` holds every twin to
:mod:`~.FXWholeLife_JP_S` cell by cell, so the worked example of
``tests/test_fx_whole_life_jp.py`` holds on this model with no number copied;
``tests/test_fx_whole_life_jp_sec.py`` holds the rest: each S point restated in force at
months that straddle the product's events continues its S projection from there, in every
cell, and future new business is S's projection moved on.  Compiled, every cell computes
what modelx computes (``tests/test_compiled_conventions_jp.py`` and the compiled section
of ``tests/test_fx_whole_life_jp_sec.py``).

Example:

    >>> import modelx as mx
    >>> model = mx.read_model("products/fx_whole_life/FXWholeLife_JP_SEC")
    >>> model.Projection[8].result_cf()      # point 9: the anchor cell in force 125 months
"""

from modelx.serialize.jsonvalues import *

_name = "FXWholeLife_JP_SEC"

_allow_none = False

_spaces = [
    "Data",
    "Projection"
]
