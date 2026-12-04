"""Lowered table-read sites per form, per model, from each build's _mx_table_reads.json, and the table-helper
functions the generated class module calls (with their call-site counts).

    formcounts.py OUT.json BUILD_DIR ...      (BUILD_DIR = an X_SECH_nomx_cy or X_SEC_nomx_cy folder)
"""
import collections
import json
import re
import sys
from pathlib import Path


def main(out, *dirs):
    res = {}
    forms_all, helpers_all = collections.Counter(), collections.Counter()
    for d in dirs:
        d = Path(d)
        reads = json.loads((d / "_mx_table_reads.json").read_text())
        forms = {"Data": collections.Counter(), "Projection": collections.Counter()}
        for cell, sites in reads.items():
            if cell.startswith("_"):
                continue
            space = cell.split(".")[0]
            for s in sites:
                forms.setdefault(space, collections.Counter())[s.get("form", "?")] += 1
        src = (d / "_mx_classes.py").read_text()
        helper_names = set()
        for pyx in d.glob("_mx_helper_*.pyx"):
            helper_names |= set(re.findall(r"^(?:cpdef|cdef|def)\s+(?:inline\s+)?(?:[\w\[\]]+\s+)?(\w+)\s*\(",
                                           pyx.read_text(), re.M))
        calls = collections.Counter()
        for name in helper_names:
            n = len(re.findall(r"\b%s\s*\(" % re.escape(name), src))
            if n:
                calls[name] = n
        res[d.name] = {"forms": {k: dict(v) for k, v in forms.items()}, "helper_calls": dict(calls),
                       "helper_functions_defined": sorted(helper_names)}
        for k, v in forms["Projection"].items():
            forms_all["Projection " + k] += v
        for k, v in forms["Data"].items():
            forms_all["Data " + k] += v
        helpers_all.update(calls)
    defined = set().union(*(set(r["helper_functions_defined"]) for r in res.values())) if res else set()
    res["_total"] = {"forms": dict(forms_all), "helper_calls": dict(helpers_all),
                     "helpers_never_called": sorted(defined - set(helpers_all))}
    Path(out).write_text(json.dumps(res, indent=1))
    print(json.dumps(res["_total"], indent=1))


if __name__ == "__main__":
    main(*sys.argv[1:])
