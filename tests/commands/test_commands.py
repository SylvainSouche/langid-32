"""The `langid32` command: what it sends to GitHub, what it refuses, what it runs on this computer."""
import json
import subprocess
import sys
from pathlib import Path

import pytest

from langid32.commands import github, local
from langid32.commands.main import main, parser

ROOT = Path(__file__).resolve().parents[2]


@pytest.mark.parametrize("url", ["https://github.com/someone/langid-32.git\n", "git@github.com:someone/langid-32.git",
                                 "https://github.com/someone/langid-32"])
def test_acts_on_the_repository_this_clone_pushes_to(url):
    assert github.repository_of(url) == "someone/langid-32"


def test_not_a_github_clone():
    with pytest.raises(SystemExit, match="not a GitHub"):
        github.repository_of("")


def test_the_trigger_it_writes_is_accepted_by_the_pipeline(tmp_path, monkeypatch):
    names = ("config/langid32.toml", "docs/source-register.md", "docs/pipeline-contract.md")
    files = {name: (ROOT / name).read_bytes() for name in names}
    for name, content in files.items():
        (tmp_path / name).parent.mkdir(exist_ok=True)
        (tmp_path / name).write_bytes(content)
    (tmp_path / "pipeline-trigger.json").write_text(json.dumps(github.trigger(files, names[0], "release-20261216-abcdef12")))
    (tmp_path / "event.json").write_text(json.dumps({"commits": [{"modified": ["pipeline-trigger.json"]}]}))
    sys.path.insert(0, str(ROOT / "ci"))
    import validate_pipeline_trigger as guard
    for key, value in {"GITHUB_EVENT_NAME": "push", "GITHUB_REF": "refs/heads/main", "GITHUB_EVENT_PATH": str(tmp_path / "event.json")}.items():
        monkeypatch.setenv(key, value)
    monkeypatch.delenv("GH_TOKEN", raising=False)
    monkeypatch.setattr(guard, "ROOT", tmp_path)
    guard.main()
    assert json.loads((tmp_path / "out/pipeline-trigger-validation.json").read_text())["status"] == "passed"


class FakeGitHub:
    """Answers the questions the commands ask, and records what they would change."""
    def __init__(self, monkeypatch, runs=(), variables=()):
        self.changes = []
        self.runs = list(runs)
        monkeypatch.setattr(github, "repository", lambda: "someone/langid-32")
        monkeypatch.setattr(github, "gh", lambda *a, stdin=None: self.changes.append((a, stdin)) or "")
        monkeypatch.setattr(github, "api", self.api)
        monkeypatch.setattr(github, "published_runs", lambda dataset: {"main": "1", "out_of_scope": "2"})
        self.variables = [{"name": n, "value": v} for n, v in variables]

    def api(self, path, *args):
        if "/contents/" in path:
            import base64
            name = path.partition("/contents/")[2].partition("?")[0]
            return {"sha": "abc", "content": base64.b64encode((ROOT / name).read_bytes()).decode()}
        if path.endswith("/artifacts?per_page=100"):
            run = next(r for r in self.runs if f"/runs/{r['id']}/" in path)
            return {"artifacts": [{"name": n, "expired": False} for n in run["artifacts"]]}
        if "/variables" in path:
            return {"variables": self.variables}
        return {"workflow_runs": [r for r in self.runs if r["path"] in path or "/workflows/" not in path]}


def finished(number, workflow, *artifacts, conclusion="success"):
    return {"id": number, "name": workflow, "path": workflow, "status": "completed", "conclusion": conclusion, "artifacts": artifacts}


def test_build_starts_both_parts_and_publishes_nothing(monkeypatch):
    fake = FakeGitHub(monkeypatch)
    main(["dataset", "build", "--yes"])
    (put, body), (other, _) = fake.changes
    assert "repos/someone/langid-32/contents/pipeline-trigger.json" in put
    assert json.loads(body)["branch"] == "main"
    assert other[:3] == ("workflow", "run", github.OUT_OF_SCOPE) and "publish=false" in other
    assert all(github.PUBLISH not in change for change, _ in fake.changes)


def test_build_waits_for_the_one_that_is_running(monkeypatch):
    run = dict(finished(1, github.SCORING), status="in_progress", conclusion=None)
    fake = FakeGitHub(monkeypatch, [run])
    with pytest.raises(SystemExit, match="Already running"):
        main(["dataset", "build", "--yes"])
    assert not fake.changes


@pytest.mark.parametrize("command", [["dataset", "build"], ["dataset", "publish"]])
def test_nothing_happens_without_a_yes(monkeypatch, command):
    fake = FakeGitHub(monkeypatch, [finished(7, github.SELECTION, "langid-32-selected-corpus-encrypted"),
                                    finished(8, github.OUT_OF_SCOPE, "out-of-scope-chunk-1-12")])
    monkeypatch.setattr("builtins.input", lambda question: "")
    with pytest.raises(SystemExit, match="Nothing was done"):
        main(command)
    assert not fake.changes


def test_publish_takes_the_last_run_that_still_has_its_files(monkeypatch):
    fake = FakeGitHub(monkeypatch, [
        finished(13, github.OUT_OF_SCOPE, "out-of-scope-manifest"),       # this run only published
        finished(12, github.OUT_OF_SCOPE, "out-of-scope-chunk-1-12"),
        finished(11, github.SELECTION, conclusion="failure"), finished(10, github.SELECTION, "langid-32-selected-corpus-encrypted")])
    main(["dataset", "publish", "--yes"])
    assert [change[-1] for change, _ in fake.changes] == ["selection_run_id=10", "source_run_id=12"]


def test_what_is_already_online_is_not_published_again(monkeypatch, capsys):
    fake = FakeGitHub(monkeypatch, [finished(1, github.SELECTION, "langid-32-selected-corpus-encrypted"),
                                    finished(5, github.OUT_OF_SCOPE, "out-of-scope-chunk-1-12")])
    main(["dataset", "publish", "--yes"])
    assert [change[-1] for change, _ in fake.changes] == ["source_run_id=5"]
    assert "run 1) is already published" in capsys.readouterr().out


def test_publish_without_a_build_stops(monkeypatch):
    fake = FakeGitHub(monkeypatch)
    with pytest.raises(SystemExit, match="Nothing to publish"):
        main(["dataset", "publish", "--yes"])
    assert not fake.changes


def test_settings_become_training_options():
    settings = local.parse_settings(["hidden_dimension=256", "adaptive-sampling=true", "clusters=nb,nn hr,bos_Latn"])
    assert local.options(settings) == ["--hidden-dimension", "256", "--adaptive-sampling", "--clusters", "nb,nn", "hr,bos_Latn"]


def test_every_recipe_uses_options_the_trainer_has():
    text = (ROOT / "src/langid32/training/train.py").read_text(encoding="utf-8")
    for name, recipe in local.recipes().items():
        assert recipe["step"], name
        for step in recipe["step"]:
            for option in {**recipe.get("settings", {}), **step}:
                assert f'"--{option}"' in text, (name, option)


def test_b2_is_trained_then_refined_from_its_best_result(tmp_path, monkeypatch, capsys):
    (tmp_path / "data").mkdir()
    monkeypatch.setattr(local, "prepare", lambda dataset, config, dry: dataset / "training-data")
    main(["train", "b2", "--data", str(tmp_path), "--set", "layers=2", "--name", "mine", "--dry-run"])
    trainings = [line for line in capsys.readouterr().out.splitlines() if "training.train" in line]
    assert len(trainings) == 2 and all("--layers 2" in line for line in trainings)
    assert "--init-from" not in trainings[0] and "mine/step-1/best.pt" in trainings[1]


def test_unknown_model():
    with pytest.raises(SystemExit, match="Unknown model"):
        local.train(["c3"], None, {}, None, None, ROOT / "config/langid32.toml", True)


def test_averaging_stays_within_the_epochs_trained(tmp_path):
    (tmp_path / "training-report.json").write_text('{"best_epoch": 1}')
    (tmp_path / "epoch-01.pt").touch()
    assert local.averaging_windows(tmp_path) == ["1"]


def test_help_names_every_command():
    for command in ("setup", "dataset", "models", "train"):
        assert command in parser().format_help()


def test_local_build_covers_the_sources_of_the_pipeline():
    yaml = pytest.importorskip("yaml")
    sys.path.insert(0, str(ROOT / "corpus"))
    from build_local import FINEWEB2, SOURCES
    jobs = yaml.safe_load((ROOT / ".github/workflows/langid32-pipeline.yml").read_text(encoding="utf-8"))["jobs"]
    matrix = jobs["waiting-source"]["strategy"]["matrix"]["include"]
    online = {e["target"] for e in matrix if e["target"] != "fineweb2"} | {"common-voice", "leipzig", "tatoeba", "dgt"}
    assert set(SOURCES) == online
    assert sorted(FINEWEB2) == sorted(e["config"] for e in matrix if e["target"] == "fineweb2")


def test_local_build_shows_its_steps_without_running_them():
    done = subprocess.run([sys.executable, "corpus/build_local.py", "--profile", "test", "--scoring-python", "python3.11",
                           "--dry-run"], cwd=ROOT, capture_output=True, text=True)
    assert done.returncode == 0, done.stderr
    steps = [line for line in done.stdout.splitlines() if line.startswith("= ")]
    assert steps[0] == "= collect common-voice" and steps[-1] == "= dataset"


def packed(folder, include, key, monkeypatch, tmp_path):
    """An encrypted file as a workflow makes it."""
    import os
    archive = tmp_path / "made.bin"
    subprocess.run([sys.executable, str(ROOT / "ci/checkpoint.py"), "pack", "--root", str(folder), "--archive", str(archive),
                    "--key-env", "EXPORT_LANGID32_LEY", "--include", include], env={**os.environ, "EXPORT_LANGID32_LEY": key}, check=True)
    return archive


def test_a_build_is_opened_with_the_key_of_this_computer_only(tmp_path, monkeypatch, capsys):
    import shutil
    made = tmp_path / "made"
    (made / "out_of_scope").mkdir(parents=True)
    (made / "out_of_scope/bos_Latn.parquet").write_text("sentences")
    archive = packed(made, "out_of_scope", "k" * 40, monkeypatch, tmp_path)
    monkeypatch.setattr(github, "gh", lambda *a, stdin=None: shutil.copy(archive, a[a.index("--dir") + 1]))
    github.open_artifact("someone/langid-32", 5, "name", tmp_path / "opened", "k" * 40)
    assert (tmp_path / "opened/out_of_scope/bos_Latn.parquet").read_text() == "sentences"
    with pytest.raises(SystemExit, match="another one"):
        github.open_artifact("someone/langid-32", 5, "name", tmp_path / "wrong", "x" * 40)
    assert "kkkk" not in capsys.readouterr().out


def test_fetch_without_a_key_says_where_to_find_it(tmp_path, monkeypatch):
    monkeypatch.delenv("EXPORT_LANGID32_LEY", raising=False)
    monkeypatch.setattr(github, "EXPORT_KEY", tmp_path / "none")
    with pytest.raises(SystemExit, match="new-export-key"):
        github.export_key()


class FakeSettings(FakeGitHub):
    def __init__(self, monkeypatch, secrets):
        super().__init__(monkeypatch)
        self.secrets = secrets

    def api(self, path, *args):
        if path.endswith("/secrets?per_page=100"):
            return {"secrets": [{"name": n} for n in self.secrets]}
        if path.endswith("/permissions"):
            return {"enabled": True}
        if path == "repos/someone/langid-32":
            return {"permissions": {"admin": True}, "fork": True}
        return super().api(path, *args)


def test_setup_of_a_fork_makes_the_keys_and_never_shows_them(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(github, "EXPORT_KEY", tmp_path / "key")
    fake = FakeSettings(monkeypatch, ["HF_TOKEN"])
    main(["setup", "--dataset", "someone/data", "--contact", "me@example.org", "--yes"])
    sent = {a[2]: stdin for a, stdin in fake.changes if a[:2] == ("secret", "set")}
    assert set(sent) == {"LANGID32_CHECKPOINT_KEY", "EXPORT_LANGID32_LEY"}
    assert sent["EXPORT_LANGID32_LEY"] == github.EXPORT_KEY.read_text().strip() != sent["LANGID32_CHECKPOINT_KEY"]
    assert github.EXPORT_KEY.stat().st_mode & 0o077 == 0            # readable by its owner only
    shown = capsys.readouterr().out
    assert not any(value in shown or any(value in part for part in a) for value in sent.values() for a, _ in fake.changes)
    assert ("variable", "set", "LANGID32_CONTACT", "--repo", "someone/langid-32", "--body", "me@example.org") in [a for a, _ in fake.changes]


def test_setup_again_keeps_the_keys_unless_a_new_one_is_asked(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(github, "EXPORT_KEY", tmp_path / "key")
    everything = ["HF_TOKEN", "LANGID32_CHECKPOINT_KEY", "EXPORT_LANGID32_LEY"]
    fake = FakeSettings(monkeypatch, everything)
    main(["setup", "--yes"])
    assert not [a for a, _ in fake.changes if a[0] == "secret"]
    assert "not on this computer" in capsys.readouterr().out
    main(["setup", "--new-export-key", "--yes"])
    assert [a[2] for a, _ in fake.changes if a[0] == "secret"] == ["EXPORT_LANGID32_LEY"]


def test_the_commands_in_the_guide_exist():
    import shlex
    lines = [line for line in (ROOT / "docs/routes.md").read_text(encoding="utf-8").splitlines()
             if line.startswith("langid32 ") and "<" not in line]
    assert len(lines) > 10
    for line in lines:
        parser().parse_args(shlex.split(line)[1:])


def test_a_silent_step_says_it_is_still_working(capsys):
    import os
    sys.path.insert(0, str(ROOT / "corpus"))
    from build_local import run
    assert run([sys.executable, "-c", "import time; time.sleep(1); raise SystemExit(3)"], dict(os.environ), every=0.2) == 3
    assert "still working" in capsys.readouterr().out


def test_a_refused_source_is_tried_again(tmp_path, monkeypatch):
    sys.path.insert(0, str(ROOT / "corpus"))
    import build_local
    tried, waits, answers = [], [], iter([1, 1, 0, 1, 1])
    monkeypatch.setattr(build_local, "run", lambda command, env: tried.append(command) or next(answers))
    monkeypatch.setattr(build_local.time, "sleep", waits.append)
    build = build_local.Build(tmp_path, False)
    build.step("a", ["get"], tries=4, last=["--allow-failures"])
    assert len(tried) == 3 and waits == [300, 300] and (tmp_path / "done/a").is_file()
    with pytest.raises(SystemExit, match="Stopped at b"):
        build.step("b", ["get"], tries=2, last=["--allow-failures"])
    assert tried[-2:] == [["get"], ["get", "--allow-failures"]] and not (tmp_path / "done/b").exists()


def test_a_source_that_cannot_be_reached_does_not_hold_up_the_others(tmp_path, monkeypatch, capsys):
    monkeypatch.syspath_prepend(str(ROOT / "corpus"))
    import build_local
    tried = []

    def run(command, env, every=60):
        tried.append(command[command.index("--target") + 1])
        return int(tried[-1] == "dgt" and len(tried) < 8)      # reachable again once the others are done

    monkeypatch.setattr(build_local, "run", run)
    monkeypatch.setattr(build_local, "ROOT", tmp_path)
    monkeypatch.setattr(build_local, "PAUSE", 0)
    monkeypatch.setattr(build_local, "FINEWEB2", [])
    monkeypatch.setattr(build_local, "SOURCES", ["tatoeba", "dgt", "catalan", "korean"])
    real = build_local.Build.step
    monkeypatch.setattr(build_local.Build, "step",
                        lambda self, name, *a, **k: real(self, name, *a, **k) if name.startswith("collect") else sys.exit("collected"))
    monkeypatch.setattr(sys, "argv", ["build_local.py", "--profile", "test"])
    with pytest.raises(SystemExit, match="collected"):
        build_local.main()
    assert tried == ["tatoeba", "dgt", "dgt", "catalan", "korean", "dgt", "dgt", "dgt"]
    assert {p.name for p in (tmp_path / "builds/test/done").glob("collect*")} == {f"collect {s}" for s in build_local.SOURCES}
