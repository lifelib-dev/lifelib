"""Released Projection call edges caller -> callee (callee a Projection cell) that the tables-only text no longer has."""
import ast, sys
sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent.parent))
import sech
def graph(src):
    t = ast.parse(src); cells = {n.name: n for n in t.body if isinstance(n, ast.FunctionDef)}
    g = {}
    for name, n in cells.items():
        g[name] = {c.func.id for c in ast.walk(n) if isinstance(c, ast.Call) and isinstance(c.func, ast.Name) and c.func.id in cells}
    return cells, g
for M in sys.argv[1:]:
    rel = (sech.released_dir(M) / M / "Projection" / "__init__.py").read_text()
    hi = (sech.higher_dir(M) / (M + "H") / "Projection" / "__init__.py").read_text()
    rc, rg = graph(rel); hc, hg = graph(hi)
    out = []
    for caller, callees in rg.items():
        for callee in callees:
            if callee in ("point_id",): continue
            if caller in hg and callee not in hg[caller]:
                args = len(rc[callee].args.args)
                out.append(f"{caller} -/-> {callee}({', '.join(a.arg for a in rc[callee].args.args)}) {'kept' if callee in hc else 'REMOVED'}")
    print(M, len(out)); [print("   ", o) for o in sorted(out)]
