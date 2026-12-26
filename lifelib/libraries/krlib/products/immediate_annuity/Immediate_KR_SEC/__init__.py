# modelx: pseudo-python
# This file is part of a modelx model.
# It can be imported as a Python module, but functions defined herein
# are model formulas and may not be executable as standard Python.

"""Immediate_KR_S taught to run in force at a valuation date: the Korean immediate annuity.

:mod:`~.Immediate_KR_SEC` is :mod:`~.Immediate_KR_S`, the reference liability cash flow
model of 즉시연금 (*jeuksi yeongeum*, the single-premium immediate annuity), projected from
a **valuation date** rather than from inception, as lifelib's ``basiclife.BasicTerm_SE``
extends ``basiclife.BasicTerm_S`` (KRLIB-SEC-PLAN.md §6.10). A model point may be a
contract bought at the valuation date, one already in payment at it, in any month of its
payout, or one to be bought in the ten years after it. The product is the composite
``products/immediate_annuity/product-spec.md`` specifies and
``products/immediate_annuity/technical-notes.md`` models;
``products/immediate_annuity/model-sec.md`` says what running in force changes. ``SEC``
adds lifelib's letters to ``S``: ``E`` for in force, as in ``BasicTerm_SE``, and ``C`` for
the compiled form, as in ``basiclife.BasicTerm_SC``, which this model takes at its C step
(KRLIB-SEC-PLAN.md KR2): the same formulas compile under modelx-cython, from
``sample_sec.py`` and ``spec_sec.py`` beside the model, and modelx reads and runs them as
before.

**Two clocks.** ``t`` counts months from the valuation date, the same month for every model
point, so the frames of a block line up and sum row by row; ``duration_mth(t)`` counts the
months since inception, ``duration_mth_init() + t``, and every contractual quantity reads
it: the attained 보험나이, the policy year and the 최저보증이율 band, the
보증지급기간 (guarantee period), the 보험기간 and the 연금지급기간, the final year's
suppressed surrender and the maturity. On a point bought at the valuation date the two
coincide, and the model computes what :mod:`~.Immediate_KR_S` computes, cell by cell.

**The count and the opening state.** The count is ``SPIA_US_SEC``'s, uslib's payout chassis:
the contracts a point stands for, never decremented, every flow that count times the
probabilities per contract. A contract in payment carries, beside its count, the
annuitant's survival and the contract's persistency, each per contract; the
계약자적립액 (account value), from which the 상속연금형 and the 확정기간연금형 re-strike
their annuity every month; and on the 종신연금형 the 연금월액 struck at commencement, on
the tables then in force, history that today's tables cannot rebuild. ``pols_if`` stays
:mod:`~.Immediate_KR_S`'s, the contracts with a payment obligation still open at the start
of the month, which the registry marks ``obligation_pols_if``.

**This model is a mechanics demonstration, not a pricing or reserving result.** It is
:mod:`~.Immediate_KR_S` on another time axis, and it reads :mod:`~.Immediate_KR_S`'s
assumption tables in place, every assumption unchanged: the contractual mechanics are
sourced, and every rate is a standardization, the mortality table a documented
construction and never the 경험생명표. Replace the basis with a filed one before drawing
any conclusion from the output.

**Spaces.** The model contains two:

:mod:`~.Immediate_KR_SEC.Data`
    Reads the four input CSVs and holds their filename References. It takes no parameters,
    so each file is read **once per model**, and it checks each as it reads it.

:mod:`~.Immediate_KR_SEC.Projection`
    The by-contract projection, parameterized by ``idx``, a model point's position in the
    table, as ``basiclife.BasicTerm_SC`` is: ``Projection[0]`` is an ItemSpace projecting
    model point 1. It reaches the input tables through its ``data`` Reference, which
    resolves to the single :mod:`~.Immediate_KR_SEC.Data` Space.

Input data is **external**: CSVs in the model folder's parent directory, read at run time
rather than stored inside the model. The model folder itself holds no data, so the model
and its inputs must travel together. Three of the tables are :mod:`~.Immediate_KR_S`'s, read
in place; the model point table, ``model_point_table_sec.csv``, is this model's own,
generated from :mod:`~.Immediate_KR_S` and its table by ``tools/gen_sec_points.py`` and held
to them by the tests.

Example:

    >>> import modelx as mx
    >>> model = mx.read_model("products/immediate_annuity/Immediate_KR_SEC")
    >>> model.Projection[10].result_cf()     # point 11, the anchor in payment 14 months
"""

from modelx.serialize.jsonvalues import *

_name = "Immediate_KR_SEC"

_allow_none = False

_spaces = [
    "Data",
    "Projection"
]
