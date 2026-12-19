"""Self cost per cell from a callgrind dump of ``sech.py ir``, for comparing two builds of a model.

    cellcost.py BUILD_DIR CALLGRIND_DUMP          (prints JSON {cell or function group: instructions})

BUILD_DIR holds the generated ``_mx_classes.py``.  Each generated C function (``_mx_dense_formula_<n>``,
``_mx_cache_entry_<n>``, ``_c_<Space>__f_<cell>``, ...) is attributed to the cell whose method calls it first in
``_mx_classes.py``; recursion copies (``'2``) and compiler clones (``.isra``, ``.constprop``) are folded in.  What
is not a cell's (the interpreter, libc, libm, the runtime) is grouped by library.  Self cost (exclusive), not
inclusive: inclusive cost double counts in recursive cells and the interpreter's tail-call cycles.
"""
import json
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path


def owners(pyfile):
    """{generated function name: 'Space.cell'} from the generated module."""
    src = Path(pyfile).read_text().splitlines()
    out = {}
    cls, meth = None, None
    for ln in src:
        m = re.match(r"(?:cdef )?class _c_(\w+)\b", ln)
        if m:
            cls = m.group(1)
            continue
        m = re.match(r"    (?:cdef |cpdef |def )[^(]*?\b(\w+)\(", ln)
        if m and cls:
            meth = m.group(1)
            continue
        if re.match(r"\S", ln):
            if not ln.startswith(("class", "cdef class")):
                cls_level = re.match(r"def (_mx_\w+)\(", ln)
                if cls_level:
                    meth = None
            continue
        if cls and meth:
            for f in re.findall(r"\b(_mx_(?:dense_formula|cache_entry|formula|entry)_\d+)\b", ln):
                out.setdefault(f, f"{cls}.{re.sub(r'^_f_', '', meth)}")
    return out


def norm_fn(fn):
    fn = fn.split("'")[0]
    fn = re.sub(r"\.(isra|constprop|part|cold)\.\d+", "", fn)
    fn = re.sub(r"\.(isra|constprop|part|cold)(\.\d+)?", "", fn)
    return fn


def main(build, dump):
    own = owners(Path(build) / "_mx_classes.py")
    out = subprocess.run(["callgrind_annotate", "--threshold=100", dump], capture_output=True, text=True).stdout
    cost = Counter()
    total = 0
    for ln in out.splitlines():
        m = re.match(r"\s*([\d,]+) \([ \d.]+%\)\s+(\S+):(\S+)\s*(\[.*\])?$", ln)
        if not m:
            mt = re.match(r"\s*([\d,]+) \(100.0%\)\s+PROGRAM TOTALS", ln)
            if mt:
                total = int(mt.group(1).replace(",", ""))
            continue
        ir, path, fn = int(m.group(1).replace(",", "")), m.group(2), norm_fn(m.group(3))
        g = None
        mm = re.search(r"_mx_classes_(?:\d+_)?(_mx_(?:dense_formula|cache_entry|formula|entry)_\d+)", fn)
        if mm and mm.group(1) in own:
            g = own[mm.group(1)]
        else:
            mm = re.search(r"_c_(Projection|Data)_+f?_?(\w+)$", fn)
            if mm:
                g = f"{mm.group(1)}.{mm.group(2)}"
        if g is None:
            lib = (m.group(4) or "").strip("[]").split("/")[-1] or path
            g = "other:" + ("python" if "python3" in lib else lib)
        cost[g] += ir
    res = dict(cost.most_common())
    res["_total"] = total
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main(*sys.argv[1:3])
