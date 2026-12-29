"""mx2cy's sample run for Pflege_DE_SEC: the calls that type every cell.

mx2cy compiles the model's export, and it types each cell from the values this run passes
it and gets back: a cell it never calls compiles as a Python object, with a dict cache,
and the typing guard fails on it (DELIB-SEC-PLAN.md §4, C3).  So the run calls every
``Projection`` cell at least once.  The two reports and the six checks reach all but the
cells called by name below: the reporting cells ``model_point`` and the label accessors,
which only a reader asks for; ``point_id``, which only a refusal names; ``mort_rate_mth``
and ``prem_net_level_pp``, which are published to be compared with; and ``tar_pols_death``,
which the tariff reads for a *Beitragsrückgewähr* alone.  The run also asks the count and
the claims at every code, which C4 compares.

The run takes two of the committed points, which meet every cell between them: one that
opens with policies in all three ledgers, in the *Karenzzeit* too, and one issued after the
valuation date, whose premium the tariff strikes.  Each call is traced, and all twenty-five
points make two million of them.  The two leave branches untaken, the *Leistungsdynamik*,
the end of the premium term and the caps on the rates among them.  That is enough to type
every cell, because every branch of a cell returns the one type its other branches return.
What the compiled model computes on every branch is not traced but tested: the compile tests
run it on points that take them, and compare it with modelx.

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
# contract allows is a cold net_cf in the last month of the longest frame: the active
# ledger's chain, two Python frames a month over the 1,104 months of the longest cover.
# 10,000 is four times what that needs.
sys.setrecursionlimit(10_000)

import pandas as pd  # noqa: E402

from Pflege_DE_SEC_nomx import mx_model  # noqa: E402
from Pflege_DE_SEC_nomx._mx_model import _c_Pflege_DE_SEC  # noqa: E402

LABELS = ("policy_id", "sex", "staffel_id", "prem_mode")
POINTS = (20, 25)

projection, labels = mx_model.Projection, list(mx_model.Data.model_point_table().index)
for point_id in POINTS:
    p = projection[labels.index(point_id)]
    p.result_cf()
    p.result_states()
    p.check_net_cf(), p.check_pols_roll_fwd(), p.check_states(), p.check_waiver()
    p.check_esc_ledger(), p.check_prem_equiv()
    p.model_point(), p.point_id()
    for label in LABELS:
        getattr(p, label)()
    for t in range(p.proj_len() + 1):
        p.mort_rate_mth(t)
        for timing in (projection.BEF_NB, projection.BEF_DECR, projection.AFT_DECR):
            p.pols_if_at(t, timing)
        for kind in (projection.ANNUITY, projection.LAPSE, projection.DEATH,
                     projection.ALL):
            p.claims(t, kind)
# The last of them is the one the tariff has priced.
p.prem_net_level_pp()
for s in range(p.end_mth()):
    p.tar_pols_death(s)

data = mx_model.Data
blank = pd.read_csv(data.input_dir() / data.model_point_file).iloc[[0]]
blank = blank.assign(**{label: None for label in LABELS})
with tempfile.TemporaryDirectory() as folder:
    path = pathlib.Path(folder) / "blank_labels.csv"
    blank.to_csv(path, index=False)
    second = _c_Pflege_DE_SEC()
    second.Data.model_point_file = str(path)
    p = second.Projection[0]
    for label in LABELS:
        getattr(p, label)()
    del p, second
