import pytest

from langid32.common.settings import acquisition_target, language_target, load_config, validate_jql_policy


def test_central_config_has_34_unique_target_languages():
    config = load_config()
    languages = config["project"]["languages"]
    assert len(languages) == 34
    assert len(set(languages)) == len(languages)


def test_source_and_language_overrides_are_explicit_and_inherit_defaults():
    config = load_config()
    assert acquisition_target(config, "leipzig_news", "hr") == 20000
    assert acquisition_target(config, "fineweb2:hrv_Latn", "hr") == 20000
    config["acquisition"]["source_language_overrides"]["fineweb2.hr"] = 12345
    assert acquisition_target(config, "fineweb2:hrv_Latn", "hr") == 12345
    assert acquisition_target(config, "macocu_hr_2.0", "hr") == 20000
    assert acquisition_target(config, "parlamint_is", "is") == 20000
    assert acquisition_target(config, "greynir_copper", "is") == 20000
    assert acquisition_target(config, "greynir_silver", "is") == 20000
    assert acquisition_target(config, "gaois_irish_legislation", "ga") == 20000
    with pytest.raises(ValueError):
        acquisition_target(config, "greynir_gold_dev_test", "is")
    assert acquisition_target(config, "fineweb2:cat_Latn", "ca") == 20000
    assert acquisition_target(config, "fineweb", "en") == 20000
    with pytest.raises(ValueError):
        acquisition_target(config, "unregistered_source", "hr")
    config["acquisition"]["source_language_overrides"]["leipzig_news.hr"] = 12345
    assert acquisition_target(config, "leipzig_news", "hr") == 12345
    assert language_target(config, "is") == 30000


def test_approved_source_scopes_and_two_pool_final_selection_policy():
    config = load_config()
    assert all("languages" not in rule for rule in config["acquisition"]["source_rules"].values())
    assert config["acquisition"]["first_pass_target_per_source_language"] == 20000
    assert config["candidate"]["final_selection_status"] == "approved_two_pool_random_selection"
    assert config["candidate"]["selection"]["first_pool_per_language"] == 15000
    assert config["candidate"]["selection"]["second_pool_per_language"] == 15000
    assert language_target(config, "fr") == 30000
    assert config["candidate"]["source_balance"]["enabled"] is False
    assert config["jql"]["consensus_disagreement_penalty"] == 0.5
    assert config["jql"]["embedder_model"] == "Snowflake/snowflake-arctic-embed-m-v2.0"
    assert config["jql"]["head_repository"] == "JQL-AI/JQL-Edu-Heads"
    assert set(config["jql"]["head_checkpoints"]) == {"gemma", "mistral", "llama"}
    assert config["jql"]["score_decimal_places"] == 6
    assert config["jql"]["prune_bottom_quantile"] == 0.25
    assert config["jql"]["pruning_scope"] == "global_all_languages_after_full_corpus_normalization"
    assert config["jql"]["final_selection_requires_user_approval"] is True
    assert config["quality"]["initial_capitalization"] == "record_flag_only"
    assert config["quality"]["terminal_punctuation"] == "record_flag_only"

def test_jql_contract_is_locked_to_full_pool_global_quartile_and_separate_selection():
    config = load_config()
    assert config["jql"]["assessment_all_candidate_rows"] is True
    assert config["jql"]["assessment_sample_per_language"] == 0
    assert config["jql"]["max_rows"] == 0
    assert config["jql"]["judges"] == ["gemma", "mistral", "llama"]
    assert config["jql"]["out_of_training_languages"] == ["ar", "ja", "ko", "zh", "nb", "nn"]
    assert config["jql"]["prune_bottom_quantile"] == 0.25
    assert config["jql"]["max_seconds"] == 3600
    assert config["jql"]["assessment_batch_size"] == 2000
    assert config["jql"]["shard_batch_rows"] == 8192
    assert config["jql"]["inference_batch_size"] == 8
    assert config["jql"]["inference_dtype"] == "bfloat16"
    assert config["jql"]["python_version"] == "3.11"
    assert config["jql"]["torch_version"] == "2.6.0"
    assert config["jql"]["transformers_version"] == "4.44.2"
    assert config["jql"]["huggingface_hub_version"] == "0.26.5"
    assert config["jql"]["shard_count"] == 8
    assert config["jql"]["max_parallel_shards"] == 4
    assert config["jql"]["job_timeout_minutes"] == 360
    assert config["jql"]["upload_buffer_minutes"] == 10
    assert config["candidate"]["source_balance"]["preferred_share"] == 0.30
    assert config["candidate"]["source_balance"]["hard_max_share"] == 0.50


def test_jql_policy_rejects_sampling_and_per_language_pruning():
    config = load_config()
    config["jql"]["assessment_all_candidate_rows"] = False
    with pytest.raises(ValueError, match="assess every"):
        validate_jql_policy(config)
    config = load_config()
    config["jql"]["prune_bottom_quantile"] = 0.20
    with pytest.raises(ValueError, match="global bottom 25"):
        validate_jql_policy(config)


def test_jql_policy_rejects_automatic_final_selection():
    config = load_config()
    config["candidate"]["source_balance"]["enabled"] = True
    with pytest.raises(ValueError, match="stays disabled"):
        validate_jql_policy(config)


def test_fineweb2_retry_policy_is_bounded_and_configured():
    config = load_config()
    execution = config["execution"]
    assert execution["fineweb2_rowgroup_retry_attempts"] == 8
    assert execution["fineweb2_rowgroup_retry_base_seconds"] == 5
    assert execution["fineweb2_rowgroup_retry_max_seconds"] == 120


def test_common_voice_has_no_configured_language_allowlist():
    config = load_config()
    assert "languages" not in config["acquisition"]["source_rules"]["common_voice_v22"]
    for language in config["project"]["languages"]:
        assert acquisition_target(config, "common_voice_v22", language) == 20000


def test_debug_profile_uses_small_source_and_language_targets():
    from pathlib import Path

    debug_path = Path(__file__).resolve().parents[2] / "config/langid32-debug.toml"
    debug = load_config(debug_path)
    assert debug["profile"]["name"] == "debug"
    assert debug["candidate"]["selection"]["first_pool_per_language"] == 1000
    assert debug["candidate"]["selection"]["second_pool_per_language"] == 1000
    assert debug["acquisition"]["first_pass_target_per_source_language"] == 200
    for source, rule in debug["acquisition"]["source_rules"].items():
        if not rule.get("exclude", False):
            assert rule.get("target", 200) == 200, source
    assert acquisition_target(debug, "gaois_irish_legislation", "ga") == 200
    assert language_target(debug, "is") == 2000


def test_release_40k_profile_is_release_with_more_data():
    from pathlib import Path

    root = Path(__file__).resolve().parents[2]
    big = load_config(root / "config/langid32-40k.toml")
    release = load_config(root / "config/langid32.toml")
    assert big["profile"]["name"] == "release-40k"
    assert big["acquisition"]["first_pass_target_per_source_language"] == 30000
    for source, rule in big["acquisition"]["source_rules"].items():
        if not rule.get("exclude", False):
            assert rule.get("target", 30000) == 30000, source
    assert acquisition_target(big, "gaois_irish_legislation", "ga") == 30000
    selection = big["candidate"]["selection"]
    assert (selection["first_pool_per_language"], selection["second_pool_per_language"]) == (20000, 20000)
    assert selection["train_extra"]["languages"]["nb"] == 20000      # config/near-languages.toml
    assert "fr" not in selection["train_extra"]["languages"]
    # Everything else is release's.
    assert big["jql"] == release["jql"] and big["project"] == release["project"]
    assert big["candidate"]["splits"] == release["candidate"]["splits"]
    assert big["execution"] == release["execution"]


def test_test_profile_uses_small_source_targets_and_debug_jql_runtime():
    from pathlib import Path

    root = Path(__file__).resolve().parents[2]
    test = load_config(root / "config/langid32-test.toml")
    debug = load_config(root / "config/langid32-debug.toml")
    assert test["profile"]["name"] == "test"
    assert test["candidate"]["selection"]["first_pool_per_language"] == 300
    assert test["candidate"]["selection"]["second_pool_per_language"] == 300
    assert test["acquisition"]["first_pass_target_per_source_language"] == 200
    for source, rule in test["acquisition"]["source_rules"].items():
        if not rule.get("exclude", False):
            assert rule.get("target", 200) == 200, source
    assert test["acquisition"]["source_rules"]["waiting_sources"]["minimum_retained_records"] == 1
    assert test["jql"] == debug["jql"]
    assert test["project"]["languages"] == debug["project"]["languages"]
    assert acquisition_target(test, "gaois_irish_legislation", "ga") == 200
    assert language_target(test, "is") == 600
    full = load_config(root / "config/langid32-40k.toml")      # a trial runs the checks of a full build
    for check in ("language_check", "segment_check", "whole_sentence_check"):
        assert test["acquisition"][check] == full["acquisition"][check]


def test_training_routes_are_centrally_configured_and_profile_consistent():
    from pathlib import Path
    from langid32.common.settings import load_config, validate_training_policy

    root = Path(__file__).resolve().parents[2]
    release = load_config(root / "config/langid32.toml")
    debug = load_config(root / "config/langid32-debug.toml")
    test = load_config(root / "config/langid32-test.toml")
    routes = ("a1", "a2", "b", "b1", "b2")
    for profile in (release, debug, test):
        assert set(profile["training"]["routes"]) == set(routes)
    assert [release["training"]["routes"][r]["max_epochs"] for r in routes] == [20, 30, 30, 30, 30]
    assert [debug["training"]["routes"][r]["max_epochs"] for r in routes] == [3, 3, 3, 3, 3]
    assert [test["training"]["routes"][r]["max_epochs"] for r in routes] == [1, 1, 1, 1, 1]
    # B1 and B2 differ from B only in the model: same training settings.
    for variant in ("b1", "b2"):
        for key in ("learning_rate", "batch_size", "schedule", "warmup_steps", "max_batch_bytes", "dropout",
                    "mixed_precision"):
            assert release["training"]["routes"][variant][key] == release["training"]["routes"]["b"][key]
    assert release["training"]["stopping"] == {"metric": "validation_loss", "patience": 3, "min_delta": 0.001, "loss_min_relative_delta": 0.002}
    assert release["training"]["mixing"] == {"fresh_each_epoch": True, "epoch_share": 0.30}
    assert "thresholds" not in release["training"]     # the decision rule is fixed
    assert release["training"]["max_train_sentences_per_language"] == 0
    assert release["evaluation"]["targets"]["detection_rate_min"] == 0.99
    assert release["evaluation"]["targets"]["false_positive_rate_max"] == 0.001
    assert release["training"]["max_bytes"] == 512
    assert release["training"]["multilingual_builder"]["max_sentence_utf8_bytes"] == 80
    assert release["training"]["multilingual_builder"]["language_count_shares"] == {
        "2": 0.50, "3": 0.30, "4": 0.15, "5": 0.05
    }
    assert release["training"]["multilingual_builder"]["mixtures_per_language_per_split"] == 1000
    assert debug["training"]["multilingual_builder"]["mixtures_per_language_per_split"] == 100
    assert test["training"]["multilingual_builder"]["mixtures_per_language_per_split"] == 10
    without_epochs = lambda cfg: {r: {k: v for k, v in c.items() if k != "max_epochs"}
                                  for r, c in cfg["training"]["routes"].items()}
    assert without_epochs(release) == without_epochs(debug) == without_epochs(test)
    assert release["evaluation"] == debug["evaluation"] == test["evaluation"]
    invalid = dict(release)
    invalid["training"] = dict(release["training"])
    invalid["training"]["routes"] = {"a1": {}, "a2": {}}
    with pytest.raises(ValueError, match="must configure the A1, A2 and B routes"):
        validate_training_policy(invalid)
