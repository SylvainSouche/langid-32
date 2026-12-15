import json
import random
import subprocess
import sys
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq

from langid32.common.out_of_scope import (
    inject_names, is_latin_with_diacritics, load_config, load_names, name_only_fragment,
    plausible_sentence, split_names, split_sentences, strip_diacritics,
)
from langid32.common.settings import load_config as load_main_config

ROOT = Path(__file__).resolve().parents[2]


def test_out_of_scope_config_is_consistent_with_the_34_languages():
    config = load_config()
    in_scope = set(load_main_config()["project"]["languages"])
    codes = config["languages"]
    assert len(codes) >= 80
    for code, entry in codes.items():
        assert "_" in code and code.split("_")[0] not in in_scope, code
        assert set(entry["mask"]) <= in_scope, code
        assert set(entry["near"]) <= in_scope, code
    held = [c for c, e in codes.items() if e["held_out"]]
    # Round 4: a neighbour counted as a false positive for an in-scope language must be
    # trained, so only distant languages (no near in-scope language) stay held out.
    assert held and {codes[c]["group"] for c in held} == {"distant"}
    assert not any(codes[c]["near"] for c in held)


def test_sentence_helpers():
    assert split_sentences("- First sentence here. Second one!\n• Third line") == [
        "First sentence here.", "Second one!", "Third line"]
    assert plausible_sentence("A perfectly ordinary sentence of text.", 20, 300)
    assert not plausible_sentence("||| 12345 678 |||", 5, 300)
    assert strip_diacritics("Þingvellir, Guðrún, Łódź, Ærø") == "Thingvellir, Gudrun, Lodz, Aero"
    assert is_latin_with_diacritics("Příliš žluťoučký kůň") and not is_latin_with_diacritics("Москва")


def test_names_split_and_augmentations_are_deterministic():
    names = load_names()
    parts = split_names(names, "seed")
    assert parts["train"] and parts["evaluation"]
    assert not set(parts["train"]) & set(parts["evaluation"])
    assert name_only_fragment(names, random.Random(1)) == name_only_fragment(names, random.Random(1))
    text = inject_names("Dette er en helt vanlig setning.", ["Þingvellir"], random.Random(3))
    assert "Þingvellir" in text and "vanlig setning" in text


def test_assemble_writes_manifest_and_checks_hashes(tmp_path):
    chunk = tmp_path / "chunk"
    chunk.mkdir()
    rows = [{"sentence": "Hetta er ein setningur.", "id": "oos:fao_Latn:1", "lang": "other",
             "oos_language": "fao_Latn", "group_id": "fao_Latn:d1", "source": "fineweb2:fao_Latn",
             "held_out": False, "mask": [], "glotlid_probability": 0.9}]
    path = chunk / "fao_Latn.parquet"
    pq.write_table(pa.Table.from_pylist(rows), path)
    import hashlib
    report = {"language": "fao_Latn", "group": "neighbour", "held_out": False, "mask": [], "near": ["is"],
              "target": 4000, "rows": 1, "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
              "short_of_target": True, "fineweb2_revision": "r", "glotlid_revision": "g",
              "candidates": 5, "reasons": {"accepted": 5, "plain_is": 4}}
    (chunk / "fao_Latn.json").write_text(json.dumps(report))
    out = tmp_path / "out"
    result = subprocess.run([sys.executable, str(ROOT / "corpus/acquire_out_of_scope.py"), "assemble",
                             "--inputs", str(chunk), "--out", str(out), "--allow-missing"],
                            capture_output=True, text=True)
    assert result.returncode == 0, result.stderr
    manifest = json.loads((out / "out-of-scope-manifest.json").read_text())
    assert manifest["rows"] == 1 and manifest["short_of_target"] == {"fao_Latn": "1/4000"}
    assert manifest["languages"]["fao_Latn"]["plain_text_removed"] == {"is": 4}
    assert "bos_Latn" in manifest["missing_languages"]
    strict = subprocess.run([sys.executable, str(ROOT / "corpus/acquire_out_of_scope.py"), "assemble",
                             "--inputs", str(chunk), "--out", str(tmp_path / "strict")],
                            capture_output=True, text=True)
    assert strict.returncode != 0
