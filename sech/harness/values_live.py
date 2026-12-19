"""Live modelx: the higher-level text against the released text, on every committed point.

    values_live.py RELEASED_MODEL_DIR HIGHER_MODEL_DIR OUT.json [VALUES_MAP.json]

For each point of the model point table, in table order (the released Projection keyed by row position, the
higher-level one by point_id): net_cf(t) over the frame, and every result_* and check_* cell without arguments, on
both; then every value the released item holds in its caches is compared with the higher-level value of the same
cell at the same arguments (the integer constants for labels are the same in both texts). DataFrames: same index,
same columns, each value. Equal means bit-identical; the tolerance (rel 1e-10, abs 1e-7) is reported separately.
A released cell the higher-level text does not have fails the comparison (exit 1), unless it is a cell without
parameters that the higher-level text has as a Reference of the same name (``point_id``), whose value is then
compared, or it is listed under ``"__removed__"`` in VALUES_MAP.json with the reason; such cells are reported with
how many values they held, as are the missing ones.
VALUES_MAP.json (optional, beside sample_sech.py as values_map.json) maps a released cell whose signature the
higher-level text changed: {"claims": ["claims", ["ALL"]], "claims_death": ["claims", ["DEATH"]]} compares the
released claims(t) with the higher-level claims(t, ALL); the extra arguments are Reference names of the
higher-level Projection, appended to the released arguments.  ``{"__removed__": {"cell": "reason"}}`` lists the
released cells the text removed on purpose, covered through their callers.
"""
import json
import math
import sys
import time

import modelx as mx
import pandas as pd

RTOL, ATOL = 1e-10, 1e-7


def compare(a, b):
    """(bit_identical, within_tolerance, note)"""
    if isinstance(a, pd.DataFrame) or isinstance(b, pd.DataFrame):
        if not (isinstance(a, pd.DataFrame) and isinstance(b, pd.DataFrame)) or list(a.columns) != list(b.columns) \
                or not a.index.equals(b.index):
            return False, False, "frame shape"
        bit = tol = True
        for c in a.columns:
            for x, y in zip(a[c].tolist(), b[c].tolist()):
                bi, ti, _ = compare(x, y)
                bit &= bi
                tol &= ti
        return bit, tol, ""
    if isinstance(a, pd.Series) or isinstance(b, pd.Series):
        ok = isinstance(a, pd.Series) and isinstance(b, pd.Series) and a.equals(b)
        return ok, ok, ""
    if isinstance(a, bool) or isinstance(b, bool):
        return bool(a) == bool(b), bool(a) == bool(b), ""
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        if isinstance(a, float) and isinstance(b, float) and math.isnan(a) and math.isnan(b):
            return True, True, ""
        return a == b, math.isclose(a, b, rel_tol=RTOL, abs_tol=ATOL), ""
    try:
        eq = bool(a == b)
    except Exception:              # noqa: BLE001
        eq = repr(a) == repr(b)
    return eq, eq, ""


def main(rel_dir, hi_dir, out, map_path=None):
    t0 = time.perf_counter()
    rel = mx.read_model(rel_dir, name="released")
    hi = mx.read_model(hi_dir, name="higher")
    labels = [int(k) for k in rel.Data.model_point_table().index]
    assert tuple(rel.Projection.parameters) == ("idx",), rel.Projection.parameters
    assert tuple(hi.Projection.parameters) == ("point_id",), hi.Projection.parameters
    assert labels == [int(k) for k in hi.Data.model_point_table().index]
    remap = json.load(open(map_path)) if map_path else {}
    reports = [n for n, c in rel.Projection.cells.items()
               if (n.startswith("result_") or n.startswith("check_")) and not c.parameters]
    res = {"points": len(labels), "reports": reports, "compared": 0, "bit_identical": 0, "within_tolerance": 0,
           "unequal": [], "missing_cells": {}, "removed_declared": {}, "as_reference": {}}
    removed = remap.pop("__removed__", {})
    for i, label in enumerate(labels):
        a, b = rel.Projection[i], hi.Projection[label]
        for t in range(int(a.proj_len())):
            a.net_cf(t)
            b.net_cf(t)
        for r in reports:
            getattr(a, r)()
            getattr(b, r)()
        for name, cell in a.cells.items():
            bname, extra = remap.get(name, (name, []))
            extra = tuple(getattr(b, r) for r in extra)
            if bname not in b.cells:
                if not cell.parameters and name in b.refs:
                    for args in list(cell._impl.data.keys()):
                        bit, tol, _ = compare(cell._impl.data[args], getattr(b, name))
                        res["compared"] += 1
                        res["bit_identical"] += bit
                        res["within_tolerance"] += tol
                        res["as_reference"][name] = res["as_reference"].get(name, 0) + 1
                        if not bit:
                            res["unequal"].append([label, name, "()", repr(cell._impl.data[args])[:60],
                                                   repr(getattr(b, name))[:60], tol])
                elif name in removed:
                    res["removed_declared"][name] = res["removed_declared"].get(name, 0) + len(cell)
                else:
                    res["missing_cells"][name] = res["missing_cells"].get(name, 0) + len(cell)
                continue
            for args in list(cell._impl.data.keys()):
                va = cell._impl.data[args]
                vb = b.cells[bname](*(tuple(args) + extra))
                bit, tol, note = compare(va, vb)
                res["compared"] += 1
                res["bit_identical"] += bit
                res["within_tolerance"] += tol
                if not bit:
                    res["unequal"].append([label, name, repr(args)[:60], repr(va)[:60], repr(vb)[:60], tol])
        del rel.Projection[i], hi.Projection[label]
    res["remapped"] = remap
    res["removed_reasons"] = removed
    res["seconds"] = round(time.perf_counter() - t0, 1)
    res["ok"] = not res["unequal"] and not res["missing_cells"]
    rel.close()
    hi.close()
    json.dump(res, open(out, "w"), indent=1)
    show = dict(res)
    show["unequal"] = res["unequal"][:10]
    print(json.dumps(show, indent=1))
    return 0 if res["ok"] else 1


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:5]))
