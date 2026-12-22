"""Load the authoritative langid-32 TOML policy."""
from __future__ import annotations

import tomllib
import os
from pathlib import Path
from typing import Any

from langid32.common import near_languages

REPO_ROOT = Path(__file__).resolve().parents[3]
DEFAULT_CONFIG = REPO_ROOT / "config" / "langid32.toml"
CONFIG_ENV = "LANGID32_CONFIG"


def load_config(path: str | Path | None = None) -> dict[str, Any]:
    config_path = Path(path) if path else Path(os.environ.get(CONFIG_ENV, DEFAULT_CONFIG))
    if not config_path.is_absolute():
        config_path = (Path.cwd() / config_path).resolve()
    with config_path.open("rb") as stream:
        config = tomllib.load(stream)
    if config.get("schema_version") != 1:
        raise ValueError(f"Unsupported langid-32 config schema in {config_path}")
    apply_near_languages(config)
    validate_acquisition_policy(config)
    validate_jql_policy(config)
    validate_training_policy(config)
    validate_evaluation_policy(config)
    return config


def apply_near_languages(config: dict[str, Any]) -> None:
    """Sizes of config/near-languages.toml: what a language gets beyond the profile's size is extra, for training only."""
    path = config.get("near_languages", {}).get("file")
    if not path:
        return
    selection = config["candidate"]["selection"]
    extra = selection["train_extra"]
    if extra["languages"]:
        raise ValueError("Extra rows are set twice: in candidate.selection.train_extra and in " + path)
    base = int(selection["first_pool_per_language"]) + int(selection["second_pool_per_language"])
    extra["languages"] = near_languages.extra_rows(near_languages.load_groups(path), base)


def validate_acquisition_policy(config: dict[str, Any]) -> None:
    """Fail closed on unsafe quota aliasing or acquisition runtime settings."""
    acquisition = config["acquisition"]
    execution = config["execution"]
    if not acquisition.get("filter_before_quota") or not acquisition.get("privacy_filter_before_quota"):
        raise ValueError("Acquisition must apply quality and privacy filters before quota accounting")
    profile = config.get("profile", {})
    profile_name = profile.get("name", "release")
    approved_profiles = {"test": 200, "debug": 200, "release": 20000, "release-40k": 30000}
    if profile_name not in approved_profiles:
        raise ValueError(f"Unknown acquisition profile: {profile_name!r}")
    expected_target = approved_profiles[profile_name]
    if (int(profile.get("first_pass_target_per_source_language", -1)) != expected_target
            or int(acquisition["first_pass_target_per_source_language"]) != expected_target):
        raise ValueError(f"{profile_name} profile must use {expected_target} eligible records per original source/language")
    for source, rule in acquisition.get("source_rules", {}).items():
        if "languages" in rule:
            raise ValueError(f"Source-language allowlists are forbidden: {source}.languages")
        if not rule.get("exclude", False):
            expected_source_target = expected_target
            if int(rule.get("target", expected_target)) != expected_source_target:
                raise ValueError(f"{source} target must be {expected_source_target} for {profile_name} profile")
        if "quota_key" in rule:
            raise ValueError(
                f"Source-family quota alias is forbidden: {source}.quota_key; "
                "each original source keeps its own source-language target"
            )
    positive = (
        "acquisition_files_per_batch",
        "acquisition_max_parallel_source_tasks",
        "acquisition_job_timeout_minutes",
        "acquisition_global_budget_minutes",
        "acquisition_safety_margin_minutes",
        "acquisition_retry_attempts",
        "acquisition_checkpoint_every_files",
        "fineweb2_rowgroup_retry_attempts",
        "fineweb2_rowgroup_retry_base_seconds",
        "fineweb2_rowgroup_retry_max_seconds",
    )
    for key in positive:
        if int(execution[key]) <= 0:
            raise ValueError(f"execution.{key} must be positive")
    budget = int(execution["acquisition_global_budget_minutes"])
    margin = int(execution["acquisition_safety_margin_minutes"])
    timeout = int(execution["acquisition_job_timeout_minutes"])
    if (int(execution["fineweb2_rowgroup_retry_attempts"]) != 8
            or int(execution["fineweb2_rowgroup_retry_base_seconds"]) != 5
            or int(execution["fineweb2_rowgroup_retry_max_seconds"]) != 120):
        raise ValueError("FineWeb2 row-group retries must remain bounded at 8 attempts, 5s base and 120s cap")
    if budget + margin > 360:
        raise ValueError("Acquisition budget plus safety margin exceeds the six-hour limit")
    if timeout > budget or timeout + margin > 360:
        raise ValueError("Per-job timeout conflicts with the acquisition budget/six-hour limit")


def validate_jql_policy(config: dict[str, Any]) -> None:
    """Lock the accepted full-pool JQL policy and deferred final-selection boundary."""
    profile_name = config.get("profile", {}).get("name", "release")
    expected_target = {"test": 200, "debug": 200, "release": 20000, "release-40k": 30000}[profile_name]
    jql = config["jql"]
    expected_judges = ["gemma", "mistral", "llama"]
    if jql.get("enabled") is not True or jql.get("judges") != expected_judges:
        raise ValueError("JQL must use the three accepted judges: Gemma, Mistral and Llama")
    if jql.get("out_of_training_languages") != ["ar", "ja", "ko", "zh", "nb", "nn"]:
        raise ValueError("JQL out-of-training target languages must remain explicitly flagged")
    if jql.get("assessment_all_candidate_rows") is not True:
        raise ValueError("JQL must assess every post-filter candidate row")
    if int(jql.get("assessment_sample_per_language", -1)) != 0 or int(jql.get("max_rows", -1)) != 0:
        raise ValueError("JQL sampling and row caps are forbidden")
    if float(jql.get("prune_bottom_quantile", -1)) != 0.25:
        raise ValueError("JQL must prune exactly the global bottom 25 percent")
    if float(jql.get("consensus_mean_weight", -1)) != 1.0:
        raise ValueError("JQL consensus mean weight must remain 1.0")
    if float(jql.get("consensus_disagreement_penalty", -1)) != 0.5:
        raise ValueError("JQL consensus disagreement penalty must remain 0.5")
    if jql.get("normalization_scope") != "full_assessment_corpus_per_judge":
        raise ValueError("Each JQL judge must be normalized over the complete assessment corpus")
    if jql.get("disagreement_standard_deviation") != "population":
        raise ValueError("JQL disagreement must use population standard deviation")
    if int(jql.get("max_seconds", 0)) != 3600:
        raise ValueError("JQL scoring batches must be capped at 3,600 seconds")
    if int(jql.get("assessment_batch_size", 0)) != 2000 or int(jql.get("shard_batch_rows", 0)) != 8192:
        raise ValueError("JQL Parquet preparation must use the configured bounded batch sizes")
    if int(jql.get("inference_batch_size", 0)) != 8:
        raise ValueError("JQL model inference batch size must remain 8")
    if jql.get("inference_dtype") != "bfloat16":
        raise ValueError("JQL inference precision must match the published bfloat16 model recipe")
    if (jql.get("python_version") != "3.11" or jql.get("torch_version") != "2.6.0"
            or jql.get("transformers_version") != "4.44.2"
            or jql.get("huggingface_hub_version") != "0.26.5"):
        raise ValueError("JQL runtime versions must remain pinned to the verified upstream-compatible stack")
    if int(jql.get("shard_count", 0)) != 8 or int(jql.get("max_parallel_shards", 0)) != 4:
        raise ValueError("JQL must use eight deterministic shards and at most four concurrent workers")
    timeout = int(jql.get("job_timeout_minutes", 0))
    buffer = int(jql.get("upload_buffer_minutes", 0))
    if timeout != 360 or buffer != 10 or timeout > 360 or timeout - buffer <= 0:
        raise ValueError("JQL job must stay within six hours and reserve ten minutes for artifact upload")

    candidate = config["candidate"]
    balance = candidate["source_balance"]
    if candidate.get("final_selection_status") != "approved_two_pool_random_selection":
        raise ValueError("Final selection must use the explicitly approved two-pool random policy")
    selection = candidate.get("selection", {})
    if selection.get("enabled") is not True:
        raise ValueError("The approved final-selection stage must be enabled")
    if int(selection.get("first_pool_per_language", 0)) <= 0 or int(selection.get("second_pool_per_language", 0)) <= 0:
        raise ValueError("Both final-selection pools must have positive targets")
    expected_pools = {"test": (300, 300), "debug": (1000, 1000), "release": (15000, 15000),
                      "release-40k": (20000, 20000)}
    actual_pools = (
        int(selection["first_pool_per_language"]),
        int(selection["second_pool_per_language"]),
    )
    if actual_pools != expected_pools[profile_name]:
        raise ValueError(f"{profile_name} selection pools must be {expected_pools[profile_name]}")
    if selection.get("family_column") != "source" or selection.get("variant_column") != "source-variant":
        raise ValueError("Selection must aggregate source families while retaining source categories")
    if selection.get("first_pool_allocation") != "equal_source_family_then_equal_variant":
        raise ValueError("The first pool must be equally allocated across source families and variants")
    if selection.get("second_pool_allocation") != "proportional_to_remaining_candidates":
        raise ValueError("The second pool must be proportional to candidates remaining after the first pool")
    if selection.get("sampling") != "uniform_without_replacement" or not selection.get("seed"):
        raise ValueError("Selection must use seeded uniform sampling without replacement")
    extra = selection.get("train_extra", {})
    if extra:
        unknown = set(extra.get("languages", {})) - set(config["project"]["languages"])
        if unknown or any(int(n) <= 0 for n in extra.get("languages", {}).values()):
            raise ValueError(f"train_extra must give positive row counts for project languages: {sorted(unknown)}")
    if jql.get("final_selection_requires_user_approval") is not True or balance.get("enabled") is not False:
        raise ValueError("Selection remains a separate approved action; legacy source-share balancing stays disabled")
    if float(balance.get("preferred_share", -1)) != 0.30 or float(balance.get("hard_max_share", -1)) != 0.50:
        raise ValueError("Deferred final selection must retain the 30% preferred / 50% hard source mix")
    gaoi = config["acquisition"]["source_rules"].get("gaois_irish_legislation", {})
    if int(gaoi.get("target", 0)) != expected_target:
        raise ValueError(f"Gaois target must be {expected_target} for {profile_name} profile")


def language_target(config: dict[str, Any], language: str) -> int:
    candidate = config.get("candidate", {})
    selection = candidate.get("selection", {})
    if candidate.get("final_selection_status") != "approved_two_pool_random_selection" or not selection.get("enabled"):
        raise RuntimeError("Final per-language selection is not approved and configured")
    overrides = candidate.get("language_target_overrides", {})
    default_target = int(selection["first_pool_per_language"]) + int(selection["second_pool_per_language"])
    return int(overrides.get(language, default_target))


def acquisition_target(config: dict[str, Any], source: str, language: str) -> int:
    acquisition = config["acquisition"]
    source_rules = acquisition.get("source_rules", {})
    normalized = source.replace("-", "_")
    rule = source_rules.get(normalized)
    if rule is None:
        matches = [
            (len(rule_name), candidate)
            for rule_name, candidate in source_rules.items()
            if normalized.startswith(rule_name + ":") or normalized.startswith(rule_name + "_")
        ]
        rule = max(matches, key=lambda item: item[0])[1] if matches else {}
    if not rule and acquisition.get("reject_unregistered_sources", False):
        raise ValueError(f"{source} is not registered in source policy")
    if rule.get("exclude", False):
        raise ValueError(f"{source} is excluded by source policy")
    allowed_languages = rule.get("languages")
    if allowed_languages is not None and language not in allowed_languages:
        raise ValueError(f"{source} is not approved for language {language}")
    overrides = acquisition.get("source_language_overrides", {})
    quota_key = str(rule.get("quota_key", source))
    for key in (f"{source}.{language}", f"{quota_key}.{language}", f"{normalized.split(chr(58), 1)[0]}.{language}"):
        if key in overrides:
            return int(overrides[key])
    return int(rule.get("target", acquisition["first_pass_target_per_source_language"]))


def source_quota_key(config: dict[str, Any], source: str) -> str:
    """Return the original source identifier; source-family quota aliases are forbidden."""
    source_rules = config["acquisition"].get("source_rules", {})
    normalized = source.replace("-", "_")
    rule = source_rules.get(normalized)
    if rule is None:
        matches = [
            (len(rule_name), candidate)
            for rule_name, candidate in source_rules.items()
            if normalized.startswith(rule_name + ":") or normalized.startswith(rule_name + "_")
        ]
        rule = max(matches, key=lambda item: item[0])[1] if matches else {}
    return str(rule.get("quota_key", source))



def validate_training_policy(config: dict[str, Any]) -> None:
    """Validate training profiles, the deterministic multilingual builder and model routes."""
    training = config["training"]
    if training.get("torch_version") != "2.6.0":
        raise ValueError("training.torch_version must remain pinned to 2.6.0")
    if int(training.get("max_bytes", 0)) <= 0:
        raise ValueError("training.max_bytes must be positive")
    if int(training.get("max_train_sentences_per_language", -1)) < 0:
        raise ValueError("training.max_train_sentences_per_language must be 0 (all) or positive")
    stopping = training.get("stopping", {})
    if int(stopping.get("patience", 0)) < 1 or float(stopping.get("min_delta", -1)) < 0:
        raise ValueError("training.stopping needs patience >= 1 and min_delta >= 0")
    mixing = training.get("mixing", {})
    if not isinstance(mixing.get("fresh_each_epoch"), bool):
        raise ValueError("training.mixing.fresh_each_epoch must be true or false")
    if not 0.0 <= float(mixing.get("epoch_share", -1)) < 1.0:
        raise ValueError("training.mixing.epoch_share must be in [0, 1)")
    if int(training.get("seed", -1)) < 0:
        raise ValueError("training.seed must be non-negative")
    if training.get("device") not in {"auto", "cpu", "cuda", "mps"}:
        raise ValueError("training.device must be auto, cpu, cuda or mps")
    builder = training.get("multilingual_builder", {})
    for key in ("seed", "min_sentence_characters", "max_sentence_characters",
                "max_sentence_utf8_bytes", "mixtures_per_language_per_split"):
        if key not in builder:
            raise ValueError("training.multilingual_builder." + key + " is required")
    if int(builder["seed"]) < 0 or int(builder["min_sentence_characters"]) < 1:
        raise ValueError("Multilingual builder seed and minimum sentence length are invalid")
    if int(builder["max_sentence_characters"]) < int(builder["min_sentence_characters"]):
        raise ValueError("Multilingual builder maximum sentence length is below its minimum")
    if int(builder["max_sentence_utf8_bytes"]) < 1:
        raise ValueError("Multilingual builder UTF-8 sentence byte limit must be positive")
    if int(training["max_bytes"]) < 1:
        raise ValueError("training.max_bytes must be positive")
    if int(builder["mixtures_per_language_per_split"]) < 1:
        raise ValueError("Multilingual mixture target must be positive")
    shares = {int(k): float(v) for k, v in builder.get("language_count_shares", {}).items()}
    if set(shares) != {2, 3, 4, 5} or any(v <= 0 for v in shares.values()):
        raise ValueError("Multilingual builder must configure positive 2–5 language shares")
    if abs(sum(shares.values()) - 1.0) > 1e-9:
        raise ValueError("Multilingual language-count shares must sum to one")
    shared = training.get("shared_labels", {"enabled": False})
    if not isinstance(shared.get("enabled"), bool):
        raise ValueError("training.shared_labels.enabled must be true or false")
    if shared["enabled"]:
        if not all(shared.get(key) for key in ("words", "clusters", "neighbour_outputs")):
            raise ValueError("training.shared_labels needs words, clusters and neighbour_outputs")
        if not {"bos_Latn", "srp_Latn"} <= set(shared["neighbour_outputs"]):
            raise ValueError("training.shared_labels.neighbour_outputs must include bos_Latn and srp_Latn")
    routes = training.get("routes", {})
    if not {"a1", "a2", "b"} <= set(routes) <= {"a1", "a2", "b", "b1", "b2"}:
        raise ValueError("training must configure the A1, A2 and B routes (B1 and B2 are optional)")
    for route_name, route in routes.items():
        if float(route.get("learning_rate", 0)) <= 0:
            raise ValueError(f"training.routes.{route_name}.learning_rate must be positive")
        if int(route.get("batch_size", 0)) <= 0 or int(route.get("max_epochs", 0)) <= 0:
            raise ValueError(f"training.routes.{route_name} batch_size and max_epochs must be positive")
        if route.get("schedule") not in {"plateau", "warmup_cosine", "constant"}:
            raise ValueError(f"training.routes.{route_name}.schedule must be plateau, warmup_cosine or constant")
        if route.get("mixed_precision", "") not in ("", "bf16"):
            raise ValueError(f"training.routes.{route_name}.mixed_precision must be \"bf16\" or left out")
        if route.get("schedule") == "warmup_cosine" and int(route.get("warmup_steps", -1)) < 0:
            raise ValueError(f"training.routes.{route_name}.warmup_steps must be non-negative")
    if int(routes["a1"].get("ngram_buckets", 0)) <= 0 or int(routes["a2"].get("ngram_buckets", 0)) <= 0:
        raise ValueError("training route n-gram bucket counts must be positive")
    if int(routes["a2"].get("embedding_dimension", 0)) <= 0:
        raise ValueError("A2 embedding dimension must be positive")
    for name in ("b", "b1", "b2"):
        if name not in routes:
            continue
        model_b = routes[name]
        dimension = int(model_b.get("dimension", 0))
        heads = int(model_b.get("heads", 0))
        if dimension <= 0 or heads <= 0 or dimension % heads:
            raise ValueError(f"{name.upper()} Transformer dimension must be positive and divisible by attention heads")
        if int(model_b.get("layers", 0)) <= 0 or int(model_b.get("feedforward_dimension", 0)) <= 0:
            raise ValueError(f"{name.upper()} Transformer layers and feedforward dimension must be positive")
        if not 0 <= float(model_b.get("dropout", -1)) < 1:
            raise ValueError(f"{name.upper()} Transformer dropout must be in [0, 1)")
    if "b1" in routes:
        words = routes["b1"]
        if int(words.get("word_buckets", 0)) <= 0 or int(words.get("word_dimension", 0)) <= 0:
            raise ValueError("B1 word_buckets and word_dimension must be positive")
        if not 0 <= float(words.get("word_dropout", 0)) < 1:
            raise ValueError("B1 word_dropout must be in [0, 1)")


def validate_evaluation_policy(config: dict[str, Any]) -> None:
    """Validate acceptance targets and out-of-corpus test settings."""
    evaluation = config.get("evaluation")
    if not evaluation:
        raise ValueError("evaluation section is required")
    languages = set(config["project"]["languages"])
    for pair in evaluation.get("confusion_pairs", []):
        if len(pair) != 2 or not set(pair) <= languages:
            raise ValueError(f"evaluation.confusion_pairs entry {pair} must name two configured languages")
    for entry in evaluation.get("separation_out_of_scope", []):
        if (len(entry) != 2 or entry[0] not in languages or not entry[1]
                or not all(isinstance(code, str) and "_" in code for code in entry[1])):
            raise ValueError(f"evaluation.separation_out_of_scope entry {entry} must be "
                             "[configured language, [out-of-scope codes such as bos_Latn]]")
    shared = evaluation.get("shared_words")
    if shared and not (Path(__file__).resolve().parents[3] / str(shared)).is_file():
        raise ValueError(f"evaluation.shared_words not found: {shared}")
    edges = list(evaluation.get("length_bucket_edges", []))
    if not edges or edges != sorted(set(edges)) or edges[0] < 1:
        raise ValueError("evaluation.length_bucket_edges must be increasing positive integers")
    for name, value in evaluation.get("targets", {}).items():
        if name == "per_language_file":
            if not (Path(__file__).resolve().parents[3] / str(value)).is_file() and not Path(str(value)).is_file():
                raise ValueError(f"evaluation.targets.per_language_file not found: {value}")
        elif name == "detection_min_characters":
            if int(value) < 1:
                raise ValueError("evaluation.targets.detection_min_characters must be positive")
        elif not 0.0 <= float(value) <= 1.0:
            raise ValueError(f"evaluation.targets.{name} must be a rate between 0 and 1")
    outside = set(evaluation.get("out_of_corpus", {}).get("out_of_scope_languages", []))
    if outside & languages:
        raise ValueError("Out-of-scope test languages overlap the configured languages: "
                         + ", ".join(sorted(outside & languages)))
