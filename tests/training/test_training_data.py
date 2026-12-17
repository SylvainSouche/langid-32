import hashlib
import json

import pyarrow as pa
import pyarrow.parquet as pq
import pytest

from langid32.common.settings import load_config
from langid32.training.training_data import prepare, split_for


def test_split_assignment_is_deterministic():
    assert split_for("doc-1", "seed", .1, .1) == split_for("doc-1", "seed", .1, .1)


def test_prepare_requires_privacy_manifest(tmp_path):
    with pytest.raises(ValueError, match="post-treatment-manifest"):
        prepare(tmp_path, tmp_path / "out")


def test_builder_writes_monolingual_and_four_multilingual_parquets(tmp_path):
    from pathlib import Path
    from langid32.common.settings import load_config

    config = load_config()
    languages = config["project"]["languages"]
    source = tmp_path / "input"
    source.mkdir()
    manifest = {"language_count": len(languages),
                "policy": {"action": "remove complete rows"}, "languages": {}}
    for lang in languages:
        rows = [{"sentence": f"This is a sufficiently long example sentence for {lang} number {i}.",
                 "id": f"{lang}-{i}", "lang": lang,
                 "group_id": f"{lang}-doc-{i // 2}"} for i in range(100)]
        path = source / f"{lang}.parquet"
        pq.write_table(pa.Table.from_pylist(rows), path)
        manifest["languages"][lang] = {
            "file": path.name, "output_rows": len(rows),
            "output_sha256": hashlib.sha256(path.read_bytes()).hexdigest()}
    (source / "post-treatment-manifest.json").write_text(json.dumps(manifest))
    output = tmp_path / "prepared"
    result = prepare(source, output, Path("config/langid32.toml"))
    assert set(result["outputs"]) == {
        "monolingual.parquet", "multilingual_2.parquet",
        "multilingual_3.parquet", "multilingual_4.parquet",
        "multilingual_5.parquet"}
    for cardinality in (2, 3, 4, 5):
        table = pq.read_table(output / f"multilingual_{cardinality}.parquet")
        assert table.num_rows > 0
        assert set(table.column("language_count").to_pylist()) == {cardinality}
        assert all(len(text.encode("utf-8")) <= 5 * 80 + 4
                   for text in table.column("text").to_pylist())
        for labels in table.column("labels").to_pylist():
            assert sum(labels) == cardinality
    monolingual = pq.read_table(output / "monolingual.parquet")
    # 0 = name-only fragments (no language present), 1 = one language.
    assert set(monolingual.column("language_count").to_pylist()) == {0, 1}
    assert all(len(row) == len(languages) for row in monolingual.column("labels").to_pylist())
    sources = set(monolingual.column("source").to_pylist())
    assert {"names_only", "names_injected"} <= sources




def test_long_and_short_sentences_stay_monolingual_but_never_enter_mixtures(tmp_path):
    from pathlib import Path
    from langid32.common.settings import load_config

    languages = load_config()["project"]["languages"]
    source = tmp_path / "input"
    source.mkdir()
    manifest = {"language_count": len(languages),
                "policy": {"action": "remove complete rows"}, "languages": {}}
    long_text = "Ελληνικό κείμενο αρκετά μεγάλο ώστε να ξεπερνά το όριο των byte. "
    for lang in languages:
        rows = [{"sentence": f"Short mixable example sentence {lang} {i}.", "id": f"{lang}-{i}",
                 "lang": lang} for i in range(60)]
        rows.append({"sentence": long_text * 3, "id": f"{lang}-long", "lang": lang})
        rows.append({"sentence": "Hi.", "id": f"{lang}-tiny", "lang": lang})
        path = source / f"{lang}.parquet"
        pq.write_table(pa.Table.from_pylist(rows), path)
        manifest["languages"][lang] = {
            "file": path.name, "output_rows": len(rows),
            "output_sha256": hashlib.sha256(path.read_bytes()).hexdigest()}
    (source / "post-treatment-manifest.json").write_text(json.dumps(manifest))
    output = tmp_path / "prepared"
    prepare(source, output, Path("config/langid32.toml"))

    mono_ids = set(pq.read_table(output / "monolingual.parquet").column("id").to_pylist())
    assert {f"{lang}-long" for lang in languages} <= mono_ids
    assert {f"{lang}-tiny" for lang in languages} <= mono_ids
    for cardinality in (2, 3, 4, 5):
        for ids in pq.read_table(output / f"multilingual_{cardinality}.parquet").column("source_ids").to_pylist():
            assert not any(i.endswith(("-long", "-tiny")) for i in ids)


def _fake_corpus(tmp_path, languages):
    source = tmp_path / "input"
    source.mkdir()
    manifest = {"language_count": len(languages),
                "policy": {"action": "remove complete rows"}, "languages": {}}
    for lang in languages:
        rows = [{"sentence": f"Ein ausreichend langer Beispielsatz für {lang} Nummer {i}.",
                 "id": f"{lang}-{i}", "lang": lang, "group_id": f"{lang}-doc-{i // 2}"}
                for i in range(80)]
        path = source / f"{lang}.parquet"
        pq.write_table(pa.Table.from_pylist(rows), path)
        manifest["languages"][lang] = {
            "file": path.name, "output_rows": len(rows),
            "output_sha256": hashlib.sha256(path.read_bytes()).hexdigest()}
    (source / "post-treatment-manifest.json").write_text(json.dumps(manifest))
    return source


def _fake_out_of_scope(tmp_path):
    folder = tmp_path / "oos"
    folder.mkdir()
    languages = {}
    for code, held_out, mask in (("fao_Latn", False, []), ("bos_Latn", False, ["hr"]),
                                 ("glv_Latn", True, [])):
        rows = [{"sentence": f"Setningur {code} nummar {i} er nóg langur til at verða brúktur.",
                 "id": f"oos:{code}:{i}", "lang": "other", "oos_language": code,
                 "group_id": f"{code}:doc-{i // 3}", "source": f"fineweb2:{code}",
                 "held_out": held_out, "mask": mask, "glotlid_probability": 0.99} for i in range(60)]
        path = folder / f"{code}.parquet"
        pq.write_table(pa.Table.from_pylist(rows), path)
        languages[code] = {"file": path.name, "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
                           "mask": mask, "held_out": held_out}
    (folder / "out-of-scope-manifest.json").write_text(json.dumps({
        "rows": 180, "held_out_languages": ["glv_Latn"], "masks": {"bos_Latn": ["hr"]},
        "fineweb2_revisions": ["x"], "config_sha256": "y", "languages": languages}))
    return folder


def test_out_of_scope_adds_other_column_masks_and_held_out_languages(tmp_path):
    from pathlib import Path
    from langid32.common.settings import load_config

    languages = load_config()["project"]["languages"]
    source = _fake_corpus(tmp_path, languages)
    output = tmp_path / "prepared"
    manifest = prepare(source, output, Path("config/langid32-test.toml"), _fake_out_of_scope(tmp_path))
    classes = manifest["language_order"]
    assert classes == languages + ["other"]
    other, hr = classes.index("other"), classes.index("hr")
    mono = pq.read_table(output / "monolingual.parquet").to_pylist()
    oos = [r for r in mono if r["source"].startswith("oos")]
    assert len(oos) == 180 and all(r["labels"][other] == 1 for r in oos)
    bosnian = [r for r in oos if r["source"] == "oos:bos_Latn"]
    assert all(r["labels"][hr] == -1 and r["language_count"] == 1 for r in bosnian)
    held = [r for r in oos if r["source"] == "oos-heldout:glv_Latn"]
    assert held and {r["split"] for r in held} == {"test"}
    for cardinality in (2, 3, 4, 5):
        for row in pq.read_table(output / f"multilingual_{cardinality}.parquet").to_pylist():
            assert -1 not in row["labels"]                     # masked rows are never mixed
            assert not any("bos_Latn" in i for i in row["source_ids"])
            if row["split"] != "test":
                assert not any("glv_Latn" in i for i in row["source_ids"])


def test_a_larger_other_language_does_not_weigh_more_in_the_test(tmp_path):
    from langid32.training.training_data import load_out_of_scope

    folder = _fake_out_of_scope(tmp_path)
    splits = {"seed": "s", "validation_fraction": 0.3, "test_fraction": 0.3}
    count = lambda rows, split: sum(r["split"] == split and r["source"] == "oos:fao_Latn" for r in rows)  # noqa: E731
    _, free = load_out_of_scope(folder, splits, ["hr", "other"])
    _, capped = load_out_of_scope(folder, splits, ["hr", "other"], {"fao_Latn": {"tested": 6}})
    assert count(free, "test") > 6 and count(free, "validation") > 6
    assert count(capped, "test") == count(capped, "validation") == 6
    assert count(capped, "train") == count(free, "train")        # left out, never moved to training
    assert {r["id"] for r in capped} <= {r["id"] for r in free}


def test_masked_loss_and_metrics_ignore_minus_one():
    import numpy as np
    import torch
    from langid32.common.metrics import macro_f1, report
    from langid32.training.train import masked_bce

    logits = torch.tensor([[5.0, -5.0], [5.0, 5.0]])
    target = torch.tensor([[1.0, 0.0], [1.0, -1.0]])
    clean = torch.nn.functional.binary_cross_entropy_with_logits(logits[:, :1], target[:, :1])
    assert masked_bce(logits, target) < 0.01 and masked_bce(logits, target) >= clean / 2
    scores = np.array([[0.9, 0.95], [0.9, 0.1], [0.1, 0.9]], dtype=np.float32)
    labels = np.array([[1, -1], [1, 0], [0, 1]], dtype=np.int8)
    named = scores >= 0.5                # the masked 0.95 is not a false alarm
    assert macro_f1(named, labels) == 1.0
    result = report(scores, labels, named, ["a", "b"], np.array([60, 60, 60]),
                    ["s", "s", "s"], {"targets": {}})
    assert result["per_language"]["b"]["false_positive_rate"] == 0.0
    assert result["single_language_exact_match"] == 1.0


@pytest.mark.parametrize("pool", ["third_train_extra", "extra"])
def test_train_only_pool_never_enters_validation_or_test(tmp_path, pool):
    from pathlib import Path
    from langid32.common.settings import load_config

    config = load_config()
    languages = config["project"]["languages"]
    seed = str(config["candidate"]["splits"]["seed"])
    source = tmp_path / "input"
    source.mkdir()
    manifest = {"language_count": len(languages),
                "policy": {"action": "remove complete rows"}, "languages": {}}
    for lang in languages:
        rows = [{"sentence": f"This is a sufficiently long example sentence for {lang} number {i}.",
                 "id": f"{lang}-{i}", "lang": lang, "group_id": f"{lang}-doc-{i}",
                 "selection_pool": pool if i >= 60 else "first_balanced"}
                for i in range(100)]
        path = source / f"{lang}.parquet"
        pq.write_table(pa.Table.from_pylist(rows), path)
        manifest["languages"][lang] = {
            "file": path.name, "output_rows": len(rows),
            "output_sha256": hashlib.sha256(path.read_bytes()).hexdigest()}
    (source / "post-treatment-manifest.json").write_text(json.dumps(manifest))
    result = prepare(source, tmp_path / "prepared", Path("config/langid32.toml"))
    mono = pq.read_table(tmp_path / "prepared" / "monolingual.parquet").to_pylist()
    extra = [r for r in mono if r["source_ids"] and int(r["source_ids"][0].rsplit("-", 1)[1]) >= 60
             and r["source"] not in ("names_injected", "diacritics_stripped")]
    assert extra and {r["split"] for r in extra} == {"train"}
    nl = languages[0]
    expected_kept = sum(split_for(f"{nl}-doc-{i}", seed, .1, .1) == "train" for i in range(60, 100))
    policy = result["split_policy"]["train_only_pool"]
    assert policy["kept_by_language"][nl] == expected_kept
    assert policy["left_out_by_language"][nl] == 40 - expected_kept


def test_reads_a_dataset_as_published_in_two_files(tmp_path):
    """data/ and extra/ together are the file the privacy manifest describes."""
    languages = load_config()["project"]["languages"]
    (tmp_path / "data").mkdir()
    (tmp_path / "extra").mkdir()
    entries = {}
    for language in languages:
        rows = [{"id": f"{language}-{i}", "lang": language, "sentence": f"Sentence number {i} in {language}", "source": "s",
                 "selection_pool": "extra" if i % 4 == 0 else "first"} for i in range(200)]
        for folder, extra in (("data", False), ("extra", True)):
            pq.write_table(pa.Table.from_pylist([r for r in rows if (r["selection_pool"] == "extra") == extra]), tmp_path / folder / f"{language}.parquet")
        entries[language] = {"file": f"{language}.parquet", "output_rows": 200, "output_sha256": "of the file before it was split", "removed_ids": ["gone"]}
    manifest = {"language_count": len(languages), "policy": {"action": "remove"}, "languages": entries}
    path = tmp_path / "data/post-treatment-manifest.json"
    path.write_text(json.dumps(manifest))
    prepare(tmp_path / "data", tmp_path / "out")
    texts = pq.read_table(tmp_path / "out/monolingual.parquet").column("text").to_pylist()
    assert "Sentence number 1 in fr" in texts
    entries["fr"]["removed_ids"] = ["fr-3"]                # a row the privacy filter removed is back
    path.write_text(json.dumps(manifest))
    with pytest.raises(ValueError, match="fr: Parquet checksum"):
        prepare(tmp_path / "data", tmp_path / "again")
