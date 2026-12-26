# modelx: pseudo-python
# This file is part of a modelx model.
# It can be imported as a Python module, but functions defined herein
# are model formulas and may not be executable as standard Python.

"""Medical_KR_S taught to run in force at a valuation date: Korean indemnity medical.

:mod:`~.Medical_KR_SEC` is :mod:`~.Medical_KR_S`, the reference liability cash flow model of
4세대 실손의료보험 (*silson uiryo boheom*, fourth-generation indemnity medical insurance),
projected from a **valuation date** rather than from issue, as lifelib's
``basiclife.BasicTerm_SE`` extends ``basiclife.BasicTerm_S`` (KRLIB-SEC-PLAN.md §6.4). A
model point may be a policy issued at the valuation date, one already in force at it, in
any month of any policy year, or one to be issued in the ten years after it. The product is
the one ``products/indemnity_medical/product-spec.md`` specifies and
``products/indemnity_medical/technical-notes.md`` models: a one-year contract renewing
annually, its benefit a reimbursement of an incurred cost on two separately re-rated priced
units, the 급여 (*geubyeo*, covered by National Health Insurance) main contract and the
비급여 (*bigeubyeo*, non-covered) rider, the rider's renewal premium fed back from its own
prior-year claim; ``products/indemnity_medical/model-sec.md`` says what running in force
changes. ``SEC`` adds lifelib's letters to ``S``: ``E`` for in force, as in
``BasicTerm_SE``, and ``C`` for the compiled form, as in ``basiclife.BasicTerm_SC``, which
this model takes at its C step (KRLIB-SEC-PLAN.md KR2); at this stage it runs in modelx
alone.

**Two clocks.** ``t`` counts months from the valuation date, the same month for every model
point, so the frames of a block line up and sum row by row; ``duration_mth(t)`` counts the
months the policy has been in force, ``duration_mth_init() + t``, and every contractual
quantity reads it: the policy year, on which every limit, counter and renewal runs and
resets, the attained 만나이, the lapse curve, the utilisation band and the 무사고
(*musago*, no-claim) lookback. The medical cost trend alone reads the valuation clock, its
step at the policy anniversary and its anniversaries counted from the valuation date, so
that the tables are the valuation date's cost level for every point of a block. On a point
issued at the valuation date the two clocks coincide, and the model computes what
:mod:`~.Medical_KR_S` computes, cell by cell.

**The opening state.** All of this contract's memory is in its premium: every limit resets
at the 계약해당일 (*gyeyak haedangil*, policy anniversary), so there is no benefit ledger.
A point in force carries, beside its count, the renewal ledger of the policy year in force
entering the valuation month, history that today's tables and References cannot rebuild:
its two 기준보험료 (*gijun boheomnyo*, base premiums), its five 요율 상대도 (*yoyul
sangdaedo*, experience relativity) band shares, its 무사고 share, and, where read, the
office premium of a year under way and the rated 비급여 claim of a year that closed at the
valuation date.

**This model is a mechanics demonstration, not a pricing or reserving result.** It is
:mod:`~.Medical_KR_S` on another time axis, and it reads :mod:`~.Medical_KR_S`'s assumption
tables in place, every assumption unchanged: the contractual mechanics are the 표준약관's,
clause by clause, and everything quantitative is a standardization, there being no public
Korean indemnity-medical morbidity or severity basis. Replace the assumption tables with
company data before drawing any conclusion from the output.

**Spaces.** The model contains two:

:mod:`~.Medical_KR_SEC.Data`
    Reads the seven input CSVs and holds their filename References. It takes no
    parameters, so each file is read **once per model**, and it checks each as it reads
    it.

:mod:`~.Medical_KR_SEC.Projection`
    The by-policy projection, parameterized by ``point_id``: ``Projection[1]`` is an
    ItemSpace projecting model point 1. It reaches the input tables through its ``data``
    Reference, which resolves to the single :mod:`~.Medical_KR_SEC.Data` Space.

Input data is **external**: CSVs in the model folder's parent directory, read at run time
rather than stored inside the model. The model folder itself holds no data, so the model
and its inputs must travel together. Six of the tables are :mod:`~.Medical_KR_S`'s, read in
place; the model point table, ``model_point_table_sec.csv``, is this model's own, generated
from :mod:`~.Medical_KR_S` and its table by ``tools/gen_sec_points.py`` and held to them by
the tests. There is no companion: every opening state is a column of the point's row.

Example:

    >>> import modelx as mx
    >>> model = mx.read_model("products/indemnity_medical/Medical_KR_SEC")
    >>> model.Projection[17].result_cf()     # the anchor cell in force 65 months
"""

from modelx.serialize.jsonvalues import *

_name = "Medical_KR_SEC"

_allow_none = False

_spaces = [
    "Data",
    "Projection"
]
