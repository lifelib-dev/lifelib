"""The deepest cold call a UK model allows, compiled, on threads of given stack sizes: released and higher-level.

    coldstack.py prepare MODEL OUT RELEASED_WORK HIGHER_WORK   rows and two build copies under OUT
    coldstack.py bracket OUT [KIB ...]                           run every head on each build, each size
    coldstack.py child WORK PACKAGE KEYED KIB HEAD JOB           one run (used by bracket)

The rows are the released test's own: ``prepare`` imports the model's test module from the released library
(``$SECH_PRODUCTS/uklib/tests``, pytest stubbed so its decorators do nothing) and calls its ``_longest_cover``, as
its ``test_the_longest_cover_runs_cold_on_a_one_megabyte_stack`` does, with the References it sets
(``LONGEST_REFS``, or PA's ``omega_age``) and its ``STACK_HEADS``.  Each head gets a copy of the rows, labels
offset by 1,000 a head, so that every call runs on an ItemSpace of its own, cold.  The two builds are copies of
``sech.py build`` work directories (released on the reference compiler, higher-level on the proposed) with the
model point table replaced; both read the same input files.

``child`` calls its head cold at ``proj_len() - 1`` on each of its rows, one fresh item each, deleted after, on the
main thread (KIB 0) or on a thread whose stack is set with ``threading.stack_size``, and prints the values.  A
stack too small ends the child: a segfault, or Python's own C-stack guard (``RecursionError: Stack overflow``) in
the thread, which then returns nothing.  ``bracket`` reports, per build and head, the smallest size that returned
every value, and whether the values equal the main thread's and the other build's.
"""
import importlib
import json
import os
import shutil
import subprocess
import sys
import threading
from pathlib import Path

HERE = Path(__file__).resolve().parent
TESTS = {"WP_UK_SEC": "test_with_profits_uk_sec", "WOL_UK_SEC": "test_whole_of_life_uk_sec",
         "ULB_UK_SEC": "test_unit_linked_bond_uk_sec", "PA_UK_SEC": "test_pension_annuity_uk_sec"}
TABLE = "model_point_table_sec.csv"
SIZES = (64, 96, 128, 192, 256, 320, 384, 512, 768, 1024, 2048)
PYTEST_STUB = '''\
class _Any:
    def __getattr__(self, name):
        return _Any()
    def __call__(self, *a, **k):
        return a[0] if len(a) == 1 and callable(a[0]) and not k else _Any()
mark = raises = _Any()
def fixture(*a, **k):
    return a[0] if a and callable(a[0]) else (lambda f: f)
def param(*a, **k):
    return a
def skip(*a, **k):
    raise RuntimeError("skip")
fail = skip
def importorskip(name, *a, **k):
    import importlib
    return importlib.import_module(name)
approx = lambda x, **k: x
'''


def prepare(model, out, released_work, higher_work):
    import pandas as pd
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    stub = out / "stub"
    stub.mkdir(exist_ok=True)
    (stub / "pytest.py").write_text(PYTEST_STUB)
    tests = Path(os.environ["SECH_PRODUCTS"]) / "uklib" / "tests"
    sys.path[:0] = [str(stub), str(tests)]
    t = importlib.import_module(TESTS[model])
    if model == "PA_UK_SEC":
        tables = []
        for k in (0, 120):
            folder, _ = t._longest_cover(out / f"rows{k}", k)
            tables.append(pd.read_csv(folder.parent / TABLE, index_col="point_id"))
        tables[1] = tables[1].set_axis(tables[1].index + 100, axis=0)
        rows = pd.concat(tables)
        refs = {"omega_age": t.OMEGA_MAX}
    else:
        if model == "ULB_UK_SEC":
            folder, _ = t._longest_cover(out / "rows")
        else:
            folder, _ = t._longest_cover(out / "rows", tuple(t.CHAIN_SHAPES if model == "WOL_UK_SEC" else t.SHAPES))
        rows = pd.read_csv(folder.parent / TABLE, index_col="point_id")
        refs = dict(t.LONGEST_REFS)
    heads = [h if isinstance(h, (tuple, list)) else (h, None) for h in t.STACK_HEADS]
    table = pd.concat([rows.set_axis(rows.index + 1000 * i, axis=0) for i in range(len(heads))])
    for name, src, keyed, pkg in (("rel", released_work, "position", model + "_nomx_cy"),
                                  ("hi", higher_work, "label", model + "H_nomx_cy")):
        dst = out / name
        if dst.exists():
            shutil.rmtree(dst)
        shutil.copytree(src, dst, ignore=shutil.ignore_patterns("*.cg*", "ir_*", "stage", "build", "*.strict"))
        table.rename_axis("point_id").to_csv(dst / TABLE)
    job = {"model": model, "refs": refs, "heads": heads, "rows": len(rows),
           "builds": {"rel": ["position", model + "_nomx_cy"], "hi": ["label", model + "H_nomx_cy"]}}
    (out / "job.json").write_text(json.dumps(job, indent=1))
    print(json.dumps(job))


def child(work, package, keyed, kib, head, job):
    sys.path.insert(0, work)
    sys.setrecursionlimit(100000)
    job = json.loads(Path(job).read_text())
    model = importlib.import_module(package).mx_model
    for ref, value in job["refs"].items():
        setattr(model.Projection, ref, value)
    name, code = job["heads"][int(head)]
    labels = [int(x) for x in model.Data.model_point_table().index]
    out = {}

    def run():
        for pos, lab in enumerate(labels):
            if lab // 1000 != int(head):
                continue
            key = lab if keyed == "label" else pos
            p = model.Projection[key]
            n = p.proj_len()
            args = (n - 1,) if code is None else (n - 1, getattr(model.Projection, code))
            out[lab] = [n, p.t_entry(), getattr(p, name)(*args)]
            del model.Projection[key]

    if int(kib):
        threading.stack_size(int(kib) * 1024)
        th = threading.Thread(target=run)
        th.start()
        th.join()
    else:
        run()
    print(json.dumps(out))


def bracket(out, sizes):
    sys.path.insert(0, str(HERE))
    import sech
    out = Path(out)
    job = json.loads((out / "job.json").read_text())
    trees = {"rel": os.environ["REFERENCE"], "hi": os.environ["PROPOSED"]}
    res = {}
    for h, (name, code) in enumerate(job["heads"]):
        head = name + (f"({code})" if code else "")
        for b, (keyed, pkg) in job["builds"].items():
            env = sech.tree_env(trees[b], "higher" if b == "hi" else "released")
            runs = {}
            for kib in (0,) + tuple(sizes):
                p = subprocess.run([sech.py(), __file__, "child", str(out / b), pkg, keyed, str(kib), str(h),
                                    str(out / "job.json")], env=env, capture_output=True, text=True, timeout=900)
                try:
                    vals = json.loads(p.stdout.strip().splitlines()[-1])
                except (IndexError, ValueError):
                    vals = {}
                runs[kib] = {"exit": p.returncode, "values": vals,
                             "guard": "Stack overflow" in p.stderr}
            main = runs[0]["values"]
            ok = [k for k in sizes if runs[k]["values"] == main and len(main) == job["rows"]]
            res[(head, b)] = {"main_ok": len(main) == job["rows"], "smallest": min(ok) if ok else None,
                              "failed": [k for k in sizes if k not in ok],
                              "guarded": [k for k in sizes if runs[k]["guard"]], "main": main}
            r = res[(head, b)]
            print(f"{job['model']} {head:32s} {b:3s} main {'ok' if r['main_ok'] else 'FAILED'}; smallest thread "
                  f"{r['smallest']} KiB; failed at {r['failed']}; Python's stack guard at {r['guarded']}", flush=True)
        same = res[(head, "rel")]["main"] == res[(head, "hi")]["main"]
        print(f"{job['model']} {head:32s} released and higher-level values {'identical' if same else 'DIFFER'}",
              flush=True)
    (out / "bracket.json").write_text(json.dumps({f"{h}|{b}": {k: v for k, v in r.items() if k != "main"}
                                                  for (h, b), r in res.items()}, indent=1))


if __name__ == "__main__":
    cmd, args = sys.argv[1], sys.argv[2:]
    if cmd == "prepare":
        prepare(*args)
    elif cmd == "child":
        child(*args)
    elif cmd == "bracket":
        bracket(args[0], [int(a) for a in args[1:]] or SIZES)
