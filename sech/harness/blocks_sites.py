"""Lowered sites per compiler block in each committed SECH build, from the build's own reports.

    blocks_sites.py BUILD_ROOT OUT.json MODEL [MODEL ...]
    blocks_sites.py --compare MINE_BUILD RELEASED_BUILD     cells with more vector sites or lowered reductions than
                                                            the released text's, both builds on one compiler

BUILD_ROOT/<MODEL>/<MODEL>H_nomx_cy/ holds the build's ``_mx_table_reads.json`` and ``_mx_admission.json``
(``sech.py build`` writes them).  Block names are those of the compiler fork's ``devnotes/syntax-blocks.md``
(modelx-cython ``d0ff3db``); the read forms are ``frame_reads.py``'s:

  P1 row attribute read   L2 entries (a field of the row cell, ``model_point()["c"]``); ``row_fields_inlined``,
                          the same sites where the row cell is inlined, is shown apart and not added
  P2 keyed .loc / .at     L1 entries
  P3 sub-table / prefix   L3 entries
  P4 asof / searchsorted  L6 entries
  P5 membership           L7 entries
  P6 index loops, extremes L8 entries (walks, ZIP over a prefix) and L5 entries (index extremes)
  P7 admission at load    frames prepared at bind (``_prepared_at_bind``)
  V  vectors              cells whose vector report lowers at least one site (``vectors.lowered``), and the sites
  G  reductions           ``native_expressions`` less one per native-math helper bound in the cell (the report
                          folds lowered reductions, enum memberships and native math into that one count; the
                          builds have no enum comparisons), and ``native_tuple_int_loops``; the reductions left on
                          objects are the ``reduction-on-objects`` slow paths
  E  enums                ``native_enum_comparisons`` and ``native_enum_constants``
  L  item locals          not in the reports
Reads that stay pandas (form ``pandas``) are counted apart, with whether they run per step.
"""
import json
import sys
from collections import Counter
from pathlib import Path


def sites(build):
    t = json.loads((build / "_mx_table_reads.json").read_text())
    a = json.loads((build / "_mx_admission.json").read_text())
    forms = Counter()
    pandas_cells = Counter()
    for cell, entries in t.items():
        if cell.startswith("_") or not isinstance(entries, list):
            continue
        for e in entries:
            forms[e["form"]] += 1
            if e["form"] == "pandas":
                pandas_cells[cell.split(".")[0]] += 1
    c = Counter()
    for k, v in a.items():
        if not isinstance(v, dict):
            continue
        c["row_fields_inlined"] += v["row_fields_inlined"]
        c["row_cells_inlined"] += int(bool(v["row_cell_inlined"]))
        math = len(v["native_helpers"])
        c["G_reductions"] += max(v["native_expressions"] - math, 0)
        c["G_tuple_int_loops"] += v["native_tuple_int_loops"]
        c["G_on_objects"] += sum(1 for s in v["slow_paths"] if s.get("kind") == "reduction-on-objects")
        c["E_comparisons"] += v["native_enum_comparisons"]
        c["E_constants"] += v["native_enum_constants"]
        vec = v.get("vectors") or {}
        if vec.get("lowered"):
            c["V_cells"] += 1
            c["V_sites"] += vec["lowered"]
        if "Vec" in str(v.get("return_type")):
            c["V_return_cells"] += 1
        c["slow_paths"] += len(v["slow_paths"])
    return {"P1": forms["L2"], "P1_L2": forms["L2"],
            "P1_inlined_fields": c["row_fields_inlined"], "P1_row_cells_inlined": c["row_cells_inlined"],
            "P2": forms["L1"], "P3": forms["L3"], "P4": forms["L6"], "P5": forms["L7"],
            "P6": forms["L8"] + forms["L5"], "P6_L8": forms["L8"], "P6_L5": forms["L5"],
            "P7": len(t.get("_prepared_at_bind", [])),
            "V": c["V_sites"], "V_cells": c["V_cells"], "V_return_cells": c["V_return_cells"],
            "G": c["G_reductions"] + c["G_tuple_int_loops"], "G_reductions": c["G_reductions"],
            "G_tuple_int_loops": c["G_tuple_int_loops"], "G_on_objects": c["G_on_objects"],
            "E": c["E_comparisons"] + c["E_constants"], "pandas": forms["pandas"],
            "pandas_by_space": dict(pandas_cells), "slow_paths": c["slow_paths"],
            "other_forms": {f: n for f, n in forms.items() if f not in ("L1", "L2", "L3", "L5", "L6", "L7", "L8",
                                                                       "pandas")}}


def per_cell(build):
    """{cell: (vector sites lowered, lowered reductions)} of a build, counted as in ``sites``."""
    a = json.loads((build / "_mx_admission.json").read_text())
    out = {}
    for k, v in a.items():
        if not isinstance(v, dict):
            continue
        vec = (v.get("vectors") or {}).get("lowered") or 0
        red = max(v.get("native_expressions", 0) - len(v.get("native_helpers", [])), 0) + v.get("native_tuple_int_loops", 0)
        out[k.split("._c_")[-1]] = (vec, red)
    return out


def compare(mine, released):
    """Cells whose vector sites or lowered reductions exceed the released text's, both built on one compiler."""
    a, b = per_cell(Path(mine)), per_cell(Path(released))
    more = {c: (v, b.get(c, (0, 0))) for c, v in a.items()
            if v[0] > b.get(c, (0, 0))[0] or v[1] > b.get(c, (0, 0))[1]}
    tot = lambda d, i: sum(x[i] for x in d.values())  # noqa: E731
    print(f"vector sites {tot(a, 0)} (released {tot(b, 0)}), lowered reductions {tot(a, 1)} (released {tot(b, 1)})")
    for c, (v, r) in sorted(more.items()):
        print(f"  MORE THAN RELEASED: {c}: vectors {v[0]} vs {r[0]}, reductions {v[1]} vs {r[1]}")
    print("OK: no cell has more" if not more else f"{len(more)} cells have more")
    return 0 if not more else 1


def main(argv):
    if argv[0] == "--compare":
        sys.exit(compare(argv[1], argv[2]))
    root, out, models = Path(argv[0]), Path(argv[1]), argv[2:]
    res = {m: sites(root / m / f"{m}H_nomx_cy") for m in models}
    out.write_text(json.dumps(res, indent=1))
    keys = ["P1", "P2", "P3", "P4", "P5", "P6", "P7", "V", "G", "E", "pandas"]
    print("model " + " ".join(keys))
    for m, r in res.items():
        print(m, " ".join(str(r[k]) for k in keys), r["other_forms"] or "")


if __name__ == "__main__":
    main(sys.argv[1:])
