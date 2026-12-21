"""The per-policy route on N threads over a book, each thread creating, projecting and releasing its own policies.

    threads.py WORK NAME KEYS(label|pos) BOOK LIVE_JSON N OUT.json

Outside the documented threading contract of modelx's export, which does not allow `del space[key]` while other
threads call the same Space: here every thread deletes only keys no other thread touches. Main thread: load the
build, point it at BOOK, project the committed points once single-threaded (every Data cell cached, every table
prepared), check the GIL is off. The book's keys, in table order, are split into N contiguous blocks; thread i
runs block i: for each key, P[key], policy_cashflows(), del P[key]. Wall time from the start of the threads to the
last join; process CPU time over the same span; peak resident size. Every value is checked against live
(expected[i] = live[i % committed]); the values are written to OUT so runs at different N can be compared exactly.
"""
import gc
import json
import math
import sys
import threading
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pipe  # noqa: E402


def main(work, name, keyspec, book, live_json, n, out):
    n = int(n)
    model = pipe.load(work, name)
    model.path = Path(book) / name
    table = model.Data.model_point_table()
    keys = [int(k) for k in table.index] if keyspec == "label" else list(range(len(table)))
    del table
    live = json.loads(Path(live_json).read_text())["values"]
    n0 = len(live)
    P = model.Projection
    for k in keys[:n0]:
        P[k].policy_cashflows()
        del P[k]
    gil = sys._is_gil_enabled()
    assert not gil, "the GIL is on"
    got = [None] * len(keys)
    errors = []
    size = -(-len(keys) // n)

    def worker(i):
        try:
            for j in range(i * size, min((i + 1) * size, len(keys))):
                k = keys[j]
                got[j] = P[k].policy_cashflows()
                del P[k]
        except BaseException as e:          # noqa: BLE001
            errors.append(f"thread {i}: {e!r}")

    threading.stack_size(64 * 1024 * 1024)
    threads = [threading.Thread(target=worker, args=(i,)) for i in range(n)]
    gc.collect()
    gc.disable()
    w0, c0 = time.perf_counter(), time.process_time()
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    wall, cpu = time.perf_counter() - w0, time.process_time() - c0
    gc.enable()
    bad = sum(g is None or not math.isclose(g, live[i % n0], rel_tol=1e-10, abs_tol=1e-7) for i, g in enumerate(got))
    hwm = next(int(ln.split()[1]) for ln in open("/proc/self/status") if ln.startswith("VmHWM:"))
    res = {"threads": n, "policies": len(keys), "gil": gil, "wall_s": wall, "process_cpu_s": cpu,
           "mismatches_vs_live": bad, "errors": errors, "peak_kib": hwm, "values": got}
    Path(out).write_text(json.dumps(res))
    print(json.dumps({k: v for k, v in res.items() if k != "values"}))
    return 1 if errors or bad else 0


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:8]))
