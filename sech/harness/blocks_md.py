"""The tables of sech/BLOCKS.md from blocks.py: model x bucket for Data and Projection, totals per bucket, the
reconciliation, the side figures (identical by choice, refusal lines, sample run), and the override list.

    blocks_md.py OUT.md MODEL [MODEL ...]
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import blocks  # noqa: E402

B = blocks.BUCKETS


def short(m):
    return m[:-4]


def table(results, space, unit):
    """unit 0: lines, 1: cells."""
    used = [b for b in B if any(r["spaces"][space]["buckets"][b][2] for r in results)]
    head = "| model | " + " | ".join(used) + " | total | released → higher |"
    rows = [head, "|---|" + "---:|" * (len(used) + 2)]
    tot = {b: 0 for b in used}
    gr = gh = 0
    for r in results:
        d = r["spaces"][space]
        pair = d["lines"] if unit == 0 else d["cells"]
        gr += pair[0]
        gh += pair[1]
        cells = []
        for b in used:
            v = d["buckets"][b]
            tot[b] += v[unit]
            cells.append(f"{v[unit]:+,}" if v[2] else "")
        s = sum(d["buckets"][b][unit] for b in B)
        assert s == pair[1] - pair[0], (r["model"], space, unit)
        rows.append(f"| {short(r['model'])} | " + " | ".join(cells) + f" | {s:+,} | {pair[0]:,} → {pair[1]:,} |")
    s = sum(tot.values())
    assert s == gh - gr
    rows.append("| **all** | " + " | ".join(f"**{tot[b]:+,}**" for b in used) + f" | **{s:+,}** | **{gr:,} → {gh:,}** |")
    return "\n".join(rows), tot, (gr, gh)


def per_bucket(results):
    rows = ["| bucket | Data lines | Data cells | Projection lines | Projection cells | items | models |",
            "|---|---:|---:|---:|---:|---:|---|"]
    for b in B:
        dl = sum(r["spaces"]["Data"]["buckets"][b][0] for r in results)
        dc = sum(r["spaces"]["Data"]["buckets"][b][1] for r in results)
        pl = sum(r["spaces"]["Projection"]["buckets"][b][0] for r in results)
        pc = sum(r["spaces"]["Projection"]["buckets"][b][1] for r in results)
        n = sum(r["spaces"][s]["buckets"][b][2] for r in results for s in ("Data", "Projection"))
        ms = [short(r["model"]) for r in results
              if any(r["spaces"][s]["buckets"][b][2] for s in ("Data", "Projection"))]
        if not n:
            rows.append(f"| {b} {blocks.NAMES[b]} | | | | | 0 | none |")
            continue
        who = f"{len(ms)}" + (f": {', '.join(ms)}" if len(ms) <= 6 else "")
        rows.append(f"| {b} {blocks.NAMES[b]} | {dl:+,} | {dc:+,} | {pl:+,} | {pc:+,} | {n} | {who} |")
    return "\n".join(rows)


def side(results):
    rows = ["| model | identical cells (Data; Projection) | of them by choice (differ from SE) | refusal lines "
            "released → higher (Data; Projection) | sample run lines released → higher |",
            "|---|---|---|---|---|"]
    t = [0] * 10
    for r in results:
        d, p = r["spaces"]["Data"], r["spaces"]["Projection"]
        s = r["sample"]
        rows.append(f"| {short(r['model'])} | {d['identical']}; {p['identical']} | {d['A']}; {p['A']} | "
                    f"{d['refusal_lines'][0]} → {d['refusal_lines'][1]}; {p['refusal_lines'][0]} → "
                    f"{p['refusal_lines'][1]} | {s[0]} → {s[1]} |")
        for i, v in enumerate([d["identical"], p["identical"], d["A"], p["A"], d["refusal_lines"][0],
                               d["refusal_lines"][1], p["refusal_lines"][0], p["refusal_lines"][1],
                               s[0] or 0, s[1] or 0]):
            t[i] += v
    rows.append(f"| **all** | {t[0]:,}; {t[1]:,} | {t[2]:,}; {t[3]:,} | {t[4]:,} → {t[5]:,}; {t[6]:,} → {t[7]:,} "
                f"| {t[8]:,} → {t[9]:,} |")
    return "\n".join(rows)


def overrides(results):
    rows = ["| model | item | bucket | rule's class | note |", "|---|---|---|---|---|"]
    n = 0
    for r in results:
        for it in r["items"]:
            if it["by"] != "override":
                continue
            n += 1
            rc = it.get("rule_bucket")
            rows.append(f"| {short(r['model'])} | {it['space']}.`{it['name']}` | {it['bucket']} | "
                        f"{rc or 'unclassed'} | {it['note']} |")
    return "\n".join(rows), n


def items_in(results, bucket):
    out = []
    for r in results:
        for it in r["items"]:
            if it["bucket"] == bucket:
                out.append(f"- {short(r['model'])} {it['space']}.`{it['name']}` ({it['status']}, "
                           f"{it['delta']:+d}): {it['note']}")
    return "\n".join(out)


def main(argv):
    out, models = argv[0], argv[1:]
    ov = blocks.load_overrides()
    results = [blocks.run(m, ov) for m in models]
    bad = [(r["model"], it["name"]) for r in results for it in r["items"] if it["by"] == "unclassed"]
    stale = [(r["model"], s) for r in results for s in r["stale_overrides"]]
    if bad or stale:
        raise SystemExit(f"unclassed {bad}; stale overrides {stale}")
    parts = {}
    for space in ("Data", "Projection"):
        for unit, name in ((0, "lines"), (1, "cells")):
            t, tot, pair = table(results, space, unit)
            parts[f"{space}_{name}"] = t
            parts[f"{space}_{name}_total"] = (tot, pair)
    parts["per_bucket"] = per_bucket(results)
    parts["side"] = side(results)
    parts["overrides"], parts["n_overrides"] = overrides(results)
    parts["E"] = items_in(results, "E")
    parts["C"] = items_in(results, "C")
    Path(out).write_text(json.dumps(parts, indent=1, default=str))
    print(f"written {out}: {len(results)} models, {parts['n_overrides']} overrides")


if __name__ == "__main__":
    main(sys.argv[1:])
