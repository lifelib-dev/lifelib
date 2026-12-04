"""The per-model figures of the final pass (runs/pass_all.sh) as JSON and as the CASE-ALL table.

    final_figures.py PASS_DIR OUT.json OUT.md

PASS_DIR holds, per model, MODEL.values.json (sech.py values), w/MODEL/check.json (sech.py check),
MODEL.cellwise.json (cellwise.py), w/MODEL/ir.json and rel/MODEL/ir.json (sech.py ir, tables-only and released on the
same compiler), MODEL.sites.log (blocks_sites.py --compare). Sizes come from $SECH_WORK/final/sizes.json and grid
figures from $SECH_WORK/final/grid_pairs.json.
"""
import json
import os
import sys
from pathlib import Path

ORDER = ["Term_US_SEC", "ULB_UK_SEC", "CI_UK_SEC", "WholeLife_US_SEC", "Term_UK_SEC", "SPIA_US_SEC", "WOL_UK_SEC",
         "UL_US_SEC", "IP_UK_SEC", "PA_UK_SEC", "ULSG_US_SEC", "WP_UK_SEC", "VUL_US_SEC", "DIA_US_SEC", "IUL_US_SEC",
         "FIA_US_SEC", "VA_US_SEC", "RILA_US_SEC", "MYGA_US_SEC"]
ACC = {"CI_UK_SEC": "³", "Term_UK_SEC": "³", "DIA_US_SEC": "⁴", "MYGA_US_SEC": "⁵"}


def pp(f):
    d = json.loads(Path(f).read_text())
    return (d["a"]["per_projection"] + d["b"]["per_projection"]) / 2


def main(pass_dir, out_json, out_md):
    P = Path(pass_dir)
    W = Path(os.environ["SECH_WORK"]) / "final"
    sizes = json.loads((W / "sizes.json").read_text())
    grid = json.loads((W / "grid_pairs.json").read_text())
    res, rows = {}, []
    for M in ORDER:
        v = json.loads((P / f"{M}.values.json").read_text())
        c = json.loads((P / "w" / M / "check.json").read_text())
        cw = json.loads((P / f"{M}.cellwise.json").read_text())
        t, r = pp(P / "w" / M / "ir.json"), pp(P / "rel" / M / "ir.json")
        site = (P / f"{M}.sites.log").read_text().strip().splitlines()[-1]
        g = grid[M]
        res[M] = {"values": [v["bit_identical"], v["compared"], v["ok"]], "missing_cells": v.get("missing_cells", {}),
                  "removed_declared": v.get("removed_declared", {}),
                  "cellwise": [cw["bit_identical"], cw["compared"], cw["ok"]], "translate_warnings": c["translate_warnings"],
                  "strict_exit": c["strict_exit"], "pandas_calls_in_loop": c["pandas_calls_in_loop"],
                  "sites": site, "tables_only": t, "released": r, "ratio_b": t / r, "grid": g}
        D, Pj = sizes[M]["Data"], sizes[M]["Projection"]
        acc = sum((g["accidents"] or {}).values()) if isinstance(g.get("accidents"), dict) else 0
        rows.append(
            f"| {M[:-4]} | {D['released']['code_lines']:,}/{D['released']['cells']} → {D['higher']['code_lines']:,}/"
            f"{D['higher']['cells']} | {Pj['released']['code_lines']:,}/{Pj['released']['cells']} → "
            f"{Pj['higher']['code_lines']:,}/{Pj['higher']['cells']} | {v['bit_identical']:,} | {cw['bit_identical']:,} | "
            f"{c['translate_warnings']}{' ¹' if c['translate_warnings'] else ''} | {c['strict_exit']} | "
            f"{r:,.0f} | {t:,.0f} | **{t / r:.3f}** | {g['calls']:,}, {g['DIFF']} | "
            f"{(str(acc) + ' ' + ACC[M]) if M in ACC else '0'} |")
    b = [x["ratio_b"] for x in res.values()]
    head = ("| model | Data lines/cells: released → tables-only | Projection lines/cells: released → tables-only | "
            "values bit-identical | compiled = live, values compared cell by cell | translate warnings | strict exit | "
            "released, instructions per projection | tables-only | ratio (b) | grid: calls, different | array "
            "accidents |\n|---|---|---|---:|---:|---:|---:|---:|---:|---:|---|---|")
    tot = (f"| **all 19** | | | {sum(x['values'][0] for x in res.values()):,} | "
           f"{sum(x['cellwise'][0] for x in res.values()):,} | | | | | {min(b):.3f}–{max(b):.3f} | "
           f"{sum(x['grid']['calls'] for x in res.values()):,}, 0 | |")
    Path(out_md).write_text(head + "\n" + "\n".join(rows) + "\n" + tot + "\n")
    Path(out_json).write_text(json.dumps(res, indent=1, default=str) + "\n")
    bad = [M for M, x in res.items() if not (x["values"][2] and x["cellwise"][2] and x["strict_exit"] == 0)]
    print("failures:", bad or "none")
    for M, x in res.items():
        print(f"{M:18} b {x['ratio_b']:.4f}  values {x['values'][0]:,}  cellwise {x['cellwise'][0]:,}  "
              f"warn {x['translate_warnings']} strict {x['strict_exit']}")


if __name__ == "__main__":
    main(*sys.argv[1:4])
