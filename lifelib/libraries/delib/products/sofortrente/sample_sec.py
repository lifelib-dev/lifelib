"""mx2cy's sample run for Sofort_DE_SEC: the calls that type every cell.

mx2cy compiles the model's export, and it types each cell from the values this run passes
it and gets back: a cell it never calls compiles as a Python object, with a dict cache,
and the typing guard fails on it (DELIB-SEC-PLAN.md §4, C3).  So the run calls every
``Projection`` cell at least once, on every point of the committed table.  The two reports
and the nine checks reach all but the cells called by name below: the reporting cells
``model_point`` and the label accessors, which only a reader asks for; ``point_id``, which
only a refusal names; the policy's calendar, ``entry_year``, ``policy_year`` and
``calendar_year``, which no cash flow reads; and S's two monthly cells of the tariff's
mortality, whose policy-year form the tariff reads.  The run also asks the counts and the
two flows at every code they take, which C4 compares.

The run takes the committed points alone, and they leave branches untaken: the cap on
mortality, a bisection that uses all its steps, a refund exhausted before the valuation
date.  That is enough to type every cell, because every branch of a cell returns the one
type its other branches return.  What the compiled model computes on those branches is not
traced but tested: the compile tests run it on points that take them, and compare it with
modelx.

The label accessors are typed from more than the committed points.  Each returns its
point's column as read, and ``Data`` accepts a table whose labels are blank, which pandas
reads as NaN, as the second life's sex is on a single life, or numbers, which modelx returns
as they are and the point's first projection refuses.  An accessor traced on text alone
would compile to ``str`` and raise ``TypeError`` on them.  So the run also calls every label
on a copy of the table's first point with every label blank, written to a temporary
directory and read by a second instance of the export, whose ``Data`` reads it by an
absolute ``model_point_file``.  mx2cy then types them as Python objects, as the reporting
cells they are, and the compiled model returns what modelx returns.  Nothing is written
beside the export, and no other cell is called there but ``model_point``,
``model_point_table`` and ``input_dir``, which are Python objects already.
"""
import pathlib
import sys
import tempfile

# The export does not raise the recursion limit as modelx does.  The deepest call the
# contract allows is a cold net_cf in the last month of the longest frame: the chain of
# one life's survival, or of the instalments paid, two Python frames a month over the 1452
# months of a life insured from birth.  10,000 is three times what that needs.
sys.setrecursionlimit(10_000)

import pandas as pd  # noqa: E402

from Sofort_DE_SEC_nomx import mx_model  # noqa: E402
from Sofort_DE_SEC_nomx._mx_model import _c_Sofort_DE_SEC  # noqa: E402

LABELS = ("policy_id", "refund_form", "payment_timing", "surplus_form")


def call_labels(p):
    """Every label accessor of a point, ``sex`` for both lives."""
    for label in LABELS:
        getattr(p, label)()
    p.sex(1), p.sex(2)


projection = mx_model.Projection
for idx in range(len(mx_model.Data.model_point_table())):
    p = projection[idx]
    p.result_cf()
    p.result_pols()
    p.check_net_cf(), p.check_lives_roll_fwd(), p.check_annuity_roll_fwd()
    p.check_refund_run_off(), p.check_payment_factor(), p.check_guarantee_certain()
    p.check_equivalence(), p.check_death_option_xor(), p.check_tariff_int_rate()
    p.model_point(), p.point_id(), p.entry_year()
    call_labels(p)
    for t in range(p.proj_len() + 1):
        p.policy_year(t), p.calendar_year(t)
        for life in (1, 2):
            p.mort_rate_tariff(t, life), p.mort_rate_tariff_mth(t, life)
        for timing in (projection.BEF_NB, projection.BEF_DECR):
            p.pols_if_at(t, timing)
        for kind in (projection.ANNUITANT, projection.SURVIVOR, projection.ALL):
            p.annuity_payments(t, kind)
        for kind in (projection.GUARANTEE, projection.REFUND, projection.ALL):
            p.claims(t, kind)

data = mx_model.Data
blank = pd.read_csv(data.input_dir() / data.model_point_file).iloc[[0]]
blank = blank.assign(**{label: None for label in (*LABELS, "sex", "surv_sex")})
with tempfile.TemporaryDirectory() as folder:
    path = pathlib.Path(folder) / "blank_labels.csv"
    blank.to_csv(path, index=False)
    second = _c_Sofort_DE_SEC()
    second.Data.model_point_file = str(path)
    p = second.Projection[0]
    call_labels(p)
    del p, second
