# modelx: pseudo-python
# This file is part of a modelx model.
# It can be imported as a Python module, but functions defined herein
# are model formulas and may not be executable as standard Python.

"""WholeLife_KR_S taught to run in force at a valuation date: Korean whole life assurance.

:mod:`~.WholeLife_KR_SEC` is :mod:`~.WholeLife_KR_S`, the reference liability cash flow
model of 종신보험 (*jongsin boheom*, whole life assurance), projected from a **valuation
date** rather than from issue, as lifelib's ``basiclife.BasicTerm_SE`` extends
``basiclife.BasicTerm_S`` (KRLIB-SEC-PLAN.md §6.2). A model point may be a policy issued at
the valuation date, one already in force at it, in any month of its premium term or after
it, or one to be issued in the ten years after it. The product is the composite
``products/whole_life/product-spec.md`` specifies and
``products/whole_life/technical-notes.md`` models; ``products/whole_life/model-sec.md`` says
what running in force changes. ``SEC`` adds lifelib's letters to ``S``: ``E`` for in force,
as in ``BasicTerm_SE``, and ``C`` for the compiled form, as in ``basiclife.BasicTerm_SC``,
which this model takes at its C step (KRLIB-SEC-PLAN.md KR2): the same formulas compile
under modelx-cython, from ``sample_sec.py`` and ``spec_sec.py`` beside the model, and
modelx reads and runs them as before.

**Two clocks.** ``t`` counts months from the valuation date, the same month for every model
point, so the frames of a block line up and sum row by row; ``duration_mth(t)`` counts the
months the policy has been in force, ``duration_mth_init() + t``, and every contractual
quantity reads it: the attained 보험나이, the policy year, the lapse curve and its bonus-date
spike, the waiver's end at 납입완료, the months a premium is due in, the 감액 and the 부활's
twelve-month lag. The values keep :mod:`~.WholeLife_KR_S`'s second index, the policy
month-end. On a point issued at the valuation date the two clocks coincide, and the model
computes what :mod:`~.WholeLife_KR_S` computes, cell by cell.

**The opening state.** A point in force carries, beside its paying count, the policies whose
premium is waived, a second count; the 보험계약대출 balance and the 계약자적립액 at the
valuation date, history that today's References cannot rebuild where a 가산금리 or a declared
rate has moved since; the basis fixed at issue, its 예정이율, 최저보증이율 and 가산금리,
which :mod:`~.WholeLife_KR_S` holds as one Reference each for the whole block; and, in a
companion table, the 부활 (*buhwal*, reinstatement) pipeline, the lapses of the last twelve
months still to return.

**This model is a mechanics demonstration, not a pricing or reserving result.** It is
:mod:`~.WholeLife_KR_S` on another time axis, and it reads :mod:`~.WholeLife_KR_S`'s
assumption tables in place, every assumption unchanged: the contractual mechanics are
sourced, and the quantitative basis is a standardization, the mortality table a documented
construction. Replace the assumption tables with company data, and the account recursion
with a real 산출방법서, before drawing any conclusion from the output.

**Spaces.** The model contains two:

:mod:`~.WholeLife_KR_SEC.Data`
    Reads the four input CSVs and holds their filename References. It takes no
    parameters, so each file is read **once per model**, and it checks each as it reads
    it.

:mod:`~.WholeLife_KR_SEC.Projection`
    The by-policy projection, parameterized by ``idx``, a model point's position in the
    table, as ``basiclife.BasicTerm_SC`` is: ``Projection[0]`` is an ItemSpace projecting
    model point 1. It reaches the input tables through its ``data`` Reference, which
    resolves to the single :mod:`~.WholeLife_KR_SEC.Data` Space.

Input data is **external**: CSVs in the model folder's parent directory, read at run time
rather than stored inside the model. The model folder itself holds no data, so the model
and its inputs must travel together. Two of the tables are :mod:`~.WholeLife_KR_S`'s, read
in place; the model point table, ``model_point_table_sec.csv``, and the 부활 pipeline,
``reinstate_pipeline_sec.csv``, are this model's own, each generated from
:mod:`~.WholeLife_KR_S` and its table by ``tools/gen_sec_points.py`` and held to them by the
tests.

Example:

    >>> import modelx as mx
    >>> model = mx.read_model("products/whole_life/WholeLife_KR_SEC")
    >>> model.Projection[10].result_cf()     # point 11, the anchor in force 15 months
"""

from modelx.serialize.jsonvalues import *

_name = "WholeLife_KR_SEC"

_allow_none = False

_spaces = [
    "Data",
    "Projection"
]
