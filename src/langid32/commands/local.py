"""The parts of `langid32` that run on this computer: get or build a dataset, train models."""
from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
DATASETS = ROOT / "datasets"
MODELS = ROOT / "models"
HUB = "SylvainSouche/langid-32"


def run(*command, dry: bool = False) -> None:
    shown = [str(c) for c in command]
    print("+ " + " ".join(shown).replace(sys.executable, "python"), flush=True)
    if not dry and subprocess.run(shown, cwd=ROOT).returncode:
        raise SystemExit("Stopped: the step above failed. Run the same command again to continue.")


def download(repo: str, revision: str | None, folder: Path | None) -> Path:
    from huggingface_hub import HfApi, snapshot_download
    sha = HfApi().dataset_info(repo, revision=revision).sha
    folder = folder or DATASETS / f"{repo.replace('/', '--')}-{sha[:8]}"
    snapshot_download(repo, repo_type="dataset", revision=sha, local_dir=folder,
                      allow_patterns=["data/*", "extra/*", "out_of_scope/*", "README.md", "ATTRIBUTION.md"])
    print(f"Dataset {repo} at {sha[:8]}: {folder}\nNext: langid32 train --data {folder}")
    return folder


def published_others(folder: Path) -> None:
    """The published sentences in other languages, for a build that has none of its own."""
    from huggingface_hub import snapshot_download
    snapshot_download(HUB, repo_type="dataset", local_dir=folder, allow_patterns=["out_of_scope/*"])


def find_dataset(folder: Path | None) -> Path:
    if folder:
        found = [folder] if (folder / "data").is_dir() else []
    else:
        found = sorted((p.parent for p in DATASETS.glob("*/data")), key=lambda p: p.stat().st_mtime)
    if not found:
        raise SystemExit("No dataset here. Run: langid32 dataset download, or: langid32 dataset build --where local")
    return found[-1]


def prepare(dataset: Path, config: Path, dry: bool = False) -> Path:
    """Training, validation and test files of a dataset; done once, then reused."""
    shared = tomllib.loads((ROOT / config).read_text(encoding="utf-8"))["training"].get("shared_labels", {}).get("enabled")
    data = dataset / ("training-data-shared-labels" if shared else "training-data")
    if (data / "dataset-manifest.json").is_file():
        print(f"Training files already prepared: {data}")
        return data
    command = [sys.executable, "training/prepare_training_dataset.py", "--input-dir", dataset / "data", "--output-dir", data, "--config", config]
    if (dataset / "out_of_scope/out-of-scope-manifest.json").is_file():
        command += ["--out-of-scope-dir", dataset / "out_of_scope"]
        if (dataset / "long").is_dir() and (dataset / "sentence-check.json").is_file():
            command += ["--even-lengths", "--long-texts", dataset / "long", "--sentence-check", dataset / "sentence-check.json"]
    if not dry:
        shutil.rmtree(data, ignore_errors=True)          # left by a run that stopped half-way
    run(*command, dry=dry)
    return data


def recipes(path: Path | None = None) -> dict:
    return tomllib.loads((path or ROOT / "config/models.toml").read_text(encoding="utf-8"))["model"]


def list_models() -> None:
    for number, (name, recipe) in enumerate(recipes().items(), 1):
        print(f"  {number}. {name:<4} {recipe['about']}")


def choose() -> list[str]:
    names = list(recipes())
    if not sys.stdin.isatty():
        raise SystemExit(f"Name the models to train: {', '.join(names)}")
    list_models()
    answer = input("Which ones? (numbers or names, separated by spaces) ").replace(",", " ").split()
    return [names[int(a) - 1] if a.isdigit() and 0 < int(a) <= len(names) else a for a in answer]


def options(settings: dict) -> list[str]:
    """{"hidden-dimension": 512} as command-line options; a list gives several values, true a switch."""
    flat: list[str] = []
    for key, value in settings.items():
        if value is False:
            continue
        flat.append(f"--{key}")
        if value is not True:
            flat += [str(v) for v in (value if isinstance(value, list) else [value])]
    return flat


def parse_settings(pairs: list[str]) -> dict:
    """key=value pairs of --set. A comma separates several values, except in an n-gram of languages."""
    found = {}
    for pair in pairs:
        key, equal, value = pair.partition("=")
        if not equal:
            raise SystemExit(f"--set takes name=value, not {pair!r}")
        found[key.strip().replace("_", "-")] = {"true": True, "false": False}.get(value.lower(), value.split() if " " in value else value)
    return found


def averaging_windows(run_dir: Path) -> list[str]:
    """Runs of epochs around the best one, tried on validation."""
    best = json.loads((run_dir / "training-report.json").read_text(encoding="utf-8"))["best_epoch"]
    last = len(list(run_dir.glob("epoch-*.pt")))
    around = [(best, best), (max(1, best - 1), min(last, best + 1)), (best, last), (max(1, best - 2), last), (min(last, best + 1), last)]
    return list(dict.fromkeys(str(a) if a == b else f"{a}-{b}" for a, b in around))


def train(names: list[str], dataset: Path | None, settings: dict, name: str | None, device: str | None, config: Path, dry: bool) -> None:
    known = recipes()
    names = names or choose()
    if wrong := [n for n in names if n not in known]:
        raise SystemExit(f"Unknown model: {', '.join(wrong)}. Known: {', '.join(known)} (config/models.toml)")
    if name and len(names) != 1:
        raise SystemExit("--name is for one model at a time")
    shared = tomllib.loads((ROOT / config).read_text(encoding="utf-8"))["training"].get("shared_labels", {}).get("enabled")
    if (needing := [n for n in names if n.endswith("-shared")]) and not shared:
        raise SystemExit(f"{', '.join(needing)}: needs enabled = true under [training.shared_labels] in {config}")
    dataset = find_dataset(dataset).resolve()
    data = prepare(dataset, config, dry)
    where = ["--device", device] if device else []
    for model in names:
        recipe = known[model]
        out = MODELS / (name or f"{model}-{dataset.name}")
        previous = None
        for number, step in enumerate(recipe["step"], 1):
            folder = out / f"step-{number}" if len(recipe["step"]) > 1 else out / "training"
            chosen = {**recipe.get("settings", {}), **step, **settings}
            signature = json.dumps({"route": recipe["route"], "settings": chosen, "data": str(data)}, sort_keys=True)
            done = folder / "settings.json"
            if done.is_file() and (folder / "training-report.json").is_file():
                if done.read_text(encoding="utf-8") != signature:
                    raise SystemExit(f"{folder} was trained with other settings: choose another folder with --name")
                print(f"Already trained: {folder}")
            else:
                start = ["--init-from", previous / "best.pt"] if previous else []
                run(sys.executable, "-m", "langid32.training.train", "--route", recipe["route"], "--data", data, "--output", folder,
                    "--config", config, *options(chosen), *start, *where, dry=dry)
                if not dry:
                    done.write_text(signature, encoding="utf-8")
            previous = folder
        best = previous / "best.pt"
        if recipe.get("average"):
            best = out / "average.pt"
            windows = ["<epochs around the best>"] if dry else averaging_windows(previous)
            run(sys.executable, "training/average_checkpoints.py", "--run", previous, "--data", data, "--windows", *windows, "--output", best, dry=dry)
        small = out / f"{model}-int8.pt"
        run(sys.executable, "training/quantize_checkpoint.py", "--checkpoint", best, "--data", data, "--output", small, dry=dry)
        for checkpoint, report in ((best, "test-report"), (small, "test-report-int8")):
            run(sys.executable, "evaluation/evaluate_model.py", "--checkpoint", checkpoint, "--data", data,
                "--output", out / report, "--config", config, dry=dry)
        for checkpoint, file in ((best, f"{model}.l32"), (small, f"{model}-int8.l32")):
            run(sys.executable, "training/export_model.py", "--checkpoint", checkpoint, "--output", out / file, "--name", model, dry=dry)
        print(f"{model}: {out}")
