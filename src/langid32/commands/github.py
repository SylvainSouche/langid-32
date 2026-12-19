"""The parts of `langid32` that act on your GitHub repository, through GitHub's own tool `gh`."""
from __future__ import annotations

import base64
import hashlib
import json
import os
import re
import secrets
import shutil
import subprocess
import sys
import tempfile
import urllib.error
import urllib.request
from collections.abc import Callable
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
PIPELINE = "langid32-pipeline.yml"
SCORING = "score-jql-assessment.yml"
SELECTION = "select-jql-language-corpus.yml"
PUBLISH = "publish-jql-language-corpus-to-hf.yml"
OUT_OF_SCOPE = "out-of-scope-corpus.yml"
PROFILES = {"release": "config/langid32.toml", "release-40k": "config/langid32-40k.toml", "debug": "config/langid32-debug.toml"}
EXPORT_KEY = Path.home() / ".langid32.key"


def gh(*args: str, stdin: str | None = None) -> str:
    try:
        done = subprocess.run(["gh", *args], input=stdin, capture_output=True, text=True, cwd=ROOT)
    except FileNotFoundError:
        raise SystemExit("GitHub's command gh is needed: install it from https://cli.github.com, then run: gh auth login") from None
    if done.returncode:
        raise SystemExit(f"gh {' '.join(args[:3])} failed: {done.stderr.strip() or done.stdout.strip()}")
    return done.stdout


def api(path: str, *args: str):
    return json.loads(gh("api", path, *args) or "null")


def repository_of(url: str) -> str:
    """owner/name of a GitHub address, as git writes it."""
    found = re.search(r"github\.com[:/]([^/]+/[^/]+?)(?:\.git)?/?$", url.strip())
    if not found:
        raise SystemExit(f"origin is not a GitHub repository: {url.strip() or 'none'}")
    return found[1]


def repository() -> str:
    """The repository this clone pushes to: in the clone of a fork, the fork and not the original."""
    done = subprocess.run(["git", "remote", "get-url", "origin"], cwd=ROOT, capture_output=True, text=True)
    return repository_of(done.stdout)


def agree(question: str, yes: bool) -> None:
    if yes:
        return
    try:
        answer = input(f"{question} [y/N] ")
    except EOFError:
        answer = ""
    if answer.strip().lower() not in ("y", "yes"):
        raise SystemExit("Nothing was done.")


def file_on_main(repo: str, name: str) -> bytes:
    """A file as it is on main: the pipeline runs that version, not the one in this folder."""
    return base64.b64decode(api(f"repos/{repo}/contents/{name}?ref=main")["content"])


def trigger(files: dict[str, bytes], config: str, nonce: str) -> dict:
    """The content of pipeline-trigger.json that ci/validate_pipeline_trigger.py accepts."""
    digest = lambda name: hashlib.sha256(files[name]).hexdigest()  # noqa: E731
    return {"run_mode": "clean_full_pipeline", "nonce": nonce, "config_sha256": digest(config),
            "source_register_sha256": digest("docs/source-register.md"),
            "pipeline_contract_sha256": digest("docs/pipeline-contract.md"),
            "artifact_reuse": False, "final_selection": "deferred", "privacy_review_required": True, "config_path": config}


def running(repo: str) -> list[str]:
    runs = api(f"repos/{repo}/actions/runs?per_page=50")["workflow_runs"]
    watched = (PIPELINE, SCORING, SELECTION, PUBLISH, OUT_OF_SCOPE)
    return [r["name"] for r in runs if r["status"] != "completed" and r["path"].rpartition("/")[2] in watched]


def build(profile: str, part: str, yes: bool) -> None:
    repo, config = repository(), PROFILES[profile]
    if busy := running(repo):
        raise SystemExit(f"Already running on {repo}: {', '.join(busy)}. See: langid32 dataset status")
    parts = {"main": "the 34 languages", "out_of_scope": "the other languages", "all": "the 34 languages and the others"}
    commit = " This adds one commit to main (pipeline-trigger.json), which starts the pipeline." if part != "out_of_scope" else ""
    agree(f"Build {parts[part]} on {repo}, profile {profile}?{commit} Nothing is published.", yes)
    if part in ("all", "main"):
        files = {name: file_on_main(repo, name) for name in (config, "docs/source-register.md", "docs/pipeline-contract.md")}
        nonce = f"{profile}-{datetime.now(timezone.utc):%Y%m%d}-{secrets.token_hex(4)}"
        content = json.dumps(trigger(files, config, nonce), indent=2) + "\n"
        current = api(f"repos/{repo}/contents/pipeline-trigger.json?ref=main")
        gh("api", "--method", "PUT", f"repos/{repo}/contents/pipeline-trigger.json", "--input", "-", stdin=json.dumps({
            "message": f"Start the corpus pipeline ({profile})", "branch": "main", "sha": current["sha"],
            "content": base64.b64encode(content.encode()).decode()}))
    if part in ("all", "out_of_scope"):
        gh("workflow", "run", OUT_OF_SCOPE, "--repo", repo, "--ref", "main", "-f", "publish=false")
    print(f"Started on https://github.com/{repo}/actions\nFollow it with: langid32 dataset status\n"
          "When it is done: langid32 dataset publish")


def runs_of(repo: str, workflow: str, count: int = 10) -> list[dict]:
    return api(f"repos/{repo}/actions/workflows/{workflow}/runs?branch=main&per_page={count}")["workflow_runs"]


def status() -> None:
    repo = repository()
    print(repo)
    for title, workflow in (("1 collect", PIPELINE), ("2 score", SCORING), ("3 select", SELECTION),
                            ("other languages", OUT_OF_SCOPE), ("publish", PUBLISH)):
        last = next(iter(runs_of(repo, workflow, 1)), None)
        state = f"{last['conclusion'] or last['status']}, {last['created_at'][:16].replace('T', ' ')}  {last['html_url']}" if last else "never run"
        print(f"  {title:<16} {state}")


def artifact_names(repo: str, run: int) -> set[str]:
    found = api(f"repos/{repo}/actions/runs/{run}/artifacts?per_page=100")["artifacts"]
    return {a["name"] for a in found if not a["expired"]}


def latest(repo: str, workflow: str, artifact: str) -> int | None:
    """The latest successful run that still has what a publication needs."""
    for run in runs_of(repo, workflow):
        if run["conclusion"] == "success" and any(n.startswith(artifact) for n in artifact_names(repo, run["id"])):
            return run["id"]
    return None


def dataset_repository(repo: str) -> str:
    variables = api(f"repos/{repo}/actions/variables?per_page=30")["variables"]
    return next((v["value"] for v in variables if v["name"] == "HF_DATASET_REPO"), repo)


def published_runs(dataset: str) -> dict[str, str]:
    """{part: run it was published from}, from the dataset itself; empty when nothing is published."""
    address = f"https://huggingface.co/datasets/{dataset}/resolve/main/data/"
    try:
        with urllib.request.urlopen(address + "release-manifest.json", timeout=60) as answer:
            found = json.load(answer)
    except urllib.error.HTTPError as error:
        if error.code not in (401, 404):
            raise
        if dataset != "SylvainSouche/langid-32":
            return {}
        # The release published before this file existed.
        found = json.loads((ROOT / "huggingface/release-2026-12-14.json").read_text(encoding="utf-8"))
    return {name: str(found[name]["run"]) for name in ("main", "out_of_scope")}


def publish(part: str, run: int | None, yes: bool) -> None:
    repo = repository()
    if run and part == "all":
        raise SystemExit("--run needs --part main or --part out_of_scope")
    dataset = dataset_repository(repo)
    plan = []
    if part in ("all", "main"):
        plan.append((PUBLISH, "selection_run_id", run or latest(repo, SELECTION, "langid-32-selected-corpus-encrypted"), "the 34 languages"))
    if part in ("all", "out_of_scope"):
        plan.append((OUT_OF_SCOPE, "source_run_id", run or latest(repo, OUT_OF_SCOPE, "out-of-scope-chunk-"), "the other languages"))
    missing = [what for _, _, source, what in plan if not source]
    if missing:
        raise SystemExit(f"Nothing to publish for {' and '.join(missing)}: no successful build with its files on {repo}. "
                         "Build first, or choose one part with --part.")
    online = published_runs(dataset)
    for step in list(plan):
        if str(step[2]) == online.get("main" if step[0] == PUBLISH else "out_of_scope") and not run:
            print(f"{step[3].capitalize()}: the last build (run {step[2]}) is already published.")
            plan.remove(step)
    if not plan:
        return
    described = " and ".join(f"{what} (run {source})" for _, _, source, what in plan)
    agree(f"Publish {described} to https://huggingface.co/datasets/{dataset}? "
          "This replaces the current files there; earlier versions stay in its history.", yes)
    for workflow, name, source, _ in plan:
        gh("workflow", "run", workflow, "--repo", repo, "--ref", "main", "-f", f"{name}={source}")
    print(f"Started on https://github.com/{repo}/actions\nFollow it with: langid32 dataset status")


def export_key() -> str:
    """The key that opens the files of a build: from the environment, else from the file setup made."""
    key = os.environ.get("EXPORT_LANGID32_LEY") or (EXPORT_KEY.read_text(encoding="utf-8").strip() if EXPORT_KEY.is_file() else "")
    if len(key) < 32:
        raise SystemExit(f"No key on this computer to open the files of a build: {EXPORT_KEY} is missing. Copy it from the computer "
                         "where you ran the setup, or make a new one with: langid32 setup --new-export-key")
    return key


def open_artifact(repo: str, run: int, name: str, folder: Path, key: str) -> None:
    """Download one encrypted file of a run and decrypt it into a folder. The key is never shown."""
    packed = folder / "download"
    packed.mkdir(parents=True)
    gh("run", "download", str(run), "--repo", repo, "--name", name, "--dir", str(packed))
    for archive in packed.glob("*.bin"):
        done = subprocess.run([sys.executable, str(ROOT / "ci/checkpoint.py"), "unpack", "--root", str(folder), "--archive", str(archive),
                               "--key-env", "EXPORT_LANGID32_LEY"], env={**os.environ, "EXPORT_LANGID32_LEY": key}, capture_output=True, text=True)
        if done.returncode:
            raise SystemExit(f"Run {run} could not be opened with the key of this computer: it was encrypted with another one, "
                             "or the download is damaged.")
    shutil.rmtree(packed)


def fetch(run: int | None, out_of_scope_run: int | None, folder: Path | None, published: Callable[[Path], None]) -> Path:
    """The last build, decrypted on this computer, before or without publishing it."""
    repo, key = repository(), export_key()
    run = run or latest(repo, SELECTION, "langid-32-selected-corpus-encrypted")
    if not run:
        raise SystemExit(f"No successful build with its files on {repo}. See: langid32 dataset status")
    folder = folder or ROOT / "datasets" / f"build-{run}"
    if folder.exists() and any(folder.iterdir()):
        raise SystemExit(f"{folder} is not empty: choose another one with --folder")
    others = out_of_scope_run or latest(repo, OUT_OF_SCOPE, "out-of-scope-corpus-encrypted")
    with tempfile.TemporaryDirectory() as temporary:
        work = Path(temporary)
        open_artifact(repo, run, "langid-32-selected-corpus-encrypted", work / "main", key)
        subprocess.run([sys.executable, str(ROOT / "corpus/split_release_sets.py"), "--selected", str(work / "main/out/languages"),
                        "--out", str(folder)], check=True)
        if others:
            open_artifact(repo, others, "out-of-scope-corpus-encrypted", work / "others", key)
            shutil.copytree(work / "others/out_of_scope", folder / "out_of_scope")
            print(f"Other languages: run {others}")
    if not others:
        print("Other languages: no build to open, the published ones are used")
        published(folder)
    print(f"Build {run}: {folder}\nNot published. Next: langid32 train --data {folder}")
    return folder


def setup(dataset: str | None, contact: str | None, new_key: bool, yes: bool) -> None:
    repo = repository()
    if not api(f"repos/{repo}")["permissions"].get("admin"):
        raise SystemExit(f"You cannot change the settings of {repo}. Fork it on GitHub, clone your fork, and run this there.")
    have = {s["name"] for s in api(f"repos/{repo}/actions/secrets?per_page=100")["secrets"]}
    variables = {v["name"]: v["value"] for v in api(f"repos/{repo}/actions/variables?per_page=30")["variables"]}
    dataset = dataset or variables.get("HF_DATASET_REPO") or repo
    todo = [n for n in ("LANGID32_CHECKPOINT_KEY", "EXPORT_LANGID32_LEY", "HF_TOKEN") if n not in have or (new_key and n == "EXPORT_LANGID32_LEY")]
    print(f"Repository: {repo}\nDataset on Hugging Face: {dataset}\nSecrets to add: {', '.join(todo) or 'none'}")
    if new_key:
        print(f"A new export key replaces {EXPORT_KEY}: builds made until now can no longer be opened on this computer, nor published.")
    agree("Save these settings on GitHub?", yes)
    if "LANGID32_CHECKPOINT_KEY" in todo:      # only GitHub needs it: protects files between two steps
        gh("secret", "set", "LANGID32_CHECKPOINT_KEY", "--repo", repo, stdin=secrets.token_urlsafe(48))
    if "EXPORT_LANGID32_LEY" in todo:          # opens the files you download from a run
        if new_key or not EXPORT_KEY.exists():
            EXPORT_KEY.touch(mode=0o600)
            EXPORT_KEY.write_text(secrets.token_urlsafe(48) + "\n")
        gh("secret", "set", "EXPORT_LANGID32_LEY", "--repo", repo, stdin=EXPORT_KEY.read_text().strip())
        print(f"Export key kept in {EXPORT_KEY}. Do not share it.")
    elif not EXPORT_KEY.exists():
        print(f"The export key is on GitHub but not on this computer: copy {EXPORT_KEY} from the one where the setup was first run, "
              "or make a new key with --new-export-key.")
    if "HF_TOKEN" in todo:
        print("Hugging Face token with write access, from https://huggingface.co/settings/tokens (gh asks for it, it is not shown):")
        if subprocess.run(["gh", "secret", "set", "HF_TOKEN", "--repo", repo], cwd=ROOT).returncode:
            raise SystemExit("HF_TOKEN was not saved. Run the command again.")
    for name, value in (("HF_DATASET_REPO", dataset), ("LANGID32_CONTACT", contact)):
        if value and variables.get(name) != value:
            gh("variable", "set", name, "--repo", repo, "--body", value)
    if not api(f"repos/{repo}/actions/permissions")["enabled"]:
        print(f"Actions are off: open https://github.com/{repo}/actions and turn them on.")
    if api(f"repos/{repo}")["fork"]:
        print(f"GitHub keeps the workflows of a new fork off: open https://github.com/{repo}/actions once and accept them.")
        if not (contact or variables.get("LANGID32_CONTACT")):
            print("Still needed before publishing: langid32 setup --contact <address for removal requests>")
    print("Ready: langid32 dataset build")
