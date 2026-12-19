#!/usr/bin/env python3
"""Lay out a selected corpus as it is published: data/ for the main set, extra/ for the extra set."""
import argparse
import shutil
from pathlib import Path

import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.parquet as pq


def split(selected: Path, out: Path) -> None:
    for folder in ("data", "extra"):
        (out / folder).mkdir(parents=True, exist_ok=True)
    for path in selected.glob("*-manifest.json"):
        shutil.copyfile(path, out / "data" / path.name)
    for path in sorted(selected.glob("*.parquet")):
        table = pq.read_table(path)
        if "release_set" not in table.column_names:
            pq.write_table(table, out / "data" / path.name, compression="zstd")
            continue
        if not pc.all(pc.is_in(table["release_set"], value_set=pa.array(["main", "extra"]))).as_py():
            raise SystemExit(f"{path.name}: a row is neither in the main nor in the extra set")
        for name, folder in (("main", "data"), ("extra", "extra")):
            part = table.filter(pc.equal(table["release_set"], name))
            if part.num_rows:
                pq.write_table(part, out / folder / path.name, compression="zstd")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--selected", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    split(args.selected, args.out)
