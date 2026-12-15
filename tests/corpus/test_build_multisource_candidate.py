import importlib.util
import json
from pathlib import Path
from collections import Counter

from langid32.common.settings import load_config


SCRIPT = Path(__file__).resolve().parents[2] / "corpus" / "build_multisource_candidate.py"
SPEC = importlib.util.spec_from_file_location("build_multisource_candidate", SCRIPT)
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


def _row(source, language, index):
    return {
        "text": f"Distinct sentence {source} {index}",
        "language": language,
        "source": source,
        "source_release": "test",
        "group_id": f"{source}:{index}",
        "licence_id": "CC0-1.0",
        "text_origin": "test",
        "provenance": {},
    }


def test_normalization_applies_source_language_scope_and_per_source_caps(tmp_path):
    config = load_config()
    config["acquisition"]["source_language_overrides"].update({
        "temu_cc0:component_a.ca": 1,
        "temu_cc0:component_b.ca": 1,
        "fineweb2:hrv_Latn.hr": 1,
        "fineweb2.hr": 1,
    })
    source = tmp_path / "input.jsonl"
    destination = tmp_path / "normalized.jsonl"
    rows = [
        _row("fineweb2:hrv_Latn", "hr", 1),
        _row("fineweb2:cat_Latn", "ca", 2),
        _row("temu_cc0:component_a", "ca", 3),
        _row("temu_cc0:component_a", "ca", 4),
        _row("temu_cc0:component_b", "ca", 5),
        _row("temu_cc0:component_b", "ca", 6),
    ]
    source.write_text("".join(json.dumps(row) + "\n" for row in rows), encoding="utf-8")

    report = MODULE.normalize_file(source, destination, config=config)
    retained = [json.loads(line) for line in destination.read_text(encoding="utf-8").splitlines()]

    assert len(retained) == 4
    assert report["filtered_superseded_sources"] == {
        "configured_source_target_reached": 2,
    }
    assert report["source_counts"] == {"fineweb2": 2, "temu_cc0": 2}
    assert {row["provenance"]["source_original_name"] for row in retained} == {
        "fineweb2:hrv_Latn", "fineweb2:cat_Latn", "temu_cc0:component_a", "temu_cc0:component_b"
    }



def test_exact_source_identity_is_not_shared_across_source_components(tmp_path):
    config = load_config()
    config["acquisition"]["source_language_overrides"].update({
        "fineweb2:hrv_Latn.hr": 1,
        "fineweb2.hr": 1,
        "temu_cc0:component_a.ca": 1,
        "temu_cc0:component_b.ca": 1,
    })
    shared_counts = Counter()
    first_source = tmp_path / "fineweb2-component.jsonl"
    second_source = tmp_path / "fineweb2-legacy.jsonl"
    first_out = tmp_path / "first.jsonl"
    second_out = tmp_path / "second.jsonl"
    first_source.write_text(json.dumps(_row("fineweb2:hrv_Latn", "hr", 1)) + "\n", encoding="utf-8")
    second_source.write_text(json.dumps(_row("fineweb2", "hr", 2)) + "\n", encoding="utf-8")

    first = MODULE.normalize_file(first_source, first_out, config=config, source_language_counts=shared_counts)
    second = MODULE.normalize_file(second_source, second_out, config=config, source_language_counts=shared_counts)

    assert first["rows_out"] == 1
    assert second["rows_out"] == 1
    assert second["filtered_superseded_sources"] == {}



def test_input_manifest_documents_encrypted_text_retention():
    source = SCRIPT.read_text(encoding="utf-8")
    assert '"acquisition_mode": "fresh upstream acquisition in this workflow run; successful source checkpoints are AES-256-GCM encrypted"' in source
    assert "candidate text removed before artifact upload" not in source


def test_language_check_drops_before_source_quota(tmp_path):
    from langid32.corpus.language_check import LanguageCheck, scan_jsonl

    config = load_config()
    config["acquisition"]["source_language_overrides"].update({"maalfrid2026.nn": 2})
    rows = [_row("maalfrid2026", "nn", i) for i in range(4)]
    rows[0]["text"] = "Dette er en setning   skrevet på bokmål, ikke nynorsk."
    rows[1]["text"] = "Dette er ei setning skriven på nynorsk, ikkje bokmål."
    source = tmp_path / "input.jsonl"
    destination = tmp_path / "normalized.jsonl"
    source.write_text("".join(json.dumps(row) + "\n" for row in rows), encoding="utf-8")
    answer = lambda texts: ["nb" if "skrevet" in t else None for t in texts]
    check = LanguageCheck({"languages": ["nb", "nn"]},
                          detectors={n: answer for n in ("glotlid-v4", "openlid-v3", "slide-fast")})

    drops = scan_jsonl(check, [source], batch_size=2)
    assert list(drops.values()) == ["nb"]
    report = MODULE.normalize_file(source, destination, config=config, language_drops=drops)
    retained = [json.loads(line)["text"] for line in destination.read_text(encoding="utf-8").splitlines()]

    assert report["filtered_superseded_sources"]["language_check_nn_as_nb"] == 1
    assert not any("skrevet" in text for text in retained)
    # The dropped sentence did not use up the quota of 2: the next rows fill it.
    assert len(retained) == 2 and rows[1]["text"] in retained


def test_segment_check_drops_mixed_rows_and_matches_repaired_text(tmp_path):
    from langid32.corpus.language_check import SegmentCheck, scan_jsonl

    config = load_config()
    rows = [_row("maalfrid2026", "nn", i) for i in range(3)]
    rows[0]["text"] = "By using this site you agree to our Cookie Policy. Dette er ei setning på nynorsk her."
    # Double-decoded text: the pre-pass must key it as the build will see it, after repair.
    rows[1]["text"] = "Dette er ei lÃ¦rd setning. By using this site you agree to our Cookie Policy now."
    source = tmp_path / "input.jsonl"
    destination = tmp_path / "normalized.jsonl"
    source.write_text("".join(json.dumps(row) + "\n" for row in rows), encoding="utf-8")
    detector = lambda texts: [("en", 0.99) if "Cookie" in t else ("nn", 0.99) for t in texts]
    check = SegmentCheck({"min_words": 5}, config["project"]["languages"],
                         detectors={"glotlid-v4": detector, "openlid-v3": detector})

    drops = scan_jsonl([check], [source])
    assert sorted(drops.values()) == ["segment:en", "segment:en"]
    report = MODULE.normalize_file(source, destination, config=config, language_drops=drops)
    retained = [json.loads(line)["text"] for line in destination.read_text(encoding="utf-8").splitlines()]
    assert report["filtered_superseded_sources"]["segment_check_nn_with_en"] == 2
    assert not any("Cookie" in text for text in retained)


def test_whole_sentence_check_drops_short_rows_in_another_language(tmp_path):
    from langid32.corpus.language_check import WHOLE_DETECTORS, WholeSentenceCheck, scan_jsonl

    config = load_config()
    rows = [_row("maalfrid2026", "nn", i) for i in range(2)]
    rows[0]["text"] = "The user has read and accepted the terms."
    source, destination = tmp_path / "input.jsonl", tmp_path / "normalized.jsonl"
    source.write_text("".join(json.dumps(row) + "\n" for row in rows), encoding="utf-8")
    detector = lambda texts: [("en", 0.6) if "terms" in t else ("nn", 0.99) for t in texts]
    check = WholeSentenceCheck({}, config["project"]["languages"], detectors=dict.fromkeys(WHOLE_DETECTORS, detector))

    drops = scan_jsonl(check, [source])
    assert list(drops.values()) == ["whole:en"]
    report = MODULE.normalize_file(source, destination, config=config, language_drops=drops)
    assert report["filtered_superseded_sources"]["whole_sentence_check_nn_as_en"] == 1
    assert "accepted the terms" not in destination.read_text(encoding="utf-8")
