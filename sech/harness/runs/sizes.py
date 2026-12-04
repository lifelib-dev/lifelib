"""Per model: released and tables-only code lines and cells per Space, lines changed released -> tables-only, cells
identical/changed/added/removed."""
import contextlib, io, json, sys
sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent.parent))
import sech
out = {}
for M in sys.argv[1:]:
    with contextlib.redirect_stdout(io.StringIO()):
        c = sech.count(M)
    r = {}
    for s in ("Data", "Projection"):
        d = c[s]
        rel_src = (sech.released_dir(M) / M / s / "__init__.py").read_text()
        hi_src = (sech.higher_dir(M) / (M + "H") / s / "__init__.py").read_text()
        r[s] = {"released": d["released"], "higher": d["higher"], "se": d.get("se"),
                "changed_lines": sech.changed_lines(rel_src, hi_src),
                "cells": {k: len(d[k]) for k in ("changed", "added", "removed")} | {"identical": d["identical"]}}
    out[M] = r
    D, P = r["Data"], r["Projection"]
    print(f"{M:18} D {D['released']['code_lines']}/{D['released']['cells']} -> {D['higher']['code_lines']}/{D['higher']['cells']} "
          f"+{D['changed_lines']['added']}/-{D['changed_lines']['removed']} | P {P['released']['code_lines']}/{P['released']['cells']} -> "
          f"{P['higher']['code_lines']}/{P['higher']['cells']} +{P['changed_lines']['added']}/-{P['changed_lines']['removed']} cells chg {P['cells']}")
open(__import__("os").environ["SECH_WORK"] + "/final/sizes.json", "w").write(json.dumps(out, indent=1))
