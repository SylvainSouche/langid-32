"""FLORES+ devtest as a parquet of (text, language) rows, for evaluation/score_distributions.py.

In-scope languages keep their label; the out-of-scope ones in [evaluation.out_of_corpus] are
labelled `other`. Sentences that are also in the training corpus are left out, as in
eval_flores.py. The output holds sentence text: keep it local.
"""
from __future__ import annotations

import argparse
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq

from eval_flores import FLORES_CODES, load_sentences
from langid32.evaluation.out_of_corpus import corpus_hashes, text_hash
from langid32.common.settings import load_config


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--corpus-dir", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--config")
    args = parser.parse_args()
    config = load_config(args.config)
    settings = config["evaluation"]["out_of_corpus"]
    in_scope = list(config["project"]["languages"])
    known = corpus_hashes(args.corpus_dir)
    texts, labels, codes = [], [], []
    for language in in_scope + list(settings["out_of_scope_languages"]):
        for code in FLORES_CODES[language]:
            for text in load_sentences(settings["flores_dataset"], settings["flores_split"], code):
                if text_hash(text) not in known:
                    texts.append(text)
                    labels.append(language if language in in_scope else "other")
                    codes.append(code)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    pq.write_table(pa.table({"text": texts, "language": labels, "flores_code": codes}), args.output)
    print(f"{len(texts)} sentences -> {args.output}")


if __name__ == "__main__":
    main()
