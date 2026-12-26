# modelx: pseudo-python
# This file is part of a modelx model.
# It can be imported as a Python module, but functions defined herein
# are model formulas and may not be executable as standard Python.

"""Pension_KR_S taught to run in force at a valuation date: Korean pension savings.

:mod:`~.Pension_KR_SEC` is :mod:`~.Pension_KR_S`, the reference liability cash flow model of
연금저축보험 (*yeongeum jeochuk boheom*, tax-qualified pension savings insurance), projected
from a **valuation date** rather than from the 계약일, as lifelib's ``basiclife.BasicTerm_SE``
extends ``basiclife.BasicTerm_S`` (KRLIB-SEC-PLAN.md §6.8). A model point may be a contract
issued at the valuation date, one already in force at it, in its deferral or in payment
after its 연금개시일, or one to be issued in the ten years after it. The product is the
composite ``products/pension_savings/product-spec.md`` specifies and
``products/pension_savings/technical-notes.md`` models;
``products/pension_savings/model-sec.md`` says what running in force changes. ``SEC`` adds
lifelib's letters to ``S``: ``E`` for in force, as in ``BasicTerm_SE``, and ``C`` for the
compiled form, as in ``basiclife.BasicTerm_SC``: from its C step (KRLIB-SEC-PLAN.md KR2,
M20) it compiles under modelx-cython into C-typed code, and runs in modelx as before,
computing the same numbers.

**Two clocks.** ``t`` counts months from the valuation date, the same month for every model
point, so the frames of a block line up and sum row by row; ``duration_mth(t)`` counts the
months since the 계약일, ``duration_mth_init() + t``, and every contractual quantity reads
it: the attained 보험나이 and the policy year, the charge windows, the 최저보증이율 ladder,
납입완료, the 납입유예, the loan's draw, the 연금개시일, the instalments and the
보증지급기간. The 공시이율 and expense inflation read the valuation clock, as a declared
rate and a price level do. On a point issued at the valuation date the two clocks coincide,
and the model computes what :mod:`~.Pension_KR_S` computes, cell by cell.

**The count and the opening state.** Through the deferral the count is Term's chassis
(KRLIB-SEC-PLAN.md §6.1): the contracts in force before the month's new business, carried
one cell a month through the month's deaths and surrenders; from the 연금개시일 it is
:mod:`~.Pension_KR_S`'s closed form on the count there. A contract in force carries, per
contract, the annuitant's survival and the premiums paid, and in the deferral the
계약자적립액, the 보험계약대출 and the 계약자배당 accumulated. A contract in payment carries
instead what was struck at its 연금개시일, on the tables and the 공시이율 then: the 연금연액,
its 평가액, the annuitant's survival to the switch and, on the ratchet, the vintage struck,
history today's tables cannot rebuild. Each point reads its own 공시이율 path, its own
최저보증이율 ladder and its own issue vintage.

**This model is a mechanics demonstration, not a pricing or reserving result.** It is
:mod:`~.Pension_KR_S` on another time axis, and it reads :mod:`~.Pension_KR_S`'s assumption
tables in place, every assumption unchanged: the contractual mechanics are sourced, the
mortality basis is a documented **[std]** construction, never the 경험생명표, and the lapse
curve, the best-estimate mortality factor, the cash expenses and the policy loan rate are
standardizations. No number it prints is a reserve. Replace the basis with a filed one
before drawing any conclusion from the output.

**Spaces.** The model contains two:

:mod:`~.Pension_KR_SEC.Data`
    Reads the nine input CSVs and holds their filename References. It takes no
    parameters, so each file is read **once per model**, and it checks each as it reads
    it.

:mod:`~.Pension_KR_SEC.Projection`
    The by-contract projection, parameterized by ``idx``, a model point's position in the
    table: ``Projection[0]`` is an ItemSpace projecting the table's first row, model point
    1. It reaches the input tables through its ``data`` Reference, which resolves to the
    single :mod:`~.Pension_KR_SEC.Data` Space, and reads each model point attribute and
    each table as a ``Data`` vector or array, by element.

Input data is **external**: CSVs in the model folder's parent directory, read at run time
rather than stored inside the model. The model folder itself holds no data, so the model
and its inputs must travel together. Six of the tables are :mod:`~.Pension_KR_S`'s, read in
place; the model point table, ``model_point_table_sec.csv``, the 공시이율 paths,
``decl_rate_table_sec.csv``, and the 최저보증이율 ladders, ``guar_rate_table_sec.csv``, are
this model's own, generated from :mod:`~.Pension_KR_S` and its tables by
``tools/gen_sec_points.py`` and held to them by the tests.

**The tax layer is carried but is not a cash flow**, as in :mod:`~.Pension_KR_S`: the
세액공제, the 기타소득세 and the 연금소득세 are cells of their own and ``result_tax()``, and
none enters ``net_cf``.

Example:

    >>> import modelx as mx
    >>> model = mx.read_model("products/pension_savings/Pension_KR_SEC")
    >>> model.Projection[10].result_cf()     # the anchor cell in force 84 months, point 11
"""

from modelx.serialize.jsonvalues import *

_name = "Pension_KR_SEC"

_allow_none = False

_spaces = [
    "Data",
    "Projection"
]
