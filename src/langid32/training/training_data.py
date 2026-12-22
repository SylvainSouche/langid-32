#!/usr/bin/env python3
"""Build leak-resistant monolingual and 2–5-language training Parquets."""
from __future__ import annotations

import argparse
import hashlib
import json
import random
from collections import Counter
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq

from langid32.training.mixing import is_mixable, make_mixtures, per_anchor_counts
from langid32.common.out_of_scope import (
    OTHER, normalized_hash, inject_names, is_latin_with_diacritics, load_names, name_only_fragment, split_names,
    strip_diacritics,
)
from langid32.common.settings import load_config
from langid32.common.text_lengths import factor, load_lengths
from langid32.training import shared_labels
from langid32.training.lengths import places_for, shape

IGNORE = -1  # label value: this language column is not trained or scored for this row
AUGMENTED_SOURCES = ("names_only", "names_injected", "diacritics_stripped")
# Selection pools of rows added for training only: the third pool of releases before 2026-12-14
# (config candidate.selection.train_extra) and the extra set (release_set = "extra") after it.
TRAIN_ONLY_POOL = "third_train_extra"
TRAIN_ONLY_POOLS = (TRAIN_ONLY_POOL, "extra")


def file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def split_for(key: str, seed: str, validation: float, test: float) -> str:
    digest = hashlib.sha256((seed + "\0" + key).encode("utf-8")).digest()[:8]
    value = int.from_bytes(digest, "big") / 2**64
    if value < test:
        return "test"
    if value < test + validation:
        return "validation"
    return "train"


def _write_parquet(path: Path, rows: list[dict]) -> None:
    if not rows:
        raise ValueError("Refusing to write an empty training Parquet: " + path.name)
    pq.write_table(pa.Table.from_pylist(rows), path, compression="zstd")


def within_tested(groups: dict[str, int], limit: int) -> set[str]:
    """Documents, in a fixed pseudo-random order, that fit in `limit` rows; the others are left out."""
    kept, rows = set(), 0
    for group in sorted(groups, key=lambda g: hashlib.sha256(g.encode("utf-8")).digest()):
        if rows + groups[group] <= limit:
            kept.add(group)
            rows += groups[group]
    return kept


def load_out_of_scope(directory: Path, split_cfg: dict, classes: list[str],
                      settings: dict | None = None) -> tuple[dict, list[dict]]:
    """Out-of-scope rows with their split: held-out languages go to test only.

    settings: the languages of config/out-of-scope.toml. One with `tested` keeps at most that many
    rows in validation and in the test. The rest of those documents is not used at all, as for the
    extra rows of our languages: a larger training set changes neither split's balance."""
    manifest_path = directory / "out-of-scope-manifest.json"
    if not manifest_path.is_file():
        raise ValueError("Missing out-of-scope-manifest.json in " + str(directory))
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    index = {language: i for i, language in enumerate(classes)}
    rows = []
    for code, entry in sorted(manifest["languages"].items()):
        path = directory / entry["file"]
        if file_sha256(path) != entry["sha256"]:
            raise ValueError(code + ": out-of-scope Parquet checksum does not match its manifest")
        bad = [m for m in entry.get("mask", []) if m not in index or m == OTHER]
        if bad:
            raise ValueError(code + ": mask names unknown languages " + str(bad))
        table = pq.read_table(path).to_pylist()
        splits = ["test" if row["held_out"] else
                  split_for(row["group_id"], str(split_cfg["seed"]),
                            float(split_cfg["validation_fraction"]), float(split_cfg["test_fraction"]))
                  for row in table]
        limit = (settings or {}).get(code, {}).get("tested")
        kept = {split: within_tested(Counter(r["group_id"] for r, s in zip(table, splits) if s == split), limit)
                for split in ("validation", "test")} if limit else {}
        for row, split in zip(table, splits):
            if split in kept and row["group_id"] not in kept[split]:
                continue
            labels = [0] * len(classes)
            labels[index[OTHER]] = 1
            for masked in row["mask"]:
                labels[index[masked]] = IGNORE
            rows.append({"id": row["id"], "text": row["sentence"].strip(), "split": split,
                         "languages": [OTHER], "labels": labels, "source_ids": [row["id"]],
                         "language_count": 1,
                         "source": ("oos-heldout:" if row["held_out"] else "oos:") + code,
                         "masked": bool(row["mask"])})
    return manifest, rows


def augment(monolingual_rows: list[dict], classes: list[str], augmentation: dict) -> tuple[list[dict], dict]:
    """Name-only fragments, name-injected copies and diacritic-stripped copies (see module docs)."""
    seed = int(augmentation["seed"])
    names = split_names(load_names(Path(augmentation["names_file"]) if augmentation.get("names_file") else None),
                        str(seed))
    rows, counts = [], {}
    for split in ("train", "validation", "test"):
        rng = random.Random(f"{seed}:{split}")
        pool = names["train" if split == "train" else "evaluation"]
        for i in range(int(augmentation["name_only_rows"][split])):
            text = name_only_fragment(pool, rng)
            rows.append({"id": f"names_only:{split}:{i}", "text": text, "split": split, "languages": [],
                         "labels": [0] * len(classes), "source_ids": [], "language_count": 0,
                         "source": "names_only"})
        in_scope = [r for r in monolingual_rows if r["split"] == split and not r["source"].startswith("oos")]
        for share_key, source in (("name_injection_share", "names_injected"),
                                  ("diacritic_stripped_share", "diacritics_stripped")):
            share = float(augmentation.get(share_key, 0))
            candidates = in_scope if source == "names_injected" else [
                r for r in in_scope if is_latin_with_diacritics(r["text"])]
            chosen = rng.sample(candidates, min(len(candidates), round(share * len(in_scope))))
            for row in chosen:
                text = inject_names(row["text"], pool, rng) if source == "names_injected" else strip_diacritics(row["text"])
                rows.append(dict(row, id=f"{source}:{row['id']}", text=text, source=source,
                                 source_ids=[row["id"]]))
        counts[split] = {source: sum(1 for r in rows if r["split"] == split and r["source"] == source)
                         for source in AUGMENTED_SOURCES}
    return rows, counts


def load_long_texts(directory: Path, cfg: dict, classes: list[str], oos: dict) -> list[dict]:
    """Passages of corpus/acquire_long_texts.py with their split: by web page, as the published rows."""
    manifest = json.loads((directory / "long-texts-manifest.json").read_text(encoding="utf-8"))
    index = {language: i for i, language in enumerate(classes)}
    rows = []
    for code, entry in manifest["languages"].items():
        path = directory / f"{code}.parquet"
        if file_sha256(path) != entry["sha256"]:
            raise ValueError(code + ": long texts do not match their manifest")
        inside = code in index
        settings = {"mask": [], "held_out": False} if inside else oos["languages"][code]
        split_cfg = cfg["candidate"]["splits"] if inside else oos["splits"]
        labels = [0] * len(classes)
        labels[index[code if inside else OTHER]] = 1
        for masked in settings["mask"]:
            labels[index[masked]] = IGNORE
        for row in pq.read_table(path).to_pylist():
            split = "test" if settings["held_out"] else split_for(
                row["group_id"], str(split_cfg["seed"]), float(split_cfg["validation_fraction"]), float(split_cfg["test_fraction"]))
            rows.append({"id": row["id"], "text": row["sentence"], "split": split, "languages": [code if inside else OTHER],
                         "labels": labels, "source_ids": [row["id"]], "language_count": 1, "code": code,
                         "origin": row["source"],
                         "source": row["source"] if inside else ("oos-heldout:" if settings["held_out"] else "oos:") + code})
    return rows


def even_lengths(rows: list[dict], long_rows: list[dict], bad: dict, classes: list[str], oos: dict,
                 lengths: dict) -> tuple[list[dict], list[dict], dict]:
    """Training rows with the same spread of lengths in every language, and the test by length.

    rows: single-language rows of every split, with `code` (language) and `origin` (source).
    bad: {language: {"rows", "sentences"}: hashes} of sentences found in another language
    (corpus/check_published_sentences.py). Those rows leave training; the existing test and
    validation rows are never touched. Returns (training rows, length test, report).
    """
    by_code: dict[str, dict[str, list[dict]]] = {}
    for row in [*rows, *long_rows]:
        by_code.setdefault(row["code"], {}).setdefault(row["split"], []).append(row)
    kept_out = {normalized_hash(r["text"]) for r in rows if r["split"] != "train"}
    seed, shares = str(lengths["shaping"]["seed"]), lengths["bands"]["shares"]
    per_band = lengths["test"]["rows_per_band"]
    added = {r["id"] for r in long_rows}              # extra material: a language keeps its number of rows
    train, test, report = [], [], {}
    parts = {}
    for code, splits in sorted(by_code.items()):      # the test first: training must not repeat it
        entry = oos["languages"].get(code, {"near": [], "held_out": False, "group": "in_scope"})
        found = bad.get(code, {})
        unit, wrong = factor(lengths, code, entry["near"]), set(found.get("rows", ())) | set(found.get("sentences", ()))
        parts[code], report[code] = (splits, unit, wrong), {"factor": unit}
        if splits.get("test"):
            wanted = int(per_band["held_out" if entry["held_out"] else entry["group"]])
            made, report[code]["test"] = shape(splits["test"], lengths, unit, [wanted] * len(shares), random.Random(f"{seed}:test:{code}"), wrong)
            test += made
    kept_out |= {normalized_hash(r["text"]) for r in test}
    for code, (splits, unit, wrong) in parts.items():
        if not splits.get("train"):
            continue
        part = report[code]
        published = [r for r in splits["train"] if r["id"] not in added]
        stock = [r for r in splits["train"] if (h := normalized_hash(r["text"])) not in wrong and h not in kept_out]
        part["in_another_language"] = sum(normalized_hash(r["text"]) in wrong for r in splits["train"])
        part["also_in_test"] = len(splits["train"]) - part["in_another_language"] - len(stock)
        # A sentence cut out of a training text can be in a test too: those are not used either.
        made, part["train"] = shape(stock, lengths, unit, places_for(len(published), shares), random.Random(f"{seed}:train:{code}"), wrong | kept_out)
        train += [r for r in made if normalized_hash(r["text"]) not in kept_out]
    return train, test, report


def check_even(report: dict, lengths: dict) -> list[str]:
    """Languages whose training rows miss a target of config/text-lengths.toml, in words."""
    shares = lengths["bands"]["shares"]
    allowed, largest = float(lengths["shaping"]["tolerance_points"]), float(lengths["shaping"]["max_source_share"])
    missed = []
    for code, part in report.items():
        made = part.get("train")
        if not made:
            continue
        for band, share in enumerate(shares):
            gap = 100 * (made["bands"][band] / max(1, made["rows"]) - share)
            if abs(gap) > allowed:
                missed.append(f"{code}: band {band + 1} is {gap:+.1f} points from its target")
            if made["sources"] >= 3 and made["largest_source"][band] > largest:
                missed.append(f"{code}: one source fills {made['largest_source'][band]:.0%} of band {band + 1}")
        if made["rows"] < 0.95 * made["wanted"]:
            missed.append(f"{code}: {made['rows']} of {made['wanted']} rows")
    return missed


def out_of_scope_config(cfg: dict) -> dict:
    """Settings of the out-of-scope set. Its splits have their own seed, so its groups split independently."""
    from langid32.common.out_of_scope import load_config as load_oos_config
    path = cfg["training"].get("out_of_scope", {}).get("config")
    return load_oos_config(Path(path) if path else None)


def shaped(rows: list[dict], out_of_scope_dir: Path, shaping: dict, cfg: dict,
           classes: list[str]) -> tuple[list[dict], list[dict], dict]:
    """The single-language rows with their training part redrawn (see even_lengths)."""
    from langid32.common.out_of_scope import load_config as load_oos_config
    path = cfg["training"].get("out_of_scope", {}).get("config")
    oos = load_oos_config(Path(path) if path else None)
    lengths = load_lengths(shaping.get("lengths"))
    origins: dict[str, str] = {}

    def described(row):
        outside = row["source"].startswith("oos")
        code = row["source"].partition(":")[2] if outside else row["languages"][0]
        return dict(row, code=code, origin=origins.get(row["id"], row["source"]))

    def read_origins(folder):
        for name in Path(folder).glob("*.parquet"):
            table = pq.read_table(name, columns=["id", "source"])
            origins.update(zip(table.column("id").to_pylist(), table.column("source").to_pylist()))

    read_origins(out_of_scope_dir)
    replaced: set[str] = set()
    newer = []
    if shaping.get("train_out_of_scope"):
        folder = Path(shaping["train_out_of_scope"])
        manifest, found = load_out_of_scope(folder, oos["splits"], classes, oos["languages"])
        replaced = set(manifest["languages"]) - set(shaping.get("keep_out_of_scope", ()))
        read_origins(folder)
        newer = [dict(r, code=r["source"].partition(":")[2]) for r in found if r["split"] == "train"]
        newer = [r for r in newer if r["code"] in replaced]
        for row in newer:
            row.pop("masked")
    rows = [described(r) for r in rows]
    rows = [r for r in rows if not (r["split"] == "train" and r["code"] in replaced and r["source"].startswith("oos"))]
    rows += [described(r) for r in newer]
    long_rows = load_long_texts(Path(shaping["long_texts"]), cfg, classes, oos) if shaping.get("long_texts") else []
    bad = json.loads(Path(shaping["sentence_check"]).read_text(encoding="utf-8")) if shaping.get("sentence_check") else {}
    train, length_test, languages = even_lengths(rows, long_rows, bad, classes, oos, lengths)
    frozen = [r for r in rows if r["split"] != "train"]
    missed = check_even(languages, lengths)
    report = {"bands": lengths["bands"], "seed": lengths["shaping"]["seed"], "missed_targets": missed,
              "out_of_scope_rows_renewed": sorted(replaced), "languages": languages}
    return frozen + train, length_test, report


def prepare(input_dir: Path, output_dir: Path, config_path: Path | None = None,
            out_of_scope_dir: Path | None = None, shaping: dict | None = None) -> dict:
    """shaping: even out text lengths in training and write length-test.parquet. Keys: long_texts
    (folder), sentence_check (JSON), train_out_of_scope (folder: these rows replace the
    out-of-scope training rows of the languages it has; validation and test stay), lengths."""
    cfg = load_config(config_path)
    if shaping and not out_of_scope_dir:
        raise ValueError("even text lengths need the out-of-scope set")
    split_cfg = cfg["candidate"]["splits"]
    builder = cfg["training"]["multilingual_builder"]
    languages = list(cfg["project"]["languages"])
    # The 35th presence column, "other", exists only when out-of-scope data is supplied.
    classes = languages + ([OTHER] if out_of_scope_dir else [])
    language_index = {language: i for i, language in enumerate(classes)}
    privacy_path = input_dir / "post-treatment-manifest.json"
    if not privacy_path.is_file():
        raise ValueError("Missing post-treatment-manifest.json; training requires the privacy-treated export")
    privacy = json.loads(privacy_path.read_text(encoding="utf-8"))
    if privacy.get("language_count") != len(languages) or not privacy.get("policy", {}).get("action"):
        raise ValueError("Privacy manifest is missing its language count or row-removal policy")
    privacy_languages = privacy.get("languages", {})
    if set(privacy_languages) != set(languages):
        raise ValueError("Privacy manifest language inventory does not match configured languages")
    if output_dir.exists() and any(output_dir.iterdir()):
        raise ValueError("Output directory must be empty: " + str(output_dir))
    paths = {p.stem: p for p in input_dir.glob("*.parquet")}
    if set(paths) != set(languages):
        raise ValueError("Expected exactly one Parquet per language; missing="
                         + str(sorted(set(languages) - set(paths))) + ", extra="
                         + str(sorted(set(paths) - set(languages))))
    output_dir.mkdir(parents=True, exist_ok=True)

    validation = float(split_cfg["validation_fraction"])
    test_fraction = float(split_cfg["test_fraction"])
    if validation <= 0 or test_fraction <= 0 or validation + test_fraction >= 1:
        raise ValueError("Training split fractions must be positive and sum to less than one")
    min_chars = int(builder["min_sentence_characters"])
    max_chars = int(builder["max_sentence_characters"])
    max_sentence_bytes = int(builder["max_sentence_utf8_bytes"])
    if min_chars < 1 or max_chars < min_chars or max_sentence_bytes < 1:
        raise ValueError("Invalid multilingual sentence length bounds")

    # Every sentence is a monolingual example. Only sentences within the character and
    # UTF-8 byte bounds may be combined into multilingual excerpts, so that up to five
    # of them fit the byte Transformer's context without truncating a language.
    by_split: dict[str, dict[str, list[dict]]] = {
        split: {language: [] for language in languages}
        for split in ("train", "validation", "test")
    }
    mixable: dict[str, dict[str, list[dict]]] = {
        split: {language: [] for language in languages}
        for split in ("train", "validation", "test")
    }
    group_columns = {}
    train_only_kept = {language: 0 for language in languages}
    train_only_dropped = {language: 0 for language in languages}
    for language in languages:
        path = paths[language]
        entry = privacy_languages[language]
        if entry.get("file") != path.name:
            raise ValueError(language + ": privacy manifest points to a different Parquet")
        table = pq.read_table(path)
        extra = input_dir.parent / "extra" / path.name
        if input_dir.name == "data" and extra.is_file():      # published in two files: main and extra set
            table = pa.concat_tables([table, pq.read_table(extra)], promote_options="default")
            table = table.sort_by("id")
        if table.num_rows != int(entry.get("output_rows", -1)):
            raise ValueError(language + ": Parquet row count does not match privacy manifest")
        # The manifest describes the file before publication split it: then check the rows themselves.
        if file_sha256(path) != entry.get("output_sha256") and (
                "removed_ids" not in entry or set(entry["removed_ids"]) & set(table.column("id").to_pylist())):
            raise ValueError(language + ": Parquet checksum does not match privacy manifest")
        names = set(table.schema.names)
        if not {"sentence", "id", "lang"} <= names:
            raise ValueError(language + ": Parquet must contain sentence, id and lang")
        group_col = next((name for name in
                          ("split_group_id", "group_id", "source_document_id", "document_id")
                          if name in names), None)
        group_columns[language] = group_col
        source_col = "source" if "source" in names else None
        pool_col = "selection_pool" if "selection_pool" in names else None
        columns = (["sentence", "id", "lang"] + ([group_col] if group_col else [])
                   + ([source_col] if source_col else []) + ([pool_col] if pool_col else []))
        for batch in table.select(columns).to_batches(max_chunksize=8192):
            values = {name: batch.column(i).to_pylist() for i, name in enumerate(columns)}
            for i, (sentence, row_id, row_lang) in enumerate(
                    zip(values["sentence"], values["id"], values["lang"])):
                if row_lang != language:
                    raise ValueError(language + ": mismatched language label " + repr(row_lang))
                if not isinstance(sentence, str) or not sentence.strip() or row_id is None:
                    raise ValueError(language + ": empty sentence or missing stable row ID")
                sentence = sentence.strip()
                group = values[group_col][i] if group_col else None
                key = str(group) if group is not None else language + ":" + str(row_id)
                split = split_for(key, str(split_cfg["seed"]), validation, test_fraction)
                if pool_col and values[pool_col][i] in TRAIN_ONLY_POOLS:
                    # Extra rows train only; one whose document belongs to validation or test
                    # is left out, so the frozen splits gain nothing and share no document.
                    if split != "train":
                        train_only_dropped[language] += 1
                        continue
                    train_only_kept[language] += 1
                row = {"text": sentence, "language": language, "id": str(row_id),
                       "source": str(values[source_col][i]) if source_col else ""}
                by_split[split][language].append(row)
                if is_mixable(sentence, min_chars, max_chars, max_sentence_bytes):
                    mixable[split][language].append(row)

    monolingual_rows = []
    for split, language_rows in by_split.items():
        for language in languages:
            for row in language_rows[language]:
                labels = [0] * len(classes)
                labels[language_index[language]] = 1
                monolingual_rows.append({
                    "id": row["id"], "text": row["text"], "split": split,
                    "languages": [language], "labels": labels,
                    "source_ids": [row["id"]], "language_count": 1,
                    "source": row["source"],
                })

    out_of_scope_manifest = None
    if out_of_scope_dir:
        oos = out_of_scope_config(cfg)
        # With a newer set for training, this folder is the validation and test already in use: kept whole.
        fixed = shaping and shaping.get("train_out_of_scope")
        out_of_scope_manifest, oos_rows = load_out_of_scope(
            Path(out_of_scope_dir), oos["splits"], classes, None if fixed else oos["languages"])
        for split in ("train", "validation", "test"):
            mixable[split][OTHER] = []
        for row in oos_rows:
            masked = row.pop("masked")
            monolingual_rows.append(row)
            # Masked rows stay out of mixes: a mix label cannot carry the ignore value.
            if not masked and is_mixable(row["text"], min_chars, max_chars, max_sentence_bytes):
                mixable[row["split"]][OTHER].append({"text": row["text"], "language": OTHER,
                                                     "id": row["id"], "source": row["source"]})
    shaping_report = None
    if shaping:
        monolingual_rows, length_test, shaping_report = shaped(monolingual_rows, out_of_scope_dir, shaping, cfg, classes)
    augmentation_counts = {}
    if cfg["training"].get("augmentation"):
        augmented, augmentation_counts = augment(monolingual_rows, classes, cfg["training"]["augmentation"])
        monolingual_rows.extend(augmented)

    seed = int(builder["seed"])
    target_per_language = int(builder["mixtures_per_language_per_split"])
    shares = {int(k): float(v) for k, v in builder["language_count_shares"].items()}
    if set(shares) != {2, 3, 4, 5} or any(v <= 0 for v in shares.values()):
        raise ValueError("Builder must configure positive shares for exactly 2, 3, 4 and 5 languages")
    if abs(sum(shares.values()) - 1.0) > 1e-9:
        raise ValueError("Multilingual cardinality shares must sum to 1.0")
    mixture_rows: dict[int, list[dict]] = {k: [] for k in shares}
    counts = per_anchor_counts(target_per_language, shares)
    for split in ("train", "validation", "test"):
        rng = random.Random(seed + {"train": 0, "validation": 1, "test": 2}[split])
        for row in make_mixtures(mixable[split], classes, counts, rng,
                                 split=split, seed_tag=str(seed)):
            mixture_rows[row["language_count"]].append(row)

    shared_report = None
    if shared_labels.enabled(cfg):
        monolingual_rows, shared_report = shared_labels.apply(monolingual_rows, classes, cfg["training"]["shared_labels"])

    monolingual_path = output_dir / "monolingual.parquet"
    for row in monolingual_rows:                       # working columns
        for name in ("code", "origin", "band", "made"):
            row.pop(name, None)
    _write_parquet(monolingual_path, monolingual_rows)
    outputs = {"monolingual.parquet": {
        "rows": len(monolingual_rows), "sha256": file_sha256(monolingual_path)
    }}
    if shaping:
        path = output_dir / "length-test.parquet"
        _write_parquet(path, length_test)
        outputs[path.name] = {"rows": len(length_test), "sha256": file_sha256(path)}
    for cardinality in (2, 3, 4, 5):
        path = output_dir / ("multilingual_" + str(cardinality) + ".parquet")
        rows = mixture_rows[cardinality]
        _write_parquet(path, rows)
        outputs[path.name] = {"rows": len(rows), "sha256": file_sha256(path),
                              "by_split": {split: sum(row["split"] == split for row in rows)
                                           for split in ("train", "validation", "test")}}

    manifest = {
        "schema_version": 4,
        "status": "prepared_for_training_not_release_cleared",
        "target_type": "multi_label_language_presence_independent_sigmoid",
        "language_order": classes,
        "label_values": {"1": "present", "0": "absent", str(IGNORE): "not trained or scored"},
        "out_of_scope": None if out_of_scope_manifest is None else {
            "label": OTHER,
            "rows": out_of_scope_manifest["rows"],
            "held_out_languages": out_of_scope_manifest["held_out_languages"],
            "masks": out_of_scope_manifest["masks"],
            "fineweb2_revisions": out_of_scope_manifest["fineweb2_revisions"],
            "config_sha256": out_of_scope_manifest["config_sha256"],
        },
        "augmentation": augmentation_counts,
        "privacy_manifest_sha256": file_sha256(privacy_path),
        "even_lengths": shaping_report,
        "shared_labels": shared_report,
        "split_policy": {
            "seed": split_cfg["seed"], "validation_fraction": validation,
            "test_fraction": test_fraction,
            "group_columns_by_language": group_columns,
            "method": "deterministic SHA-256 source-group assignment before synthesis",
            "train_only_pool": {
                "pool": list(TRAIN_ONLY_POOLS),
                "rule": "kept only where the source group falls in train; left out otherwise",
                "kept_by_language": {k: v for k, v in train_only_kept.items() if v or train_only_dropped[k]},
                "left_out_by_language": {k: v for k, v in train_only_dropped.items() if v or train_only_kept[k]},
            },
        },
        "builder": {
            "seed": seed, "minimum_sentence_characters": min_chars,
            "maximum_sentence_characters": max_chars,
            "maximum_sentence_utf8_bytes": max_sentence_bytes,
            "maximum_excerpt_utf8_bytes": int(cfg["training"]["max_bytes"]) - 1,
            "mixtures_per_language_per_split": target_per_language,
            "language_count_shares": {str(k): v for k, v in shares.items()},
            "mixing": "one complete short sentence per included language; randomized order",
            "monolingual": "every privacy-treated sentence; length bounds apply only to mixture components",
        },
        "outputs": outputs,
        "monolingual_rows_by_split": {
            split: sum(row["split"] == split for row in monolingual_rows)
            for split in ("train", "validation", "test")
        },
    }
    (output_dir / "dataset-manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    return manifest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input-dir", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--config", type=Path)
    parser.add_argument("--out-of-scope-dir", type=Path,
                        help="Assembled out-of-scope set; adds the 'other' presence column")
    parser.add_argument("--even-lengths", action="store_true",
                        help="Same spread of text lengths in every language (config/text-lengths.toml); adds length-test.parquet")
    parser.add_argument("--long-texts", type=Path, help="With --even-lengths: folder of corpus/acquire_long_texts.py")
    parser.add_argument("--sentence-check", type=Path, help="With --even-lengths: JSON of corpus/check_published_sentences.py")
    parser.add_argument("--train-out-of-scope-dir", type=Path,
                        help="With --even-lengths: newer out-of-scope set, used for training rows only")
    parser.add_argument("--keep-out-of-scope", nargs="*", default=[],
                        help="Languages whose training rows still come from --out-of-scope-dir")
    args = parser.parse_args()
    shaping = {"long_texts": args.long_texts, "sentence_check": args.sentence_check,
               "train_out_of_scope": args.train_out_of_scope_dir, "keep_out_of_scope": args.keep_out_of_scope} if args.even_lengths else None
    result = prepare(args.input_dir, args.output_dir, args.config, args.out_of_scope_dir, shaping)
    print(json.dumps({name: value["rows"] for name, value in result["outputs"].items()},
                     indent=2))


if __name__ == "__main__":
    main()
