"""Compare DV01 and CS01 reports with the first one given: a runner's --json file, or the JSON line of a compiled run
(``--run BUILD --workers N``).

    dv01_compare.py REFERENCE.json REPORT.json [REPORT.json ...]

Per report: whether every DV01 and CS01 entry and both totals equal the reference's bit for bit, else the largest
relative difference of an entry and the differences of the totals.
"""
import json
import sys


def flat(r):
    return [x for k in ("dv01", "cs01") for row in r[k] for x in row]


def load(path):
    r = json.load(open(path))
    return r[0] if isinstance(r, list) else r


def main(ref_path, *paths):
    ref = load(ref_path)
    for p in paths:
        r = load(p)
        a, b = flat(ref), flat(r)
        if len(a) != len(b):
            print(f"{p}: {len(b)} entries against {len(a)}")
            continue
        same = a == b and r["dv01_total"] == ref["dv01_total"] and r["cs01_total"] == ref["cs01_total"]
        rel = max((abs(x - y) / abs(x) if x else abs(y)) for x, y in zip(a, b))
        print(f"{p}: {'bit-identical' if same else 'differs'}; largest relative entry difference {rel:.3g}; "
              f"DV01 total {r['dv01_total'] - ref['dv01_total']:+.3g}, CS01 total {r['cs01_total'] - ref['cs01_total']:+.3g}")


if __name__ == "__main__":
    main(*sys.argv[1:])
