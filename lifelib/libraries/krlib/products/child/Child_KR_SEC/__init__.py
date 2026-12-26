# modelx: pseudo-python
# This file is part of a modelx model.
# It can be imported as a Python module, but functions defined herein
# are model formulas and may not be executable as standard Python.

"""Child_KR_S taught to run in force at a valuation date: Korean children's insurance.

:mod:`~.Child_KR_SEC` is :mod:`~.Child_KR_S`, the reference liability cash flow model of
어린이보험 (*eorini boheom*, children's insurance), projected from a **valuation date**
rather than from issue, as lifelib's ``basiclife.BasicTerm_SE`` extends
``basiclife.BasicTerm_S`` (KRLIB-SEC-PLAN.md §6.7). A model point may be a policy issued at
the valuation date, one already in force at it, in any month of any policy year, before
its child is born among them, or one to be issued in the ten years after it. The product is
the one ``products/child/technical-notes.md`` models: the fixed-benefit 제3보험 contract
written on a child, very often before the child is born, running to a 100세 or 110세 만기
or a 30세 만기, with a 상해후유장해 기본계약, a bundled 특별약관 stack of diagnosis,
surgery, hospital-cash, fracture, burn and liability limbs, four of them 최초 1회한, a 태아
module with two terms of its own, two premium waivers on two lives, the child and the
계약자 (*gyeyakja*, the policyholder), the 계약자적립액 on a death the contract does not
cover and the 해약환급금 of its three forms; ``products/child/model-sec.md`` says what
running in force changes. ``SEC`` adds lifelib's letters to ``S``: ``E`` for in force, as in
``BasicTerm_SE``, and ``C`` for the compiled form, as in ``basiclife.BasicTerm_SC``: the
same formulas compile under modelx-cython, from ``sample_sec.py`` and ``spec_sec.py`` beside
the model (KRLIB-SEC-PLAN.md KR2, M8), and modelx runs them as before.

**Two clocks.** ``t`` counts months from the valuation date, the same month for every
model point, so the frames of a block line up and sum row by row; ``duration_mth(t)``
counts the months since the 계약일, ``duration_mth_init() + t``, and every contractual
quantity reads it: the birth and the two ages, 보험나이 and 만나이, the 태아 module's terms
and the P코드 carve-out, the policy year, the 면책기간 and the 감액기간, the 2026 discount,
the 누수 cycle, the lapse curve, the 납입기간 and the 미지급형 cliff at its end, the graded
ladder, the 해약공제액's run-off and the 환급률's build and taper, renewal commission and
the terminal 계약해당일. Expense inflation alone reads the valuation clock. On a point issued
at the valuation date the two clocks coincide, and the model computes what
:mod:`~.Child_KR_S` computes, cell by cell, but the pricing diagnostics, which it does not
carry.

**The opening state.** A point in force carries, beside its paying policies, the history
today's tables and References cannot rebuild: the **waived strand**, the policies a waiver
on the child or on the 계약자 has stopped paying, a count of its own; the four 최초 1회한
**ledgers**, each the share of the policies in force whose line is still open; and the
표준해약공제액 fixed at its 계약일, read where the account and the acquisition cost read the
cap.

**This model is a mechanics demonstration, not a pricing or reserving result.** It is
:mod:`~.Child_KR_S` on another time axis, and it reads :mod:`~.Child_KR_S`'s assumption
tables in place, every assumption unchanged: the contractual mechanics are sourced, and
almost everything quantitative is a standardization. Replace the assumption tables with
company data before drawing any conclusion from the output.

**Spaces.** The model contains two:

:mod:`~.Child_KR_SEC.Data`
    Reads the seven input CSVs and holds their filename References. It takes no parameters,
    so each file is read **once per model**, and it checks each as it reads it.

:mod:`~.Child_KR_SEC.Projection`
    The by-policy projection, parameterized by ``idx``, a model point's position in the
    table: ``Projection[0]`` is an ItemSpace projecting the table's first row, model
    point 1. It reaches the input tables through its ``data`` Reference, which resolves to
    the single :mod:`~.Child_KR_SEC.Data` Space, and reads each as a vector or an array.

Input data is **external**: CSVs in the model folder's parent directory, read at run time
rather than stored inside the model. The model folder itself holds no data, so the model
and its inputs must travel together. Six of the tables are :mod:`~.Child_KR_S`'s, read in
place; the model point table, ``model_point_table_sec.csv``, is this model's own, generated
from :mod:`~.Child_KR_S` and its table by ``tools/gen_sec_points.py`` and held to them by
the tests.

Example:

    >>> import modelx as mx
    >>> model = mx.read_model("products/child/Child_KR_SEC")
    >>> model.Projection[12].result_cf()     # point 13, the anchor in force 17 months
"""

from modelx.serialize.jsonvalues import *

_name = "Child_KR_SEC"

_allow_none = False

_spaces = [
    "Data",
    "Projection"
]
