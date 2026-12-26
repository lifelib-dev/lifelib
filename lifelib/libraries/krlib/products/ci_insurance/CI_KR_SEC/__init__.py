# modelx: pseudo-python
# This file is part of a modelx model.
# It can be imported as a Python module, but functions defined herein
# are model formulas and may not be executable as standard Python.

"""CI_KR_S taught to run in force at a valuation date: Korean critical illness assurance.

:mod:`~.CI_KR_SEC` is :mod:`~.CI_KR_S`, the reference liability cash flow model of
CI보험 (*CI boheom*, critical illness insurance), a level premium 종신보험 carrying an
**acceleration clause**, projected from a **valuation date** rather than from issue, as
lifelib's ``basiclife.BasicTerm_SE`` extends ``basiclife.BasicTerm_S`` (KRLIB-SEC-PLAN.md
§6.3). A model point may be a policy issued at the valuation date, one already in force at
it, in any month of its premium term or after it, pre-CI or with post-CI policies of its
own, or one to be issued in the ten years after it. The product is the composite
``products/ci_insurance/product-spec.md`` specifies and
``products/ci_insurance/technical-notes.md`` models; ``products/ci_insurance/model-sec.md``
says what running in force changes. ``SEC`` adds lifelib's letters to ``S``: ``E`` for in
force, as in ``BasicTerm_SE``, and ``C`` for the compiled form, as in
``basiclife.BasicTerm_SC``, which this model takes at its C step (KRLIB-SEC-PLAN.md KR2);
at this stage it runs in modelx alone.

**Two clocks.** ``t`` counts months from the valuation date, the same month for every model
point, so the frames of a block line up and sum row by row; ``duration_mth(t)`` counts the
months the policy has been in force, ``duration_mth_init() + t``, and every contractual
quantity reads it: the attained 보험나이, the policy year, the 90-day 보장개시일, the
first-year 감액, the CI cover's end, the lapse curve, the waiver's and the premium's end at
납입완료 and the loan's draw. The values keep :mod:`~.CI_KR_S`'s second index, the policy
month-end, and a post-CI cohort its label, the month-end its acceleration was paid at. On a
point issued at the valuation date the two clocks coincide, and the model computes what
:mod:`~.CI_KR_S` computes, cell by cell, at every argument :mod:`~.CI_KR_S` evaluates in
projecting it.

**The opening state.** A point in force carries, beside its pre-CI count, the share of it
whose premium is waived; the 보험계약대출 balance, history that today's References cannot
rebuild where a rate has moved since; the basis fixed at issue, its 예정이율 and
보험계약대출이율, which :mod:`~.CI_KR_S` holds as one Reference each for the whole block;
and, in a companion table, the post-CI cohorts, each holding lives at the valuation date,
with its count and the nominal residual its claim fixed.

**This model is a mechanics demonstration, not a pricing or reserving result.** It is
:mod:`~.CI_KR_S` on another time axis, and it reads :mod:`~.CI_KR_S`'s assumption tables in
place, every assumption unchanged: the contractual mechanics are sourced, and the
quantitative basis is a standardization, the decrement tables documented constructions.
Replace the assumption tables with company data before drawing any conclusion from the
output.

**Spaces.** The model contains two:

:mod:`~.CI_KR_SEC.Data`
    Reads the five input CSVs and holds their filename References. It takes no
    parameters, so each file is read **once per model**, and it checks each as it reads
    it.

:mod:`~.CI_KR_SEC.Projection`
    The by-policy projection, parameterized by ``point_id``: ``Projection[1]`` is an
    ItemSpace projecting model point 1. It reaches the input tables through its ``data``
    Reference, which resolves to the single :mod:`~.CI_KR_SEC.Data` Space.

Input data is **external**: CSVs in the model folder's parent directory, read at run time
rather than stored inside the model. The model folder itself holds no data, so the model
and its inputs must travel together. Three of the tables are :mod:`~.CI_KR_S`'s, read in
place; the model point table, ``model_point_table_sec.csv``, and the post-CI cohorts,
``ci_cohort_sec.csv``, are this model's own, each generated from :mod:`~.CI_KR_S` and its
table by ``tools/gen_sec_points.py`` and held to them by the tests.

Example:

    >>> import modelx as mx
    >>> model = mx.read_model("products/ci_insurance/CI_KR_SEC")
    >>> model.Projection[10].result_cf()     # the anchor cell in force 13 months
"""

from modelx.serialize.jsonvalues import *

_name = "CI_KR_SEC"

_allow_none = False

_spaces = [
    "Data",
    "Projection"
]
