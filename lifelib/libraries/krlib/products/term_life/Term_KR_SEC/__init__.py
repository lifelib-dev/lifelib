# modelx: pseudo-python
# This file is part of a modelx model.
# It can be imported as a Python module, but functions defined herein
# are model formulas and may not be executable as standard Python.

"""Term_KR_S taught to run in force at a valuation date: Korean level term life.

:mod:`~.Term_KR_SEC` is :mod:`~.Term_KR_S`, the reference liability cash flow model of
정기보험 (*jeonggi boheom*, level term life), projected from a **valuation date** rather
than from issue, as lifelib's ``basiclife.BasicTerm_SE`` extends ``basiclife.BasicTerm_S``
(KRLIB-SEC-PLAN.md §6.1). A model point may be a policy issued at the valuation date, one
already in force at it, in any month of any 보험기간 (*boheom gigan*, policy term) or
갱신형 (*gaengsinhyeong*, renewable) cycle, or one to be issued in the ten years after it.
The product is the composite ``products/term_life/product-spec.md`` specifies and
``products/term_life/technical-notes.md`` models; ``products/term_life/model-sec.md`` says
what running in force changes. ``SEC`` adds lifelib's letters to ``S``: ``E`` for in force,
as in ``BasicTerm_SE``, and ``C`` for the compiled form, as in ``basiclife.BasicTerm_SC``,
which this model takes at its C step (KRLIB-SEC-PLAN.md KR2); at this stage it runs in
modelx alone.

**Two clocks.** ``t`` counts months from the valuation date, the same month for every model
point, so the frames of a block line up and sum row by row; ``duration_mth(t)`` counts the
months the policy has been in force, ``duration_mth_init() + t``, and every contractual
quantity reads it: the attained 보험나이, the policy year, the renewal index and the
premium of each cycle, the lapse curve, the renewal decline and the waiver's reset. On a
point issued at the valuation date the two coincide, and the model computes what
:mod:`~.Term_KR_S` computes, cell by cell.

**The opening state.** A point in force carries, beside its count, the premium of the
보험기간 under way, fixed at that term's start at the scale then in force and so history
that today's tables and References cannot rebuild; the share of the policies in force whose
premium is waived; and, in a companion table, the 부활 (*buhwal*, reinstatement) pool by
vintage, the lapses still inside the 36-month window, carried with the module on or off.

**This model is a mechanics demonstration, not a pricing or reserving result.** It is
:mod:`~.Term_KR_S` on another time axis, and it reads :mod:`~.Term_KR_S`'s assumption tables
in place, every assumption unchanged: the contractual mechanics and the premiums are
sourced, and everything else is a standardization, the mortality table a documented
construction. Replace the assumption tables with company data before drawing any
conclusion from the output.

**Spaces.** The model contains two:

:mod:`~.Term_KR_SEC.Data`
    Reads the six input CSVs and holds their filename References. It takes no
    parameters, so each file is read **once per model**, and it checks each as it reads
    it.

:mod:`~.Term_KR_SEC.Projection`
    The by-policy projection, parameterized by ``point_id``: ``Projection[1]`` is an
    ItemSpace projecting model point 1. It reaches the input tables through its ``data``
    Reference, which resolves to the single :mod:`~.Term_KR_SEC.Data` Space.

Input data is **external**: CSVs in the model folder's parent directory, read at run time
rather than stored inside the model. The model folder itself holds no data, so the model
and its inputs must travel together. Four of the tables are :mod:`~.Term_KR_S`'s, read in
place; the model point table, ``model_point_table_sec.csv``, and the 부활 pool,
``lapse_pool_sec.csv``, are this model's own, each generated from :mod:`~.Term_KR_S` and its
table by ``tools/gen_sec_points.py`` and held to them by the tests.

Example:

    >>> import modelx as mx
    >>> model = mx.read_model("products/term_life/Term_KR_SEC")
    >>> model.Projection[11].result_cf()     # the anchor cell in force 130 months
"""

from modelx.serialize.jsonvalues import *

_name = "Term_KR_SEC"

_allow_none = False

_spaces = [
    "Data",
    "Projection"
]
