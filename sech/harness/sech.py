"""Harness for adapting a released SEC model to higher-level syntax (sech/CASE-ALL.md): one model name per call.

    sech.py count  MODEL                       code lines and cells of SE, released and higher-level, per Space, and
                                               code lines changed SE -> released against SE -> higher-level
    sech.py slow   MODEL TEXT WORK             what the compiler left slow in a build: Projection cells with a
                                               dictionary cache, an object result or a slow path, and the read
                                               audit's reads left on pandas
    sech.py values MODEL OUT.json COMPILER     live modelx (COMPILER's modelx): higher-level against released, every committed point,
                                               every value the released item caches; bit-identity
    sech.py build  MODEL TEXT COMPILER WORK    TEXT released|higher; COMPILER a tree holding modelx-cython/ and modelx/
    sech.py ir     MODEL TEXT COMPILER WORK    instructions per projection: two concurrent callgrind counts of the
                                               loop (15 x the committed points), both reported
    sech.py check  MODEL TEXT COMPILER WORK    compiled = live on every projection, translate warnings, strict
                                               table-read switch, pandas calls in the measured loop

Locations (environment): SECH_SE, the SE trees (SE/<model>/ holding the product folder of the tree at the
parent of the model's compile-step commit, at its repository path); SECH_PRODUCTS, the released libraries (a lifelib-products checkout's lifelib/libraries);
SECH_BRANCH, the libraries holding X_SECH (this repository's lifelib/libraries); SECH_PY, the free-threaded python
with Cython, pandas, numpy and valgrind's callgrind on PATH; SECH_PROBE, the directory of the built regionprobe
extension (regionprobe.c, compiled -O0). The released text is X_SEC with sample_sec.py and spec_sec.py beside it;
the higher-level text is X_SECH with sample_sech.py beside it and the same spec_sec.py.
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
PIPE = HERE / "pipe.py"


def env_path(name):
    v = os.environ.get(name)
    if not v:
        raise SystemExit(f"set {name}")
    return Path(v)


def released_dir(model):
    """The product folder that holds MODEL (X_SEC), in the released libraries."""
    root = env_path("SECH_PRODUCTS")
    hits = [p.parent for p in root.glob(f"*/products/*/{model}") if p.is_dir()]
    if len(hits) != 1:
        raise SystemExit(f"{model}: {len(hits)} folders under {root}")
    return hits[0]


def higher_dir(model):
    root = env_path("SECH_BRANCH")
    rel = released_dir(model).relative_to(env_path("SECH_PRODUCTS"))
    return root / rel


def name_of(model, text):
    return model if text == "released" else model + "H"


def stage_product(model, text, dest):
    """A product folder for TEXT: the released folder (CSVs, spec, sample) with X_SECH and sample_sech.py added."""
    src = released_dir(model)
    shutil.copytree(src, dest, ignore=shutil.ignore_patterns("__pycache__", "*_nomx*", "build"))
    if text == "higher":
        h = higher_dir(model)
        shutil.copytree(h / (model + "H"), dest / (model + "H"), ignore=shutil.ignore_patterns("__pycache__"))
        shutil.copyfile(h / "sample_sech.py", dest / "sample_sech.py")
    return dest


def tree_env(tree, text):
    tree = Path(tree)
    e = dict(os.environ)
    e.update(PYTHONPATH=f"{tree / 'modelx-cython'}:{tree / 'modelx'}", PYTHON_GIL="0", PYTHONHASHSEED="0",
             OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1", NUMEXPR_NUM_THREADS="1",
             SECH_PROBE=str(env_path("SECH_PROBE")), RPIPE_KEYS="label" if text == "higher" else "")
    for k in ("CFLAGS", "CPPFLAGS", "LDFLAGS", "CC", "MX_CY_STRICT_TABLES"):
        e.pop(k, None)
    return e


def py():
    return str(env_path("SECH_PY"))


def se_dir(model):
    root = env_path("SECH_SE") / model
    hits = [p for p in root.glob(f"**/products/*/{model}") if p.is_dir()]
    if len(hits) != 1:
        raise SystemExit(f"{model}: {len(hits)} SE folders under {root}")
    return hits[0]


def changed_lines(a_src, b_src):
    """Code lines added plus removed between two module texts (difflib over code lines, comments dropped)."""
    import difflib
    from cells_lib import code_lines
    a = list(code_lines(a_src).values())
    b = list(code_lines(b_src).values())
    added = removed = 0
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if op in ("replace", "delete"):
            removed += i2 - i1
        if op in ("replace", "insert"):
            added += j2 - j1
    return {"added": added, "removed": removed}


def count(model):
    sys.path.insert(0, str(HERE))
    from cells_lib import cells
    out = {}
    for space in ("Data", "Projection"):
        rel_src = (released_dir(model) / model / space / "__init__.py").read_text()
        hi_src = (higher_dir(model) / (model + "H") / space / "__init__.py").read_text()
        a, ra = cells(rel_src)
        b, rb = cells(hi_src)
        out[space] = {
            "released": {"code_lines": sum(map(len, a.values())) + len(ra), "cells": len(a)},
            "higher": {"code_lines": sum(map(len, b.values())) + len(rb), "cells": len(b)},
            "identical": sum(1 for n in b if n in a and a[n] == b[n]),
            "changed": sorted(n for n in b if n in a and a[n] != b[n]),
            "added": sorted(set(b) - set(a)), "removed": sorted(set(a) - set(b))}
        if os.environ.get("SECH_SE"):
            se_src = (se_dir(model) / space / "__init__.py").read_text()
            c, rc = cells(se_src)
            out[space]["se"] = {"code_lines": sum(map(len, c.values())) + len(rc), "cells": len(c)}
            out[space]["se_to_released"] = changed_lines(se_src, rel_src)
            out[space]["se_to_higher"] = changed_lines(se_src, hi_src)
            out[space]["higher_vs_se"] = {"identical": sum(1 for n in b if n in c and c[n] == b[n]),
                                          "changed": sorted(n for n in b if n in c and c[n] != b[n]),
                                          "added": sorted(set(b) - set(c)), "removed": sorted(set(c) - set(b))}
    print(json.dumps({s: {k: (v if not isinstance(v, list) else (len(v), v)) for k, v in d.items()}
                      for s, d in out.items()}, indent=1))
    return out


def values(model, out, tree):
    with tempfile.TemporaryDirectory() as tmp:
        prod = stage_product(model, "higher", Path(tmp) / "product")
        vmap = higher_dir(model) / "values_map.json"
        code = subprocess.call([py(), str(HERE / "values_live.py"), str(prod / model), str(prod / (model + "H")), out]
                               + ([str(vmap)] if vmap.exists() else []), env=tree_env(tree, "higher"))
    return code


def build(model, text, tree, work):
    work = Path(work)
    with tempfile.TemporaryDirectory() as tmp:
        prod = stage_product(model, text, Path(tmp) / "product")
        sample = prod / ("sample_sec.py" if text == "released" else "sample_sech.py")
        code = subprocess.call([py(), str(PIPE), "build", str(prod), name_of(model, text), str(sample),
                                str(prod / "spec_sec.py"), str(work)], env=tree_env(tree, text))
    if code == 0:
        code = subprocess.call([py(), str(PIPE), "live", str(work / "stage" / name_of(model, text)),
                                str(work / "live.json")], env=tree_env(tree, text), cwd=work)
    return code


def ir(model, text, tree, work):
    work = Path(work)
    name = name_of(model, text)
    procs = []
    for r in ("a", "b"):
        cmd = ["valgrind", "--tool=callgrind", "--collect-atstart=no", "--instr-atstart=no",
               "--toggle-collect=counted_region", "--dump-after=counted_region",
               f"--callgrind-out-file={work / f'ir_{r}.cg'}", py(), str(PIPE), "ir", str(work), name, "15",
               str(work / "live.json"), str(work / f"ir_{r}.json")]
        procs.append(subprocess.Popen(cmd, env=tree_env(tree, text), cwd=work,
                                      stdout=open(work / f"ir_{r}.log", "w"), stderr=subprocess.STDOUT))
    res = {}
    for r, p in zip(("a", "b"), procs):
        p.wait()
        total = None
        for line in open(work / f"ir_{r}.cg.1"):
            if line.startswith(("summary:", "totals:")):
                total = int(line.split()[1])
                break
        meta = json.loads((work / f"ir_{r}.json").read_text())
        res[r] = {"total": total, "per_projection": total / meta["counted_projections"], **meta}
    res["equal"] = res["a"]["total"] == res["b"]["total"]
    (work / "ir.json").write_text(json.dumps(res, indent=1))
    print(json.dumps({r: (res[r] if r == "equal" else {k: res[r][k] for k in ("per_projection", "mismatches", "gil")})
                      for r in res}))
    return 0


def check(model, text, tree, work):
    work = Path(work)
    name = name_of(model, text)
    res = {}
    res["translate_warnings"] = sum(1 for ln in open(work / "translate.log", errors="replace") if "WARNING" in ln)
    strict = work.parent / (work.name + ".strict")
    shutil.rmtree(strict, ignore_errors=True)
    strict.mkdir(parents=True)
    shutil.copytree(work / f"{name}_nomx", strict / f"{name}_nomx")
    for csv in work.glob("*.csv"):
        shutil.copyfile(csv, strict / csv.name)
    e = tree_env(tree, text)
    e["MX_CY_STRICT_TABLES"] = "1"
    with open(strict / "translate.log", "w") as log:
        res["strict_exit"] = subprocess.call(
            [py(), "-P", "-m", "modelx_cython", str(strict / f"{name}_nomx"), "--sample", str(work / "stage" / "sample_run.py"),
             "--spec", str(work / "stage" / "spec_run.py"), "--setup", str(strict / "setup.py"), "--translate-only"],
            env=e, cwd=strict, stdout=log, stderr=subprocess.STDOUT)
    subprocess.call([py(), str(HERE / "fallback.py"), str(work), name, str(work / "fallback.json")], env=tree_env(tree, text))
    fb = json.loads((work / "fallback.json").read_text())
    res["pandas_calls_in_loop"] = fb["total"]
    res["compiled_equals_live"] = fb["mismatches"] == 0
    res["projections"] = fb["projections"]
    res["ok"] = (res["translate_warnings"] == 0 and res["strict_exit"] == 0 and res["pandas_calls_in_loop"] == 0
                 and res["compiled_equals_live"])
    (work / "check.json").write_text(json.dumps(res, indent=1))
    print(json.dumps(res))
    return 0 if res["ok"] else 1


def slow(model, text, work):
    name = name_of(model, text)
    pkg = Path(work) / f"{name}_nomx_cy"
    adm = json.loads((pkg / "_mx_admission.json").read_text())
    rows = []
    for k, v in adm.items():
        if "._c_Projection._f_" not in k:
            continue
        cell = k.split("._f_", 1)[1]
        paths = [s["kind"] + ("/step" if s.get("per_step") else "") for s in v.get("slow_paths", [])]
        untyped = (v.get("table_reads_untyped") or []) + (v.get("expressions_object") or [])
        if paths or untyped or v.get("cache") not in ("dense", "none", None, "numeric", "scalar") \
                or v.get("return_type") in ("object", "str"):
            rows.append({"cell": cell, "return": v.get("return_type"), "cache": v.get("cache"), "slow_paths": paths,
                         "untyped": [str(x)[:160] for x in untyped][:4]})
    audit = {}
    p = pkg / "_mx_read_audit.json"
    if p.exists():
        audit = json.loads(p.read_text())
    left = {c: [e for e in es if not e.get("pandas_operation")] for c, es in audit.items() if c != "_summary"}
    res = {"cells": rows, "read_audit_summary": audit.get("_summary"),
           "reads_left_on_pandas": {c: [(e.get("expression"), e.get("per_step"), e.get("reason")) for e in es]
                                    for c, es in left.items() if es}}
    print(json.dumps(res, indent=1))
    return 0


def main(argv):
    cmd, args = argv[0], argv[1:]
    if cmd == "count":
        count(*args)
        return 0
    return {"values": values, "build": build, "ir": ir, "check": check, "slow": slow}[cmd](*args)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
