import pathlib
import pytest
import numpy as np

modelx = pytest.importorskip("modelx")
scipy = pytest.importorskip("scipy")

HERE = pathlib.Path(__file__).resolve()
EX4_PATH = HERE.parents[2] / "libraries" / "savings" / "CashValue_ME_EX4"


def test_cashvalue_me_ex4_formula_option_put():
    model = modelx.read_model(EX4_PATH)
    try:
        res = model.Projection.formula_option_put(120)
        expected = np.array([
            27116.49437741,
            104840.91429683,
            2044594.24701365,
            3793289.6639734,
            10936999.8977298,
        ])
        np.testing.assert_allclose(res, expected, rtol=1e-5)
    finally:
        model.close()


@pytest.mark.parametrize("model_dir, table", [
    # model_point_table is an alias of one of these tables, so each table
    # read from a file is checked, not only the alias.
    ("savings/CashValue_ME", "model_point_samples"),
    ("savings/CashValue_ME_EX1", "model_point_1"),
    ("savings/CashValue_ME_EX1", "model_point_moneyness"),
    ("savings/CashValue_ME_EX2", "model_point_1"),
    ("savings/CashValue_ME_EX2", "model_point_moneyness"),
    ("savings/CashValue_ME_EX4", "model_point_1"),
    ("savings/CashValue_ME_EX4", "model_point_moneyness"),
    ("savings/CashValue_SE", "model_point_samples"),
    ("economic/CashValue_ME_G2PP", "model_point_1"),
    ("economic/CashValue_ME_G2PP", "model_point_moneyness"),
    ("economic/CashValue_ME_LMM", "model_point_1"),
    ("economic/CashValue_ME_LMM", "model_point_moneyness"),
])
def test_cashvalue_model_point_index_name(model_dir, table):
    model_path = HERE.parents[2] / "libraries" / model_dir
    model = modelx.read_model(model_path)
    try:
        assert getattr(model.Projection, table).index.name == "point_id"
        assert model.Projection.model_point_table.index.name == "point_id"
    finally:
        model.close()


@pytest.mark.parametrize("library, model_name", [
    ("savings", "CashValue_ME"),
    ("savings", "CashValue_ME_EX1"),
    ("savings", "CashValue_ME_EX2"),
    ("savings", "CashValue_ME_EX4"),
    ("savings", "CashValue_SE"),
    ("economic", "CashValue_ME_G2PP"),
    ("economic", "CashValue_ME_LMM"),
])
def test_cashvalue_level_premium_zero_before_issue(library, model_name):
    model_path = HERE.parents[2] / "libraries" / library / model_name
    model = modelx.read_model(model_path)
    try:
        proj = model.Projection
        tbl = proj.model_point_table.copy()
        if model_name in ("CashValue_ME_EX1", "CashValue_ME_EX2"):
            tbl = tbl.iloc[:1].copy()
            tbl.iloc[0, tbl.columns.get_loc("spec_id")] = "C"
            tbl.iloc[0, tbl.columns.get_loc("duration_mth")] = -6
            tbl.iloc[0, tbl.columns.get_loc("premium_pp")] = 1000
            lvl_id = tbl.index[0]
        else:
            lvl_id = tbl.index[tbl["spec_id"] == "C"][0]
            tbl.loc[lvl_id, "duration_mth"] = -6
        proj.model_point_table = tbl

        if model_name == "CashValue_ME_EX2":
            space = proj[1]
        elif model_name == "CashValue_SE":
            proj.point_id = lvl_id
            space = proj
        else:
            space = proj

        expected_prem = tbl.loc[lvl_id, "premium_pp"]
        if model_name == "CashValue_SE":
            assert all(space.premium_pp(t) == 0 for t in range(6))
            assert space.premium_pp(6) == expected_prem
        elif model_name in ("CashValue_ME_EX4", "CashValue_ME_G2PP", "CashValue_ME_LMM"):
            n = len(space.scen_index())
            pos = list(tbl.index).index(lvl_id)
            sl = slice(pos * n, (pos + 1) * n)
            assert all(np.all(space.premium_pp(t)[sl] == 0) for t in range(6))
            assert np.all(space.premium_pp(6)[sl] == expected_prem)
        else:
            assert all(np.all(space.premium_pp(t).loc[lvl_id] == 0) for t in range(6))
            assert np.all(space.premium_pp(6).loc[lvl_id] == expected_prem)

        if model_name == "CashValue_ME":
            assert space.av_pp_at(6, "BEF_PREM").loc[lvl_id] == 0
            assert space.check_av_roll_fwd()
            assert space.check_margin()
    finally:
        model.close()
