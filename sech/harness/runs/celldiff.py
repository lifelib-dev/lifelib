"""Print released vs tables-only text of named Projection/Data cells (and module-level names) for a model."""
import ast, sys, difflib
sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent.parent))
import sech
M = sys.argv[1]; names = sys.argv[2:]
for sp in ("Projection", "Data"):
    rel = (sech.released_dir(M) / M / sp / "__init__.py").read_text(); hi = (sech.higher_dir(M) / (M + "H") / sp / "__init__.py").read_text()
    def seg(src):
        L = src.splitlines(); out = {}
        for n in ast.parse(src).body:
            if isinstance(n, ast.FunctionDef): out[n.name] = L[n.lineno-1:n.end_lineno]
            elif isinstance(n, ast.Assign) and isinstance(n.targets[0], ast.Name): out[n.targets[0].id] = L[n.lineno-1:n.end_lineno]
        return out
    r, h = seg(rel), seg(hi)
    for nm in names:
        if nm in r or nm in h:
            d = list(difflib.unified_diff(r.get(nm, []), h.get(nm, []), f"rel {sp}.{nm}", f"hi {sp}.{nm}", lineterm="", n=1))
            print("\n".join(d) if d else f"== {sp}.{nm} identical")
