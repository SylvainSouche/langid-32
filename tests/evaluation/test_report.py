"""The benchmark report: what it reads, when a local result is outdated, and the pages it writes."""
import json

import pytest

from langid32.evaluation import benchmark, measure, report


def result(model, languages, **more):
    inside = {"rows": 10, "macro_f1": 0.9, "single_exact": 0.8, "mix2_exact": 0.5,
              "f1": {c: 0.9 for c in languages}, "false_positive_rate": {c: 0.001 for c in languages}}
    return {"fingerprint": "x", "model": model, "languages": languages, "modes": {"top1": {"in_scope": inside}}, **more}


@pytest.fixture
def results(tmp_path):
    """A results branch with one transformer, whose fingerprint is out of date."""
    path = tmp_path / "branch" / "results" / "corpus-r4" / "papluca-xlmr.json"
    path.parent.mkdir(parents=True)
    path.write_text(json.dumps(result("papluca-xlmr", ["fr", "de"])))
    return tmp_path / "branch"


def test_pages_join_both_sources(tmp_path, results):
    store = tmp_path / "store"
    same = {"papluca-xlmr": {"fixed": result("b2", ["fr", "de"])["modes"]["top1"]}}
    measure.save("b2-d224-ft", "corpus-r4", "x", result("b2", ["fr", "de", "sv"], same_languages=same), store)
    pages = report.write(tmp_path / "out", store, results)
    text = (tmp_path / "out" / "README.md").read_text()
    assert "[papluca-xlmr](models/papluca-xlmr.md) (outdated)" in text
    assert "| 2 | **[B2](models/b2-d224-ft.md)** | fixed rule | 90.0 |" in text
    assert "No result yet:" in text
    assert "German (de)" in (tmp_path / "out" / "models" / "papluca-xlmr.md").read_text()
    models = set(measure.load_local()[0]) | set(benchmark.load_registry()[0])
    assert {p.stem for p in pages} == models | {"README"}


def test_report_is_stable_and_removes_old_pages(tmp_path, results):
    out = tmp_path / "out"
    report.write(out, tmp_path / "store", results)
    first = {p: p.read_text() for p in out.rglob("*.md")}
    (out / "models" / "gone.md").write_text("old")
    report.write(out, tmp_path / "store", results)
    assert {p: p.read_text() for p in out.rglob("*.md")} == first       # no new commit without a new figure


def test_stored_results_give_complete_pages(tmp_path):
    """The figures kept in the repository: every model with a result has its details."""
    report.write(tmp_path, results=None)
    for name, entry in report.collect(measure.STORE, None).items():
        text = (tmp_path / "models" / f"{name}.md").read_text()
        assert ("## Our test" in text) == ("test-split" in entry["tests"])
        assert ("### FLORES+" in text) == ("flores" in entry["tests"])
        assert "None |" not in text and "nan" not in text


def test_stored_results_hold_no_local_path():
    for path in measure.STORE.rglob("*.json"):
        text = path.read_text(encoding="utf-8")
        assert "/Users/" not in text and "C:\\\\" not in text, path


def test_only_missing_results_are_measured(tmp_path, monkeypatch):
    root, store, calls = tmp_path / "root", tmp_path / "store", []
    (root / "data").mkdir(parents=True)
    (root / "data" / "dataset-manifest.json").write_text("{}")
    (root / "weights.pt").write_bytes(b"1")
    model = {"name": "m", "kind": "ours", "title": "M", "checkpoint": "weights.pt"}
    monkeypatch.setattr(measure, "load_local", lambda: ({"m": model}, {"prepared": "data", "known": []}))

    def run(model, test, *_):
        calls.append(test)
        if test == "flores":
            raise ValueError("gated")
        return {"checkpoint": "/Users/x", "value": 1}
    monkeypatch.setattr(measure, "run", run)
    assert measure.measure(root, {}, store=store) == ["m / flores"]     # one failure does not stop the others
    assert set(calls) == set(measure.tests_of(model, benchmark.load_registry()[1]))
    assert "checkpoint" not in measure.stored("m", "external", store)["result"]
    calls.clear()
    measure.measure(root, {}, store=store)
    assert calls == ["flores"]
    (root / "weights.pt").write_bytes(b"2")                              # new weights: everything again
    calls.clear()
    measure.measure(root, {}, store=store)
    assert len(calls) == len(measure.tests_of(model, benchmark.load_registry()[1]))


def test_best_marks_ties():
    assert report.best([0.9, 0.95001, 0.95, None]) == ["90.0", "**95.0**", "**95.0**", "–"]
    assert report.best([0.9]) == ["90.0"]


def test_checks_are_readable():
    assert report.check_name("detection_rate[hr]") == "Croatian (hr): detected"
    assert report.check_name("pair_accuracy[nb/sv]") == "Bokmål (nb) and Swedish (sv): told apart"
    assert report.check_name("false_positive_rate[other]") == "Other languages: false alarms"
    assert report.check_name("mix2_exact_set") == "Mix of 2 languages: exact answer"
    assert report.target(">= 0.9545") == "at least 95.45" and report.target("<= 0.00101") == "at most 0.101"


def test_called_croatian_reads_every_code():
    model = {"hr": {"sentences": {"top": {"hrv": 0.75, "bos": 0.25}}}, "bs": {"sentences": {"top": {"hr": 0.5}, "hr_detected": 0.25}}}
    assert report.called(model, "hr") == 0.75 and report.called(model, "bs") == 0.25


def test_a_download_that_stops_is_refused(tmp_path, monkeypatch):
    import urllib.request
    from langid32.common import baselines
    monkeypatch.setattr(baselines, "CACHE", tmp_path)
    monkeypatch.setenv("LANGID32_ALLOW_MODEL_DOWNLOAD", "1")

    def stop(url, path):
        path.write_bytes(b"12")
        return path, {"Content-Length": "4"}
    monkeypatch.setattr(urllib.request, "urlretrieve", stop)
    with pytest.raises(OSError, match="stopped at 2 of 4"):
        baselines.model_file("openlid-v3")
    assert not (tmp_path / "openlid-v3.bin").exists()


def test_models_are_never_downloaded_here(tmp_path, monkeypatch):
    import urllib.request
    import huggingface_hub
    from langid32.common import downloads
    monkeypatch.delenv("GITHUB_ACTIONS", raising=False)
    monkeypatch.delenv("LANGID32_ALLOW_MODEL_DOWNLOAD", raising=False)
    monkeypatch.setattr(urllib.request, "urlretrieve", lambda *a: pytest.fail("downloaded"))
    with pytest.raises(downloads.ModelDownloadRefused):
        downloads.url_file("https://example.org/model.bin", tmp_path / "model.bin")
    asked = {}

    def cached_only(repo, filename, **options):
        asked.update(options)
        raise huggingface_hub.errors.LocalEntryNotFoundError("not cached")
    monkeypatch.setattr(huggingface_hub, "hf_hub_download", cached_only)
    with pytest.raises(downloads.ModelDownloadRefused):
        downloads.hub_file("someone/model", "model.bin")
    assert asked["local_files_only"] is True


def test_tools_are_never_measured_here(tmp_path, monkeypatch):
    monkeypatch.setattr(measure, "load_local", lambda: ({"tool": {"name": "tool", "kind": "tool", "title": "Tool"}}, {}))
    monkeypatch.setattr(measure, "run", lambda *a, **k: pytest.fail("measured"))
    assert measure.measure(tmp_path, {}, store=tmp_path) == []
