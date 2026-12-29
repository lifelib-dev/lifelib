"""mx2cy's sample run for Riester_DE_SEC: the calls that type every cell.

mx2cy compiles the model's export, and it types each cell from the values this run passes
it and gets back: a cell it never calls compiles as a Python object, with a dict cache,
and the typing guard fails on it (DELIB-SEC-PLAN.md §4, C3).  So the run calls every
``Projection`` cell at least once, on every point of the committed table.  The three
reports and the six checks reach all but the cells called by name below: the reporting
cells ``model_point`` and the label accessors, and the *Garantielücke* at the
*Rentenbeginn*, which only a reader asks for; ``point_id``, which only a refusal names; and
the calendar year and the three running totals of a policy year, which no cash flow reads.
The run also asks the counts, the claims and the two account values at every code, which C4
compares.

The run takes the committed points alone, and they leave branches untaken: the caps on
mortality and on the biometric carve-out, a certain exit, a transfer charge above the
account.  That is enough to type every cell, because every branch of a cell returns the one
type its other branches return.  What the compiled model computes on those branches is not
traced but tested: the compile tests run it on points that take them, and compare it with
modelx.

The label accessors are typed from more than the committed points.  Each returns its
point's column as read, and ``Data`` accepts a table whose labels are blank, which pandas
reads as NaN, or numbers, which modelx returns as they are and the point's first projection
refuses where it reads what they name.  An accessor traced on text alone would compile to
``str`` and raise ``TypeError`` on them.  So the run also calls every label on a copy of the
table's first point with every label blank, written to a temporary directory and read by a
second instance of the export, whose ``Data`` reads it by an absolute ``model_point_file``.
mx2cy then types them as Python objects, as the reporting cells they are, and the compiled
model returns what modelx returns.  Nothing is written beside the export, and no other cell
is called there but ``model_point``, ``model_point_table`` and what it reads, which are
Python objects already.
"""
import pathlib
import sys
import tempfile

# The export does not raise the recursion limit as modelx does.  The deepest call the
# contract allows is a cold net_cf in the last month of the longest frame: the count's
# chain, two Python frames a month over the 1,140 months of the longest contract.  10,000 is
# four times what that needs.
sys.setrecursionlimit(10_000)

import pandas as pd  # noqa: E402

from Riester_DE_SEC_nomx import mx_model  # noqa: E402
from Riester_DE_SEC_nomx._mx_model import _c_Riester_DE_SEC  # noqa: E402

LABELS = ("policy_id", "sex", "contrib_form", "income_id", "zulage_id", "prem_freq",
          "scenario_id")

projection = mx_model.Projection
for idx in range(len(mx_model.Data.model_point_table())):
    p = projection[idx]
    p.result_cf()
    p.result_cf_annual()
    p.result_acct()
    p.check_net_cf(), p.check_av_roll_fwd(), p.check_guar_roll_fwd()
    p.check_pols_roll_fwd(), p.check_conversion(), p.check_zulage_lag()
    p.model_point(), p.point_id(), p.garantieluecke_conv_pp()
    for label in LABELS:
        getattr(p, label)()
    for t in range(p.proj_len() + 1):
        p.calendar_year(t)
        for timing in (projection.BEF_NB, projection.BEF_DECR, projection.AFT_DECR):
            p.pols_if_at(t, timing)
        p.claims(t, projection.ALL)
    for y in range(p.y_start(), p.y_end() + 1):
        p.zulage_cum_pp(y), p.pool_gefoerdert_pp(y), p.pool_ungefoerdert_pp(y)
        for timing in (projection.BEF_PREM, projection.AFT_PREM, projection.AFT_INT):
            p.av_total_pp_at(y, timing), p.av_total_at(y, timing)

data = mx_model.Data
blank = pd.read_csv(data.input_dir() / data.model_point_file).iloc[[0]]
blank = blank.assign(**{label: None for label in LABELS})
with tempfile.TemporaryDirectory() as folder:
    path = pathlib.Path(folder) / "blank_labels.csv"
    blank.to_csv(path, index=False)
    second = _c_Riester_DE_SEC()
    second.Data.model_point_file = str(path)
    p = second.Projection[0]
    for label in LABELS:
        getattr(p, label)()
    del p, second
