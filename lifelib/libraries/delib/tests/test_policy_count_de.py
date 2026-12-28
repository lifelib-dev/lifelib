"""Every S model's cash flows follow the policies its model points count.

A model point's ``pols_if_init`` is the policies it stands for, 1.0 on every shipped point,
and ``pols_if_init()`` reads it.  A charge written as an amount instead of an amount per
policy gives the same figures at 1.0 and the wrong ones at any other count, so the shipped
points can't tell the two apart.  These tests read each model from a copy whose model points
count twice the policies, and a doubled block has to double every column of ``result_cf()``,
to the bit: a factor of two is a power of two, which scales a product and a sum without a
rounding.

The SEC models count a block of policies in the same column, renamed ``policy_count``
(DELIB-SEC-PLAN.md D5), so this is also what lets each one agree with its S model.
"""
import shutil

import modelx as mx
import numpy as np
import pandas as pd
import pytest

from de_registry import MODELS, is_sec, model_path

#: A new-business point and an in-force point of each model, whose flows are compared.
POINTS = {
    "KLV_DE_S": (1, 10), "RV_DE_S": (1, 6), "FRV_DE_S": (1, 6), "Index_DE_S": (1, 8),
    "Basis_DE_S": (1, 6), "Riester_DE_S": (2, 1), "Sofort_DE_S": (1, 10),
    "RLV_DE_S": (1, 8), "BU_DE_S": (1, 7), "Pflege_DE_S": (1, 11),
}


def test_every_s_model_is_covered():
    """A model registered without a row in :data:`POINTS` would go untested."""
    assert set(POINTS) == {name for name in MODELS if not is_sec(name)}


@pytest.mark.parametrize("name", sorted(POINTS))
def test_the_count_in_force_at_the_start_is_the_model_point_column(name, tmp_path):
    """``pols_if_init()`` is the column, and a doubled column doubles every cash flow.

    The checks still hold on the doubled block: each one's tolerance is scaled by the count.
    """
    path = model_path(name)
    table = pd.read_csv(path.parent / "model_point_table.csv", index_col="point_id")
    assert "policy_id" in table.columns and table["policy_id"].is_unique
    assert str(table["pols_if_init"].dtype) == "float64" and (table["pols_if_init"] > 0).all()
    for csv in path.parent.glob("*.csv"):
        shutil.copy(csv, tmp_path / csv.name)
    dest = shutil.copytree(path, tmp_path / path.name,
                           ignore=shutil.ignore_patterns("__pycache__"))
    table["pols_if_init"] *= 2.0
    table.to_csv(tmp_path / "model_point_table.csv")

    shipped = mx.read_model(path, name=name + "_shipped")
    doubled = mx.read_model(dest, name=name + "_doubled")
    try:
        for point in POINTS[name]:
            one, two = shipped.Projection[point], doubled.Projection[point]
            assert one.pols_if_init() == table.loc[point, "pols_if_init"] / 2.0
            assert two.pols_if_init() == table.loc[point, "pols_if_init"]
            a, b = one.result_cf(), two.result_cf()
            assert list(a.columns) == list(b.columns) and list(a.index) == list(b.index)
            for column in a.columns:
                got, want = b[column].to_numpy(dtype=float), 2.0 * a[column].to_numpy(dtype=float)
                assert np.array_equal(got, want), (
                    name, point, column, a.index[got != want][:5].tolist())
            checks = [c for c in two.cells if c.startswith("check_")
                      and not c.endswith("_resid") and not two.cells[c].parameters]
            assert checks and all(getattr(two, c)() is True for c in checks), checks
    finally:
        shipped.close()
        doubled.close()
