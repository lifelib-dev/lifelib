"""The domain-grid figures of every model, from domaingrid.py's JSON, for final_figures.py.

    grid_figures.py

Reads $SECH_WORK/grid/MODEL.json and writes $SECH_WORK/final/grid_pairs.json: per model the calls, variants,
differences, listed array accidents, every both-raise pair of exception types with its count, the pairs whose types
differ with their cells, and the skipped cells.
"""
import json
import os
from collections import Counter
from pathlib import Path

from final_figures import ORDER

WORK = Path(os.environ["SECH_WORK"])


def figures(d):
    s = d["summary"]
    pairs, cells = Counter(), {}
    for cell, c in sorted(d["per_cell"].items()):
        for pair, n in (c.get("raise_pairs") or {}).items():
            pairs[pair] += n
            a, b = pair.split("/")
            if a != b:
                cells.setdefault(pair, []).append(cell)
    return {"calls": s["calls"], "variants": s["variants"], "DIFF": s["DIFF"], "accidents": s["array_accidents"],
            "differing_pairs": {p: [pairs[p], cs] for p, cs in cells.items()}, "all_pairs": dict(pairs),
            "skipped": [f"{x['cell']} ({x['text']})" for x in d["skipped"]]}


def main():
    out = {M: figures(json.loads((WORK / "grid" / f"{M}.json").read_text())) for M in ORDER}
    (WORK / "final").mkdir(parents=True, exist_ok=True)
    (WORK / "final" / "grid_pairs.json").write_text(json.dumps(out, indent=1) + "\n")
    for M, g in out.items():
        print(f"{M:18} calls {g['calls']:,} DIFF {g['DIFF']} differing pairs {g['differing_pairs'] or 'none'}")


if __name__ == "__main__":
    main()
