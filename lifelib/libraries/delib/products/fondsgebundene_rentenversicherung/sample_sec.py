"""mx2cy's sample run for FRV_DE_SEC: the calls that type every cell.

mx2cy compiles the model's export, and it types each cell from the values this run passes
it and gets back: a cell it never calls compiles as a Python object, with a dict cache,
and the typing guard fails on it (DELIB-SEC-PLAN.md §4, C3).  So the run calls every
``Projection`` cell at least once, on every point of the committed table.  The two reports
and the seven checks reach all but the cells called by name below: the reporting cells
``model_point`` and the label accessors, which only a reader asks for; ``point_id``, which
only a refusal names; the *Kapitalwahlrecht*, the in-force fund, the *Rentenfaktoren* and
the annuity they buy, and the three yield cells, which stand beside the cash flows and
enter none.  The run also asks the counts and the claims at every code, which C4 compares.

The run takes the committed points alone, and they leave branches untaken: a fund its
charges use up, the cap on the lapse rate, the dynamic lapse, which ships off.  That is
enough to type every cell, because every branch of a cell returns the one type its other
branches return.  What the compiled model computes on those branches is not traced but
tested: the compile tests run it on points that take them, and compare it with modelx.

The label accessors are typed from more than the committed points.  Each returns its
point's column as read, and ``Data`` accepts a table whose labels are blank, which pandas
reads as NaN, or numbers, which modelx returns as they are and the point's first projection
refuses.  An accessor traced on text alone would compile to ``str`` and raise ``TypeError``
on them.  So the run also calls the labels on a copy of the table's first point with every
label blank, written to a temporary directory and read by a second instance of the export,
whose ``Data`` reads it by an absolute ``model_point_file``.  mx2cy then types them as
Python objects, as the reporting cells they are, and the compiled model returns what modelx
returns.  ``sex`` is not among them: it refuses what is neither M nor F, so it returns text
or nothing.  Nothing is written beside the export, and no other cell is called there but
``model_point``, ``model_point_table`` and ``input_dir``, which are Python objects already.
"""
import pathlib
import sys
import tempfile

# The export does not raise the recursion limit as modelx does.  The deepest call the
# contract allows is a cold net_cf in the last month of the longest frame: the chains of
# the count, of the units and of the two ledgers, two Python frames a month over the 804
# months of the longest cover.  10,000 is six times what that needs.
sys.setrecursionlimit(10_000)

import pandas as pd  # noqa: E402

from FRV_DE_SEC_nomx import mx_model  # noqa: E402
from FRV_DE_SEC_nomx._mx_model import _c_FRV_DE_SEC  # noqa: E402

LABELS = ("policy_id", "prem_form", "db_form", "charge_id", "scenario_id",
          "rentenfaktor_id")

projection = mx_model.Projection
for idx in range(len(mx_model.Data.model_point_table())):
    p = projection[idx]
    p.result_cf()
    p.result_fund()
    p.check_net_cf(), p.check_prem_split(), p.check_units_roll_fwd()
    p.check_av_roll_fwd(), p.check_benefit_funding(), p.check_pols_roll_fwd()
    p.check_acq_charge()
    p.model_point(), p.point_id(), p.sex(), p.kapitalwahl()
    for label in LABELS:
        getattr(p, label)()
    p.gross_return_ref(), p.irr_ann(), p.reduction_in_yield()
    p.annuity_mth_pp()
    for t in range(p.proj_len() + 1):
        for timing in (projection.BEF_NB, projection.BEF_DECR, projection.AFT_DEATH,
                       projection.AFT_DECR):
            p.pols_if_at(t, timing)
        for timing in (projection.BEF_CHARGE, projection.AFT_CHARGE, projection.AFT_WD,
                       projection.BEF_DECR):
            p.av_pp_at(t, timing), p.av_at(t, timing)
        p.claims(t, projection.ALL)

data = mx_model.Data
blank = pd.read_csv(data.input_dir() / data.model_point_file).iloc[[0]]
blank = blank.assign(**{label: None for label in LABELS})
with tempfile.TemporaryDirectory() as folder:
    path = pathlib.Path(folder) / "blank_labels.csv"
    blank.to_csv(path, index=False)
    second = _c_FRV_DE_SEC()
    second.Data.model_point_file = str(path)
    p = second.Projection[0]
    for label in LABELS:
        getattr(p, label)()
    del p, second
