"""Wall time per projection, tables-only against released on the same compiler, on the per-policy route.

    walltime.py OUT.json MODEL HIGHER_WORK RELEASED_WORK [ROUNDS]     (env: the compiler tree, as sech.py ir runs)

Each round runs ``pipe.py time`` once on each build, each in a fresh process, the order alternating between rounds
(released first in even rounds). One run projects the committed points ``reps`` times, reps chosen so that a run
makes about 1,000 projections, after one warm pass; ``pipe.py time`` repeats the run five times and the run's figure
here is the median of the five. Reported per build: the median and range of the rounds' figures, in microseconds per
projection, and the ratio of the medians. Every run's values are checked against live modelx's (pipe.py's diff).
None of the 19 models declares a Collect, so the per-policy route is the only one timed here.
"""
import json
import math
import os
import statistics
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def run(work, name, reps, out):
    py = os.environ.get("SECH_PY", sys.executable)
    subprocess.run([py, str(HERE / "pipe.py"), "time", str(work), name, str(reps), str(Path(work) / "live.json"), out],
                   check=True, capture_output=True, text=True)
    d = json.loads(Path(out).read_text())
    return statistics.median(d["runs_s"]) / d["projections"] * 1e6, d["mismatches"]


def main(out, model, hi_work, rel_work, rounds="5"):
    keys = len(json.loads((Path(hi_work) / "live.json").read_text())["keys"])
    reps = max(1, math.ceil(1000 / keys))
    res = {"model": model, "keys": keys, "reps": reps, "higher": [], "released": [], "mismatches": 0}
    tmp = Path(out).with_suffix(".run.json")
    for r in range(int(rounds)):
        order = [("released", rel_work, model), ("higher", hi_work, model + "H")]
        if r % 2:
            order.reverse()
        for kind, work, name in order:
            us, bad = run(work, name, reps, str(tmp))
            res[kind].append(us)
            res["mismatches"] += bad
    for kind in ("higher", "released"):
        v = res[kind]
        res[kind + "_median"], res[kind + "_min"], res[kind + "_max"] = statistics.median(v), min(v), max(v)
    res["ratio_of_medians"] = res["higher_median"] / res["released_median"]
    tmp.unlink(missing_ok=True)
    Path(out).write_text(json.dumps(res, indent=1))
    print(f"{model}: tables-only {res['higher_median']:.1f} us [{res['higher_min']:.1f}-{res['higher_max']:.1f}], "
          f"released {res['released_median']:.1f} us [{res['released_min']:.1f}-{res['released_max']:.1f}], "
          f"ratio {res['ratio_of_medians']:.3f}, mismatches {res['mismatches']}")
    return 0


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:]))
