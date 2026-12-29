"""The task runner: task files, queue, steps, status, cancel, retry, trial, copies by hash."""
import importlib.util
import json
import sys
import threading
import time
from pathlib import Path

import pytest

PATH = Path(__file__).resolve().parents[2] / "training" / "runner.py"
spec_ = importlib.util.spec_from_file_location("runner", PATH)
runner = importlib.util.module_from_spec(spec_)
sys.modules["runner"] = runner
spec_.loader.exec_module(runner)

TASK = '''
id = "r1/demo"
title = "Demo"
machine = "here"
code = "code"
reference = "r0/demo"

[vars]
data = "{root}/data"
extra = ["--epochs", "3"]

[trial.vars]
extra = ["--epochs", "1"]

[[step]]
name = "train"
python = ["{code}/train.py", "--data", "{data}", "--out", "{out}", "{*extra}"]
metrics = true

[[step]]
name = "evaluate"
python = ["{code}/evaluate.py", "{out}"]
needs = "{out}/model.txt"
required = false
env = { STEP_ONLY = "{id}" }
'''

TRAIN = '''import json, os, sys, pathlib
assert "STEP_ONLY" not in os.environ
args = sys.argv[1:]
epochs = int(args[args.index("--epochs") + 1])
out = pathlib.Path(args[args.index("--out") + 1])
for e in range(1, epochs + 1):
    print(json.dumps({"epoch": e, "validation_macro_f1": 0.5 + e / 10, "train_loss": 1 / e}), flush=True)
(out / "model.txt").write_text("ok")
'''


@pytest.fixture
def root(tmp_path):
    (tmp_path / "code" / "src").mkdir(parents=True)
    (tmp_path / "code" / "train.py").write_text(TRAIN)
    (tmp_path / "code" / "evaluate.py").write_text("import os, sys; sys.exit(3 if os.environ['STEP_ONLY'] == 'r1/demo' else 9)")
    (tmp_path / "data").mkdir()
    return tmp_path


def serve(root):
    runner.POLL = 0.05
    runner.Runner(runner.Queue(root), "here").serve(once=True)


def test_parse_rejects_mistakes():
    with pytest.raises(runner.TaskError, match="required"):
        runner.parse('title = "x"\nmachine = "m"\ncode = "c"\n[[step]]\nname = "a"\npython = ["x"]')
    with pytest.raises(runner.TaskError, match="either python"):
        runner.parse(TASK.replace('python = ["{code}/evaluate.py", "{out}"]', 'command = ["x"]\npython = ["y"]'))
    with pytest.raises(runner.TaskError, match="unknown keys"):
        runner.parse("colour = 1\n" + TASK)


def test_plan_expands_names_and_lists(root):
    planned = runner.plan(runner.parse(TASK), root)
    train = planned["steps"][0]["args"]
    assert train[-2:] == ["--epochs", "3"] and train[2] == f"{root}/data"
    assert planned["out"] == str(root / "runs" / "r1" / "demo")
    trial = runner.plan(runner.variant(runner.parse(TASK), True), root)
    assert trial["steps"][0]["args"][-1] == "1" and trial["out"].endswith("demo-trial")
    with pytest.raises(runner.TaskError, match="unknown name"):
        runner.plan(runner.parse(TASK.replace("{data}", "{missing}")), root)
    with pytest.raises(runner.TaskError, match="is a list"):
        runner.plan(runner.parse(TASK.replace('"{*extra}"', '"x{extra}"')), root)


def test_task_runs_steps_and_keeps_status(root):
    queue = runner.Queue(root)
    assert queue.enqueue(TASK) == ["r1/demo"]
    serve(root)
    status = queue.status("r1/demo")
    assert status["state"] == "done" and "1 optional" in status["reason"]
    assert [s["state"] for s in status["steps"]] == ["done", "failed"]
    assert status["steps"][1]["exit"] == 3
    dump = queue.dump()
    assert dump["runner"]["machine"] == "here"
    (task,) = dump["tasks"]
    assert [h["epoch"] for h in task["history"]] == [1, 2, 3] and task["reference"] == "r0/demo"
    with pytest.raises(runner.TaskError, match="exists"):
        queue.enqueue(TASK)


def test_required_failure_stops_and_retry_runs_again(root):
    (root / "code" / "train.py").write_text("import sys; sys.exit(2)")
    queue = runner.Queue(root)
    queue.enqueue(TASK)
    serve(root)
    status = queue.status("r1/demo")
    assert status["state"] == "failed" and [s["state"] for s in status["steps"]] == ["failed", "skipped"]
    (root / "code" / "train.py").write_text(TRAIN)
    queue.retry("r1/demo")
    serve(root)
    status = queue.status("r1/demo")
    assert status["state"] == "done" and status["attempt"] == 2


def test_with_trial_runs_trial_first_and_blocks_on_failure(root):
    queue = runner.Queue(root)
    assert queue.enqueue(TASK, with_trial=True) == ["r1/demo-trial", "r1/demo"]
    assert queue.status("r1/demo")["after"] == ["r1/demo-trial"]
    serve(root)
    assert queue.status("r1/demo-trial")["state"] == "done" and queue.status("r1/demo")["state"] == "done"
    other = TASK.replace('id = "r1/demo"', 'id = "r1/other"')
    (root / "code" / "train.py").write_text("import sys; sys.exit(1)")
    queue.enqueue(other, with_trial=True)
    serve(root)
    assert queue.status("r1/other-trial")["state"] == "failed"
    assert queue.status("r1/other")["state"] == "blocked"
    (root / "code" / "train.py").write_text(TRAIN)
    queue.retry("r1/other-trial")                  # the blocked task waits for the trial again
    assert queue.status("r1/other")["state"] == "queued"
    serve(root)
    assert queue.status("r1/other")["state"] == "done"


def test_cancel_queued_and_running(root):
    queue = runner.Queue(root)
    queue.enqueue(TASK)
    assert queue.cancel("r1/demo") == "cancelled"
    (root / "code" / "train.py").write_text("import time; time.sleep(60)")
    queue.enqueue(TASK.replace('id = "r1/demo"', 'id = "r1/slow"'))
    thread = threading.Thread(target=serve, args=(root,))
    thread.start()
    for _ in range(100):
        if (queue.status("r1/slow") or {}).get("state") == "running":
            break
        time.sleep(0.05)
    assert queue.cancel("r1/slow") == "stopping"
    thread.join(30)
    assert queue.status("r1/slow")["state"] == "cancelled"


def test_check_needs_code_and_inputs(root):
    queue = runner.Queue(root)
    with pytest.raises(runner.TaskError, match="code folder"):
        queue.enqueue(TASK.replace('code = "code"', 'code = "nowhere"'))
    with pytest.raises(runner.TaskError, match="inputs"):
        queue.enqueue(TASK.replace('reference = "r0/demo"', 'reference = "r0/demo"\ninputs = ["{root}/absent"]'))


def test_interrupted_task_is_marked_failed(root):
    queue = runner.Queue(root)
    queue.enqueue(TASK)
    status = queue.status("r1/demo")
    status["state"] = "running"
    queue.save(status)
    runner.Runner(queue, "here").claim()
    assert queue.status("r1/demo")["state"] == "failed"
    assert "interrupted" in queue.status("r1/demo")["reason"]


def test_toml_copy_reads_back(root):
    spec = runner.parse(TASK)
    assert runner.parse(runner.dump_toml(spec)) == spec


def test_pack_unpack_checks_hash(tmp_path):
    source = tmp_path / "a" / "code"
    (source / "src").mkdir(parents=True)
    (source / "src" / "x.py").write_text("print(1)")
    want = runner.tree_hash(source)
    archive = tmp_path / "c.tar.gz"
    runner.pack(source, archive)
    runner.unpack(archive, tmp_path / "b" / "code", want)
    assert runner.tree_hash(tmp_path / "b" / "code") == want
    runner.pack(source, archive)
    with pytest.raises(runner.TaskError, match="hash differs"):
        runner.unpack(archive, tmp_path / "b" / "other", "0" * 64)
    assert not (tmp_path / "b" / "other").exists()


def test_stop_request_ends_serving_between_tasks(root):
    queue = runner.Queue(root)
    queue.enqueue(TASK)
    (queue.dir / "runner.stop").write_text("now")
    thread = threading.Thread(target=lambda: runner.Runner(queue, "here").serve())
    (queue.dir / "runner.stop").unlink()
    thread.start()
    for _ in range(200):
        if queue.status("r1/demo")["state"] == "done":
            break
        time.sleep(0.05)
    (queue.dir / "runner.stop").write_text("now")
    thread.join(10)
    assert not thread.is_alive() and queue.dump()["runner"]["alive"] is False


def test_tree_hash_does_not_depend_on_the_system_order(tmp_path, monkeypatch):
    """Windows sorts paths without regard to case: README.md after a.py. The hash is the same on both."""
    import pathlib
    folder = tmp_path / "code"
    folder.mkdir()
    for name in ("README.md", "a.py", "b.py"):
        (folder / name).write_text(name)
    want = runner.tree_hash(folder)
    monkeypatch.setattr(pathlib.PurePath, "__lt__", lambda a, b: str(a).lower() < str(b).lower())
    assert runner.tree_hash(folder) == want
