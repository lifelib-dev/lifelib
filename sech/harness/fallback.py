"""After a warm pass, one pass of the loop (P[key].policy_cashflows(), del P[key]) over the committed points with
every pandas indexing call counted (DataFrame/Series .loc, .at, .iloc, [], Index.asof/get_loc/in): a read the
compiled model left on pandas calls one of them. The pass's values are checked against live (WORK/live.json).

    fallback.py WORK NAME OUT.json
"""
import collections
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pipe  # noqa: E402


def main(work, name, out):
    import pandas as pd
    from pandas.core import indexing
    model = pipe.load(work, name)
    keys, one = pipe.loop_fn(model, 1)
    one()
    counts = collections.Counter()

    def wrap(owner, attr, label):
        orig = getattr(owner, attr)

        def f(*a, **k):
            counts[label] += 1
            return orig(*a, **k)
        setattr(owner, attr, f)
    wrap(indexing._LocIndexer, "__getitem__", ".loc[]")
    wrap(indexing._AtIndexer, "__getitem__", ".at[]")
    wrap(indexing._iLocIndexer, "__getitem__", ".iloc[]")
    wrap(pd.DataFrame, "__getitem__", "DataFrame[]")
    wrap(pd.Series, "__getitem__", "Series[]")
    wrap(pd.Index, "asof", "Index.asof")
    wrap(pd.Index, "get_loc", "Index.get_loc")
    wrap(pd.Index, "__contains__", "Index in")
    wrap(pd.MultiIndex, "get_loc", "MultiIndex.get_loc")
    wrap(pd.MultiIndex, "__contains__", "MultiIndex in")
    got = one()
    live = json.loads((Path(work) / "live.json").read_text())["values"]
    bad = sum(not math.isclose(g, e, rel_tol=1e-10, abs_tol=1e-7) for g, e in zip(got, live)) + abs(len(got) - len(live))
    res = {"projections": len(got), "pandas_calls": dict(counts), "total": sum(counts.values()), "mismatches": bad}
    Path(out).write_text(json.dumps(res, indent=1))
    print(json.dumps(res))


if __name__ == "__main__":
    main(*sys.argv[1:4])
