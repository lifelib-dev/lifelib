"""Attribute every difference between a released X_SEC and its X_SECH, cell by cell, to one block of syntax.

    blocks.py MODEL [MODEL ...] [--json OUT] [--dump] [--items]

Environment as ``sech.py``: SECH_PRODUCTS (the released libraries), SECH_BRANCH (this repository's), SECH_SE (the
SE trees).

Baseline: the released text.  For each Space (Data, Projection), every released cell is identical, changed or
removed in the higher-level text, and every higher-level cell is in the released text or new.  Module-level lines
(References and the like) are items too, one per assigned name.  Line counting is ``cells_lib``'s, the one
``sech.py count`` and ``sech/CASE-ALL.md`` use: code lines, with docstrings, comments and blank lines left out.

Each removed, new or changed item gets exactly one bucket: from ``blocks_overrides/<MODEL>.json`` where it names
the item, else from the rules in ``classify``.  Its code-line delta, higher minus released, goes to that
bucket, and so does its cell delta (−1 removed, +1 new).  The buckets of a Space therefore sum exactly to the
Space's change; the script checks this and prints the reconciliation.  An item touched by two things goes to the
dominant one, and the note names the other.

Buckets (syntax blocks, then not-syntax):
  1  row attribute read, ``model_point()["x"]``, in place of a Data vector read at ``[idx]``; keying by
     ``point_id``; per-policy numbers as model-point columns
  2  a text field decoded from the row, one-line ``is_*`` cells, in place of a decoded Data vector
  3  keyed table read ``.loc[key, col]`` in place of a padded value array
  4  membership ``key in index`` / KeyError in place of count, extent, first/last and bound cells and range guards
  5  step lookup ``index.asof`` in place of a step array expanded per month
  6  per-policy sub-table or prefix view ``.loc[group]`` and loops over its index
  7  list-valued cells in place of hand-split scalars or arrays
  8  reductions over a generator or tuple in place of hand loops or hand-written adds
  9  tuple unpacking / multi-value cells in place of a hand split
  B  SE's spelling where the released text differs only in form
  C  items that exist only for the domain rule (refusals, clamps, emulations that match the released text on
     direct calls)
  E  anything else, each item named in its note
Two figures are reported beside the buckets, outside the reconciliation:
  A  cells identical to the released text by choice: identical to it, and different from SE's text or absent there;
  refusal lines: code lines of ``raise`` statements and of the ``if`` tests whose body is only a ``raise``, in each
     text, so the figures can be read with or without them;
  D  the sample run files, ``sample_sec.py`` and ``sample_sech.py``, in code lines (the spec file is shared).
"""
import ast
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import sech  # noqa: E402
from cells_lib import cells, code_lines, count as count_lines  # noqa: E402

BUCKETS = ["1", "2", "3", "4", "5", "6", "7", "8", "9", "B", "C", "E"]
NAMES = {"1": "row attribute read", "2": "text decode from the row", "3": "keyed table read",
         "4": "membership", "5": "step lookup (asof)", "6": "per-policy sub-table / prefix view",
         "7": "vectors (list cells)", "8": "generators and reductions", "9": "tuple / multi-value cells",
         "B": "SE spelling", "C": "domain rule", "E": "other"}

EXTENT = re.compile(r"(_count|_counts|_first|_firsts|_last|_lasts|_last_mth|_last_age|_width|_extent|_len|_size"
                    r"|_max|_min|_mths|_ages|_years|_bound|_bounds|_horizon)$|^(read_last|n_|num_)")
DATA_CALL = re.compile(r"data\.(\w+)\(")
STR_CMP = re.compile(r"(==|!=)\s*['\"]|['\"]\s*(==|!=)|\.isin\(|in \(['\"]|\.str\.")


# ------------------------------------------------------------------------------------------------------------
# Texts and items

def refs_by_name(src):
    _, refs = cells(src)
    out = {}
    for ln in refs:
        m = re.match(r"\s*([A-Za-z_]\w*)\s*=", ln)
        out.setdefault(m.group(1) if m else ln.strip(), []).append(ln)
    return out


def texts(model):
    rel = sech.released_dir(model) / model
    hi = sech.higher_dir(model) / (model + "H")
    try:
        se = sech.se_dir(model)
    except SystemExit:
        se = None
    out = {}
    for space in ("Data", "Projection"):
        s = se / space / "__init__.py" if se else None
        out[space] = ((rel / space / "__init__.py").read_text(), (hi / space / "__init__.py").read_text(),
                      s.read_text() if s and s.exists() else None)
    return out


def refusal_lines(src):
    """Code lines of raise statements, and of if-tests whose body is only a raise, inside top-level defs."""
    tree = ast.parse(src)
    cl = code_lines(src)
    lines = set()
    for fn in tree.body:
        if not isinstance(fn, ast.FunctionDef):
            continue
        for n in ast.walk(fn):
            if isinstance(n, ast.Raise):
                lines.update(range(n.lineno, n.end_lineno + 1))
            elif isinstance(n, ast.If) and len(n.body) == 1 and isinstance(n.body[0], ast.Raise):
                lines.update(range(n.lineno, n.body[0].lineno))
    return sum(1 for i in lines if i in cl)


def items(model):
    res, extra = [], {}
    for space, (r, h, s) in texts(model).items():
        rc, _ = cells(r)
        hc, _ = cells(h)
        sc = cells(s)[0] if s else {}
        extra[space] = {"rel_cells": rc, "hi_cells": hc, "se_cells": sc,
                        "refusal_lines": (refusal_lines(r), refusal_lines(h)),
                        "A": sorted(n for n in hc if n in rc and rc[n] == hc[n] and sc.get(n) != hc[n]),
                        "identical": sum(1 for n in hc if n in rc and rc[n] == hc[n])}
        for kind, a, b in (("cell", rc, hc), ("ref", refs_by_name(r), refs_by_name(h))):
            for n in list(a) + [n for n in b if n not in a]:
                ra, hb = a.get(n), b.get(n)
                if ra == hb:
                    continue
                status = "changed" if ra is not None and hb is not None else ("removed" if hb is None else "new")
                res.append({"space": space, "name": n, "kind": kind, "status": status, "rel": ra or [],
                            "hi": hb or [], "se": sc.get(n) if kind == "cell" else None,
                            "delta": len(hb or []) - len(ra or []),
                            "dcells": (-1 if status == "removed" else 1 if status == "new" else 0)
                            if kind == "cell" else 0})
    return res, extra


# ------------------------------------------------------------------------------------------------------------
# Rules

def diff(a, b):
    import difflib
    rm, ad = [], []
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if op != "equal":
            rm += a[i1:i2]
            ad += b[j1:j2]
    return rm, ad


def norm(lines):
    """Lines with ``point_id()`` read as ``point_id`` and quoted upper-case codes as the released names."""
    return [re.sub(r"['\"]([A-Z][A-Z0-9_]*)['\"]", r"\1", ln.replace("point_id()", "point_id")) for ln in lines]


def j(lines):
    return "\n".join(lines)


def has_gen(text):
    return bool(re.search(r"\b(sum|any|all|max|min)\((?:[^()]|\([^()]*\))*\bfor\b", text))


def readers(cells_map, name):
    """Cells of a Space map that call data.<name>() (or <name>() inside Data)."""
    pat = re.compile(r"(data\.)?\b" + re.escape(name) + r"\(")
    return [n for n, ls in cells_map.items() if n != name and pat.search(j(ls[1:]))]


def kind_of_read(hi_lines):
    t = j(hi_lines)
    if ".asof(" in t:
        return "5"
    if re.search(r"for \w+ in [^:]*\.index", t) or re.search(r"\.loc\[(point_id|group|\w+_id\(\))\]", t):
        return "6"
    if "model_point()[" in t:
        return "2" if STR_CMP.search(t) else "1"
    if ".loc[" in t or " in table.index" in t or ".at[" in t:
        return "3"
    return None


def pick(kinds):
    """The most common kind; on a tie, the lowest bucket, marked so that an override can settle it."""
    top = max(kinds.count(k) for k in set(kinds))
    best = sorted(k for k in set(kinds) if kinds.count(k) == top)
    return best[0] + ("~" if len(best) > 1 else "")


def classify(it, ctx):
    """(bucket, note) by rule, or (None, why) when no rule applies."""
    sp, st, name, R, H = it["space"], it["status"], it["name"], it["rel"], it["hi"]
    rm, ad = diff(R, H)
    trm, tad = j(rm), j(ad)
    if it["kind"] == "ref":
        if name in ("_formula", "idx", "point_id"):
            return "1", "the Space keyed by point_id"
        if st == "removed" and (EXTENT.search(name) or "last" in name or "first" in name):
            return "4", "an extent Reference of the arrays"
        return None, "reference"
    # SE's spelling: the higher text is SE's, and the released differs from SE in form only
    if it["se"] is not None and st == "changed" and not re.search(r"\[idx\]|data\.|\.iloc\[", trm + tad) \
            and (norm(it["se"]) == norm(H) or set(norm(ad)) <= set(norm(it["se"]))):
        return "B", "SE's text"
    if sp == "Projection" and st == "removed" and it["se"] is None \
            and not re.search(r"\[idx\]|data\.|\.iloc\[", trm):
        return "B", "a released helper cell SE does not have, inlined as SE writes it"
    if sp == "Projection":
        if name in ("point_id", "model_point") or (st == "changed" and set(norm(rm)) == set(norm(ad))):
            return "1", "keyed by point_id"
        if st == "new":
            own = kind_of_read(H)
            rd = [ctx["Projection"]["hi_cells"][n] for n in readers(ctx["Projection"]["hi_cells"], name)]
            ks = [k for k in (kind_of_read(c) for c in rd) if k]
            if own == "5" or "5" in ks:
                return "5", "the sub-table asof reads"
            if own:
                return own, "new reader"
            if ks:
                return pick(ks), "read by " + ", ".join(readers(ctx["Projection"]["hi_cells"], name)[:3])
        if "[idx]" in trm and "model_point()[" in tad:
            return ("2", "decode from the row") if STR_CMP.search(tad) else ("1", "row read")
        if ".asof(" in tad:
            return "5", "asof"
        k6 = re.search(r"for \w+ in [^:]*\.index", tad) or re.search(r"\.loc\[(point_id|group)\]", tad)
        if k6:
            return "6", "sub-table / prefix view"
        if re.search(r"^\s*\w+\s*,\s*\w+(\s*,\s*\w+)*\s*=\s*\w+\(", tad, re.M) and not re.search(r"\w+, \w+ = data\.", tad):
            return "9", "tuple unpacking"
        if has_gen(tad) and not has_gen(trm) and (re.search(r"^\s*for ", trm, re.M) or st == "changed"):
            return "8", "reduction over a generator"
        if re.search(r"return \[.*\bfor\b", tad):
            return "7", "list cell"
        arr = re.search(r"data\.\w+\(\)\[[^\]]*,|_array\(\)\[", trm)
        if (".loc[" in tad or ".at[" in tad) and (arr or "data." in trm):
            if re.search(r"(not )?in [\w.()]*\.index", tad):
                return "3", "keyed table read (with membership)"
            return "3", "keyed table read"
        if re.search(r"(not )?in [\w.()]*\.index", tad):
            return "4", "membership"
        if re.search(r"_array\(\)\[", trm):
            return "3", "padded array read replaced by a keyed read"
        ext = [c for c in DATA_CALL.findall(trm) if EXTENT.search(c)]
        if ext:
            return "4", "extent " + ", ".join(sorted(set(ext)))
        if st == "removed":
            return None, "removed Projection cell"
        if "raise" in tad and "raise" not in trm:
            return "C", "refusal"
        return None, "Projection"
    # Data
    body = j(R[1:] if st != "new" else H[1:])
    if st == "removed":
        rd = readers(ctx["Projection"]["rel_cells"], name) + readers(ctx["Data"]["rel_cells"], name)
        if re.search(r"model_point_numbers\(\)|model_point_table\(\)\[|model_points\(\)\[", body) \
                and ("to_numpy" in body or "len(values)" in body or "tolist" in body):
            return ("2", "decoded vector") if STR_CMP.search(body) else ("1", "attribute vector")
        if name == "point_id":
            return "1", "the point labels"
        if EXTENT.search(name):
            return "4", "extent / count"
        prow = [ctx["Projection"]["hi_cells"].get(n) for n in readers(ctx["Projection"]["rel_cells"], name)]
        kinds = [kind_of_read(p) for p in prow if p]
        kinds = [k for k in kinds if k]
        if kinds:
            k = pick(kinds)
            return k, "read now by " + {"1": "the row", "2": "a decode", "3": ".loc", "5": "asof",
                                        "6": "a sub-table"}.get(k, k)
        if "np.zeros" in body or "np.full" in body or name.endswith("_array"):
            return "3", "padded array"
        return None, "removed Data cell, readers: " + ", ".join(rd[:4])
    if st == "new":
        if name == "model_points":
            return "1", "the row with the per-policy numbers"
        prow = [c for n, c in ctx["Projection"]["hi_cells"].items()
                if re.search(r"data\." + re.escape(name) + r"\(", j(c[1:]))]
        drow = [c for n, c in ctx["Data"]["hi_cells"].items()
                if n != name and re.search(r"\b" + re.escape(name) + r"\(", j(c[1:]))]
        kinds = [k for k in (kind_of_read(p) for p in prow) if k]
        if kinds:
            k = pick(kinds)
            return k, "table read by " + {"1": "the row", "2": "a decode", "3": ".loc", "5": "asof",
                                          "6": "a sub-table"}.get(k, k)
        if drow and not prow:
            return None, "Data helper"
        return None, "new Data cell"
    if "raise" in tad and "raise" not in trm:
        return "C", "refusal"
    return None, "changed Data cell"


# ------------------------------------------------------------------------------------------------------------

def load_overrides():
    """{model: {(space, name): (bucket, note)}} from ``blocks_overrides/<MODEL>.json``, ``{"Space.name": [bucket,
    note]}``."""
    out = {}
    for f in sorted((HERE / "blocks_overrides").glob("*.json")):
        d = json.loads(f.read_text())
        out[f.stem] = {tuple(k.split(".", 1)): tuple(v) for k, v in d.items()}
        bad = [k for k, v in d.items() if v[0] not in BUCKETS or not v[1]]
        if bad:
            raise SystemExit(f"{f.name}: bucket not in {BUCKETS} or note empty: {bad}")
    return out


def sample_lines(model):
    rel = sech.released_dir(model) / "sample_sec.py"
    hi = sech.higher_dir(model) / "sample_sech.py"
    f = lambda p: count_lines(p.read_text()) if p.exists() else None  # noqa: E731
    return f(rel), f(hi)


def run(model, ov):
    its, ctx = items(model)
    mo = ov.get(model, {})
    used = set()
    for it in its:
        key = (it["space"], it["name"])
        rb, rnote = classify(it, ctx)
        it["tie"] = bool(rb and rb.endswith("~"))
        if it["tie"]:
            rb, rnote = rb[:-1], rnote + " (a tie between reader kinds, settled to the lower bucket)"
        it["rule_bucket"] = rb
        if key in mo:
            it["bucket"], it["note"] = mo[key]
            it["by"] = "override"
            used.add(key)
        else:
            it["bucket"], it["note"], it["by"] = (rb or "E"), rnote, ("rule" if rb else "unclassed")
    for it in its:
        it["year_step"] = it["bucket"] == "B" and (
            it["name"].endswith("_py") or bool(re.search(r"\b\w+_py\(", "\n".join(it["rel"][1:])))
            and not re.search(r"\b\w+_py\(", "\n".join(it["hi"][1:])))
    stale = sorted(set(mo) - used)
    out = {"model": model, "items": its, "stale_overrides": stale, "spaces": {}}
    for space in ("Data", "Projection"):
        rc, hc = ctx[space]["rel_cells"], ctx[space]["hi_cells"]
        r_src, h_src, _ = texts(model)[space]
        rl, hl = count_lines(r_src), count_lines(h_src)
        by = {b: [0, 0, 0] for b in BUCKETS}
        for it in its:
            if it["space"] == space:
                by[it["bucket"]][0] += it["delta"]
                by[it["bucket"]][1] += it["dcells"]
                by[it["bucket"]][2] += 1
        sl, sc = sum(v[0] for v in by.values()), sum(v[1] for v in by.values())
        out["spaces"][space] = {"lines": (rl, hl), "cells": (len(rc), len(hc)), "buckets": by,
                                "ok": sl == hl - rl and sc == len(hc) - len(rc),
                                "A": len(ctx[space]["A"]), "identical": ctx[space]["identical"],
                                "refusal_lines": ctx[space]["refusal_lines"],
                                "B_year_step": [sum(it["delta"] for it in its if it["space"] == space and it["year_step"]),
                                                sum(it["dcells"] for it in its if it["space"] == space and it["year_step"]),
                                                sum(1 for it in its if it["space"] == space and it["year_step"])]}
    out["sample"] = sample_lines(model)
    return out


def main(argv):
    dump = "--dump" in argv
    show = "--items" in argv
    jpath = argv[argv.index("--json") + 1] if "--json" in argv else None
    models = [a for i, a in enumerate(argv) if not a.startswith("--") and (i == 0 or argv[i - 1] != "--json")]
    ov = load_overrides()
    results = []
    for m in models:
        if dump:
            import difflib
            for it in items(m)[0]:
                print(f"--- {m} {it['space']} {it['kind']} {it['name']} {it['status']} {it['delta']:+d}")
                for ln in difflib.unified_diff(it["rel"], it["hi"], lineterm="", n=0):
                    if not ln.startswith(("---", "+++", "@@")):
                        print("   " + ln)
            continue
        r = run(m, ov)
        results.append(r)
        for space, d in r["spaces"].items():
            b = d["buckets"]
            cols = " ".join(f"{k}:{v[0]:+d}/{v[1]:+d}" for k, v in b.items() if v[2])
            print(f"{m} {space}: lines {d['lines'][0]}→{d['lines'][1]} ({d['lines'][1]-d['lines'][0]:+d}), "
                  f"cells {d['cells'][0]}→{d['cells'][1]} ({d['cells'][1]-d['cells'][0]:+d}) "
                  f"{'OK' if d['ok'] else 'MISMATCH'} | {cols}")
        unc = [it for it in r["items"] if it["by"] == "unclassed"]
        if unc:
            print(f"  unclassed {len(unc)}: " + "; ".join(f"{i['space'][0]}.{i['name']}({i['status']},{i['delta']:+d}: "
                                                         f"{i['note']})" for i in unc))
        ties = [it for it in r["items"] if it.get("tie") and it["by"] == "rule"]
        if ties:
            print("  ties left to the rule: " + ", ".join(f"{i['space'][0]}.{i['name']}" for i in ties))
        if r["stale_overrides"]:
            print("  stale overrides: " + ", ".join(map(str, r["stale_overrides"])))
        if show:
            for it in r["items"]:
                print(f"  {it['space'][:4]} {it['bucket']} {it['delta']:+3d} {it['dcells']:+d} {it['status'][:3]} "
                      f"{it['name']} [{it['by']}: {it['note']}]")
    if jpath:
        Path(jpath).write_text(json.dumps(results, indent=1, default=list))


if __name__ == "__main__":
    main(sys.argv[1:])
