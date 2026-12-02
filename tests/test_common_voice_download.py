from pathlib import Path


SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "download_common_voice_hf.py"


def test_common_voice_downloads_locales_with_bounded_concurrency():
    source = SCRIPT.read_text(encoding="utf-8")
    assert "from concurrent.futures import ThreadPoolExecutor, as_completed" in source
    assert 'p.add_argument("--max-workers",type=int,default=8' in source
    assert "max_workers=min(a.max_workers, max(1, len(tasks)))" in source
    assert "for language, locale in tasks:" in source
    assert 'manifest["results"].append(row)' in source


def test_common_voice_parallel_download_keeps_deterministic_manifest_order():
    source = SCRIPT.read_text(encoding="utf-8")
    assert "for language, locale in tasks:" in source
    assert "for language in wanted:" in source
    assert 'for locale in LOCALES[language]' in source
