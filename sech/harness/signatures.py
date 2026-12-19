"""Names and signatures: the released X_SEC against the tables-only X_SECH, for every model.

    signatures.py [OUT.md] [MODEL ...]

Per model and Space (Data, Projection), from the module texts (no modelx, no build):
  - cells only in the released text (removed), only in the tables-only text (added), and in both with different
    parameters (re-signatured);
  - module-level names (the Space's References and constants, and imported names) only in one text, and in both
    with a different value expression;
  - every entry of the product's values_map.json: a remap (the released cell compared through another cell) or a
    declared removal (``__removed__``, with its reason).
Prints a Markdown table, one row per model, and the detail list; with OUT.md writes both there.
"""
import ast
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import sech  # noqa: E402

MODELS = ["Term_US_SEC", "ULB_UK_SEC", "CI_UK_SEC", "WholeLife_US_SEC", "Term_UK_SEC", "SPIA_US_SEC", "WOL_UK_SEC",
          "UL_US_SEC", "IP_UK_SEC", "PA_UK_SEC", "ULSG_US_SEC", "WP_UK_SEC", "VUL_US_SEC", "DIA_US_SEC",
          "IUL_US_SEC", "FIA_US_SEC", "VA_US_SEC", "RILA_US_SEC", "MYGA_US_SEC"]


def module(src):
    """({cell: [params]}, {name: value expression}) of one Space module's top level."""
    cells, names = {}, {}
    for n in ast.parse(src).body:
        if isinstance(n, ast.FunctionDef):
            cells[n.name] = [a.arg for a in n.args.args]
        elif isinstance(n, (ast.Assign, ast.AnnAssign)):
            targets = n.targets if isinstance(n, ast.Assign) else [n.target]
            for t in targets:
                if isinstance(t, ast.Name):
                    names[t.id] = ast.unparse(n.value) if n.value is not None else ""
        elif isinstance(n, (ast.Import, ast.ImportFrom)):
            for a in n.names:
                names[a.asname or a.name] = "import"
    return cells, names


def compare(model):
    out = {"model": model, "spaces": {}}
    for space in ("Data", "Projection"):
        rc, rn = module((sech.released_dir(model) / model / space / "__init__.py").read_text())
        hc, hn = module((sech.higher_dir(model) / (model + "H") / space / "__init__.py").read_text())
        out["spaces"][space] = {
            "cells_removed": sorted(f"{c}({', '.join(rc[c])})" for c in rc if c not in hc),
            "cells_added": sorted(f"{c}({', '.join(hc[c])})" for c in hc if c not in rc),
            "cells_resignatured": sorted(f"{c}: ({', '.join(rc[c])}) -> ({', '.join(hc[c])})"
                                         for c in rc if c in hc and rc[c] != hc[c]),
            "names_removed": sorted(f"{k} = {rn[k]}" for k in rn if k not in hn),
            "names_added": sorted(f"{k} = {hn[k]}" for k in hn if k not in rn),
            "names_changed": sorted(f"{k}: {rn[k]} -> {hn[k]}" for k in rn if k in hn and rn[k] != hn[k]),
        }
    vm = sech.higher_dir(model) / "values_map.json"
    m = json.loads(vm.read_text()) if vm.exists() else {}
    out["values_map"] = {"removed": m.pop("__removed__", {}), "remapped": m}
    return out


def main(argv):
    out_path = Path(argv[0]) if argv and argv[0].endswith(".md") else None
    models = [a for a in argv if not a.endswith(".md")] or MODELS
    res = [compare(m) for m in models]
    keys = ("cells_removed", "cells_added", "cells_resignatured", "names_removed", "names_added", "names_changed")
    lines = ["| model | Space | cells removed | cells added | cells re-signatured | names removed | names added | "
             "names changed | values map |", "|---|---|---:|---:|---:|---:|---:|---:|---|"]
    for r in res:
        vm = r["values_map"]
        vtxt = ", ".join([f"removed {k}" for k in vm["removed"]] + [f"remap {k}" for k in vm["remapped"]]) or "–"
        for i, space in enumerate(("Data", "Projection")):
            s = r["spaces"][space]
            lines.append(f"| {r['model'][:-4] if i == 0 else ''} | {space} | " +
                         " | ".join(str(len(s[k])) for k in keys) + f" | {vtxt if i == 0 else ''} |")
    detail = []
    for r in res:
        detail.append(f"\n### {r['model'][:-4]}\n")
        for space in ("Data", "Projection"):
            s = r["spaces"][space]
            for k in keys:
                if s[k] and not (space == "Data" and k in ("cells_removed", "cells_added")):
                    detail.append(f"- {space}, {k.replace('_', ' ')}: " + "; ".join(f"`{x}`" for x in s[k]))
            if space == "Data" and (s["cells_removed"] or s["cells_added"]):
                detail.append(f"- Data: {len(s['cells_removed'])} cells removed, {len(s['cells_added'])} added "
                              f"(the vectors and arrays the table reads replace; `blocks.py` classes each)")
        for k, v in r["values_map"]["removed"].items():
            detail.append(f"- values map, removed `{k}`: {v}")
        for k, v in r["values_map"]["remapped"].items():
            detail.append(f"- values map, remap `{k}` -> {v}")
    text = "\n".join(lines) + "\n" + "\n".join(detail) + "\n"
    print(text)
    if out_path:
        out_path.write_text("# Names and signatures, released X_SEC against tables-only X_SECH\n\n"
                            "Generated by `sech/harness/signatures.py`.\n\n" + text)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
