"""Groups of near languages: one place for their sizes, followed by collection, selection and training."""
import tomllib
from pathlib import Path

import pytest

from langid32.common import near_languages
from langid32.common.out_of_scope import load_config as load_out_of_scope, target_for
from langid32.common.settings import load_config

ROOT = Path(__file__).resolve().parents[2]
GROUPS = near_languages.load_groups()


def written(tmp_path, text):
    path = tmp_path / "near.toml"
    path.write_text(text, encoding="utf-8")
    return path


def test_every_language_and_every_neighbour_has_one_group():
    config = load_out_of_scope()
    neighbours = {c for c, e in config["languages"].items() if e["group"] == "neighbour"}
    assert set(near_languages.outside(GROUPS)) == neighbours
    languages = set(load_config()["project"]["languages"])
    assert set(near_languages.ours(GROUPS)) <= languages
    for group in GROUPS.values():       # a neighbour is in the group of the language it is closest to
        for code in group["outside"]:
            assert set(config["languages"][code]["near"]) & set(group["ours"]), code


def test_sizes_reach_collection_and_selection():
    config = load_out_of_scope()
    for code, member in near_languages.outside(GROUPS).items():
        assert target_for(config, code) == member["sentences"]
        sources = config["languages"][code].get("sources")
        assert sources is None or sum(sources.values()) == member["sentences"]
    assert config["languages"]["bos_Latn"]["sources"]["fineweb2"] == 15000
    big = load_config(ROOT / "config/langid32-40k.toml")
    extra = big["candidate"]["selection"]["train_extra"]["languages"]
    assert extra["hr"] == near_languages.ours(GROUPS)["hr"] - 40000 and "fr" not in extra


def test_clusters_of_the_models_stay_within_one_group():
    for name, model in tomllib.loads((ROOT / "config/models.toml").read_text(encoding="utf-8"))["model"].items():
        for cluster in model["settings"].get("clusters", []):
            assert any(set(cluster.split(",")) <= {*g["ours"], *g["outside"]} for g in GROUPS.values()), (name, cluster)


@pytest.mark.parametrize("text, message", [
    ("[group.a.ours]\nnb = 5\n[group.b.ours]\nnb = 5\n", "two groups"),
    ("[group.a.ours]\nnb = 0\n", "positive"),
    ("[group.a.outside]\nfao_Latn = { sentences = 5, size = 6 }\n", "unknown"),
    ("[group.a.outside]\nfao_Latn = { tested = 5 }\n", "positive"),
])
def test_mistakes_are_refused(tmp_path, text, message):
    with pytest.raises(ValueError, match=message):
        near_languages.load_groups(written(tmp_path, text))


def test_a_size_under_the_profile_is_refused(tmp_path):
    groups = near_languages.load_groups(written(tmp_path, "[group.a.ours]\nnb = 100\n"))
    with pytest.raises(ValueError, match="under the profile"):
        near_languages.extra_rows(groups, 200)
