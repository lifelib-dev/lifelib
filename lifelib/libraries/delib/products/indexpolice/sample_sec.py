"""mx2cy's sample run for Index_DE_SEC: the calls that type every cell.

mx2cy compiles the model's export, and it types each cell from the values this run passes
it and gets back: a cell it never calls compiles as a Python object, with a dict cache,
and the typing guard fails on it (DELIB-SEC-PLAN.md §4, C3).  So the run calls every
``Projection`` cell at least once, on every point of the committed table.  The three
reports and the six checks reach all but the cells called by name below: the reporting
cells ``model_point`` and the label accessors, which only a reader asks for; ``point_id``,
which only a refusal names; ``is_anniv``, which only a decrement of certainty asks; and
those of S's which no other cell reads, the attained age and the index by policy year, the
month of the *Indexjahr*, the account in force at each instant, the budget ratio and the
*Leibrente* the capital buys.  The run also asks the counts, the claims and both accounts at
every code, which C4 compares.

The run takes the committed points alone, and they leave branches untaken: a decrement of
certainty, the cap on the acquisition charge, the floor of the five-year spread, a current
*Rentenfaktor* above the guaranteed one.  That is enough to type every cell, because every
branch of a cell returns the one type its other branches return.  What the compiled model
computes on those branches is not traced but tested: the compile tests run it on points that
take them, and compare it with modelx.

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
# chain, two Python frames a month over the 480 months of the longest Aufschubdauer.
# 10,000 is ten times what that needs.
sys.setrecursionlimit(10_000)

import pandas as pd  # noqa: E402

from Index_DE_SEC_nomx import mx_model  # noqa: E402
from Index_DE_SEC_nomx._mx_model import _c_Index_DE_SEC  # noqa: E402

LABELS = ("policy_id", "sex", "prem_form", "prem_freq", "payoff_form", "index_id",
          "elect_id", "ann_option")

projection = mx_model.Projection
for idx in range(len(mx_model.Data.model_point_table())):
    p = projection[idx]
    p.result_cf()
    p.result_cf_annual()
    p.result_index()
    p.check_net_cf(), p.check_av_roll_fwd(), p.check_pols_roll_fwd()
    p.check_surplus_alloc(), p.check_lock_in(), p.check_index_credit()
    p.index_budget_ratio(), p.rentenfaktor(), p.ann_monthly_pp()
    p.model_point(), p.point_id()
    for label in LABELS:
        getattr(p, label)()
    for t in range(p.proj_len() + 1):
        p.is_anniv(t), p.index_month(t)
        for timing in (projection.BEF_NB, projection.AFT_DEATH, projection.AFT_LAPSE):
            p.pols_if_at(t, timing)
        p.claims(t, projection.ALL)
    for k in range(p.k_start(), p.proj_len_y()):
        p.age_y(k)
        for timing in (projection.BEF_PREM, projection.AFT_PREM, projection.AFT_CHARGE,
                       projection.AFT_GUAR, projection.AFT_CREDIT):
            p.av_at(k, timing), p.av_min_pp_at(k, timing)
        for m in range(1, 13):
            if 12 * k + m - 1 >= p.duration_mth_init():
                p.index_return_capped(k, m)

data = mx_model.Data
blank = pd.read_csv(data.input_dir() / data.model_point_file).iloc[[0]]
blank = blank.assign(**{label: None for label in LABELS})
with tempfile.TemporaryDirectory() as folder:
    path = pathlib.Path(folder) / "blank_labels.csv"
    blank.to_csv(path, index=False)
    second = _c_Index_DE_SEC()
    second.Data.model_point_file = str(path)
    p = second.Projection[0]
    for label in LABELS:
        getattr(p, label)()
    del p, second
