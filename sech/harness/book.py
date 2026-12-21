"""A larger book for the four-worker runs: the committed model points repeated in order.

    book.py SRC OUT N

SRC is a build's work directory (it holds the model's input files). Every file in it is copied to OUT unchanged,
except ``model_point_table_sec.csv``: its rows are repeated in order to N rows, ``point_id`` renumbered 1 to N, and
the ``policy_id`` of every row past the committed ones becomes ``COPY-`` and its new ``point_id``. Row i of the book
copies committed row ``i % committed``, so each copy's values are the committed point's.
"""
import shutil
import sys
from pathlib import Path

import pandas as pd

TABLE = "model_point_table_sec.csv"


def main(src, out, n):
    src, out, n = Path(src), Path(out), int(n)
    out.mkdir(parents=True, exist_ok=True)
    for f in src.iterdir():
        if f.is_file() and f.suffix == ".csv" and f.name != TABLE:
            shutil.copy2(f, out / f.name)
    table = pd.read_csv(src / TABLE, dtype=str, keep_default_na=False)
    k = len(table)
    rows = table.iloc[[i % k for i in range(n)]].reset_index(drop=True)
    rows["point_id"] = [str(i + 1) for i in range(n)]
    if "policy_id" in rows:
        rows.loc[k:, "policy_id"] = [f"COPY-{i + 1}" for i in range(k, n)]
    rows.to_csv(out / TABLE, index=False)
    print(f"{TABLE}: {k} committed rows repeated to {n}")


if __name__ == "__main__":
    main(*sys.argv[1:4])
