#!/usr/bin/env python3
"""Run off-the-shelf language identifiers over every corpus sentence and store the results.

    score    For one or more detectors, score every sentence of the per-language Parquets
             (the Hugging Face dataset's data/ folder). Writes one Parquet per detector and
             language under <out>/<detector>/<lang>.parquet (resumable: finished files are kept).
    export   One CSV row per sentence with every detector's label and probabilities, plus
             agree/voters (detectors naming our label / detectors able to name it).
    build    Gather everything into one SQLite database, <out>/lid-scores.sqlite:
               sentences(id, lang, source, chars, text)
               predictions(id, detector, top_label, top_class, top_prob, label_prob,
                           second_label, second_prob, supported)
             top_label is the tool's own label (e.g. nob_Latn, no, sh); top_class is our class
             for it ("other" outside the 34, "" for unknown); label_prob is the probability
             the tool gives to the sentence's own language; supported is 0 when the tool cannot
             output that language at all (e.g. Lingua and Maltese).

    .venv/bin/python corpus/score_corpus_with_baselines.py score --detectors glotlid-v4 cld2
    .venv/bin/python corpus/score_corpus_with_baselines.py build
"""
from __future__ import annotations

import argparse
import sqlite3
import sys
import time
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from langid32.common.baselines import BASELINES, BaselineIdentifier, class_for  # noqa: E402
from langid32.common.settings import load_config  # noqa: E402

SCHEMA = pa.schema([
    ("id", pa.string()), ("top_label", pa.string()), ("top_class", pa.string()),
    ("top_prob", pa.float32()), ("label_prob", pa.float32()),
    ("second_label", pa.string()), ("second_prob", pa.float32()),
])
# Languages each tool can name, among ours (checked against the tools' label lists).
UNSUPPORTED = {"lingua": {"mt"}}


def score(args):
    languages = load_config(args.config)["project"]["languages"]
    for detector in args.detectors:
        model = BaselineIdentifier(detector, languages + ["other"], "tuned")
        scheme = BASELINES[detector]["labels"]
        folder = args.out / detector
        folder.mkdir(parents=True, exist_ok=True)
        started = time.perf_counter()
        for language in args.languages or languages:
            target = folder / f"{language}.parquet"
            if target.is_file():
                continue
            table = pq.read_table(args.data / f"{language}.parquet", columns=["id", "sentence"])
            ids, texts = table.column("id").to_pylist(), table.column("sentence").to_pylist()
            rows = []
            for start in range(0, len(texts), 2000):
                chunk = texts[start:start + 2000]
                for row_id, pairs in zip(ids[start:start + 2000], model._distributions(chunk)):
                    mapped = [(label, value, class_for(label, scheme, languages + ["other"])) for label, value in pairs]
                    top = mapped[0] if mapped else ("", 0.0, None)
                    second = mapped[1] if len(mapped) > 1 else ("", 0.0, None)
                    rows.append({"id": str(row_id), "top_label": top[0].removeprefix("__label__"),
                                 "top_class": top[2] or "", "top_prob": top[1],
                                 "label_prob": sum(v for _, v, c in mapped if c == language),
                                 "second_label": second[0].removeprefix("__label__"), "second_prob": second[1]})
            pq.write_table(pa.Table.from_pylist(rows, schema=SCHEMA), target.with_suffix(".tmp"))
            target.with_suffix(".tmp").rename(target)
            print(f"{detector} {language}: {len(rows)} sentences, {time.perf_counter() - started:.0f} s", flush=True)


def build(args):
    languages = load_config(args.config)["project"]["languages"]
    path = args.out / "lid-scores.sqlite"
    path.unlink(missing_ok=True)
    db = sqlite3.connect(path)
    db.executescript("""
        CREATE TABLE sentences (id TEXT PRIMARY KEY, lang TEXT, source TEXT, chars INTEGER, text TEXT);
        CREATE TABLE predictions (id TEXT, detector TEXT, top_label TEXT, top_class TEXT, top_prob REAL,
                                  label_prob REAL, second_label TEXT, second_prob REAL, supported INTEGER);
        CREATE TABLE detectors (name TEXT PRIMARY KEY, about TEXT);
    """)
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from score_specialised import SPECIALISED
    about = {k: v["about"] for k, v in BASELINES.items()} | {k: v["about"] for k, v in SPECIALISED.items()}
    db.executemany("INSERT INTO detectors VALUES (?, ?)", list(about.items()))
    for language in languages:
        table = pq.read_table(args.data / f"{language}.parquet", columns=["id", "sentence", "source"])
        db.executemany("INSERT INTO sentences VALUES (?, ?, ?, ?, ?)",
                       ((str(i), language, str(s or "").split(":")[0], len(t), t) for i, t, s in zip(
                           table.column("id").to_pylist(), table.column("sentence").to_pylist(),
                           table.column("source").to_pylist())))
        for detector in about:   # specialised detectors only have files for their own languages
            part = args.out / detector / f"{language}.parquet"
            if not part.is_file():
                continue
            supported = int(language not in UNSUPPORTED.get(detector, set()))
            rows = pq.read_table(part).to_pylist()
            db.executemany("INSERT INTO predictions VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
                           ((r["id"], detector, r["top_label"], r["top_class"], r["top_prob"], r["label_prob"],
                             r["second_label"], r["second_prob"], supported) for r in rows))
        db.commit()
        print(f"{language}: loaded", flush=True)
    db.executescript("CREATE INDEX predictions_id ON predictions(id); CREATE INDEX sentences_lang ON sentences(lang);")
    db.close()
    print(path)


def export(args):
    """One CSV row per sentence: our label, then each detector's answer and probabilities."""
    import csv
    db = sqlite3.connect(args.out / "lid-scores.sqlite")
    detectors = [r[0] for r in db.execute("SELECT DISTINCT detector FROM predictions ORDER BY detector")]
    target = args.csv or args.out / "lid-scores.csv"
    header = ["id", "lang", "source", "chars", "text"]
    for d in detectors:
        header += [f"{d}_label", f"{d}_class", f"{d}_prob", f"{d}_label_prob", f"{d}_second", f"{d}_second_prob"]
    header += ["agree", "voters"]
    rows = db.execute(
        "SELECT s.id, s.lang, s.source, s.chars, s.text, p.detector, p.top_label, p.top_class, p.top_prob, "
        "p.label_prob, p.second_label, p.second_prob, p.supported FROM sentences s "
        "LEFT JOIN predictions p ON p.id = s.id ORDER BY s.lang, s.id")
    with open(target, "w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(header)
        current, record, agree, voters = None, None, 0, 0

        def flush():
            if record is not None:
                writer.writerow(record + [agree, voters])
        for i, lang, source, chars, text, det, label, cls, prob, lprob, second, sprob, supported in rows:
            if i != current:
                flush()
                current, agree, voters = i, 0, 0
                record = [i, lang, source, chars, text] + [""] * (6 * len(detectors))
            if det is None:
                continue
            k = 5 + 6 * detectors.index(det)
            record[k:k + 6] = [label, cls, f"{prob:.4f}", f"{lprob:.4f}", second, f"{sprob:.4f}"]
            if supported and cls:          # "unknown" answers and unsupported languages abstain
                voters += 1
                agree += cls == lang
        flush()
    print(target)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("command", choices=("score", "build", "export"))
    parser.add_argument("--data", type=Path, default=Path("hf-dataset/data"),
                        help="Folder with the 34 per-language Parquets (the dataset's data/ folder)")
    parser.add_argument("--out", type=Path, default=Path("eval-data/lid-scores"))
    parser.add_argument("--detectors", nargs="+", default=list(BASELINES))
    parser.add_argument("--languages", nargs="*")
    parser.add_argument("--config")
    parser.add_argument("--csv", type=Path, help="export: output file (default <out>/lid-scores.csv)")
    args = parser.parse_args()
    {"score": score, "build": build, "export": export}[args.command](args)


if __name__ == "__main__":
    main()
