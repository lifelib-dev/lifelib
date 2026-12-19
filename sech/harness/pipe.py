"""Build and measure a compiled SEC model (released text keyed by idx, or its higher-level text keyed by point_id).

    pipe.py build PRODUCT MODEL SAMPLE SPEC WORK [--book]
        stage PRODUCT -> WORK/stage (policy_cashflows added before net_cf; the sample calls it after
        its `p = projection[...]` line), export, translate (--sample/--spec), directive line, compile.
        Writes WORK/build.json {translate_s, build_s, o3_ok, source_hash...}.
    pipe.py live MODEL_DIR OUT                live modelx policy_cashflows() of every committed point (table order)
    pipe.py ir WORK MODEL REPS LIVE OUT       loop route under callgrind (P[key], policy_cashflows(), del P[key])
    pipe.py mem WORK MODEL REPS LIVE OUT      the same loop, plain (peak memory by the parent)
    pipe.py time WORK MODEL REPS LIVE OUT     the same loop, plain, perf_counter (best of 5 passes after a warm pass)

The key of Projection is the table's index when Projection takes point_id, else the row position (idx), so the
same ordered book is driven for both texts.
"""
import gc
import json
import math
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

RTOL, ATOL = 1e-10, 1e-7
CELL = "def policy_cashflows():\n    total = 0.0\n    for t in range(proj_len()):\n        total += net_cf(t)\n    return total\n\n\n"
SEC_EXPORT = ("import sys, modelx; m = modelx.read_model(sys.argv[1])\n"
              "m.export(sys.argv[2]); m.close()")


def write(path, value):
    Path(path).write_text(json.dumps(value, indent=1) + "\n", encoding="utf-8")


def sh(cmd, cwd, log):
    t0 = time.perf_counter()
    with open(log, "wb") as out:
        code = subprocess.call(list(map(str, cmd)), cwd=cwd, stdout=out, stderr=subprocess.STDOUT)
    return code, round(time.perf_counter() - t0, 2)


def build(product, model, sample, spec, work):
    product, work = Path(product), Path(work)
    shutil.rmtree(work, ignore_errors=True)
    work.mkdir(parents=True)
    stage = work / "stage"
    shutil.copytree(product, stage, ignore=shutil.ignore_patterns("__pycache__", "*_nomx*", "build", "dv01"))
    proj = stage / model / "Projection" / "__init__.py"
    t = proj.read_text()
    t, k = re.subn(r"^def net_cf\(t\):", lambda m: CELL + m.group(0), t, count=1, flags=re.M)
    assert k == 1
    proj.write_text(t)
    s = Path(sample).read_text()
    s, k = re.subn(r"^(\s*)p = projection\[.+\]\n", lambda m: m.group(0) + m.group(1) + "p.policy_cashflows()\n", s,
                   count=1, flags=re.M)
    assert k == 1, "the sample has no `p = projection[key]` line"
    (stage / "sample_run.py").write_text(s)
    shutil.copyfile(spec, stage / "spec_run.py")
    for csv in stage.glob("*.csv"):
        shutil.copyfile(csv, work / csv.name)
    exp, pkg = work / f"{model}_nomx", work / f"{model}_nomx_cy"
    py = sys.executable
    code, esec = sh([py, "-P", "-c", SEC_EXPORT, stage / model, exp], work, work / "export.log")
    assert code == 0, (work / "export.log").read_text()[-3000:]
    code, tsec = sh([py, "-P", "-m", "modelx_cython", exp, "--sample", stage / "sample_run.py", "--spec",
                     stage / "spec_run.py", "--setup", work / "setup.py", "--translate-only"], work, work / "translate.log")
    assert code == 0, (work / "translate.log").read_text()[-3000:]
    for m in pkg.rglob("_mx_classes.py"):
        text = m.read_text(encoding="utf-8")
        if not text.startswith("# cython: infer_types"):
            m.write_text("# cython: infer_types=True, cpow=True\n" + text, encoding="utf-8")
    code, bsec = sh([py, "-P", "-m", "modelx_cython", exp, "--setup", work / "setup.py", "--compile-only"], work,
                    work / "compile.log")
    ok = code == 0 and bool(list(pkg.glob("_mx_classes*.so")))
    o3 = all(re.findall(r"-O\w*", ln)[-1:] == ["-O3"] for ln in (work / "compile.log").read_text(errors="replace").splitlines()
             if re.search(r"\bgcc\b.*\s-c\s", ln))
    write(work / "build.json", {"export_s": esec, "translate_s": tsec, "build_s": bsec, "ok": ok, "o3_ok": o3})
    assert ok, (work / "compile.log").read_text()[-3000:]


def keys_of(model):
    table = model.Data.model_point_table()
    try:
        by_label = tuple(model.Projection.parameters) == ("point_id",)
    except AttributeError:          # compiled: the higher-level text (X_SECH) is keyed by point_id, the released by idx
        by_label = os.environ.get("RPIPE_KEYS") == "label" or type(model).__module__.split(".")[0].endswith("_SECH_nomx_cy")
    return [int(k) for k in table.index] if by_label else list(range(len(table)))


def live(model_dir, out):
    import modelx
    m = modelx.read_model(model_dir)
    keys = keys_of(m)
    t0 = time.perf_counter()
    vals = [float(m.Projection[k].policy_cashflows()) for k in keys]
    sec = time.perf_counter() - t0
    m.close()
    write(out, {"policies": len(keys), "keys": [int(k) for k in keys], "values": vals, "live_s": sec})


def diff(expected, actual):
    worst_abs = worst_rel = 0.0
    bad = 0
    for a, b in zip(expected, actual):
        d = abs(a - b)
        worst_abs, worst_rel = max(worst_abs, d), max(worst_rel, d / abs(a) if a else (0.0 if d == 0 else math.inf))
        bad += not math.isclose(a, b, rel_tol=RTOL, abs_tol=ATOL)
    return {"max_abs_diff": worst_abs, "max_rel_diff": worst_rel, "mismatches": bad}


def load(work, name):
    import importlib
    import importlib.machinery
    sys.setrecursionlimit(100000)
    sys.path.insert(0, str(work))
    model = importlib.import_module(name + "_nomx_cy").mx_model
    assert sys.modules[type(model.Projection).__module__].__file__.endswith(tuple(importlib.machinery.EXTENSION_SUFFIXES))
    return model


def loop_fn(model, reps):
    keys = keys_of(model)
    P = model.Projection

    def one():
        gc.disable()
        try:
            per = []
            for _ in range(reps):
                for k in keys:
                    p = P[k]
                    per.append(p.policy_cashflows())
                    del p
                    del P[k]
        finally:
            gc.enable()
        return per
    return keys, one


def ir(work, name, reps, live_json, out):
    sys.path.insert(0, os.environ["SECH_PROBE"])
    import regionprobe
    model = load(work, name)
    keys, one = loop_fn(model, int(reps))
    gc.freeze()
    per = one()
    n = len(keys)
    expected = json.loads(Path(live_json).read_text())["values"]
    res = {"policies": n, "reps": int(reps), "counted_projections": n * int(reps), **diff(expected, per[:n])}
    res["ok"] = res["mismatches"] == 0 and len(expected) == n
    gc.collect()
    if os.environ.get("SECH_PLAIN") != "1":
        subprocess.run(["callgrind_control", "-i", "on", str(os.getpid())], check=True, capture_output=True)
    per2 = regionprobe.call(one)
    res["warm_equal_cold"] = per2[:n] == per[:n]
    res["gil"] = sys._is_gil_enabled()
    write(out, res)


def mem(work, name, reps, live_json, out):
    import resource
    model = load(work, name)
    rss0 = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    keys, one = loop_fn(model, int(reps))
    per = one()
    n = len(keys)
    expected = json.loads(Path(live_json).read_text())["values"]
    res = {"policies": n, "reps": int(reps), "projections": len(per), "rss_after_import_kb": rss0, **diff(expected, per[:n])}
    res["ok"] = res["mismatches"] == 0
    res["ru_maxrss_kb"] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    write(out, res)


def timed(work, name, reps, live_json, out):
    model = load(work, name)
    keys, one = loop_fn(model, int(reps))
    gc.freeze()
    per = one()
    runs = []
    for _ in range(5):
        gc.collect()
        t0 = time.perf_counter()
        per2 = one()
        runs.append(time.perf_counter() - t0)
    n = len(keys)
    expected = json.loads(Path(live_json).read_text())["values"]
    write(out, {"projections": len(per2), "runs_s": runs, "best_us_per_projection": min(runs) / len(per2) * 1e6,
                **diff(expected, per2[:n])})


if __name__ == "__main__" and sys.argv[1] != "pyspeed":
    cmd, args = sys.argv[1], sys.argv[2:]
    {"build": build, "live": live, "ir": ir, "mem": mem, "time": timed}[cmd](*args)


def pyspeed(kind, path, name, out):
    """Seconds per projection of the uncompiled texts on the committed points, one pass after a warm pass:
    kind export = the exported package WORK/NAME_nomx (pure Python, modelx-free); kind live = modelx on MODEL_DIR."""
    sys.setrecursionlimit(100000)
    import threading
    threading.stack_size(0x10000000 - 1)
    res = {}

    def run():
        if kind == "export":
            sys.path.insert(0, str(path))
            import importlib
            model = importlib.import_module(name + "_nomx").mx_model
        else:
            import modelx
            model = modelx.read_model(path)
        keys = keys_of(model)
        P = model.Projection
        runs = []
        for rep in range(3):
            t0 = time.perf_counter()
            vals = []
            for k in keys:
                vals.append(P[k].policy_cashflows())
                del P[k]
            runs.append(time.perf_counter() - t0)
        res.update(kind=kind, projections=len(keys), runs_s=runs, best_ms_per_projection=min(runs[1:]) / len(keys) * 1e3)
    t = threading.Thread(target=run)
    t.start()
    t.join()
    write(out, res)


if __name__ == "__main__" and sys.argv[1] == "pyspeed":
    pyspeed(*sys.argv[2:6])
