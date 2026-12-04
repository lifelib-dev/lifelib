"""Domain-equality grid: the released X_SEC against the higher-level X_SECH on direct calls, one model per call.

    source $SECH_WORK/env.sh   (SECH_PRODUCTS, SECH_BRANCH, PROPOSED, SECH_PY; sech/harness/runs/README.md)
    $SECH_PY domaingrid.py MODEL [-j JOBS] [--variant NAME ...] [--cell NAME ...] [--cap N]

MODEL is a released model name (e.g. Term_US_SEC), found as sech.py finds it. The rule checked, per call: where
the released Projection refuses, the higher-level one refuses too (type and message may differ); where the released
one returns a value, the higher-level one returns the same value (exact ==, or both NaN; a Series/DataFrame result is
the same when both have the same labels, and columns, with equal values).

Cells: every Projection cell of the released text that is in the higher-level text (or mapped by values_map.json
beside sample_sech.py) whose formula, in either text, reads Data (``data.`` in the code, docstrings and comments
excluded) or calls a cell that does (one level).  Cells with no parameters are called once.  Cells in one text only
are listed as skipped.  Arguments: a grid per parameter, its role from its name and spec_sec.py (time-like: below the
first key, the committed range, every released extent +-1 and 2x, the spec size +-, 5000, the doctored keys of
the variant, and, on an in-force point of duration_mth d > 0, the point's past: -d-1, -d, -d+1, -d//2, -2, -1 for a
month-like parameter, the same in policy years (Y = d//12 and ceil(d/12): -Y-1, -Y, -Y+1, -Y//2, -2, -1) for a
year- or age-like one, YEAR_NAMES and AGE_NAMES; label: 0 .. spec size, and -1), the cross product sampled
deterministically to --cap calls (400) per cell and point.  Points: the first committed point, the first
future-issued (duration_mth < 0) and the first in-force (duration_mth > 0) point, by point_id; the released
Projection is keyed by row position in the variant's table.

Variants: the committed tables, then for each CSV the Data spaces read, a copy with (a) ``below`` a row keyed below
the first numeric key (-1; and ``below1``, first - 1, when that is 0 or more), (b) ``beyond`` a row keyed one past
the largest key (a and b in every group of a grouped table, e.g. every sex), (c) ``gap`` one interior row removed
(within the first group), (e) ``permuted`` every row in reverse order (any table of two rows or more: the
text must not depend on the file's row order), each alone, under $SECH_WORK/grid/MODEL/VARIANT/; and with --far, (d) for a table keyed
by month (``t`` or ``*_mth``), ``far``: a row 1,500 months past each group's last, its non-integer numbers raised by
0.01, so that a released clamp to the last month an array holds shows.  "Load" is every
parameterless Data cell of a text evaluated; both refusing is agreement (calls skipped), one refusing is a DIFF.
One process per variant loads both models (modelx live, model.path pointed into the variant folder).

Output: $SECH_WORK/grid/MODEL.json (per variant and per cell counts, every DIFF with point, args and both
outcomes) and the line ``MODEL: cells N, calls C, variants V, DIFF D (cells with DIFF: K), array accidents A``.

Array accidents: ``grid_accidents/MODEL.json`` lists, per cell and argument condition, the out-of-range direct calls
whose released result exists only because of an array (a negative-index wraparound, a padding value, the array's
width), which the domain rule (sech/CASE-ALL.md, section 3) does not ask the text to reproduce.  A DIFF that falls in a
listed entry is counted there, not as a DIFF; every other call is still compared.
Worker mode (internal): domaingrid.py --worker MODEL VARIANT_DIR META.json OUT.json
"""
import ast
import csv
import io
import json
import math
import os
import random
import re
import shutil
import subprocess
import sys
import time
import zlib
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

GRID = Path(os.environ.get("SECH_WORK", ".")) / "grid"
TIME_NAMES = {"t", "m", "k", "y", "a", "x", "d", "n", "age", "year", "mth", "month", "dur", "duration", "s"}
LABEL_NAMES = {"timing", "kind", "name", "basis", "leg", "i", "j", "life", "sub", "sub_id", "fund", "scen", "code"}
KEY_RE = re.compile(r"(^|_)(age|year|years|mth|month|months|duration|dur|t|x|k)($|_)|^point_id$")
NOTE_COLS = {"provenance", "source", "note", "notes", "comment", "comments", "row_kind", "source_policy_id",
             "source_refs", "policy_id"}
EXTENT_RE = re.compile(r"(^|_)(first|last|horizon|max|min|extent|len|size)(_|$)|^read_last")
FAR = 5000
FAR_MONTHS = 1500       # the "far" variant: a month-keyed row past every released read extent (MYGA's 1,321)
FAR_ON = "--far" in sys.argv
YEAR_NAMES = {"y", "year", "years", "dur", "duration", "n"}
AGE_NAMES = {"age", "x", "a"}


def past_keys(p, d):
    """The negative keys of time-like parameter p that reach back into an in-force point's past (duration_mth d)."""
    if not d or d <= 0:
        return set()
    if p in YEAR_NAMES or p in AGE_NAMES:
        spans = {d // 12, -(-d // 12)} - {0}
    else:
        spans = {d}
    out = {-2, -1}
    for n in spans:
        out |= {-n - 1, -n, -n + 1, -(n // 2)}
    return out


# ---------------------------------------------------------------------------------------------------------------
# Source inspection

def _strip_doc(fn):
    body = fn.body
    if body and isinstance(body[0], ast.Expr) and isinstance(getattr(body[0], "value", None), ast.Constant) \
            and isinstance(body[0].value.value, str):
        body = body[1:]
    return body


def cell_info(path):
    """{cell: (params, reads_data, called_names)}, {reference: value} of a modelx Space module."""
    tree = ast.parse(Path(path).read_text())
    cells, refs = {}, {}
    for n in tree.body:
        if isinstance(n, ast.FunctionDef):
            reads, calls = False, set()
            for stmt in _strip_doc(n):
                for sub in ast.walk(stmt):
                    if isinstance(sub, ast.Attribute) and isinstance(sub.value, ast.Name) and sub.value.id == "data":
                        reads = True
                    if isinstance(sub, ast.Call) and isinstance(sub.func, ast.Name):
                        calls.add(sub.func.id)
            cells[n.name] = ([a.arg for a in n.args.args], reads, calls)
        elif isinstance(n, ast.Assign) and len(n.targets) == 1 and isinstance(n.targets[0], ast.Name):
            try:
                refs[n.targets[0].id] = ast.literal_eval(n.value)
            except Exception:  # noqa: BLE001
                pass
    return cells, refs


def read_csv_index_cols(path):
    """{reference or file name: [index columns]} from the pd.read_csv calls of a Data module."""
    tree = ast.parse(Path(path).read_text())
    out = {}
    for sub in ast.walk(tree):
        if isinstance(sub, ast.Call) and isinstance(sub.func, ast.Attribute) and sub.func.attr == "read_csv":
            names = [x.id for a in sub.args for x in ast.walk(a) if isinstance(x, ast.Name)]
            names += [x.value for a in sub.args for x in ast.walk(a)
                      if isinstance(x, ast.Constant) and isinstance(x.value, str)]
            idx = None
            for kw in sub.keywords:
                if kw.arg == "index_col":
                    try:
                        v = ast.literal_eval(kw.value)
                        idx = [v] if isinstance(v, str) else list(v) if isinstance(v, (list, tuple)) else None
                    except Exception:  # noqa: BLE001
                        idx = None
            for nm in names:
                if idx is not None:
                    out[nm] = idx
    return out


def load_spec(path):
    if not Path(path).exists():
        return {}
    src = "\n".join(ln for ln in Path(path).read_text().splitlines() if not ln.lstrip().startswith("#"))
    try:
        return ast.literal_eval(src.strip())["spaces"]["Projection"]["cells_param_size"]
    except Exception:  # noqa: BLE001
        return {}


def spec_size(spec, cell_params, p):
    """Size spec_sec.py gives parameter p: the key of the cell's own parameter tuple first, else any key with p."""
    key = cell_params[0] if len(cell_params) == 1 else tuple(cell_params)
    if key in spec:
        v = spec[key]
        return v if isinstance(v, int) else v[list(cell_params).index(p)]
    for k, v in spec.items():
        if k == p:
            return v
        if isinstance(k, tuple) and p in k:
            return v[k.index(p)]
    return None


# ---------------------------------------------------------------------------------------------------------------
# Model location and cell selection

def locate(model):
    """The released product folder (SECH_PRODUCTS) and the branch's (SECH_BRANCH) that hold MODEL, as sech.py finds
    them."""
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import sech
    return sech.released_dir(model), sech.higher_dir(model)


def select_cells(model, rel_prod, hi_prod):
    rc, rrefs = cell_info(rel_prod / model / "Projection" / "__init__.py")
    hc, hrefs = cell_info(hi_prod / (model + "H") / "Projection" / "__init__.py")
    vmap_path = hi_prod / "values_map.json"
    vmap = json.loads(vmap_path.read_text()) if vmap_path.exists() else {}
    vmap.pop("__removed__", None)                     # declared removals: listed by values_live.py, not remapped

    def readers(cells):
        direct = {n for n, (_, r, _) in cells.items() if r}
        return direct | {n for n, (_, _, calls) in cells.items() if calls & direct}

    rr, hr = readers(rc), readers(hc)
    chosen, skipped = [], []
    for name, (params, _, _) in rc.items():
        hname, extra = vmap.get(name, (name, []))
        if hname not in hc:
            if name in rr:
                skipped.append({"cell": name, "text": "released only", "params": params})
            continue
        if name in rr or hname in hr:
            chosen.append({"cell": name, "hcell": hname, "extra": list(extra), "params": params,
                           "hparams": hc[hname][0]})
    mapped_h = {v[0] for v in vmap.values()}
    for name, (params, _, _) in hc.items():
        if name not in rc and name not in mapped_h and name in hr:
            skipped.append({"cell": name, "text": "higher only", "params": params})
    return chosen, skipped, rrefs, vmap


# ---------------------------------------------------------------------------------------------------------------
# Tables and their doctored copies

def table_files(model, rel_prod, hi_prod):
    """{csv file name: [index columns or None]} of every CSV either Data module names."""
    out = {}
    for d in (rel_prod / model / "Data" / "__init__.py", hi_prod / (model + "H") / "Data" / "__init__.py"):
        _, refs = cell_info(d)
        idx = read_csv_index_cols(d)
        for ref, val in refs.items():
            if isinstance(val, str) and val.endswith(".csv"):
                out.setdefault(val, idx.get(ref) or idx.get(val))
    return out


def _is_int(s):
    try:
        f = float(s)
    except ValueError:
        return False
    return math.isfinite(f) and f == int(f)


def table_shape(rows, header, index_cols):
    """(key column, group columns) of a table: the key is its numeric, time-like (or point_id) column."""
    cols = list(index_cols) if index_cols else header
    keys = [c for c in cols if c and KEY_RE.search(c) and rows and all(_is_int(r[header.index(c)]) for r in rows)]
    if not keys:
        return None, []
    key = keys[-1] if index_cols else keys[0]
    if key == "point_id":
        groups = []
    elif index_cols:
        groups = [c for c in index_cols if c != key]
    else:
        groups = [c for c in header if c and c != key and c not in NOTE_COLS
                  and not all(_is_int(r[header.index(c)]) or _is_float(r[header.index(c)]) for r in rows)]
    return key, groups


def _is_float(s):
    try:
        float(s)
        return True
    except ValueError:
        return False


def doctor(src_text, index_cols):
    """{variant: (csv text, keys added/removed, note)} for one CSV; other rows kept byte for byte."""
    lines = src_text.splitlines(keepends=True)
    header = next(csv.reader([lines[0]]))
    body = [ln for ln in lines[1:] if ln.strip()]
    rows = [next(csv.reader([ln])) for ln in body]
    key, groups = table_shape(rows, header, index_cols)
    out = {}

    def text(new_body):
        return lines[0] + "".join(ln if ln.endswith("\n") else ln + "\n" for ln in new_body)

    def with_key(row, k):
        r = list(row)
        r[header.index(key)] = str(k)
        buf = io.StringIO()
        csv.writer(buf, lineterminator="\n").writerow(r)
        return buf.getvalue()

    if len(rows) >= 2:
        out["permuted"] = (text(list(reversed(body))), [], f"the {len(rows)} rows in reverse order")
    if key is None:
        if len(rows) >= 3:
            mid = len(rows) // 2
            out["gap"] = (text(body[:mid] + body[mid + 1:]), [], f"row {mid + 1} of {len(rows)} removed (no numeric key)")
        return key, groups, out
    ki = header.index(key)
    gi = [header.index(g) for g in groups]
    gkey = [tuple(r[i] for i in gi) for r in rows]
    order = list(dict.fromkeys(gkey))
    kval = [int(float(r[ki])) for r in rows]
    span = {g: [j for j in range(len(rows)) if gkey[j] == g] for g in order}
    lo = {g: min(span[g], key=lambda j: kval[j]) for g in order}
    hi = {g: max(span[g], key=lambda j: kval[j]) for g in order}
    where = f"in every group of {groups}" if groups else ""

    def insert(new_key, at_lo):
        """Every group gets a row keyed new_key(group's own first or last key), copied from that row."""
        new_body, keys = [], set()
        anchors = {(lo if at_lo else hi)[g]: g for g in order}
        for j, ln in enumerate(body):
            g = anchors.get(j)
            if g is not None and at_lo:
                k = new_key(kval[j])
                new_body.append(with_key(rows[j], k))
                keys.add(k)
            new_body.append(ln)
            if g is not None and not at_lo:
                k = new_key(kval[j])
                new_body.append(with_key(rows[j], k))
                keys.add(k)
        return text(new_body), sorted(keys)

    t_, k_ = insert(lambda first: min(first - 1, -1), True)
    out["below"] = (t_, k_, f"{key}={k_} added (copy of each first row) {where}")
    if all(kval[lo[g]] - 1 >= 0 for g in order):
        t_, k_ = insert(lambda first: first - 1, True)
        out["below1"] = (t_, k_, f"{key}={k_} added, first - 1 (copy of each first row) {where}")
    t_, k_ = insert(lambda last: last + 1, False)
    out["beyond"] = (t_, k_, f"{key}={k_} added, last + 1 (copy of each last row) {where}")
    if FAR_ON and (key == "t" or key.endswith(("_mth", "mth", "month"))):
        far_body, far_keys = [], set()
        for j, ln in enumerate(body):
            new_body_row = None
            if j in set(hi.values()):
                r = list(rows[j])
                for c, v in enumerate(r):
                    if c == ki or c in gi:
                        continue
                    try:
                        x = float(v)
                    except ValueError:
                        continue
                    if x != int(x) or "." in v:
                        r[c] = repr(x + 0.01)
                k = kval[j] + FAR_MONTHS
                r[ki] = str(k)
                buf = io.StringIO()
                csv.writer(buf, lineterminator="\n").writerow(r)
                new_body_row = buf.getvalue()
                far_keys.add(k)
            far_body.append(ln)
            if new_body_row:
                far_body.append(new_body_row)
        out["far"] = (text(far_body), sorted(far_keys),
                      f"{key}={sorted(far_keys)} added, last + {FAR_MONTHS}, its rates raised by 0.01 {where}")
    g0 = order[0]
    interior = sorted(span[g0], key=lambda j: kval[j])[1:-1]
    if interior:
        j = interior[len(interior) // 2]
        out["gap"] = (text(body[:j] + body[j + 1:]), [kval[j]],
                      f"{key}={kval[j]} removed in group {dict(zip(groups, g0))}")
    return key, groups, out


# ---------------------------------------------------------------------------------------------------------------
# Worker: one variant, both models loaded once

def outcome(fn, args):
    try:
        v = fn(*args)
    except BaseException as e:  # noqa: BLE001
        if isinstance(e, KeyboardInterrupt):
            raise
        return ("RAISE", type(e).__name__, str(e).splitlines()[0][:160] if str(e) else "")
    return ("VALUE", v)


def same_value(a, b):
    import numpy as np
    import pandas as pd
    if isinstance(a, pd.DataFrame) or isinstance(b, pd.DataFrame):
        if not (isinstance(a, pd.DataFrame) and isinstance(b, pd.DataFrame)):
            return False
        return set(a.columns) == set(b.columns) and a.index.equals(b.index) and \
            all(same_value(x, y) for c in a.columns for x, y in zip(a[c].tolist(), b[c].tolist()))
    if isinstance(a, pd.Series) or isinstance(b, pd.Series):
        if not (isinstance(a, pd.Series) and isinstance(b, pd.Series)):
            return False
        return set(a.index) == set(b.index) and all(same_value(a[k], b[k]) for k in a.index)
    if isinstance(a, np.ndarray) or isinstance(b, np.ndarray):
        try:
            return np.array_equal(np.asarray(a), np.asarray(b), equal_nan=True)
        except TypeError:
            return np.array_equal(np.asarray(a), np.asarray(b))
    if isinstance(a, (float, np.floating)) and isinstance(b, (float, np.floating)) and math.isnan(a) and math.isnan(b):
        return True
    try:
        a_na = a is None or (isinstance(a, float) and math.isnan(a)) or a is pd.NA
        b_na = b is None or (isinstance(b, float) and math.isnan(b)) or b is pd.NA
        if a_na or b_na:
            return a_na and b_na
        return bool(a == b)
    except Exception:  # noqa: BLE001
        return repr(a) == repr(b)


def declared_extra(a, b, labels):
    """True when b is the Series a with exactly the declared extra labels added (a's labels equal in b)."""
    import pandas as pd
    if not labels or not (isinstance(a, pd.Series) and isinstance(b, pd.Series)):
        return False
    if set(b.index) - set(a.index) != set(labels) or not set(a.index) <= set(b.index):
        return False
    return all(same_value(a[k], b[k]) for k in a.index)


def declared(model):
    """{cell: [labels]} from the "declared" entries of ``grid_accidents/<MODEL>.json``: a result of the text that is
    the released Series with these labels added, by design (a row carrying the released numbering columns)."""
    return {a["cell"]: a["extra_labels"] for a in accidents(model) if a.get("class") == "declared"}


def show(o):
    if o[0] == "RAISE":
        return f"RAISE({o[1]}: {o[2]})"
    v = o[1]
    try:
        import numpy as np
        if isinstance(v, np.generic):
            v = v.item()
    except Exception:  # noqa: BLE001
        pass
    return f"VALUE({type(v).__name__} {repr(v)[:100]})"


def param_grid(cell, meta, var_keys, dur=None):
    spec, extents = meta["spec"], meta["extents"]
    grids, roles = [], []
    for p in cell["params"]:
        size = spec_size(spec, cell["params"], p)
        if p in LABEL_NAMES or (p not in TIME_NAMES and size is not None and size <= 20):
            n = size if size is not None else meta["label_max"] + 1
            grids.append(sorted(set(range(n)) | {n, -1}))
            roles.append("label")
            continue
        top = size if size is not None else max([e for e in extents if e < FAR] + [120]) + 2
        stride = max(1, math.ceil(top / 250))
        dense = set(range(0, top, stride))
        special = {-3, -1, 0, 1, 2, top - 2, top - 1, top, top + 1, 2 * top, FAR}
        for e in extents:
            if 0 < e < FAR:
                special |= {e - 1, e, e + 1, 2 * e}
        for k in var_keys:
            special |= {k - 1, k, k + 1}
        special |= past_keys(p, dur)
        grids.append((sorted(special), sorted(dense - special)))
        roles.append("time")
    return grids, roles


def sample_args(cell, meta, var_keys, cap, dur=None):
    grids, roles = param_grid(cell, meta, var_keys, dur)
    if not grids:
        return [()]
    rng = random.Random(zlib.crc32(cell["cell"].encode()))
    if len(grids) == 1:
        g = grids[0]
        if roles[0] == "label":
            return [(v,) for v in g]
        special, dense = g
        room = max(0, cap - len(special))
        pick = dense if len(dense) <= room else sorted(rng.sample(dense, room))
        return [(v,) for v in sorted(set(special) | set(pick))]
    flat = [g if r == "label" else g[0] + g[1] for g, r in zip(grids, roles)]
    total = math.prod(len(g) for g in flat)
    if total <= cap:
        import itertools
        return list(itertools.product(*flat))
    out = set()
    # every value of every parameter at least once; time-like special values with every label value
    for i, g in enumerate(flat):
        for v in g:
            out.add(tuple(v if j == i else rng.choice(flat[j]) for j in range(len(flat))))
    for i, (g, r) in enumerate(zip(grids, roles)):
        if r != "time":
            continue
        for v in g[0]:
            labels = [j for j, rr in enumerate(roles) if rr == "label"]
            if len(labels) == 1:
                for lv in flat[labels[0]]:
                    out.add(tuple(v if j == i else lv if j == labels[0] else rng.choice(flat[j])
                                  for j in range(len(flat))))
    while len(out) < cap:
        out.add(tuple(rng.choice(g) for g in flat))
    return sorted(out)


def worker(model, vdir, meta_path, out_path):
    import modelx as mx
    import pandas as pd
    t0 = time.perf_counter()
    meta = json.loads(Path(meta_path).read_text())
    meta["spec"] = {(tuple(k.split(",")) if "," in k else k): (tuple(v) if isinstance(v, list) else v)
                    for k, v in meta["spec"].items()}
    vdir = Path(vdir)
    vinfo = json.loads((vdir / "variant.json").read_text())
    only = set(meta.get("only_cells") or [])
    mx.use_formula_error(False)
    rel = mx.read_model(meta["rel_model_dir"], name="released")
    rel.path = vdir / model
    hi = mx.read_model(meta["hi_model_dir"], name="higher")
    hi.path = vdir / (model + "H")
    res = {"variant": vinfo["name"], "note": vinfo.get("note", ""), "load": {}, "cells": {}, "diffs": [],
           "calls": 0}
    for tag, m in (("released", rel), ("higher", hi)):
        fails = []
        for name, c in m.Data.cells.items():
            if c.parameters:
                continue
            o = outcome(c, ())
            if o[0] == "RAISE":
                fails.append([name, o[1], o[2]])
        res["load"][tag] = fails
    lr, lh = bool(res["load"]["released"]), bool(res["load"]["higher"])
    res["load_status"] = "both refuse at load" if lr and lh else "DIFF" if lr != lh else "ok"
    if meta.get("extents_out"):
        ext = set()
        for name, c in rel.Data.cells.items():
            if c.parameters or not EXTENT_RE.search(name):
                continue
            o = outcome(c, ())
            if o[0] != "VALUE":
                continue
            v = o[1]
            vals = v.tolist() if hasattr(v, "tolist") else v
            vals = vals if isinstance(vals, list) else [vals]
            for x in vals[:200]:
                if isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x) and x == int(x):
                    ext.add(int(x))
        res["extents_from_data_cells"] = sorted(ext)
    if res["load_status"] != "both refuse at load":
        table = pd.read_csv(vdir / meta["mpt_file"], index_col="point_id", low_memory=False)
        order = [int(k) for k in table.index]
        pids = [p for p in meta["points"] + vinfo.get("extra_points", []) if p in order]
        res["points"] = pids
        durs = {}
        if "duration_mth" in table.columns:
            for pid, x in zip(order, pd.to_numeric(table["duration_mth"], errors="coerce").tolist()):
                durs[pid] = int(x) if x == x and x > 0 else None
        res["durations"] = {pid: durs.get(pid) for pid in pids}
        for pid in pids:
            a, b = rel.Projection[order.index(pid)], hi.Projection[pid]
            for cell in meta["cells"]:
                if only and cell["cell"] not in only:
                    continue
                st = res["cells"].setdefault(cell["cell"], {"calls": 0, "same": 0, "both_raise": 0, "DIFF": 0,
                                                            "raise_pairs": {}})
                fa, fb = a.cells[cell["cell"]], b.cells[cell["hcell"]]
                extra = tuple(getattr(b, r) for r in cell["extra"])
                for args in sample_args(cell, meta, vinfo.get("keys", []), meta["cap"], durs.get(pid)):
                    oa = outcome(fa, args)
                    ob = outcome(fb, tuple(args) + extra)
                    st["calls"] += 1
                    if oa[0] == "RAISE" and ob[0] == "RAISE":
                        st["both_raise"] += 1
                        st["same"] += 1
                        pair = f"{oa[1]}/{ob[1]}"
                        st["raise_pairs"][pair] = st["raise_pairs"].get(pair, 0) + 1
                    elif oa[0] == "VALUE" and ob[0] == "VALUE" and same_value(oa[1], ob[1]):
                        st["same"] += 1
                    elif oa[0] == "VALUE" and ob[0] == "VALUE" and declared_extra(oa[1], ob[1],
                                                                             meta["declared"].get(cell["cell"])):
                        st["same"] += 1
                        st["declared"] = st.get("declared", 0) + 1
                    else:
                        st["DIFF"] += 1
                        res["diffs"].append({"point_id": pid, "cell": cell["cell"], "args": list(args),
                                             "released": show(oa), "higher": show(ob)})
            del rel.Projection[order.index(pid)], hi.Projection[pid]
        res["calls"] = sum(s["calls"] for s in res["cells"].values())
    res["seconds"] = round(time.perf_counter() - t0, 1)
    rel.close()
    hi.close()
    Path(out_path).write_text(json.dumps(res, indent=1, default=str))
    return 0


# ---------------------------------------------------------------------------------------------------------------
# Driver

def worker_env():
    e = dict(os.environ)
    prop = Path(os.environ.get("PROPOSED") or sys.exit("source $SECH_WORK/env.sh first (PROPOSED unset)"))
    e.update(PYTHONPATH=f"{prop / 'modelx-cython'}:{prop / 'modelx'}", PYTHON_GIL="0", PYTHONHASHSEED="0",
             OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1")
    return e


def pick_points(mpt_path):
    import pandas as pd
    t = pd.read_csv(mpt_path, index_col="point_id", low_memory=False)
    ids = [int(k) for k in t.index]
    pts = [ids[0]]
    if "duration_mth" in t.columns:
        d = pd.to_numeric(t["duration_mth"], errors="coerce").tolist()
        for cond in (lambda x: x < 0, lambda x: x > 0):
            for pid, x in zip(ids, d):
                if cond(x) and pid not in pts:
                    pts.append(pid)
                    break
    return pts


def accidents(model):
    """The listed calls whose released result is an array accident, from ``grid_accidents/<MODEL>.json``: a list of
    {"cell", "when" (a Python condition over the cell's parameters), "released", "text", "why"}."""
    f = Path(__file__).resolve().parent / "grid_accidents" / f"{model}.json"
    return json.loads(f.read_text()) if f.exists() else []


def accident_of(accepted, d, params):
    """The index of the listed accident a DIFF falls in, or None."""
    for i, a in enumerate(accepted):
        if a["cell"] != d["cell"]:
            continue
        env = dict(zip(params.get(d["cell"], []), d["args"]))
        try:
            if eval(a["when"], {"__builtins__": {}}, env):      # noqa: S307 (a condition from the listed file)
                return i
        except Exception:                                        # noqa: BLE001
            continue
    return None


def main(argv):
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("model")
    ap.add_argument("-j", type=int, default=2)
    ap.add_argument("--variant", action="append")
    ap.add_argument("--cell", action="append")
    ap.add_argument("--cap", type=int, default=400)
    ap.add_argument("--far", action="store_true", help="add the far variant of each month-keyed table")
    o = ap.parse_args(argv)
    model = o.model
    t0 = time.perf_counter()
    rel_prod, hi_prod = locate(model)
    cells, skipped, rrefs, vmap = select_cells(model, rel_prod, hi_prod)
    files = table_files(model, rel_prod, hi_prod)
    rel_data_cells, rel_data_refs = cell_info(rel_prod / model / "Data" / "__init__.py")
    mpt_file = rel_data_refs.get("model_point_file", "model_point_table_sec.csv")
    extents = {v for v in list(rrefs.values()) + list(rel_data_refs.values())
               if isinstance(v, int) and not isinstance(v, bool)}
    label_consts = [v for k, v in rrefs.items() if k.isupper() and isinstance(v, int) and not isinstance(v, bool)]
    base = GRID / model
    if base.exists() and not o.variant:
        shutil.rmtree(base)
    base.mkdir(parents=True, exist_ok=True)
    # inputs: every data file of the released product folder, then the higher-level folder's missing ones
    inputs = {}
    for prod in (rel_prod, hi_prod):
        for f in prod.iterdir():
            if f.is_file() and f.suffix.lower() in (".csv", ".xlsx", ".json") and f.name not in inputs \
                    and f.name != "values_map.json":
                inputs[f.name] = f
    variants = [{"name": "committed", "doctor": None, "note": "committed tables"}]
    shapes = {}
    for fname in sorted(files):
        if fname not in inputs:
            continue
        key, groups, docs = doctor(inputs[fname].read_text(), files[fname])
        shapes[fname] = {"key": key, "groups": groups, "index_col": files[fname]}
        for kind, (text, keys, note) in docs.items():
            v = {"name": f"{Path(fname).stem}.{kind}", "doctor": fname, "text": text, "keys": keys,
                 "note": f"{fname}: {note}"}
            if fname == mpt_file and kind != "gap":
                v["extra_points"], v["keys"] = keys, []
            variants.append(v)
    if o.variant:
        variants = [v for v in variants if v["name"] in o.variant or v["name"] == "committed"]
    for v in variants:
        d = base / v["name"]
        if d.exists():
            shutil.rmtree(d)
        d.mkdir(parents=True)
        for name, f in inputs.items():
            shutil.copyfile(f, d / name)
        if v["doctor"]:
            (d / v["doctor"]).write_text(v["text"])
        (d / "variant.json").write_text(json.dumps({k: v.get(k) for k in ("name", "note", "keys", "extra_points")
                                                    if v.get(k) is not None}))
    spec = load_spec(rel_prod / "spec_sec.py")
    meta = {"rel_model_dir": str(rel_prod / model), "hi_model_dir": str(hi_prod / (model + "H")),
            "mpt_file": mpt_file, "points": pick_points(inputs[mpt_file]), "cells": cells, "cap": o.cap,
            "spec": {(",".join(k) if isinstance(k, tuple) else k): v for k, v in spec.items()},
            "label_max": max(label_consts + [0]), "only_cells": o.cell, "declared": declared(model)}
    env = worker_env()
    py = os.environ.get("SECH_PY", sys.executable)

    def run(v, m):
        mp = base / v["name"] / "meta.json"
        mp.write_text(json.dumps(m))
        out = base / v["name"] / "result.json"
        log = open(base / v["name"] / "worker.log", "w")
        code = subprocess.call([py, str(Path(__file__).resolve()), "--worker", model, str(base / v["name"]),
                                str(mp), str(out)], env=env, stdout=log, stderr=subprocess.STDOUT)
        if code != 0 or not out.exists():
            return {"variant": v["name"], "error": f"worker exit {code}, see {base / v['name'] / 'worker.log'}",
                    "cells": {}, "diffs": [], "calls": 0, "load_status": "worker failed"}
        return json.loads(out.read_text())

    first = run(variants[0], dict(meta, extents=sorted(extents), extents_out=True))
    extents |= set(first.get("extents_from_data_cells", []))
    meta["extents"] = sorted(e for e in extents if -FAR < e < FAR)
    with ThreadPoolExecutor(max(1, o.j)) as ex:
        rest = list(ex.map(lambda v: run(v, meta), variants[1:]))
    results = [first] + rest
    params = {c["cell"]: c["params"] for c in cells}
    accepted, acc_by = [a for a in accidents(model) if a.get("class") != "declared"], {}
    for r in results:
        keep = []
        for d in r["diffs"]:
            hit = accident_of(accepted, d, params)
            if hit is None:
                keep.append(d)
            else:
                acc_by.setdefault(hit, []).append(dict(variant=r["variant"], **d))
        r["accidents"] = len(r["diffs"]) - len(keep)
        r["diffs"] = keep
    diffs, by_cell = 0, {}
    for r in results:
        r_d = len(r["diffs"]) + (1 if r.get("load_status") in ("DIFF", "worker failed") else 0)
        r["DIFF"] = r_d
        diffs += r_d
        for d in r["diffs"]:
            by_cell[d["cell"]] = by_cell.get(d["cell"], 0) + 1
        if r.get("load_status") in ("DIFF", "worker failed"):
            by_cell["<load>"] = by_cell.get("<load>", 0) + 1
    per_cell = {}
    for r in results:
        for c, s in r["cells"].items():
            agg = per_cell.setdefault(c, {"calls": 0, "same": 0, "both_raise": 0, "DIFF": 0})
            for k in ("calls", "same", "both_raise", "DIFF"):
                agg[k] += s[k]
            if s.get("declared"):
                agg["declared"] = agg.get("declared", 0) + s["declared"]
            for k, n in s.get("raise_pairs", {}).items():
                agg.setdefault("raise_pairs", {})[k] = agg.get("raise_pairs", {}).get(k, 0) + n
    calls = sum(r["calls"] for r in results)
    out = {"model": model, "released": str(rel_prod / model), "higher": str(hi_prod / (model + "H")),
           "points": meta["points"], "cap": o.cap, "extents": meta["extents"], "spec": meta["spec"],
           "tables": shapes, "values_map": vmap,
           "cells": [{k: c[k] for k in ("cell", "hcell", "extra", "params")} for c in cells], "skipped": skipped,
           "variants": {r["variant"]: {k: r.get(k) for k in ("note", "load_status", "load", "points", "durations",
                                                              "calls", "DIFF", "seconds", "error")} for r in results},
           "per_variant_cell": {r["variant"]: r["cells"] for r in results}, "per_cell": per_cell,
           "summary": {"cells": len(cells), "calls": calls, "variants": len(results), "DIFF": diffs,
                       "cells_with_DIFF": sorted(by_cell),
                       "array_accidents": {accepted[i]["cell"] + ": " + accepted[i]["when"]: len(v)
                                           for i, v in sorted(acc_by.items())}},
           "array_accidents": [dict(accepted[i], calls=v) for i, v in sorted(acc_by.items())],
           "diffs": [dict(variant=r["variant"], **d) for r in results for d in r["diffs"]],
           "seconds": round(time.perf_counter() - t0, 1)}
    (GRID / f"{model}.json").write_text(json.dumps(out, indent=1, default=str))
    n_acc = sum(len(v) for v in acc_by.values())
    print(f"{model}: cells {len(cells)}, calls {calls}, variants {len(results)}, DIFF {diffs} "
          f"(cells with DIFF: {len(by_cell)}), array accidents {n_acc}  [{out['seconds']} s]")
    for i, v in sorted(acc_by.items()):
        print(f"  array accident, {accepted[i]['cell']} where {accepted[i]['when']}: {len(v)} calls")
    for a in accidents(model):
        if a.get("class") == "declared":
            n = per_cell.get(a["cell"], {}).get("declared", 0)
            print(f"  declared, {a['cell']}: the released row with {', '.join(a['extra_labels'])} added: {n} calls")
    for sk in skipped:
        print(f"  skipped ({sk['text']}): {sk['cell']}({', '.join(sk['params'])})")
    pairs = {}
    for c, agg in per_cell.items():
        for k, n in agg.get("raise_pairs", {}).items():
            pairs.setdefault(k, [0, []])
            pairs[k][0] += n
            pairs[k][1].append(c)
    for k, (n, cs) in sorted(pairs.items(), key=lambda x: -x[1][0]):
        print(f"  both raise, released/text {k}: {n} calls, {len(cs)} cells"
              + (f" ({', '.join(sorted(cs))})" if k.split('/')[0] != k.split('/')[1] else ""))
    return 0


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--worker":
        sys.exit(worker(*sys.argv[2:6]))
    sys.exit(main(sys.argv[1:]))
