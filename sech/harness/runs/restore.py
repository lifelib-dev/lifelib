"""Take named items (cells or References) of one Space from the released text into X_SECH: replace the higher-level
item, or insert a removed one after its released predecessor. `point_id()` in taken text becomes the `point_id`
Reference (bucket 1).   restore.py MODEL SPACE NAME [NAME ...]"""
import re, sys
sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent.parent))
import sech, tables_only as T
M, sp, names = sys.argv[1], sys.argv[2], sys.argv[3:]
rp = sech.released_dir(M) / M / sp / "__init__.py"; hp = sech.higher_dir(M) / (M + "H") / sp / "__init__.py"
rel, hi = rp.read_text(), hp.read_text()
for nm in names:
    rs = {(s[0], s[1]): s for s in T.segments(rel)}; order = [(s[0], s[1]) for s in T.segments(rel)]
    key = next(k for k in rs if k[1] == nm)
    text = T.text_of(rel, rs[key])
    text = re.sub(r"\bpoint_id\(\)", "point_id", text)
    hs = {(s[0], s[1]): s for s in T.segments(hi)}
    L = hi.splitlines()
    if key in hs:
        s = hs[key]; L[s[2]-1:s[3]] = text.splitlines()
    else:
        i = order.index(key); before = [k for k in order[:i] if k in hs]
        s = hs[before[-1]]; L[s[3]:s[3]] = [""] + ([""] if key[0] == "cell" or hs[before[-1]][0] == "cell" else []) + text.splitlines()
    hi = "\n".join(L) + "\n"
    print("took", key)
import ast; ast.parse(hi); hp.write_text(hi)
