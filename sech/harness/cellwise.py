"""Compiled = live, cell by cell: every value the live text caches on the committed points, against the compiled
build's value of the same cell at the same arguments.

    cellwise.py MODEL WORK OUT.json        (run with the build's compiler tree on PYTHONPATH, as sech.py check does)

MODEL is the released name (X_SEC); WORK the work directory of ``sech.py build MODEL higher`` (X_SECH_nomx_cy in it).
For each point of the model point table, keyed by point_id: the live text (modelx reading X_SECH, staged with the
released product's inputs by ``sech.stage_product``) projects ``net_cf(t)`` over the frame and every ``result_*`` and
``check_*`` cell without arguments, as ``values_live.py`` does; then every Projection cell's cached values are compared
with the compiled item's value of the same cell at the same arguments. Equal means bit-identical (floats ==, both NaN
equal; Series and DataFrames: the same labels and columns with equal values). The compiled item is created afresh for
each point and the cells are called in the live cache's order. Exit 1 on any difference or on a compiled call that
raises where live returned.
"""
import json
import math
import sys
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))


def same(a, b):
    import pandas as pd
    if isinstance(a, pd.DataFrame) or isinstance(b, pd.DataFrame):
        return (isinstance(a, pd.DataFrame) and isinstance(b, pd.DataFrame) and list(a.columns) == list(b.columns)
                and a.index.equals(b.index) and all(same(x, y) for c in a.columns
                                                     for x, y in zip(a[c].tolist(), b[c].tolist())))
    if isinstance(a, pd.Series) or isinstance(b, pd.Series):
        return (isinstance(a, pd.Series) and isinstance(b, pd.Series) and set(a.index) == set(b.index)
                and all(same(a[k], b[k]) for k in a.index))
    try:
        if isinstance(a, float) and isinstance(b, float) and math.isnan(a) and math.isnan(b):
            return True
        return bool(a == b)
    except Exception:  # noqa: BLE001
        return repr(a) == repr(b)


def main(model, work, out):
    import modelx as mx
    import sech
    import pipe
    t0 = time.perf_counter()
    work = Path(work)
    name = model + "H"
    comp = pipe.load(work, name)
    res = {"model": model, "points": 0, "cells": 0, "compared": 0, "bit_identical": 0, "different": [],
           "compiled_raised": [], "per_cell": {}}
    with tempfile.TemporaryDirectory() as tmp:
        prod = sech.stage_product(model, "higher", Path(tmp) / "product")
        live = mx.read_model(str(prod / name), name="live")
        labels = [int(k) for k in live.Data.model_point_table().index]
        reports = [n for n, c in live.Projection.cells.items()
                   if (n.startswith("result_") or n.startswith("check_")) and not c.parameters]
        for label in labels:
            a = live.Projection[label]
            for t in range(int(a.proj_len())):
                a.net_cf(t)
            for r in reports:
                getattr(a, r)()
            b = comp.Projection[label]
            for cname, cell in a.cells.items():
                cached = list(cell._impl.data.items())
                if not cached:
                    continue
                st = res["per_cell"].setdefault(cname, [0, 0])
                fb = getattr(b, cname)
                for args, va in cached:
                    try:
                        vb = fb(*args)
                    except Exception as e:  # noqa: BLE001
                        res["compiled_raised"].append([label, cname, repr(args)[:60], f"{type(e).__name__}: {e}"[:160]])
                        res["compared"] += 1
                        st[0] += 1
                        continue
                    ok = same(va, vb)
                    res["compared"] += 1
                    res["bit_identical"] += ok
                    st[0] += 1
                    st[1] += ok
                    if not ok:
                        res["different"].append([label, cname, repr(args)[:60], repr(va)[:60], repr(vb)[:60]])
            del a, b, live.Projection[label], comp.Projection[label]
            res["points"] += 1
        live.close()
    res["cells"] = len(res["per_cell"])
    res["ok"] = not res["different"] and not res["compiled_raised"]
    res["seconds"] = round(time.perf_counter() - t0, 1)
    Path(out).write_text(json.dumps(res, indent=1))
    show = {k: (v[:10] if isinstance(v, list) else v) for k, v in res.items() if k != "per_cell"}
    print(json.dumps(show))
    return 0 if res["ok"] else 1


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:4]))
