from pathlib import Path

import modelx as mx
import pytest

ql = pytest.importorskip("QuantLib")


def test_schedule_follows_tenor():
    model = mx.read_model(Path(__file__).resolve().parents[1] / "BasicBonds")
    try:
        bonds = model.Bonds
        data = bonds.bond_data
        months = {"6M": 6, "1Y": 12}
        for tenor, gap in months.items():
            bond_id = data.index[data["tenor"] == tenor][0]
            schedule = bonds.schedule(bond_id)
            first, second = schedule[0], schedule[1]
            assert first + ql.Period(gap, ql.Months) == second
    finally:
        model.close()
