"""mx2cy's sample run for Term_US_SECH: the model run on its committed policies.

For every policy of the committed table it computes the three reports, then calls the cells only a reader asks for
(``model_point``, the four label accessors and ``band``), ``phase`` before issue, in cover and from the month cover
ends, and the count in that month, which the roll-forward reads, so that every cell is typed from the values it
computes.
"""
import sys

# The export does not raise the recursion limit as modelx does (F7).  The deepest call the
# contract allows, a cold net_cf in the last month of the longest frame, needs a limit of
# 1,881 in the export, and the reports below, which run in ascending t, need 48 (measured
# at M14).  10,000 is five times the first.
sys.setrecursionlimit(10_000)

from Term_US_SECH_nomx import mx_model  # noqa: E402

projection = mx_model.Projection
for key in mx_model.Data.model_point_table().index:
    p = projection[int(key)]
    p.result_cf()
    p.result_pols()
    p.result_cf_annual()
    p.model_point(), p.sex(), p.rate_class(), p.plan(), p.premium_mode()
    p.band()
    for t in range(p.proj_len() + 1):
        p.phase(t)
    p.pols_if_at(p.proj_len(), projection.BEF_NB)
