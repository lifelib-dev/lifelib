# modelx: pseudo-python
# This file is part of a modelx model.
# It can be imported as a Python module, but functions defined herein
# are model formulas and may not be executable as standard Python.

"""VA_KR_S taught to run in force at a valuation date: the Korean variable annuity.

:mod:`~.VA_KR_SEC` is :mod:`~.VA_KR_S`, the reference liability cash flow model of
변액연금보험 (*byeonaek yeongeum boheom*, the individual deferred variable annuity written
on a **특별계정**, *teukbyeol gyejeong*, separate account), projected from a **valuation
date** rather than from the 계약일, as lifelib's ``basiclife.BasicTerm_SE`` extends
``basiclife.BasicTerm_S`` (KRLIB-SEC-PLAN.md §6.9). A model point may be a contract issued
at the valuation date, one already in force at it, in its 연금개시 전 보험기간 (the
deferral) or in payment after its 연금개시, or one to be issued in the ten years after it.
The product is the composite ``products/variable_annuity/product-spec.md`` specifies and
``products/variable_annuity/technical-notes.md`` models;
``products/variable_annuity/model-sec.md`` says what running in force changes. ``SEC``
adds lifelib's letters to ``S``: ``E`` for in force, as in ``BasicTerm_SE``, and ``C`` for
the compiled form, as in ``basiclife.BasicTerm_SC``, which this model takes at its C step
(KRLIB-SEC-PLAN.md KR2): the same formulas compile under modelx-cython, from
``sample_sec.py`` and ``spec_sec.py`` beside the model, and modelx reads and runs them as
before.

**Two clocks.** ``t`` counts months from the valuation date, the same month for every model
point, so the frames of a block line up and sum row by row; ``duration_mth(t)`` counts the
months since the 계약일, ``duration_mth_init() + t``, and every contractual quantity reads
it: the attained 보험나이 and the policy year, the premium's end at 납입완료, the charge
windows, the surrender charge's run-off, the de-risking before the 연금개시, the 중도인출's
anniversaries and its ten-year cumulative limit, the 연금개시 itself, the instalments and
the 보증기간. On a point issued at the valuation date the two coincide, and the model
computes what :mod:`~.VA_KR_S` computes, cell by cell.

**The count and the opening state.** The count is Term's chassis (KRLIB-SEC-PLAN.md §6.1):
the contracts in force before the month's new business, carried one cell a month through
the month's deaths, lapses and maturity. A contract in force carries, per contract, the
value of each 특별계정 fund, which the de-risking and the funds' own returns move apart
from the allocation; the 이미 납입한 보험료 (premiums paid), the strike of both guarantees,
re-based by every 중도인출; and the 중도인출 to date, which the ten-year cumulative limit
reads. A contract in payment carries instead the 연금 연액 struck at its 연금개시, on the
tables then in force, and the count that annuitised, each owed the 보증기간's
instalments: history today's tables cannot rebuild.

**This model is a mechanics demonstration, not a pricing or reserving result.** It is
:mod:`~.VA_KR_S` on another time axis, and it reads :mod:`~.VA_KR_S`'s assumption tables
in place, every assumption unchanged: the contractual mechanics are sourced, every return
assumption is a standardization and the mortality table a documented construction, never
the 경험생명표, and no number it prints is a reserve. Replace the basis with a filed one
before drawing any conclusion from the output.

**Spaces.** The model contains two:

:mod:`~.VA_KR_SEC.Data`
    Reads the eight input CSVs and holds their filename References. It takes no
    parameters, so each file is read **once per model**, and it checks each as it reads
    it.

:mod:`~.VA_KR_SEC.Projection`
    The by-contract projection, parameterized by ``idx``, a model point's position in the
    table, as ``basiclife.BasicTerm_SC`` is: ``Projection[0]`` is an ItemSpace projecting
    model point 1. It reaches the input tables through its ``data`` Reference, which
    resolves to the single :mod:`~.VA_KR_SEC.Data` Space.

Input data is **external**: CSVs in the model folder's parent directory, read at run time
rather than stored inside the model. The model folder itself holds no data, so the model
and its inputs must travel together. Seven of the tables are :mod:`~.VA_KR_S`'s, read in
place; the model point table, ``model_point_table_sec.csv``, is this model's own,
generated from :mod:`~.VA_KR_S` and its table by ``tools/gen_sec_points.py`` and held to
them by the tests.

Example:

    >>> import modelx as mx
    >>> model = mx.read_model("products/variable_annuity/VA_KR_SEC")
    >>> model.Projection[11].result_cf()     # point 12, the anchor in force 84 months
"""

from modelx.serialize.jsonvalues import *

_name = "VA_KR_SEC"

_allow_none = False

_spaces = [
    "Data",
    "Projection"
]
