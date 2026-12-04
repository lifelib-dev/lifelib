"""Cells and code lines of a modelx Space module.

Code line: a physical line that is not blank, not comment-only and not inside a module or function docstring
(docstrings by ast, comments by tokenize). A trailing comment is dropped when two lines are compared.
Cell: a top-level def. Module-level statements other than defs are "refs" (compared as lines).
"""
import ast
import io
import tokenize


def _docstring_lines(tree):
    out = set()
    nodes = [tree] + [n for n in ast.walk(tree) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))]
    for n in nodes:
        body = getattr(n, "body", [])
        if body and isinstance(body[0], ast.Expr) and isinstance(getattr(body[0], "value", None), ast.Constant) \
                and isinstance(body[0].value.value, str):
            out.update(range(body[0].lineno, body[0].end_lineno + 1))
    return out


def code_lines(src):
    """{lineno: code text without trailing comment, rstripped} for every code line."""
    tree = ast.parse(src)
    doc = _docstring_lines(tree)
    lines = src.splitlines()
    comment_at = {}
    for tok in tokenize.generate_tokens(io.StringIO(src).readline):
        if tok.type == tokenize.COMMENT:
            comment_at[tok.start[0]] = tok.start[1]
    out = {}
    for i, line in enumerate(lines, 1):
        if i in doc:
            continue
        text = line[:comment_at[i]] if i in comment_at else line
        if text.strip():
            out[i] = text.rstrip()
    return out


def cells(src):
    """(cells {name: [code lines]}, refs [code lines outside defs])."""
    tree = ast.parse(src)
    cl = code_lines(src)
    out = {}
    inside = set()
    for n in tree.body:
        if isinstance(n, ast.FunctionDef):
            start = min([d.lineno for d in n.decorator_list] + [n.lineno])
            rng = range(start, n.end_lineno + 1)
            inside.update(rng)
            out[n.name] = [cl[i] for i in rng if i in cl]
    refs = [cl[i] for i in sorted(cl) if i not in inside]
    return out, refs


def count(src):
    return len(code_lines(src))


def compare(src_a, src_b):
    """Counts of b against a: code lines, cells identical / changed / added / removed, lines added/removed (difflib)."""
    import difflib
    ca, ra = cells(src_a)
    cb, rb = cells(src_b)
    res = {"code_a": count(src_a), "code_b": count(src_b), "cells_a": len(ca), "cells_b": len(cb),
           "identical": [], "changed": [], "added": [], "removed": [], "lines_added": 0, "lines_removed": 0}
    for name in cb:
        if name not in ca:
            res["added"].append(name)
            res["lines_added"] += len(cb[name])
        elif ca[name] == cb[name]:
            res["identical"].append(name)
        else:
            res["changed"].append(name)
            for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, ca[name], cb[name], autojunk=False).get_opcodes():
                if op != "equal":
                    res["lines_removed"] += i2 - i1
                    res["lines_added"] += j2 - j1
    for name in ca:
        if name not in cb:
            res["removed"].append(name)
            res["lines_removed"] += len(ca[name])
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, ra, rb, autojunk=False).get_opcodes():
        if op != "equal":
            res["lines_removed"] += i2 - i1
            res["lines_added"] += j2 - j1
    return res
