"""mx2cy's sample run for KLV_DE_SEC: the calls that type every cell.

mx2cy compiles the model's export, and it types each cell from the values this run passes
it and gets back: a cell it never calls compiles as a Python object, with a dict cache,
and the typing guard fails on it (DELIB-SEC-PLAN.md §4, C3).  So the run calls every
``Projection`` cell at least once, on every point of the committed table.  The three
reports and the ten checks reach all but the cells called by name below: the reporting
cells ``model_point`` and the label accessors, which only a reader asks for; ``point_id``,
which only a refusal names; and the *Überschussguthaben* of the whole point, ``av_sur``,
which S publishes beside the cash flows and neither model reads.  The run also asks the
counts, the claims, the reserve and the two balances at every code, which C4 compares.

The run takes the committed points alone, and they leave branches untaken: the caps on
mortality, the premium offset and the interest surplus, a reserve below zero where the
surplus is struck, the surrender floor of a contract older than 2008, a share of the
terminal bonus paid on surrender.  That is enough to type every cell, because every branch
of a cell returns the one type its other branches return.  What the compiled model computes
on those branches is not traced but tested: the compile tests run it on points that take
them, and compare it with modelx.

The label accessors are typed from more than the committed points.  Each returns its
point's column as read, and ``Data`` accepts a table whose labels are blank, which pandas
reads as NaN, or numbers, which modelx returns as they are and the point's first projection
refuses.  An accessor traced on text alone would compile to ``str`` and raise ``TypeError``
on them.  So the run also calls every label on a copy of the table's first point with every
label blank, written to a temporary directory and read by a second instance of the export,
whose ``Data`` reads it by an absolute ``model_point_file``.  mx2cy then types them as
Python objects, as the reporting cells they are, and the compiled model returns what modelx
returns.  Nothing is written beside the export, and no other cell is called there but
``model_point``, ``model_point_table`` and ``input_dir``, which are Python objects already.
"""
import pathlib
import sys
import tempfile

# The export does not raise the recursion limit as modelx does.  The deepest call the
# contract allows is a cold net_cf in the last month of the longest frame: the count's
# chain, two Python frames a month over the 480 months of the longest cover, and the
# reserves' beside it.  10,000 is ten times what that needs.
sys.setrecursionlimit(10_000)

import pandas as pd  # noqa: E402

from KLV_DE_SEC_nomx import mx_model  # noqa: E402
from KLV_DE_SEC_nomx._mx_model import _c_KLV_DE_SEC  # noqa: E402

LABELS = ("policy_id", "sex", "smoker", "prem_freq", "unterjaehrig_form", "cost_id",
          "surplus_use", "scenario_id")

projection = mx_model.Projection
for idx in range(len(mx_model.Data.model_point_table())):
    p = projection[idx]
    p.result_cf()
    p.result_cf_annual()
    p.result_surplus()
    p.check_net_cf(), p.check_pols_roll_fwd(), p.check_decrement_closure()
    p.check_res_roll_fwd(), p.check_surplus_roll_fwd()
    p.check_surr_floor(), p.check_surr_nonneg()
    p.check_equivalence(), p.check_rechnungszins_cap(), p.check_zillmer_cap()
    p.model_point(), p.point_id()
    for label in LABELS:
        getattr(p, label)()
    for t in range(p.proj_len() + 1):
        for timing in (projection.BEF_NB, projection.AFT_MORT, projection.AFT_LAPSE):
            p.pols_if_at(t, timing)
        p.claims(t, projection.ALL)
    for k in range(p.k_start(), p.policy_term()):
        p.av_sur(k)
        for timing in (projection.BEF_PREM, projection.AFT_PREM, projection.AFT_INT):
            p.res_pp_at(k, timing)
        for timing in (projection.BEF_INT, projection.AFT_INT, projection.AFT_CREDIT):
            p.av_sur_at(k, timing)

data = mx_model.Data
blank = pd.read_csv(data.input_dir() / data.model_point_file).iloc[[0]]
blank = blank.assign(**{label: None for label in LABELS})
with tempfile.TemporaryDirectory() as folder:
    path = pathlib.Path(folder) / "blank_labels.csv"
    blank.to_csv(path, index=False)
    second = _c_KLV_DE_SEC()
    second.Data.model_point_file = str(path)
    p = second.Projection[0]
    for label in LABELS:
        getattr(p, label)()
    del p, second
