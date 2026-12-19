from pathlib import Path

import modelx as mx
import numpy as np


def test_accumulated_rate_at_zero_volatility():
    model = mx.read_model(Path(__file__).resolve().parents[1] / "BasicHullWhite")
    try:
        hw = model.HullWhite
        hw.sigma = 0.0
        hw.scen_size = 3
        for step in (1, 2):
            np.testing.assert_allclose(hw.accum_short_rate2(step), -np.log(hw.mkt_zcb(step)))
    finally:
        model.close()
