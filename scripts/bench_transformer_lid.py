#!/usr/bin/env python3
"""Transformer language identifiers on our test split, limited to the languages each one knows.

Tagging results do not depend on the machine, so scores can be computed anywhere; speed does,
so every tool is timed in one job on one runner. Steps (see
.github/workflows/benchmark-transformer-lid.yml):

  prepare   download the public dataset at a fixed revision, rebuild the prepared splits and
            check that the test split is byte-for-byte the one our models were scored on
  score     one shard of one model: score its validation and test rows (no text is written,
            only per-row scores over our classes and the top label)
  evaluate  merge the shards of one model and compute the metrics; with --checkpoint the same
            rows and metrics for one of our models (run locally: our weights are not public)
  speed     texts per second on a fixed sample, for the transformers and for random-weight
            copies of our models (same shapes and code paths, so the same speed)

Rows kept for a model: original sentences (no augmented copies), not out of scope, whose
languages are all among the model's languages. Decisions are read on those languages only.
Three decision modes, the same for every tool:
  top1   the single best label (how a classifier is normally used)
  tuned  per-language thresholds tuned on the kept validation rows by our rule
         (lowest threshold whose false positive rate is at most 0.1%), so several languages
         can be reported for a mix
  own    our models only: their own thresholds, unchanged
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

MODELS = {
    "papluca-xlmr": {"repo": "papluca/xlm-roberta-base-language-detection",
                     "revision": "9865598389ca9d95637462f743f683b51d75b87b", "kind": "softmax",
                     "about": "XLM-RoBERTa-base fine-tuned on 20 languages (MIT)"},
    "qanastek-51": {"repo": "qanastek/51-languages-classifier",
                    "revision": "966ca1a15a30f218ad48561943f046d809d4ed26", "kind": "softmax",
                    "about": "XLM-RoBERTa-base fine-tuned on MASSIVE, 51 languages (CC BY 4.0)"},
    "polyglot-multilabel": {"repo": "polyglot-tagger/multilabel-language-identification",
                            "revision": "163392aa1aaa890138b8575fe4e8d5b17159b485", "kind": "sigmoid",
                            "about": "XLM-RoBERTa-base, 105 languages, one sigmoid per language (MIT)"},
    "polyglot-tokens": {"repo": "polyglot-tagger/language-identification",
                        "revision": "545415c5f7629213e9c7aaec2674614c022e3e5e", "kind": "tokens",
                        "about": "XLM-RoBERTa-base, 105 languages, a language per token (MIT)"},
    "joshi-xlmr": {"repo": "Joshi-Aryan/Fine_Tuned_HF_Language_Identification_Model",
                   "revision": "e47c0f642c509d74c46c65c161a70ef20ffa37a8", "kind": "softmax",
                   "about": "XLM-RoBERTa-base fine-tuned on 5 languages, labels as names (no license stated)"},
    "dinalzein-xlmr": {"repo": "dinalzein/xlm-roberta-base-finetuned-language-identification",
                       "revision": "c369439fa6258c051d624f2da8903481a4830033", "kind": "softmax",
                       "about": "XLM-RoBERTa-base fine-tuned on 20 languages (papluca's set) (MIT)"},
}
DATASET = "SylvainSouche/langid-32"
DATASET_REVISION = "0755dfaf611e6d01d0f91987a4c74b23b4925839"
TEST_SHA256 = "170ff00eb69cfe9e6c0f20611ebc7c2b66e80e7938a26386dea9a6784b0322f5"
AUGMENTED = ("names_only", "names_injected", "diacritics_stripped")
OTHER = "other"
# Labels written as English language names (Joshi-Aryan) rather than codes.
LANGUAGE_NAMES = {"arabic": "ar", "english": "en", "french": "fr", "german": "de", "russian": "ru"}
NORWEGIAN = {"no": "nb"}            # an unsplit Norwegian label counts as Bokmal, as for lid.176
MAX_TOKENS = 512


# --- data ---------------------------------------------------------------------------------
def split_digest(rows) -> str:
    pairs = sorted(zip(rows.ids, rows.texts))
    digest = hashlib.sha256()
    for row_id, text in pairs:
        digest.update(row_id.encode() + b"\0" + text.encode("utf-8", "surrogatepass") + b"\n")
    return digest.hexdigest()


def prepare(args):
    from huggingface_hub import snapshot_download
    snapshot = Path(snapshot_download(DATASET, repo_type="dataset", revision=DATASET_REVISION,
                                      allow_patterns=["data/*", "out_of_scope/*"],
                                      local_dir=args.work / "snapshot"))
    import subprocess
    subprocess.run([sys.executable, "-m", "langid32.training_data", "--input-dir", str(snapshot / "data"),
                    "--output-dir", str(args.work / "prepared"), "--config", str(ROOT / "config/langid32.toml"),
                    "--out-of-scope-dir", str(snapshot / "out_of_scope")], check=True,
                   stdout=subprocess.DEVNULL)
    from langid32.train import load_prepared
    _, _, splits = load_prepared(args.work / "prepared")
    digest = split_digest(splits["test"])
    print(f"test rows {len(splits['test'])}, sha256 {digest}")
    if digest != TEST_SHA256:
        raise SystemExit("The rebuilt test split differs from the one our models were scored on")


def our_class(label: str, classes: list[str]) -> str | None:
    """Our class for a model label ('af-ZA', 'EN', 'B-EN', 'zh-TW'); None for 'O'."""
    if label in ("O", ""):
        return None
    if label[:2] in ("B-", "I-"):
        label = label[2:]
    label = LANGUAGE_NAMES.get(label.lower(), label)
    code = label.replace("_", "-").split("-")[0].lower()
    code = NORWEGIAN.get(code, code)
    return code if code in classes and code != OTHER else OTHER


def supported(labels: list[str], classes: list[str]) -> list[str]:
    found = {our_class(label, classes) for label in labels}
    return [c for c in classes if c in found and c != OTHER]


def kept_rows(rows, classes: list[str], languages: list[str]):
    """Indices of original, in-scope rows whose languages are all in `languages`."""
    import numpy as np
    allowed = np.zeros(len(classes), bool)
    allowed[[classes.index(c) for c in languages]] = True
    positive = rows.labels == 1
    original = ~np.isin(np.asarray(rows.sources, dtype=object), AUGMENTED)
    return np.flatnonzero(original & positive.any(1) & ~(positive & ~allowed).any(1))


def model_labels(name: str) -> list[str]:
    from transformers import AutoConfig
    spec = MODELS[name]
    config = AutoConfig.from_pretrained(spec["repo"], revision=spec["revision"])
    return [config.id2label[i] for i in range(config.num_labels)]


def selection(name: str, data: Path):
    from langid32.train import load_prepared
    _, classes, splits = load_prepared(data)
    languages = supported(model_labels(name), classes)
    return classes, languages, {split: (splits[split], kept_rows(splits[split], classes, languages))
                                for split in ("validation", "test")}


# --- scoring ------------------------------------------------------------------------------
class Transformer:
    def __init__(self, name: str, classes: list[str], threads: int = 0):
        import numpy as np
        import torch
        from transformers import (AutoModelForSequenceClassification, AutoModelForTokenClassification,
                                  AutoTokenizer)
        if threads:
            torch.set_num_threads(threads)
        self.spec, self.classes = MODELS[name], classes
        loader = AutoModelForTokenClassification if self.spec["kind"] == "tokens" else AutoModelForSequenceClassification
        self.tokenizer = AutoTokenizer.from_pretrained(self.spec["repo"], revision=self.spec["revision"])
        self.model = loader.from_pretrained(self.spec["repo"], revision=self.spec["revision"]).eval()
        labels = [self.model.config.id2label[i] for i in range(self.model.config.num_labels)]
        self.target = np.array([classes.index(c) if (c := our_class(label, classes)) else -1 for label in labels])

    def __call__(self, texts: list[str]):
        """(scores over our classes, top class index: -1 none, -2 a label outside ours)."""
        import numpy as np
        import torch
        batch = self.tokenizer(texts, padding=True, truncation=True, max_length=MAX_TOKENS, return_tensors="pt")
        with torch.inference_mode():
            logits = self.model(**batch).logits.float()
        scores = np.zeros((len(texts), len(self.classes)), np.float32)
        top = np.full(len(texts), -1, np.int16)
        other = self.classes.index(OTHER)
        if self.spec["kind"] == "tokens":
            probabilities = logits.softmax(-1).numpy()
            mask = batch["attention_mask"].numpy().astype(bool)
            mask[:, 0] = False                                   # <s>
            mask[np.arange(len(texts)), batch["attention_mask"].sum(1).numpy() - 1] = False   # </s>
            for row in range(len(texts)):
                tokens = probabilities[row][mask[row]]
                if not len(tokens):
                    continue
                winners = self.target[tokens.argmax(1)]
                language = winners[winners >= 0]
                if not len(language):
                    continue
                shares = np.bincount(language, minlength=len(self.classes)) / len(tokens)
                scores[row] = shares
                best = int(shares.argmax())
                top[row] = best if best != other else -2
            return np.clip(scores, 0, 1), top
        probabilities = (logits.sigmoid() if self.spec["kind"] == "sigmoid" else logits.softmax(-1)).numpy()
        for column, target in enumerate(self.target):
            if target >= 0:
                scores[:, target] += probabilities[:, column]
        best = self.target[probabilities.argmax(1)]
        top[:] = np.where(best == other, -2, best)
        return np.clip(scores, 0, 1), top


def score(args):
    import numpy as np
    classes, languages, chosen = selection(args.model, args.data)
    model = Transformer(args.model, classes)
    out = {"classes": np.array(classes), "languages": np.array(languages)}
    started, count = time.perf_counter(), 0
    for split, (rows, index) in chosen.items():
        mine = index[args.shard::args.shards]
        order = mine[np.argsort([len(rows.texts[i]) for i in mine], kind="stable")]
        scores = np.zeros((len(order), len(classes)), np.float16)
        top = np.zeros(len(order), np.int16)
        for start in range(0, len(order), args.batch):
            part = order[start:start + args.batch]
            s, t = model([rows.texts[i] for i in part])
            scores[start:start + len(part)], top[start:start + len(part)] = s, t
            count += len(part)
            if start // args.batch % 50 == 0:
                print(f"{split} {start + len(part)}/{len(order)}  {count / (time.perf_counter() - started):.1f} texts/s",
                      flush=True)
        out[f"{split}_index"], out[f"{split}_scores"], out[f"{split}_top"] = order, scores, top
    args.out.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(args.out, **out)


# --- FLORES+ out of scope -----------------------------------------------------------------
# Languages outside our 33, from FLORES+ devtest: does a tool name one of its (kept) languages?
# The text is downloaded where it is scored (gated, CC BY-SA 4.0) and never written out.
FLORES = "openlanguagedata/flores_plus"
FLORES_REVISION = "cc95975e3c0cf80679291780d5f9ce9eb73ba2de"
FLORES_PER_LANGUAGE = 200
# FLORES+ files of our own languages (incl. Valencian and radical Bokmal), left out.
FLORES_IN_SCOPE = {
    "bul_Cyrl", "hrv_Latn", "ces_Latn", "dan_Latn", "nld_Latn", "eng_Latn", "ekk_Latn", "fin_Latn",
    "fra_Latn", "deu_Latn", "ell_Grek", "hun_Latn", "gle_Latn", "ita_Latn", "lvs_Latn", "lit_Latn",
    "mlt_Latn", "pol_Latn", "por_Latn", "ron_Latn", "slk_Latn", "slv_Latn", "spa_Latn", "swe_Latn",
    "nob_Latn", "nob_Latn_radical", "nno_Latn", "rus_Cyrl", "jpn_Jpan", "cmn_Hans", "cmn_Hant",
    "kor_Hang", "arb_Arab", "tur_Latn", "cat_Latn", "cat_Latn_vale1252", "isl_Latn"}
# Arabic varieties and romanised Arabic: neither clearly ours nor clearly other; reported apart.
FLORES_AMBIGUOUS_PREFIXES = ("acm_", "acq_", "aeb_", "apc_", "apd_", "ars_", "ary_", "arz_", "arb_Latn")


def flores_rows():
    """[(code, text)] for every out-of-scope FLORES+ devtest file, FLORES_PER_LANGUAGE each."""
    import random
    from huggingface_hub import HfApi, hf_hub_download
    files = sorted(f for f in HfApi().list_repo_files(FLORES, repo_type="dataset", revision=FLORES_REVISION)
                   if f.startswith("devtest/") and f.endswith(".jsonl"))
    rows = []
    for path in files:
        code = path[len("devtest/"):-len(".jsonl")]
        if code in FLORES_IN_SCOPE:
            continue
        local = hf_hub_download(FLORES, path, repo_type="dataset", revision=FLORES_REVISION)
        with open(local, encoding="utf-8") as stream:
            texts = [json.loads(line)["text"] for line in stream if line.strip()]
        chosen = sorted(random.Random(f"flores:{code}").sample(range(len(texts)), min(FLORES_PER_LANGUAGE, len(texts))))
        rows += [(code, texts[i]) for i in chosen]
    return rows


def flores_digest(rows) -> str:
    digest = hashlib.sha256()
    for code, text in rows:
        digest.update(code.encode() + b"\0" + text.encode("utf-8", "surrogatepass") + b"\n")
    return digest.hexdigest()


def flores_score(args):
    """Scores of one transformer on its shard of the out-of-scope FLORES+ rows (no text saved)."""
    import numpy as np
    from langid32.train import load_prepared
    _, classes, _ = load_prepared(args.data)
    rows = flores_rows()
    print(f"FLORES+ out-of-scope rows {len(rows)}, sha256 {flores_digest(rows)}", flush=True)
    index = np.arange(len(rows))[args.shard::args.shards]
    order = index[np.argsort([len(rows[i][1]) for i in index], kind="stable")]
    model = Transformer(args.model, classes)
    scores = np.zeros((len(order), len(classes)), np.float16)
    top = np.zeros(len(order), np.int16)
    for start in range(0, len(order), args.batch):
        part = order[start:start + args.batch]
        s, t = model([rows[i][1] for i in part])
        scores[start:start + len(part)], top[start:start + len(part)] = s, t
    args.out.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(args.out, classes=np.array(classes), index=order, scores=scores, top=top,
                        codes=np.array([rows[i][0] for i in order]), digest=np.array(flores_digest(rows)))


def flores_ours(args):
    """Scores of our checkpoints on all out-of-scope FLORES+ rows (run where FLORES+ is accessible)."""
    import numpy as np
    from langid32.baselines import load_identifier
    from langid32.train import load_prepared
    _, classes, splits = load_prepared(args.data)
    rows = flores_rows()
    known = set(splits["train"].texts)
    print(f"FLORES+ out-of-scope rows {len(rows)}, sha256 {flores_digest(rows)}, "
          f"in our training split: {sum(text in known for _, text in rows)}", flush=True)
    out = {"codes": np.array([c for c, _ in rows]), "digest": np.array(flores_digest(rows)),
           "classes": np.array(classes)}
    for checkpoint in args.checkpoints:
        model = load_identifier(checkpoint, classes)
        name = Path(checkpoint).parent.name
        out[f"{name}__scores"] = model.scores([t for _, t in rows]).astype(np.float16)
        out[f"{name}__thresholds"] = np.asarray(model.thresholds, np.float32)
        print("scored", name, flush=True)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(args.out, **out)


def flores_report(args):
    """Rejection of out-of-scope FLORES+ languages: each tool on its kept languages, ours alongside."""
    import numpy as np
    ours = np.load(args.ours)
    digest, codes = str(ours["digest"]), ours["codes"]
    classes = [str(c) for c in ours["classes"]]
    ambiguous = np.array([c.startswith(FLORES_AMBIGUOUS_PREFIXES) for c in codes])

    def summary(fp):
        """fp: rows wrongly given a language. Rejection per FLORES+ language, then means."""
        per = {}
        for code in sorted(set(codes)):
            rows = codes == code
            per[code] = round(1 - float(fp[rows].mean()), 4)
        main = [v for c, v in per.items() if not c.startswith(FLORES_AMBIGUOUS_PREFIXES)]
        side = [v for c, v in per.items() if c.startswith(FLORES_AMBIGUOUS_PREFIXES)]
        worst = sorted((v, c) for c, v in per.items() if not c.startswith(FLORES_AMBIGUOUS_PREFIXES))[:8]
        return {"rejected_mean": round(float(np.mean(main)), 4), "languages": len(main),
                "rows": int((~ambiguous).sum()),
                "fully_rejected_languages": sum(v >= 0.99 for v in main),
                "arabic_varieties_rejected_mean": round(float(np.mean(side)), 4) if side else None,
                "worst": [[c, v] for v, c in worst], "per_language": per}

    report = {"dataset": FLORES, "revision": FLORES_REVISION, "per_language": FLORES_PER_LANGUAGE,
              "sha256": digest, "tools": {}}
    names = sorted({n.split("__")[0] for n in ours.files if "__" in n})
    report["ours_all_languages"] = {
        name: summary((ours[f"{name}__scores"] >= ours[f"{name}__thresholds"])[:, [classes.index(c) for c in classes if c != OTHER]].any(1))
        for name in names}
    for path in sorted(args.reports):
        tool_report = json.loads(Path(path).read_text())
        tool = tool_report["model"]
        shards = sorted(args.shards_dir.glob(f"flores-{tool}-*.npz"))
        if not shards:
            continue
        scores = np.zeros((len(codes), len(classes)), np.float32)
        top = np.full(len(codes), -1, np.int16)
        for shard in shards:
            part = np.load(shard)
            if str(part["digest"]) != digest:
                raise SystemExit(f"{shard}: FLORES+ rows differ from ours")
            scores[part["index"]], top[part["index"]] = part["scores"], part["top"]
        kept = list(tool_report["languages"])
        columns = [classes.index(c) for c in kept]
        tuned = np.array([tool_report["tuned_thresholds"][c] for c in kept], np.float32)
        entry = {"languages": kept,
                 "top1": summary(np.isin(top, columns)),
                 "tuned": summary((scores[:, columns] >= tuned).any(1)),
                 "ours_on_same_languages": {
                     name: summary((ours[f"{name}__scores"][:, columns] >= ours[f"{name}__thresholds"][columns]).any(1))
                     for name in names}}
        report["tools"][tool] = entry
        print(tool, "top1", entry["top1"]["rejected_mean"], "tuned", entry["tuned"]["rejected_mean"],
              {n: v["rejected_mean"] for n, v in entry["ours_on_same_languages"].items()})
    print("ours, all 33 languages", {n: v["rejected_mean"] for n, v in report["ours_all_languages"].items()})
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(report, indent=1) + "\n")


# --- metrics ------------------------------------------------------------------------------
def metrics(predicted, actual, languages: list[str]) -> dict:
    """predicted / actual: (rows, languages) booleans over the kept languages only."""
    import numpy as np
    tp = (predicted & actual).sum(0).astype(float)
    fp = (predicted & ~actual).sum(0).astype(float)
    fn = (~predicted & actual).sum(0).astype(float)
    precision = np.divide(tp, tp + fp, out=np.zeros_like(tp), where=(tp + fp) > 0)
    recall = np.divide(tp, tp + fn, out=np.zeros_like(tp), where=(tp + fn) > 0)
    f1 = np.divide(2 * precision * recall, precision + recall, out=np.zeros_like(tp), where=(precision + recall) > 0)
    counts = actual.sum(1)
    exact = (predicted == actual).all(1)
    found = ~(actual & ~predicted).any(1)
    result = {"macro_f1": float(f1.mean()), "rows": int(len(actual)),
              "f1": {language: round(float(v), 4) for language, v in zip(languages, f1)},
              "single_language_exact": float(exact[counts == 1].mean()) if (counts == 1).any() else None}
    for k in (2, 3, 4, 5):
        rows = counts == k
        result[f"mix{k}_rows"] = int(rows.sum())
        result[f"mix{k}_exact"] = float(exact[rows].mean()) if rows.any() else None
        result[f"mix{k}_all_found"] = float(found[rows].mean()) if rows.any() else None
    return result


def decisions(scores_valid, labels_valid, scores_test, top_test, columns, own_thresholds=None):
    """Predicted (test rows x kept languages) for each mode."""
    import numpy as np
    from langid32.evaluation import tune_thresholds
    from langid32.settings import load_config
    bounds = load_config(str(ROOT / "config/langid32.toml"))["training"]["thresholds"]
    tuned = tune_thresholds(scores_valid[:, columns], labels_valid[:, columns],
                            float(bounds["target_false_positive_rate"]), float(bounds["minimum"]),
                            float(bounds["maximum"]))
    modes = {"tuned": scores_test[:, columns] >= tuned}
    onehot = np.zeros((len(scores_test), len(columns)), bool)
    where = {c: i for i, c in enumerate(columns)}
    for row, best in enumerate(top_test):
        if int(best) in where:
            onehot[row, where[int(best)]] = True
    modes["top1"] = onehot
    if own_thresholds is not None:
        modes["own"] = scores_test[:, columns] >= np.asarray(own_thresholds)[columns]
    return modes, tuned


def evaluate(args):
    import numpy as np
    from langid32.train import load_prepared
    _, classes, splits = load_prepared(args.data)
    if args.checkpoint:                  # one of our models, on the rows kept for --model
        if not args.languages_from:
            raise SystemExit("--checkpoint needs --languages-from <a transformer report>")
        reference = json.loads(args.languages_from.read_text())
        languages = reference["languages"]
        from langid32.baselines import load_identifier
        model = load_identifier(args.checkpoint, classes)
        data, name, about = {}, Path(args.checkpoint).parent.name, str(args.checkpoint)
        for split in ("validation", "test"):
            index = kept_rows(splits[split], classes, languages)
            cache = args.cache.with_name(f"{args.cache.stem}-{split}.npz") if args.cache else None
            if cache and cache.is_file():          # scores on a superset of these rows
                saved = np.load(cache)
                where = np.searchsorted(saved["index"], index)
                if not np.array_equal(saved["index"][np.minimum(where, len(saved["index"]) - 1)], index):
                    raise SystemExit(f"{cache} does not cover the kept rows")
                scores = saved["scores"][where]
            else:
                scores = model.scores([splits[split].texts[i] for i in index])
                if cache:
                    cache.parent.mkdir(parents=True, exist_ok=True)
                    np.savez(cache, index=index, scores=scores)
            data[split] = (index, scores, None)
        own = model.thresholds
    else:
        name, about, own = args.model, MODELS[args.model]["about"], None
        parts = [np.load(path) for path in sorted(args.shards_dir.glob(f"{args.model}-*.npz"))]
        if len(parts) != args.shards:
            raise SystemExit(f"found {len(parts)} shards of {args.model}, expected {args.shards}")
        languages = [str(x) for x in parts[0]["languages"]]
        data = {}
        for split in ("validation", "test"):
            index = np.concatenate([p[f"{split}_index"] for p in parts])
            order = np.argsort(index)
            expected = kept_rows(splits[split], classes, languages)
            if not np.array_equal(index[order], expected):
                raise SystemExit(f"{split}: the shards do not cover the kept rows exactly")
            data[split] = (index[order], np.concatenate([p[f"{split}_scores"] for p in parts])[order].astype(np.float32),
                           np.concatenate([p[f"{split}_top"] for p in parts])[order])
    columns = [classes.index(c) for c in languages]
    valid_index, valid_scores, _ = data["validation"]
    test_index, test_scores, test_top = data["test"]
    if test_top is None:                 # our models: best kept language
        restricted = test_scores[:, columns]
        test_top = np.array(columns)[restricted.argmax(1)]
    labels_valid = splits["validation"].labels[valid_index]
    actual = splits["test"].labels[test_index][:, columns] == 1
    modes, tuned = decisions(valid_scores, labels_valid, test_scores, test_top, columns, own)
    result = {"model": name, "about": about, "dataset_revision": DATASET_REVISION, "test_sha256": TEST_SHA256,
              "languages": languages, "language_count": len(languages),
              "validation_rows": int(len(valid_index)), "test_rows": int(len(test_index)),
              "tuned_thresholds": {c: round(float(t), 4) for c, t in zip(languages, tuned)},
              "modes": {mode: metrics(predicted, actual, languages) for mode, predicted in modes.items()}}
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(result, indent=1) + "\n")
    for mode, m in result["modes"].items():
        print(f"{name} {mode}: macro-F1 {m['macro_f1']:.4f}  single {m['single_language_exact']:.4f}  "
              f"mix2 {m['mix2_exact'] or 0:.4f}  ({len(languages)} languages, {m['rows']} test rows)")


# --- speed --------------------------------------------------------------------------------
def sample_texts(data: Path, count: int) -> list[str]:
    import numpy as np
    from langid32.train import load_prepared
    _, _, splits = load_prepared(data)
    test = splits["test"]
    index = np.random.default_rng(1).choice(len(test), count, replace=False)
    return [test.texts[i] for i in index]


def timed(function, texts, batch: int) -> float:
    order = sorted(range(len(texts)), key=lambda i: len(texts[i]))
    started = time.perf_counter()
    for start in range(0, len(order), batch):
        function([texts[i] for i in order[start:start + batch]])
    return round(len(texts) / (time.perf_counter() - started), 1)


_worker_model = None


def _worker_load(path: str):
    global _worker_model
    for variable in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
        os.environ[variable] = "1"                 # one core per process: no oversubscription
    from langid32 import runtime
    _worker_model = runtime.load(path)


def _worker_scores(block: list[str]) -> int:
    for text in block:
        _worker_model.scores([text])
    return len(block)


def parallel_throughput(path: Path, texts: list[str], processes: int) -> float:
    """Texts per second with `processes` worker processes, one text per call in each.

    Benchmark only: it shows what a machine can process when every core works on its own
    share of a large batch. A single request still runs at the one-process speed, and a
    multithreaded service on standard Python is held to one core by the hashing loop."""
    import multiprocessing
    context = multiprocessing.get_context("spawn")
    blocks = [texts[i:i + 50] for i in range(0, len(texts), 50)]
    with context.Pool(processes, initializer=_worker_load, initargs=(str(path),)) as pool:
        pool.map(_worker_scores, blocks[:processes * 2])              # load and warm every worker
        started = time.perf_counter()
        done = sum(pool.map(_worker_scores, blocks, chunksize=1))
        return round(done / (time.perf_counter() - started), 1)


def random_export(name: str, spec: dict, path: Path):
    import numpy as np
    from langid32.runtime import write_safetensors
    rng = np.random.default_rng(0)
    tensors = {}
    for key, (shape, dtype) in spec["tensors"].items():
        if dtype == "int8":
            tensors[key] = rng.integers(-127, 128, size=shape, dtype=np.int8)
        elif dtype == "uint8":
            tensors[key] = rng.integers(0, 256, size=shape, dtype=np.uint8)
        elif key.endswith(".scale"):
            tensors[key] = np.full(shape, 0.01, dtype=dtype)
        else:
            tensors[key] = (rng.standard_normal(shape) * 0.05).astype(dtype)
    write_safetensors(path, tensors, {"langid32": json.dumps(spec["metadata"])})


def speed(args):
    import platform
    import numpy as np
    texts = sample_texts(args.data, args.count)
    threads = args.threads or os.cpu_count()
    report = {"threads": threads,
              "note*": "processes*: one worker process per core, each scoring its own share of a large "
                       "batch (benchmark only). A single request runs at the batch_1 speed; a multithreaded "
                       "service on standard Python stays near one core for A1/A2, whose n-gram hashing "
                       "holds the interpreter lock.", "texts": len(texts), "mean_characters": float(np.mean([len(t) for t in texts])),
              "machine": {"platform": platform.platform(), "processor": platform.processor(),
                          "cpu_count": os.cpu_count(), "python": platform.python_version()}, "tools": {}}
    try:
        report["machine"]["cpu"] = next(line.split(":", 1)[1].strip() for line in open("/proc/cpuinfo")
                                        if line.startswith("model name"))
    except (OSError, StopIteration):
        pass
    import torch
    torch.set_num_threads(threads)
    spec = json.loads((ROOT / "config/bench/our-model-shapes.json").read_text())["models"]
    from langid32 import runtime
    work = args.work / "speed"
    work.mkdir(parents=True, exist_ok=True)
    for name in spec:                   # our models, NumPy runtime (no PyTorch)
        path = work / f"{name}-random.safetensors"
        random_export(name, spec[name], path)
        identifier = runtime.load(path)
        identifier.scores(texts[:20])
        first = timed(identifier.scores, texts, 1)                      # n-gram cache filling
        report["tools"][f"{name} numpy-runtime"] = {"batch_1": first, "batch_1_warm": timed(identifier.scores, texts, 1),
                                                    "file_bytes": path.stat().st_size}
        if args.threads != 1:
            report["tools"][f"{name} numpy-runtime"]["processes*"] = parallel_throughput(path, texts * 4, threads)
        print(name, report["tools"][f"{name} numpy-runtime"], flush=True)
    b2 = spec["b2-d224-int8"]           # B2 in PyTorch and ONNX Runtime, random weights
    from langid32.inference import build_model
    from langid32.features import byte_ids
    model = build_model("b2", b2["torch_hyper"], b2["torch_outputs"]).eval()
    max_bytes = int(b2["torch_hyper"]["max_bytes"])

    def encode(block):
        rows = [byte_ids(t, max_bytes) for t in block]
        width = max(len(r) for r in rows)
        return np.stack([np.pad(np.asarray(r, np.int64), (0, width - len(r))) for r in rows])

    @torch.inference_mode()
    def torch_scores(block):
        return model(torch.from_numpy(encode(block))).numpy()
    report["tools"]["b2-d224 pytorch-fp32"] = {b: timed(torch_scores, texts, n) for b, n in (("batch_1", 1), ("batch_32", 32))}
    try:
        import onnxruntime as ort
        from onnxruntime.quantization import QuantType, quantize_dynamic
        fp32, int8 = work / "b2-fp32.onnx", work / "b2-int8.onnx"
        if not int8.is_file():
            batch, length = torch.export.Dim("batch", max=4096), torch.export.Dim("length", min=2, max=max_bytes + 1)
            program = torch.onnx.export(model, (torch.ones((2, 64), dtype=torch.long),),
                                        dynamic_shapes={"input_ids": {0: batch, 1: length}}, opset_version=18,
                                        dynamo=True, external_data=False)
            program.save(str(fp32))
            quantize_dynamic(str(fp32), str(int8), weight_type=QuantType.QInt8)
        options = ort.SessionOptions()
        options.intra_op_num_threads, options.inter_op_num_threads = threads, 1
        for label, path in (("onnx-fp32", fp32), ("onnx-int8", int8)):
            session = ort.InferenceSession(str(path), options, providers=["CPUExecutionProvider"])
            input_name = session.get_inputs()[0].name
            run = lambda block, s=session, i=input_name: s.run(None, {i: encode(block)})[0]
            report["tools"][f"b2-d224 {label}"] = {b: timed(run, texts, n) for b, n in (("batch_1", 1), ("batch_32", 32))}
    except Exception as error:          # keep the transformer timings if ONNX export fails
        report["tools"]["b2-d224 onnx"] = {"error": repr(error)[:300]}
    for key in [k for k in report["tools"] if k.startswith("b2-d224 ")]:
        print(key, report["tools"][key], flush=True)
    from langid32.train import load_prepared
    classes = load_prepared(args.data)[1]
    for name in args.models:            # transformers
        model_ = Transformer(name, classes, threads)
        model_(texts[:8])
        few = texts[:args.transformer_count]
        report["tools"][name] = {"batch_1": timed(model_, few, 1), "batch_32": timed(model_, few, 32),
                                 "texts": len(few)}
        print(name, report["tools"][name], flush=True)
        del model_
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(report, indent=1) + "\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("prepare")
    p.add_argument("--work", type=Path, required=True)
    p = sub.add_parser("languages")
    p.add_argument("--data", type=Path, required=True)
    p = sub.add_parser("score")
    p.add_argument("--model", choices=MODELS, required=True)
    p.add_argument("--data", type=Path, required=True)
    p.add_argument("--shard", type=int, required=True)
    p.add_argument("--shards", type=int, required=True)
    p.add_argument("--batch", type=int, default=32)
    p.add_argument("--out", type=Path, required=True)
    p = sub.add_parser("evaluate")
    p.add_argument("--model", choices=MODELS)
    p.add_argument("--checkpoint", help="one of our models (local), on the rows of --languages-from")
    p.add_argument("--languages-from", type=Path)
    p.add_argument("--cache", type=Path, help="our model's scores, saved on the first (largest) row set")
    p.add_argument("--data", type=Path, required=True)
    p.add_argument("--shards-dir", type=Path)
    p.add_argument("--shards", type=int, default=0)
    p.add_argument("--out", type=Path, required=True)
    p = sub.add_parser("flores-score")
    p.add_argument("--model", choices=MODELS, required=True)
    p.add_argument("--data", type=Path, required=True)
    p.add_argument("--shard", type=int, required=True)
    p.add_argument("--shards", type=int, required=True)
    p.add_argument("--batch", type=int, default=32)
    p.add_argument("--out", type=Path, required=True)
    p = sub.add_parser("flores-ours")
    p.add_argument("--data", type=Path, required=True)
    p.add_argument("--checkpoints", nargs="+", required=True)
    p.add_argument("--out", type=Path, required=True)
    p = sub.add_parser("flores-report")
    p.add_argument("--ours", type=Path, required=True)
    p.add_argument("--reports", nargs="+", required=True, help="transformer reports (languages, tuned thresholds)")
    p.add_argument("--shards-dir", type=Path, required=True)
    p.add_argument("--out", type=Path, required=True)
    p = sub.add_parser("speed")
    p.add_argument("--data", type=Path, required=True)
    p.add_argument("--work", type=Path, required=True)
    p.add_argument("--threads", type=int, default=1, help="0 = all cores")
    p.add_argument("--count", type=int, default=1000)
    p.add_argument("--transformer-count", type=int, default=300)
    p.add_argument("--models", nargs="*", default=list(MODELS))
    p.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    if args.command == "speed" and args.threads:     # before NumPy and its BLAS load
        for variable in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
            os.environ[variable] = str(args.threads)
    if args.command == "languages":
        from langid32.train import load_prepared
        classes = load_prepared(args.data)[1]
        for name in MODELS:
            languages = supported(model_labels(name), classes)
            _, _, chosen = selection(name, args.data)
            print(name, len(languages), " ".join(languages),
                  {split: len(index) for split, (_, index) in chosen.items()})
        return
    {"prepare": prepare, "score": score, "evaluate": evaluate, "speed": speed, "flores-score": flores_score,
     "flores-ours": flores_ours, "flores-report": flores_report}[args.command](args)


if __name__ == "__main__":
    main()
