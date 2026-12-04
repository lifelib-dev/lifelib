"""Make X_SECH the released X_SEC text with table improvements only, from blocks.py's classification.

    tables_only.py MODEL [--write]

Buckets 1-6 of sech/BLOCKS.md (row reads and keying by point_id, decodes from the row, keyed .loc, membership,
asof, per-policy sub-tables and loops over their index) keep the higher-level form.  Every other item (7 vectors, 8
reductions, 9, B SE spelling, C, E) takes the released text: a changed item is replaced by the released cell or
Reference, an item the released text has and the higher-level text removed is put back after its released
predecessor, and an item only the higher-level text has is deleted.  Each Space's module docstring stays the
higher-level one.

The script then lists what it cannot settle, for a person to finish by hand:
  mixed     items kept (1-6) whose note names a non-table bucket (7, 8, 9, B, C, E): the table change stays and
            the rest should take the released text; and items reverted whose note names a table bucket;
  undefined names a cell calls that neither Space defines after the splice (``data.x()`` in Projection, ``x()``),
            typically a released count or extent cell that a table bucket removed.
Without --write it prints the plan and the lists; with --write it rewrites the X_SECH Space modules in place.
"""
import ast
import builtins
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import blocks  # noqa: E402
import sech  # noqa: E402

TABLE = {"1", "2", "3", "4", "5", "6"}


def segments(src):
    """[(kind, name, start, end)] of the top-level statements, 1-based inclusive line ranges; a def's range takes
    its decorators and the comment lines right above it."""
    tree = ast.parse(src)
    lines = src.splitlines()
    out = []
    for n in tree.body:
        if isinstance(n, ast.FunctionDef):
            start = min([d.lineno for d in n.decorator_list] + [n.lineno])
            while start > 1 and lines[start - 2].lstrip().startswith("#") and not lines[start - 2].startswith("# --"):
                start -= 1
            out.append(("cell", n.name, start, n.end_lineno))
        elif isinstance(n, (ast.Assign, ast.AnnAssign)):
            t = n.targets[0] if isinstance(n, ast.Assign) else n.target
            if isinstance(t, ast.Name):
                out.append(("ref", t.id, n.lineno, n.end_lineno))
    return out


def text_of(src, seg):
    lines = src.splitlines()
    return "\n".join(lines[seg[2] - 1:seg[3]])


def splice(rel_src, hi_src, items):
    """The higher-level module with every non-table item taken from the released module."""
    rel = {(k, n): s for k, n, *_ in [s for s in segments(rel_src)] for s in [(k, n, *_)]}
    rel = {(s[0], s[1]): s for s in segments(rel_src)}
    rel_order = [(s[0], s[1]) for s in segments(rel_src)]
    revert = {(it["kind"], it["name"]): it for it in items if it["bucket"] not in TABLE}
    lines = hi_src.splitlines()
    hi = {(s[0], s[1]): s for s in segments(hi_src)}
    # blocks: the higher-level module cut at its top-level statements, each block the text up to the next
    order = sorted(hi.values(), key=lambda s: s[2])
    pieces = []          # (key or None, text)
    pos = 1
    for s in order:
        if s[2] > pos:
            pieces.append((None, "\n".join(lines[pos - 1:s[2] - 1])))
        pieces.append(((s[0], s[1]), "\n".join(lines[s[2] - 1:s[3]])))
        pos = s[3] + 1
    if pos <= len(lines):
        pieces.append((None, "\n".join(lines[pos - 1:])))
    out = []
    for key, text in pieces:
        if key in revert:
            it = revert[key]
            if it["status"] == "new":
                continue                                   # only the higher-level text has it
            text = text_of(rel_src, rel[key])              # changed: the released text
        out.append((key, text))
    present = {k for k, _ in out if k}
    for i, key in enumerate(rel_order):                    # removed by the higher-level text: put back
        if key in revert and revert[key]["status"] == "removed" and key not in present:
            before = [k for k in rel_order[:i] if k in present]
            at = max((j for j, (k, _) in enumerate(out) if k == before[-1]), default=len(out) - 1) if before \
                else len(out) - 1
            out.insert(at + 1, (key, "\n\n" + text_of(rel_src, rel[key])))
            present.add(key)
    return "\n".join(t for _, t in out).rstrip("\n") + "\n"


def undefined(data_src, proj_src):
    d = {s[1] for s in segments(data_src)}
    p = {s[1] for s in segments(proj_src)}
    tree = ast.parse(proj_src)
    params = set()
    for n in ast.walk(tree):
        if isinstance(n, ast.arg):
            params.add(n.arg)
    out = set()
    for n in ast.walk(tree):
        if isinstance(n, ast.Call):
            f = n.func
            if isinstance(f, ast.Attribute) and isinstance(f.value, ast.Name) and f.value.id == "data":
                if f.attr not in d:
                    out.add(f"data.{f.attr}")
            elif isinstance(f, ast.Name) and f.id not in p and f.id not in params and not hasattr(builtins, f.id):
                out.add(f.id)
    dtree = ast.parse(data_src)
    bound = {n.id for n in ast.walk(dtree) if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store)}
    bound |= {n.arg for n in ast.walk(dtree) if isinstance(n, ast.arg)}
    for n in ast.walk(dtree):
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Name):
            if n.func.id not in d and n.func.id not in bound and not hasattr(builtins, n.func.id):
                out.add(f"Data:{n.func.id}")
    return sorted(out)


def main(argv):
    model, write = argv[0], "--write" in argv
    r = blocks.run(model, blocks.load_overrides())
    hi_dir = sech.higher_dir(model) / (model + "H")
    rel_dir = sech.released_dir(model) / model
    new = {}
    for space in ("Data", "Projection"):
        items = [it for it in r["items"] if it["space"] == space]
        new[space] = splice((rel_dir / space / "__init__.py").read_text(),
                            (hi_dir / space / "__init__.py").read_text(), items)
        ast.parse(new[space])
    keep = [it for it in r["items"] if it["bucket"] in TABLE]
    back = [it for it in r["items"] if it["bucket"] not in TABLE]
    print(f"{model}: keep {len(keep)} table items, take the released text for {len(back)}")
    mixed = [it for it in keep if re.search(r"\((7|8|9|B|C|E)\b|\bB-type\b|SE's|as SE", it["note"])]
    mixed += [it for it in back if re.search(r"\(([1-6])\)", it["note"])]
    for it in mixed:
        print(f"  mixed: {it['space']}.{it['name']} [{it['bucket']}] {it['note']}")
    for u in undefined(new["Data"], new["Projection"]):
        print(f"  undefined: {u}")
    if write:
        for space in ("Data", "Projection"):
            (hi_dir / space / "__init__.py").write_text(new[space])
        print("  written")


if __name__ == "__main__":
    main(sys.argv[1:])
