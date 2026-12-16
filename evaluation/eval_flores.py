#!/usr/bin/env python3
"""Out-of-corpus test on FLORES+ devtest: the same 1,012 sentences in every language.

FLORES+ (openlanguagedata/flores_plus, CC BY-SA 4.0) is gated on Hugging Face: accept its
terms once on the dataset page with the account whose token is used here.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from huggingface_hub import hf_hub_download
from huggingface_hub.errors import GatedRepoError

from langid32.evaluation.identifiers import load_identifier
from langid32.evaluation.out_of_corpus import corpus_hashes, markdown_table, summarize, text_hash
from langid32.common.settings import load_config

# Project label -> FLORES+ file code(s). Chinese is tested in both scripts.
FLORES_CODES = {
    "bg": ["bul_Cyrl"], "hr": ["hrv_Latn"], "cs": ["ces_Latn"], "da": ["dan_Latn"], "nl": ["nld_Latn"],
    "en": ["eng_Latn"], "et": ["ekk_Latn"], "fi": ["fin_Latn"], "fr": ["fra_Latn"], "de": ["deu_Latn"],
    "el": ["ell_Grek"], "hu": ["hun_Latn"], "ga": ["gle_Latn"], "it": ["ita_Latn"], "lv": ["lvs_Latn"],
    "lt": ["lit_Latn"], "mt": ["mlt_Latn"], "pl": ["pol_Latn"], "pt": ["por_Latn"], "ro": ["ron_Latn"],
    "sk": ["slk_Latn"], "sl": ["slv_Latn"], "es": ["spa_Latn"], "sv": ["swe_Latn"], "nb": ["nob_Latn"],
    "nn": ["nno_Latn"], "ru": ["rus_Cyrl"], "ja": ["jpn_Jpan"], "zh": ["cmn_Hans", "cmn_Hant"],
    "ko": ["kor_Hang"], "ar": ["arb_Arab"], "tr": ["tur_Latn"], "ca": ["cat_Latn"], "is": ["isl_Latn"],
    "gl": ["glg_Latn"], "oc": ["oci_Latn"], "lb": ["ltz_Latn"], "af": ["afr_Latn"], "fo": ["fao_Latn"],
    "bs": ["bos_Latn"], "sr": ["srp_Cyrl"], "mk": ["mkd_Cyrl"], "uk": ["ukr_Cyrl"], "be": ["bel_Cyrl"],
    "gd": ["gla_Latn"], "cy": ["cym_Latn"], "yue": ["yue_Hant"], "fa": ["pes_Arab"], "ur": ["urd_Arab"],
    "eu": ["eus_Latn"], "sq": ["als_Latn"], "id": ["ind_Latn"], "vi": ["vie_Latn"], "hi": ["hin_Deva"],
    "th": ["tha_Thai"],
}


def load_sentences(dataset: str, split: str, code: str) -> list[str]:
    path = hf_hub_download(dataset, f"{split}/{code}.jsonl", repo_type="dataset")
    with open(path, encoding="utf-8") as stream:
        return [json.loads(line)["text"] for line in stream if line.strip()]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--checkpoints", nargs="+", required=True,
                        help="Checkpoint paths and/or baseline:<name>[:top1] (langid32.common.baselines)")
    parser.add_argument("--corpus-dir", type=Path, nargs="+", required=True)
    parser.add_argument("--output", type=Path, required=True, help="Output path without extension")
    parser.add_argument("--config")
    args = parser.parse_args()

    config = load_config(args.config)
    settings = config["evaluation"]["out_of_corpus"]
    in_scope = list(config["project"]["languages"])
    languages = in_scope + list(settings["out_of_scope_languages"])
    missing = [language for language in languages if language not in FLORES_CODES]
    if missing:
        raise SystemExit("No FLORES+ code for: " + ", ".join(missing))
    models = {}
    for path in args.checkpoints:
        model = load_identifier(path, list(config["project"]["languages"]))
        models[model.route] = model
    known = set().union(*map(corpus_hashes, args.corpus_dir))

    report = {"dataset": settings["flores_dataset"], "split": settings["flores_split"],
              "models": list(models), "languages": {}}
    for language in languages:
        try:
            texts = [t for code in FLORES_CODES[language]
                     for t in load_sentences(settings["flores_dataset"], settings["flores_split"], code)]
        except GatedRepoError:
            raise SystemExit(f"{settings['flores_dataset']} is gated: accept its terms on "
                             f"https://huggingface.co/datasets/{settings['flores_dataset']} first")
        kept = [t for t in texts if text_hash(t) not in known]
        expected = language if language in in_scope else None
        item = {"scope": "in" if expected else "out", "codes": FLORES_CODES[language],
                "sentence_count": len(kept), "removed_as_in_corpus": len(texts) - len(kept), "sentences": {}}
        for route, model in models.items():
            item["sentences"][route] = summarize(model.scores(kept), model.thresholds, model.classes, expected)
        report["languages"][language] = item
        print(language, len(kept), flush=True)

    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.with_suffix(".json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n",
                                                encoding="utf-8")
    table = ("# Out-of-corpus test — FLORES+ devtest\n\n"
             "In scope: detected / another language also detected / nothing detected. "
             "Out of scope: share rejected, then the in-scope languages detected instead.\n\n"
             + markdown_table(report))
    args.output.with_suffix(".md").write_text(table, encoding="utf-8")
    print(table)


if __name__ == "__main__":
    main()
