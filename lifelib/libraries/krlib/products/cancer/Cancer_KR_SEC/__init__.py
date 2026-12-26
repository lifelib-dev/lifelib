# modelx: pseudo-python
# This file is part of a modelx model.
# It can be imported as a Python module, but functions defined herein
# are model formulas and may not be executable as standard Python.

"""Cancer_KR_S taught to run in force at a valuation date: Korean cancer insurance.

:mod:`~.Cancer_KR_SEC` is :mod:`~.Cancer_KR_S`, the reference liability cash flow model of
암보험 (*am boheom*, cancer insurance), projected from a **valuation date** rather than from
issue, as lifelib's ``basiclife.BasicTerm_SE`` extends ``basiclife.BasicTerm_S``
(KRLIB-SEC-PLAN.md §6.5). A model point may be a policy issued at the valuation date, one
already in force at it, in any month of any policy year, or one to be issued in the ten
years after it. The product is the one ``products/cancer/product-spec.md`` specifies and
``products/cancer/technical-notes.md`` models: 개인, 무배당, **정액** (fixed-benefit)
제3보험, written 비갱신형 to the 100세 계약해당일, on the **해약환급금 미지급형** form, paying
a four-tier diagnosis benefit with inpatient, surgery and anti-cancer treatment modules
attached, the premium waived from the first invasive diagnosis and the 계약자적립액
(*gyeyakja jeongnipaek*, the policyholder's account) payable on death;
``products/cancer/model-sec.md`` says what running in force changes, and how the model
compiles. ``SEC`` adds lifelib's letters to ``S``: ``E`` for in force, as in
``BasicTerm_SE``, and ``C`` for the compiled form, as in ``basiclife.BasicTerm_SC``: the
same formulas compile under modelx-cython, from ``sample_sec.py`` and ``spec_sec.py``
beside the model (KRLIB-SEC-PLAN.md KR2, M12).

**Two clocks.** ``t`` counts months from the valuation date, the same month for every
model point, so the frames of a block line up and sum row by row; ``duration_mth(t)``
counts the months the policy has been in force, ``duration_mth_init() + t``, and every
contractual quantity reads it: the attained 만나이, the policy year, the 면책기간 and the
감액기간, the lapse curve, the 납입기간 and the 미지급형 cliff at its end, the 해약공제액's
run-off, the ten-year 갱신 repricing, renewal commission and the 100세 계약해당일. Expense
inflation alone reads the valuation clock, stepping on its anniversaries. On a point
issued at the valuation date the two clocks coincide, and every cell the two models share
agrees at every argument :mod:`~.Cancer_KR_S` evaluates inside its frame, but the few whose
meaning running in force changed, which the ``Projection`` docstring names; outside the
frame this model's rates are 0 where :mod:`~.Cancer_KR_S` reads its tables.

**The opening state.** A point in force carries, beside its count, the history today's
tables and References cannot rebuild: the share never diagnosed with an invasive cancer;
the **diagnosed cohorts** of the last five years, by the months since their diagnosis, in
a companion, ``diag_cohorts_sec.csv``, each select bucket's twelve vintages graduating on
twelve different months; each diagnosed state's ultimate bucket; the probability the
once-only 유사암 benefit is unused; the 계약자적립액; and, on the 10년 갱신형 flag, the
repricing its renewals have given.

**This model is a mechanics demonstration, not a pricing or reserving result.** It is
:mod:`~.Cancer_KR_S` on another time axis, and it reads :mod:`~.Cancer_KR_S`'s assumption
tables in place, every assumption unchanged: the contractual mechanics are sourced, the
incidence basis is 보험개발원's published grid, and everything else is a standardization.
Replace the assumption tables with company data before drawing any conclusion from the
output.

**Spaces.** The model contains two:

:mod:`~.Cancer_KR_SEC.Data`
    Reads the nine input CSVs and holds their filename References. It takes no parameters,
    so each file is read **once per model**, and it checks each as it reads it.

:mod:`~.Cancer_KR_SEC.Projection`
    The by-policy projection, parameterized by ``idx``, the position of a model point in
    the table: ``Projection[15]`` is an ItemSpace projecting model point 16, the table's
    sixteenth row, and its ``point_id()`` is 16. It reaches the input tables through its
    ``data`` Reference, which resolves to the single :mod:`~.Cancer_KR_SEC.Data` Space.

Input data is **external**: CSVs in the model folder's parent directory, read at run time
rather than stored inside the model. The model folder itself holds no data, so the model
and its inputs must travel together. Seven of the tables are :mod:`~.Cancer_KR_S`'s, read
in place; the model point table, ``model_point_table_sec.csv``, and the diagnosed cohorts,
``diag_cohorts_sec.csv``, are this model's own, generated from :mod:`~.Cancer_KR_S` and its
table by ``tools/gen_sec_points.py`` and held to them by the tests.

Example:

    >>> import modelx as mx
    >>> model = mx.read_model("products/cancer/Cancer_KR_SEC")
    >>> model.Projection[15].result_cf()     # point 16, the anchor cell in force 240 months
"""

from modelx.serialize.jsonvalues import *

_name = "Cancer_KR_SEC"

_allow_none = False

_spaces = [
    "Data",
    "Projection"
]
