#!/usr/bin/env python3
"""Sentences of the Croatian, Bosnian and Serbian parliaments (ParlaMint 5.0, CC BY 4.0).

Reads one ParlaMint-XX.tgz on stdin, without storing it, and writes:
  <country>.parquet          one row per sentence: file, speaker, role, text
  <country>-persons.json     speaker -> party and other affiliations, with their dates
Sentences are split and cleaned as in ci/classla_shared.py: Cyrillic is written in Latin letters and
only running text of 20 to 400 characters is kept. Nothing else is normalised (e/ije is a difference).
"""
import argparse, collections, json, sys, tarfile
import xml.etree.ElementTree as ET
from multiprocessing import Pool
from pathlib import Path
import pyarrow as pa, pyarrow.parquet as pq

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "ci"))
from classla_shared import sentences

T, X = "{http://www.tei-c.org/ns/1.0}", "{http://www.w3.org/XML/1998/namespace}"
SCHEMA = pa.schema([("file", pa.string()), ("speaker", pa.string()), ("role", pa.string()), ("text", pa.string())])


def read(job):
    name, data = job
    rows, speeches = [], 0
    for u in ET.fromstring(data).iter(T + "u"):
        speeches += 1
        who, role = (u.get("who") or "").lstrip("#"), (u.get("ana") or "").split()[0].lstrip("#") if u.get("ana") else ""
        for seg in u.iter(T + "seg"):
            rows += [(name, who, role, s) for s in sentences("".join(seg.itertext()))]
    return speeches, rows


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--country", required=True)
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--workers", type=int, default=2)
    a = p.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    persons, count = {}, collections.Counter()

    def jobs():
        with tarfile.open(fileobj=sys.stdin.buffer, mode="r|gz") as tar:
            for m in tar:
                base = m.name.rsplit("/", 1)[-1]
                if not m.isfile() or not base.endswith(".xml") or ".ana" in base:
                    continue
                data = tar.extractfile(m).read()
                if "listPerson" in base:
                    for person in ET.fromstring(data).iter(T + "person"):
                        persons[person.get(X + "id")] = [dict(x.attrib) for x in person.iter(T + "affiliation")]
                elif base.startswith(f"ParlaMint-{a.country}_"):
                    yield base[:-4], data

    with Pool(a.workers) as pool, pq.ParquetWriter(a.out / f"{a.country}.parquet", SCHEMA, compression="zstd") as w:
        buffer = []
        def flush():
            w.write_table(pa.table([pa.array(c, pa.string()) for c in zip(*buffer)], schema=SCHEMA)); buffer.clear()
        for speeches, rows in pool.imap(read, jobs()):
            count["files"] += 1; count["speeches"] += speeches; count["sentences"] += len(rows)
            buffer += rows
            if len(buffer) > 300_000: flush()
        if buffer: flush()
    (a.out / f"{a.country}-persons.json").write_text(json.dumps(persons, ensure_ascii=False))
    print(json.dumps({"country": a.country, **count, "persons": len(persons)}))


if __name__ == "__main__":
    main()
