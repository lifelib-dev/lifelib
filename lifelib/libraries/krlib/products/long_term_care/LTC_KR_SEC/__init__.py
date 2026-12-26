# modelx: pseudo-python
# This file is part of a modelx model.
# It can be imported as a Python module, but functions defined herein
# are model formulas and may not be executable as standard Python.

"""LTC_KR_S taught to run in force at a valuation date: Korean long-term-care insurance.

:mod:`~.LTC_KR_SEC` is :mod:`~.LTC_KR_S`, the reference liability cash flow model of
간병보험 (*ganbyeong boheom*, long-term-care insurance), projected from a **valuation date**
rather than from issue, as lifelib's ``basiclife.BasicTerm_SE`` extends
``basiclife.BasicTerm_S`` (KRLIB-SEC-PLAN.md §6.6). A model point may be a policy issued at
the valuation date, one already in force at it, in any month of any policy year, or one to
be issued in the ten years after it. The product is the one
``products/long_term_care/product-spec.md`` specifies and
``products/long_term_care/technical-notes.md`` models: the 제3보험 contract whose trigger is
the **public** scheme's own 장기요양등급, paying a 장기요양진단급여금 on the first award at or
above the contractual threshold, a 간병연금 (care annuity) metered by an annual survival test
with a guarantee and a cap, the premium waived on the same award, the 계약자적립액
(*gyeyakja jeongnipaek*, the policyholder's account) on a death the contract does not cover,
the 해약환급금 of its form and an optional 치매진단급여금 rider;
``products/long_term_care/model-sec.md`` says what running in force changes. ``SEC`` adds
lifelib's letters to ``S``: ``E`` for in force, as in ``BasicTerm_SE``, and ``C`` for the
compiled form, as in ``basiclife.BasicTerm_SC``, which this model takes at its C step
(KRLIB-SEC-PLAN.md KR2): the same formulas compile under modelx-cython, from
``sample_sec.py`` and ``spec_sec.py`` beside the model, and modelx reads and runs them as
before.

**Two clocks.** ``t`` counts months from the valuation date, the same month for every
model point, so the frames of a block line up and sum row by row; ``duration_mth(t)``
counts the months the policy has been in force, ``duration_mth_init() + t``, and every
contractual quantity reads it: the attained 만나이 and the 65 gate, the policy year, the
보장개시일 and its void, the 감액기간, the rider's wait, the lapse curve, the 납입기간 and
the 미지급형 cliff at its end, the 계약자적립액's accumulation and run-off, the 해약공제액's
run-off, renewal commission and the 만기. Expense inflation alone reads the valuation clock,
stepping on its anniversaries. On a point issued at the valuation date the two clocks
coincide, and the model computes what :mod:`~.LTC_KR_S` computes, cell by cell.

**The opening state.** A point in force carries, beside its count, the history today's
tables and References cannot rebuild: the healthy, light and care shares; the rider's
ledger; the **annuity cohorts in payment**, by the months since their 진단확정일, in a
companion, ``ann_cohorts_sec.csv``, two counts a cohort, its lives alive in care and the
lives its block of monthly instalments under way is paid on, and its amount, the grade blend
and the 감액 both frozen at certification; and the basis the contract fixed at issue, the
예정이율 and the 해약공제, the point's own.

**This model is a mechanics demonstration, not a pricing or reserving result.** It is
:mod:`~.LTC_KR_S` on another time axis, and it reads :mod:`~.LTC_KR_S`'s assumption tables
in place, every assumption unchanged: the contractual mechanics are sourced, the morbidity
basis is converted in the open from the public certification prevalence, and almost
everything quantitative is a standardization. Replace the assumption tables with company
data before drawing any conclusion from the output.

**Spaces.** The model contains two:

:mod:`~.LTC_KR_SEC.Data`
    Reads the nine input CSVs and holds their filename References. It takes no parameters,
    so each file is read **once per model**, and it checks each as it reads it.

:mod:`~.LTC_KR_SEC.Projection`
    The by-policy projection, parameterized by ``idx``, a model point's position in the
    table, as ``basiclife.BasicTerm_SC`` is: ``Projection[0]`` is an ItemSpace projecting
    model point 1. It reaches the input tables through its ``data`` Reference, which
    resolves to the single :mod:`~.LTC_KR_SEC.Data` Space.

Input data is **external**: CSVs in the model folder's parent directory, read at run time
rather than stored inside the model. The model folder itself holds no data, so the model
and its inputs must travel together. Seven of the tables are :mod:`~.LTC_KR_S`'s, read in
place; the model point table, ``model_point_table_sec.csv``, and the annuity cohorts,
``ann_cohorts_sec.csv``, are this model's own, generated from :mod:`~.LTC_KR_S` and its
table by ``tools/gen_sec_points.py`` and held to them by the tests.

Example:

    >>> import modelx as mx
    >>> model = mx.read_model("products/long_term_care/LTC_KR_SEC")
    >>> model.Projection[12].result_cf()     # point 13, the anchor in force 130 months
"""

from modelx.serialize.jsonvalues import *

_name = "LTC_KR_SEC"

_allow_none = False

_spaces = [
    "Data",
    "Projection"
]
