"""mx2cy's sample run for BU_DE_SEC: the calls that type every cell.

mx2cy compiles the model's export, and it types each cell from the values this run passes
it and gets back: a cell it never calls compiles as a Python object, with a dict cache,
and the typing guard fails on it (DELIB-SEC-PLAN.md §4, C3).  So the run calls every
``Projection`` cell at least once.  The two reports and the seven checks reach all but the
cells called by name below: the reporting cells ``model_point`` and the label accessors,
which only a reader asks for, and ``point_id``, which only a refusal names.  The run also
asks the count and the claims at every code, which C4 compares.

The run takes four of the committed points, the shortest that meet every cell: a
new-business one with a *Karenzzeit*, whose premium the first-order run strikes; one that
opens with policies in all three ledgers and escalates; one in its last covered month; and
one issued after the valuation date.  Each call is traced, and the anchor point alone makes
six hundred thousand.  The four leave branches untaken, a *Leistungsendalter* before the end
of cover and the caps on the rates among them.  That is enough to type every cell,
because every branch of a cell returns the one type its other branches return.  What the
compiled model computes on every branch is not traced but tested: the compile tests run it
on points that take them, and compare it with modelx.

The label accessors are typed from more than the committed points.  Each returns its
point's column as read, and ``Data`` accepts a table whose labels are blank, which pandas
reads as NaN, or numbers, which modelx returns as they are and the point's first projection
refuses.  An accessor traced on text alone would compile to ``str`` and raise ``TypeError``
on them.  So the run also calls every label on a copy of the table's first point with every
label blank, written to a temporary directory and read by a second instance of the export,
whose ``Data`` reads it by an absolute ``model_point_file``.  mx2cy then types them as
Python objects, as the reporting cells they are, and the compiled model returns what modelx
returns.  Nothing is written beside the export, and no other cell is called there but
``model_point``, ``model_point_table``, ``freq_loading_table`` and ``input_dir``, which are
Python objects already.
"""
import pathlib
import sys
import tempfile

# The export does not raise the recursion limit as modelx does.  The deepest call the
# contract allows is a cold net_cf in the last month of the longest frame: the active
# ledger's chain, two Python frames a month over the 624 months of the longest cover.
# 10,000 is eight times what that needs.
sys.setrecursionlimit(10_000)

import pandas as pd  # noqa: E402

from BU_DE_SEC_nomx import mx_model  # noqa: E402
from BU_DE_SEC_nomx._mx_model import _c_BU_DE_SEC  # noqa: E402

LABELS = ("sex", "berufsgruppe", "premium_form", "prem_mode")
POINTS = (8, 14, 17, 24)

projection, labels = mx_model.Projection, list(mx_model.Data.model_point_table().index)
for point_id in POINTS:
    p = projection[labels.index(point_id)]
    p.result_cf()
    p.result_states()
    p.check_net_cf(), p.check_states(), p.check_pols_roll_fwd(), p.check_dis_roll_fwd()
    p.check_runoff_roll_fwd(), p.check_prem_split(), p.check_cover_end()
    p.model_point(), p.point_id()
    for label in LABELS:
        getattr(p, label)()
    for t in range(p.proj_len() + 1):
        for timing in (projection.BEF_NB, projection.BEF_DECR, projection.AFT_DECR):
            p.pols_if_at(t, timing)
        for kind in (projection.BU_RENTE, projection.REINTEGRATION, projection.LAPSE,
                     projection.ALL):
            p.claims(t, kind)

data = mx_model.Data
blank = pd.read_csv(data.input_dir() / data.model_point_file).iloc[[0]]
blank = blank.assign(**{label: None for label in LABELS})
with tempfile.TemporaryDirectory() as folder:
    path = pathlib.Path(folder) / "blank_labels.csv"
    blank.to_csv(path, index=False)
    second = _c_BU_DE_SEC()
    second.Data.model_point_file = str(path)
    p = second.Projection[0]
    for label in LABELS:
        getattr(p, label)()
    del p, second
