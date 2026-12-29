#!/usr/bin/env python3
"""Task runner: tasks defined in files, queued per machine, run one at a time, supervised.

A task is a TOML file (docs/tasks.md): an id such as r16/a2-neighbours, the machine it runs
on, a frozen code folder, variables and steps. Each machine runs one copy of this file
(`serve`), which takes the next queued task whose prerequisites are done, runs its steps in
order and writes the task's status (state, step, exit codes, heartbeat) next to it. Nothing
else is needed to know what runs where: the dashboard and `status` only read those files.

Standard library only (Python 3.11+), so the same file runs on the Mac and on Windows.

On a machine (where the tasks run):
    python runner.py serve --machine NAME [--sandbox PROFILE]   run queued tasks, forever
    python runner.py enqueue SPEC [--trial | --with-trial]       queue a task file found here
    python runner.py dump                                        all tasks and their status (JSON)
    python runner.py cancel ID | retry ID
    python runner.py hash PATH | unpack ARCHIVE DEST --expect HASH

From the control machine (runs/machines.toml names every machine):
    python runner.py submit SPEC [--trial | --with-trial]       send a task file to its machine and queue it
    python runner.py send PATH --to MACHINE                      copy code or data there, checked by hash
    python runner.py status                                      every machine's tasks
    python runner.py start MACHINE | stop MACHINE | install MACHINE
    python runner.py cancel ID --on MACHINE | retry ID --on MACHINE

Files, under each machine's root: runs/tasks/<id with / as __>.toml (the task as queued),
.status.json (its state), .cancel (a request to stop it); runs/tasks/runner.json (the runner's
heartbeat); the task's outputs and step logs in runs/<id>/.
"""
from __future__ import annotations

import argparse
import datetime
import hashlib
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import tarfile
import tempfile
import time
import tomllib
from pathlib import Path

VERSION = 1
ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]*(/[A-Za-z0-9][A-Za-z0-9._-]*)*$")
NAME = re.compile(r"\{(\*?)([a-z_][a-z0-9_]*)\}")
WINDOWS = os.name == "nt"
POLL = 5                    # seconds between checks of a running step
STALE = 120                 # a heartbeat older than this: the runner is gone
FINAL = ("done", "failed", "cancelled", "blocked")
EPOCH_KEYS = ("epoch", "validation_macro_f1", "validation_cluster_f1", "validation_loss", "train_loss",
              "epoch_seconds", "learning_rate")
OFFLINE = {"HF_HUB_OFFLINE": "1", "HF_DATASETS_OFFLINE": "1", "TRANSFORMERS_OFFLINE": "1"}


class TaskError(ValueError):
    pass


def now() -> str:
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def age(stamp: str | None) -> float | None:
    if not stamp:
        return None
    then = datetime.datetime.strptime(stamp, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=datetime.timezone.utc)
    return (datetime.datetime.now(datetime.timezone.utc) - then).total_seconds()


def flat(task_id: str) -> str:
    if not ID.match(task_id):
        raise TaskError(f"task id {task_id!r}: letters, digits, . _ - and / only")
    return task_id.replace("/", "__")


def write_json(path: Path, data: dict) -> None:
    """Atomic write; on Windows a reader holding the file open can make replace fail a moment."""
    tmp = path.with_name(path.name + f".{os.getpid()}.tmp")
    tmp.write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    for attempt in range(20):
        try:
            os.replace(tmp, path)
            return
        except PermissionError:
            time.sleep(0.25)
    os.replace(tmp, path)


def read_json(path: Path) -> dict | None:
    for attempt in range(5):
        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except FileNotFoundError:
            return None
        except (json.JSONDecodeError, PermissionError):
            time.sleep(0.1)
    return None


# ---------------------------------------------------------------- task files

def parse(text: str) -> dict:
    """A task file, checked. Placeholders are expanded later, on the machine that runs it."""
    spec = tomllib.loads(text)
    known = {"id", "title", "detail", "machine", "code", "reference", "after", "priority", "network",
             "env", "vars", "inputs", "step", "trial"}
    unknown = set(spec) - known
    if unknown:
        raise TaskError(f"unknown keys {sorted(unknown)}")
    for key in ("id", "title", "machine", "code"):
        if not isinstance(spec.get(key), str) or not spec[key]:
            raise TaskError(f"{key!r} is required (text)")
    flat(spec["id"])
    for other in spec.get("after", []):
        flat(other)
    steps = spec.get("step")
    if not isinstance(steps, list) or not steps:
        raise TaskError("at least one [[step]] is required")
    names = set()
    for step in steps:
        extra = set(step) - {"name", "python", "command", "metrics", "needs", "required", "log", "env"}
        if extra:
            raise TaskError(f"step {step.get('name')!r}: unknown keys {sorted(extra)}")
        if not isinstance(step.get("name"), str) or not re.fullmatch(r"[A-Za-z0-9._ -]+", step["name"]):
            raise TaskError("every step needs a name (letters, digits, space . _ -)")
        if step["name"] in names:
            raise TaskError(f"two steps are named {step['name']!r}")
        names.add(step["name"])
        if ("python" in step) == ("command" in step):
            raise TaskError(f"step {step['name']!r}: give either python = [...] or command = [...]")
        args = step.get("python", step.get("command"))
        if not isinstance(args, list) or not args or not all(isinstance(a, str) for a in args):
            raise TaskError(f"step {step['name']!r}: arguments must be a list of text")
    trial = spec.get("trial", {})
    if set(trial) - {"vars"}:
        raise TaskError("[trial] takes only [trial.vars]")
    return spec


def variables(spec: dict, root: Path, out: Path, task_id: str) -> dict:
    """Built-in names, then the task's vars, each expanded against the ones before it."""
    values = {"root": str(root), "out": str(out), "id": task_id,
              "code": str((root / spec["code"]).resolve()) if not Path(spec["code"]).is_absolute() else spec["code"],
              "python": sys.executable}
    for name, value in spec.get("vars", {}).items():
        if name in values:
            raise TaskError(f"var {name!r} hides a built-in name")
        values[name] = expand_list(value, values) if isinstance(value, list) else expand(value, values)
    return values


def expand(text: str, values: dict) -> str:
    def one(match):
        star, name = match.groups()
        if name not in values:
            raise TaskError(f"unknown name {{{name}}} in {text!r}")
        if star or isinstance(values[name], list):
            raise TaskError(f"{{{name}}} is a list: write it as its own argument, {{*{name}}}")
        return str(values[name])
    return NAME.sub(one, text)


def expand_list(items: list, values: dict) -> list[str]:
    """Arguments: an item that is exactly {*name} takes the place of that list's items."""
    out = []
    for item in items:
        whole = NAME.fullmatch(item)
        if whole and whole.group(1):
            value = values.get(whole.group(2))
            if value is None:
                raise TaskError(f"unknown name {item}")
            out += value if isinstance(value, list) else [str(value)]
        else:
            out.append(expand(item, values))
    return out


def variant(spec: dict, trial: bool) -> dict:
    """The task itself, or its trial: id-trial, [trial.vars] over vars, the same steps."""
    if not trial:
        return spec
    spec = json.loads(json.dumps(spec))
    spec["id"] += "-trial"
    spec["title"] = "Trial: " + spec["title"]
    spec["vars"] = {**spec.get("vars", {}), **spec.get("trial", {}).get("vars", {})}
    spec["after"] = []
    spec.pop("reference", None)
    return spec


def plan(spec: dict, root: Path) -> dict:
    """Every step's arguments with names expanded (raises TaskError on an unknown name)."""
    out = root / "runs" / spec["id"]
    values = variables(spec, root, out, spec["id"])
    steps = []
    for step in spec["step"]:
        args = expand_list(step.get("python", step.get("command")), values)
        steps.append({"name": step["name"], "python": "python" in step, "args": args,
                      "metrics": bool(step.get("metrics", False)), "required": bool(step.get("required", True)),
                      "needs": [expand(n, values) for n in ([step["needs"]] if isinstance(step.get("needs"), str)
                                                            else step.get("needs", []))],
                      "env": {k: expand(str(v), values) for k, v in step.get("env", {}).items()},
                      "log": str(out / "logs" / (step.get("log") or f"{len(steps) + 1:02d}-{slug(step['name'])}.log"))})
    return {"out": str(out), "code": values["code"], "steps": steps,
            "env": {k: expand(str(v), values) for k, v in spec.get("env", {}).items()},
            "inputs": [expand(i, values) for i in spec.get("inputs", [])]}


def slug(name: str) -> str:
    return re.sub(r"[^A-Za-z0-9._-]+", "-", name).strip("-")


# ---------------------------------------------------------------- one machine's queue

class Queue:
    """runs/tasks under a machine's root."""

    def __init__(self, root: Path):
        self.root = Path(root).resolve()
        self.dir = self.root / "runs" / "tasks"
        self.dir.mkdir(parents=True, exist_ok=True)

    def spec_path(self, task_id): return self.dir / f"{flat(task_id)}.toml"
    def status_path(self, task_id): return self.dir / f"{flat(task_id)}.status.json"
    def cancel_path(self, task_id): return self.dir / f"{flat(task_id)}.cancel"

    def ids(self) -> list[str]:
        return sorted(p.name[:-len(".status.json")].replace("__", "/") for p in self.dir.glob("*.status.json"))

    def status(self, task_id) -> dict | None:
        return read_json(self.status_path(task_id))

    def save(self, status: dict) -> None:
        write_json(self.status_path(status["id"]), status)

    def spec(self, task_id) -> dict:
        return parse(self.spec_path(task_id).read_text(encoding="utf-8"))

    def enqueue(self, text: str, trial: bool = False, with_trial: bool = False, replace: bool = False) -> list[str]:
        """Queue a task (and its trial first, with_trial) after checking it can run here."""
        spec = parse(text)
        queued = []
        for variant_spec in ([variant(spec, True), spec] if with_trial else [variant(spec, trial)]):
            if with_trial and variant_spec is spec:
                variant_spec = dict(spec, after=[*spec.get("after", []), spec["id"] + "-trial"])
            self.check(variant_spec, replace)
            queued.append(variant_spec)
        for item in queued:
            self.spec_path(item["id"]).write_text(dump_toml(item), encoding="utf-8")
            self.cancel_path(item["id"]).unlink(missing_ok=True)
            steps = plan(item, self.root)["steps"]
            self.save({"id": item["id"], "title": item["title"], "detail": item.get("detail", ""),
                       "machine": item["machine"], "reference": item.get("reference"),
                       "after": item.get("after", []), "priority": int(item.get("priority", 0)),
                       "state": "queued", "submitted": now(), "attempt": 1,
                       "steps": [{"name": s["name"], "state": "pending", "log": s["log"], "metrics": s["metrics"],
                                  "required": s["required"]} for s in steps]})
        return [item["id"] for item in queued]

    def check(self, spec: dict, replace: bool) -> None:
        planned = plan(spec, self.root)
        code = Path(planned["code"])
        if not (code / "src").is_dir():
            raise TaskError(f"code folder {code} not found here (or has no src/): send it first")
        missing = [i for i in planned["inputs"] if not Path(i).exists()]
        if missing:
            raise TaskError(f"inputs not found here: {missing}")
        old = self.status(spec["id"])
        if old and old["state"] in ("queued", "running"):
            raise TaskError(f"{spec['id']} is already {old['state']}")
        if old and not replace:
            raise TaskError(f"{spec['id']} exists ({old['state']}): retry it, or queue with --replace")

    def cancel(self, task_id) -> str:
        status = self.status(task_id)
        if status is None:
            raise TaskError(f"no task {task_id}")
        if status["state"] in FINAL:
            return status["state"]
        self.cancel_path(task_id).write_text(now(), encoding="utf-8")
        if status["state"] == "queued":
            status.update(state="cancelled", ended=now(), reason="cancelled before it started")
            self.save(status)
            return "cancelled"
        return "stopping"

    def retry(self, task_id) -> None:
        status = self.status(task_id)
        if status is None:
            raise TaskError(f"no task {task_id}")
        if status["state"] in ("queued", "running"):
            raise TaskError(f"{task_id} is {status['state']}")
        self.cancel_path(task_id).unlink(missing_ok=True)
        status.update(state="queued", attempt=status.get("attempt", 1) + 1, reason=None,
                      started=None, ended=None, submitted=now())
        for step in status["steps"]:
            step.update(state="pending", started=None, ended=None, exit=None)
        self.save(status)
        # Tasks blocked only because this one had failed wait for it again.
        for other in self.ids():
            waiting = self.status(other)
            if waiting and waiting["state"] == "blocked" and task_id in waiting.get("after", []):
                self.retry(other)

    # -- reading, for status and the dashboard

    def dump(self) -> dict:
        runner = read_json(self.dir / "runner.json") or {}
        if runner:
            runner["alive"] = not runner.get("stopped") and (age(runner.get("heartbeat")) or 1e9) < STALE
        tasks = []
        for task_id in self.ids():
            status = self.status(task_id)
            if not status:
                continue
            if status["state"] == "running" and not runner.get("alive"):
                status["state_note"] = "runner not answering"
            status["history"] = []
            for step in status["steps"]:
                log = Path(step["log"])
                if step.get("metrics") and log.exists():
                    status["history"] += epochs(log)
                if step.get("state") == "running" and log.exists():
                    step["last_line"] = last_line(log)
            tasks.append(status)
        return {"version": VERSION, "root": str(self.root), "time": now(), "runner": runner,
                "tasks": tasks, "load": load()}


def dump_toml(spec: dict) -> str:
    """The task as queued (TOML), so the machine keeps exactly what it runs."""
    def value(v):
        if isinstance(v, bool):
            return "true" if v else "false"
        if isinstance(v, (int, float)):
            return str(v)
        if isinstance(v, list):
            return "[" + ", ".join(value(x) for x in v) + "]"
        if isinstance(v, dict):
            return "{ " + ", ".join(f"{json.dumps(k)} = {value(x)}" for k, x in v.items()) + " }"
        return json.dumps(v, ensure_ascii=False)
    lines = []
    tables = {k: v for k, v in spec.items() if isinstance(v, dict)}
    for key, v in spec.items():
        if key != "step" and not isinstance(v, dict):
            lines.append(f"{key} = {value(v)}")
    for key, table in tables.items():
        flat_items = {k: x for k, x in table.items() if not isinstance(x, dict)}
        lines += ["", f"[{key}]"] + [f"{json.dumps(k)} = {value(x)}" for k, x in flat_items.items()]
        for sub, inner in table.items():
            if isinstance(inner, dict):
                lines += ["", f"[{key}.{sub}]"] + [f"{json.dumps(k)} = {value(x)}" for k, x in inner.items()]
    for step in spec["step"]:
        lines += ["", "[[step]]"] + [f"{k} = {value(x)}" for k, x in step.items()]
    return "\n".join(lines) + "\n"


def epochs(log: Path) -> list[dict]:
    out = []
    with log.open(encoding="utf-8", errors="replace") as handle:
        for line in handle:
            if line.startswith('{"epoch"') and "validation_" in line:
                try:
                    row = json.loads(line)
                except json.JSONDecodeError:
                    continue
                out.append({k: row.get(k) for k in EPOCH_KEYS})
    return out


def last_line(log: Path) -> str:
    with log.open("rb") as handle:
        handle.seek(max(0, log.stat().st_size - 4000))
        lines = [l for l in handle.read().decode("utf-8", "replace").replace("\r", "\n").split("\n") if l.strip()]
    return lines[-1][:240] if lines else ""


def load() -> str | None:
    if shutil.which("nvidia-smi"):
        try:
            text = subprocess.run(["nvidia-smi", "--query-gpu=utilization.gpu,memory.used,memory.total,temperature.gpu",
                                   "--format=csv,noheader"], capture_output=True, text=True, timeout=10).stdout
            return "GPU " + text.strip()
        except Exception:
            return None
    if hasattr(os, "getloadavg"):
        return "load average " + " / ".join(f"{x:.1f}" for x in os.getloadavg())
    return None


# ---------------------------------------------------------------- serving: running tasks

def alive(pid: int) -> bool:
    if WINDOWS:
        import ctypes
        handle = ctypes.windll.kernel32.OpenProcess(0x1000, False, pid)   # PROCESS_QUERY_LIMITED_INFORMATION
        if not handle:
            return False
        code = ctypes.c_ulong()
        ctypes.windll.kernel32.GetExitCodeProcess(handle, ctypes.byref(code))
        ctypes.windll.kernel32.CloseHandle(handle)
        return code.value == 259                                           # STILL_ACTIVE
    try:
        os.kill(pid, 0)
        return True
    except OSError:
        return False


def stop_tree(process: subprocess.Popen) -> None:
    if WINDOWS:
        subprocess.run(["taskkill", "/PID", str(process.pid), "/T", "/F"], capture_output=True)
        return
    try:
        os.killpg(process.pid, signal.SIGTERM)
        process.wait(15)
    except (ProcessLookupError, subprocess.TimeoutExpired):
        try:
            os.killpg(process.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass


def keep_awake() -> None:
    if WINDOWS:   # ES_CONTINUOUS | ES_SYSTEM_REQUIRED, for this thread, while it lives
        import ctypes
        ctypes.windll.kernel32.SetThreadExecutionState(0x80000000 | 0x00000001)


class Runner:
    def __init__(self, queue: Queue, machine: str, sandbox: str | None = None):
        self.queue, self.machine = queue, machine
        self.sandbox = str((queue.root / sandbox).resolve()) if sandbox else None
        self.info = {"pid": os.getpid(), "machine": machine, "started": now(), "version": VERSION,
                     "python": sys.executable, "sandbox": self.sandbox, "task": None}

    def beat(self, task: str | None = None) -> None:
        self.info.update(heartbeat=now(), task=task)
        write_json(self.queue.dir / "runner.json", self.info)

    def claim(self) -> None:
        """One runner per machine; tasks left running by a runner that died are marked interrupted."""
        other = read_json(self.queue.dir / "runner.json")
        if other and other.get("pid") != os.getpid() and alive(int(other["pid"])) \
                and (age(other.get("heartbeat")) or 1e9) < STALE:
            raise SystemExit(f"a runner already serves {self.queue.root} (pid {other['pid']})")
        self.beat()
        for task_id in self.queue.ids():
            status = self.queue.status(task_id)
            if status and status["state"] == "running":
                status.update(state="failed", ended=now(), reason="interrupted: the runner stopped while it ran")
                for step in status["steps"]:
                    if step["state"] == "running":
                        step.update(state="failed", ended=now(), exit=None)
                self.queue.save(status)

    def next_task(self) -> dict | None:
        ready = []
        for task_id in self.queue.ids():
            status = self.queue.status(task_id)
            if not status or status["state"] != "queued" or status.get("machine") != self.machine:
                continue
            before = [self.queue.status(a) for a in status.get("after", [])]
            if any(b is None or b["state"] in ("failed", "cancelled", "blocked") for b in before):
                bad = [a for a, b in zip(status["after"], before) if b is None or b["state"] != "done"]
                status.update(state="blocked", ended=now(), reason=f"prerequisite not done: {', '.join(bad)}")
                self.queue.save(status)
                continue
            if all(b["state"] == "done" for b in before):
                ready.append(status)
        ready.sort(key=lambda s: (-s.get("priority", 0), s["submitted"], s["id"]))
        return ready[0] if ready else None

    def serve(self, once: bool = False) -> None:
        self.claim()
        stop = self.queue.dir / "runner.stop"
        stop.unlink(missing_ok=True)
        while True:
            if stop.exists():          # asked to stop: only between tasks
                stop.unlink(missing_ok=True)
                self.info["stopped"] = now()
                self.beat()
                return
            task = self.next_task()
            if task:
                self.run(task)
            elif once:
                return
            else:
                self.beat()
                time.sleep(POLL)

    def run(self, status: dict) -> None:
        task_id = status["id"]
        spec = self.queue.spec(task_id)
        planned = plan(spec, self.queue.root)
        status.update(state="running", started=now(), runner_pid=os.getpid())
        self.queue.save(status)
        keep_awake()
        env = dict(os.environ, PYTHONPATH=str(Path(planned["code"]) / "src"), PYTHONUNBUFFERED="1",
                   PYTHONIOENCODING="utf-8", LANGID32_TASK=task_id)
        network = bool(spec.get("network", False))
        if not network:
            env.update(OFFLINE)
        env.update(planned["env"])
        Path(planned["out"], "logs").mkdir(parents=True, exist_ok=True)
        problems, stopped = 0, None
        for index, (step, row) in enumerate(zip(planned["steps"], status["steps"])):
            row.update(metrics=step["metrics"], required=step["required"], log=step["log"])
            if stopped:
                row.update(state="skipped", reason=stopped)
                continue
            missing = [n for n in step["needs"] if not Path(n).exists()]
            if missing:
                row.update(state="skipped", reason=f"missing {', '.join(missing)}")
                self.queue.save(status)
                continue
            args = ([sys.executable] if step["python"] else []) + step["args"]
            if self.sandbox and not network:
                args = ["sandbox-exec", "-f", self.sandbox] + args
            row.update(state="running", started=now(), exit=None)
            status["step"] = index + 1
            self.queue.save(status)
            with open(step["log"], "a", encoding="utf-8") as log:
                log.write(f"=== {now()} {task_id} step {step['name']} (attempt {status.get('attempt', 1)})\n")
                log.flush()
                process = subprocess.Popen(args, cwd=planned["code"], env={**env, **step["env"]}, stdout=log, stderr=subprocess.STDOUT,
                                           stdin=subprocess.DEVNULL, start_new_session=not WINDOWS,
                                           creationflags=subprocess.CREATE_NEW_PROCESS_GROUP if WINDOWS else 0)
                row["pid"] = process.pid
                self.queue.save(status)
                while process.poll() is None:
                    self.beat(task_id)
                    if self.queue.cancel_path(task_id).exists():
                        stop_tree(process)
                        stopped = "cancelled"
                        break
                    time.sleep(POLL)
                code = process.wait()
            row.update(ended=now(), exit=code, state="done" if code == 0 and not stopped else
                       "cancelled" if stopped else "failed")
            if row["state"] == "failed":
                problems += 1
                if step["required"]:
                    stopped = f"step {step['name']} failed (exit {code})"
            self.queue.save(status)
        if stopped == "cancelled":
            status.update(state="cancelled", reason="cancelled while it ran")
        elif stopped:
            status.update(state="failed", reason=stopped)
        else:
            status.update(state="done", reason=f"{problems} optional step(s) failed" if problems else None)
        status.update(ended=now(), step=None)
        self.queue.save(status)
        self.beat()


# ---------------------------------------------------------------- copying code and data (by hash)

def tree_hash(path: Path) -> str | None:
    """sha256 over the relative names and contents of every file (caches excluded)."""
    path = Path(path)
    if not path.exists():
        return None
    digest = hashlib.sha256()
    files = [path] if path.is_file() else sorted(
        (p for p in path.rglob("*") if p.is_file() and "__pycache__" not in p.parts and not p.name.startswith("._")),
        key=lambda p: p.relative_to(path).parts)       # not the paths: Windows sorts those without regard to case
    for file in files:
        digest.update((file.relative_to(path).as_posix() if path.is_dir() else file.name).encode() + b"\0")
        with file.open("rb") as handle:
            for block in iter(lambda: handle.read(1 << 20), b""):
                digest.update(block)
        digest.update(b"\0")
    return digest.hexdigest()


def pack(path: Path, archive: Path) -> None:
    path = Path(path)

    def keep(info):
        name = Path(info.name)
        return None if "__pycache__" in name.parts or name.name.startswith("._") else info
    with tarfile.open(archive, "w:gz") as tar:
        tar.add(path, arcname=path.name, filter=keep)


def unpack(archive: Path, dest: Path, expect: str) -> None:
    """Extract into dest's parent under dest's name, then check the hash; a mismatch removes it."""
    dest = Path(dest)
    dest.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=dest.parent) as tmp:
        with tarfile.open(archive) as tar:
            tar.extractall(tmp, filter="data")
        (inner,) = list(Path(tmp).iterdir())
        got = tree_hash(inner)
        if got != expect:
            raise TaskError(f"hash differs after copy: {got} != {expect}")
        if dest.exists():
            raise TaskError(f"{dest} exists with other contents: not replaced")
        os.replace(inner, dest)
    Path(archive).unlink(missing_ok=True)


# ---------------------------------------------------------------- machines (control side)

def machines(path: Path) -> dict:
    """runs/machines.toml: [machine.NAME] root, python, ssh (remote only), os, sandbox, hardware."""
    data = tomllib.loads(Path(path).read_text(encoding="utf-8")).get("machine", {})
    for name, item in data.items():
        for key in ("root", "python"):
            if key not in item:
                raise TaskError(f"machines: {name} needs {key}")
    return data


class Machine:
    def __init__(self, name: str, item: dict):
        self.name, self.item = name, item
        self.ssh = item.get("ssh")
        self.windows = item.get("os") == "windows"
        self.root = item["root"]
        sep = "\\" if self.windows else "/"
        self.python = self.join(item["python"])
        self.runner = self.join("runs/tasks/runner.py")
        self.sep = sep

    def join(self, rel: str) -> str:
        if Path(rel).is_absolute() or re.match(r"^[A-Za-z]:", rel):
            return rel
        return self.root.rstrip("/\\") + "/" + rel

    def call(self, *args: str, input_text: str | None = None, timeout: int = 120) -> str:
        """runner.py ARGS on this machine; returns stdout, raises on failure."""
        command = [self.python, self.runner, *args]
        if self.ssh:
            command = ["ssh", "-o", "BatchMode=yes", "-o", "ConnectTimeout=10", self.ssh, " ".join(command)]
        result = subprocess.run(command, capture_output=True, text=True, encoding="utf-8", errors="replace",
                                input=input_text, timeout=timeout)
        if result.returncode:
            raise TaskError(f"{self.name}: {result.stderr.strip()[-800:] or result.stdout.strip()[-800:]}")
        return result.stdout

    def copy_to(self, local: Path, remote_rel: str) -> None:
        if self.ssh:
            subprocess.run(["scp", "-q", str(local), f"{self.ssh}:{self.join(remote_rel)}"], check=True, timeout=7200)
        else:
            shutil.copy(local, self.join(remote_rel))


def control(args) -> dict:
    return machines(Path(args.machines))


def machine_of(all_machines: dict, name: str) -> Machine:
    if name not in all_machines:
        raise TaskError(f"no machine {name!r} in the machines file ({', '.join(all_machines)})")
    return Machine(name, all_machines[name])


def submit(args) -> None:
    text = Path(args.spec).read_text(encoding="utf-8")
    spec = parse(text)
    target = machine_of(control(args), spec["machine"])
    flags = (["--trial"] if args.trial else []) + (["--with-trial"] if args.with_trial else []) + \
            (["--replace"] if args.replace else [])
    # The file travels on stdin: no copy step, and the target checks it against its own files.
    print(target.call("enqueue", "-", *flags, input_text=text).strip())


def send(args) -> None:
    """Copy a folder or file under the root to the same place on another machine, checked by hash."""
    all_machines = control(args)
    local_root = Path(args.root).resolve()
    source = Path(args.path).resolve()
    rel = source.relative_to(local_root).as_posix()
    target = machine_of(all_machines, args.to)
    want = tree_hash(source)
    there = target.call("hash", rel).strip()
    if there == want:
        print(f"{rel}: already on {target.name} (same hash)")
        return
    if there != "missing":
        raise TaskError(f"{rel} exists on {target.name} with other contents: not replaced (use another name)")
    with tempfile.TemporaryDirectory() as tmp:
        archive = Path(tmp) / f"{source.name}.tar.gz"
        pack(source, archive)
        incoming = f"runs/tasks/incoming-{source.name}.tar.gz"
        target.call("mkdirs", "runs/tasks")
        target.copy_to(archive, incoming)
    target.call("unpack", incoming, rel, "--expect", want, timeout=7200)
    print(f"{rel}: copied to {target.name}, hash {want[:16]} checked")


def status_all(args) -> None:
    for name, item in control(args).items():
        try:
            data = json.loads(Machine(name, item).call("dump"))
        except Exception as error:
            print(f"{name}: not reachable ({str(error)[:200]})")
            continue
        runner = data.get("runner") or {}
        print(f"{name}: runner {'running' if runner.get('alive') else 'NOT running'}"
              f"{', on ' + runner['task'] if runner.get('task') else ''} · {data.get('load') or ''}")
        for task in data["tasks"]:
            steps = task["steps"]
            done = sum(s["state"] == "done" for s in steps)
            current = next((s["name"] for s in steps if s["state"] == "running"), "")
            print(f"  {task['state']:9} {task['id']:44} {done}/{len(steps)} steps {current}"
                  f"{' · ' + task['reason'] if task.get('reason') else ''}")


def start(args) -> None:
    item = control(args)[args.machine]
    target = Machine(args.machine, item)
    serve = [target.python, target.runner, "serve", "--machine", args.machine]
    if item.get("sandbox"):
        serve += ["--sandbox", item["sandbox"]]
    log = target.join("runs/tasks/runner.log")
    if target.ssh and target.windows:
        line = " ".join(serve)
        script = (f"$r = Invoke-CimMethod -ClassName Win32_Process -MethodName Create -Arguments "
                  f"@{{ CommandLine = 'cmd /c {line} >> {log} 2>&1'; CurrentDirectory = '{target.root}' }}; $r.ReturnValue")
        out = subprocess.run(["ssh", target.ssh, script], capture_output=True, text=True, timeout=60).stdout.strip()
        print(f"{args.machine}: started (return value {out})")
    elif target.ssh:
        subprocess.run(["ssh", target.ssh, f"cd {target.root} && nohup {' '.join(serve)} >> {log} 2>&1 < /dev/null &"],
                       check=True, timeout=60)
        print(f"{args.machine}: started")
    else:
        prefix = ["caffeinate", "-i"] if shutil.which("caffeinate") else []
        with open(log, "a") as handle:
            subprocess.Popen(prefix + serve, cwd=target.root, stdout=handle, stderr=subprocess.STDOUT,
                             stdin=subprocess.DEVNULL, start_new_session=True)
        print(f"{args.machine}: started")


def install(args) -> None:
    """Copy this file to runs/tasks/runner.py on a machine (a running runner keeps the old copy until restarted)."""
    target = machine_of(control(args), args.machine)
    if target.ssh:
        folder = target.join("runs/tasks")
        make = f"New-Item -ItemType Directory -Force '{folder}' | Out-Null" if target.windows else f"mkdir -p '{folder}'"
        subprocess.run(["ssh", target.ssh, make], check=True, timeout=60)
    else:
        Path(target.join("runs/tasks")).mkdir(parents=True, exist_ok=True)
    target.copy_to(Path(__file__).resolve(), "runs/tasks/runner.py")
    print(f"{args.machine}: runner.py installed ({tree_hash(Path(__file__))[:16]})")


# ---------------------------------------------------------------- command line

def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--root", default=str(Path(__file__).resolve().parents[2]),
                        help="this machine's root (default: two folders above runs/tasks/runner.py)")
    parser.add_argument("--machines", help="machines file (default: ROOT/runs/machines.toml)")
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("serve"); p.add_argument("--machine", required=True); p.add_argument("--sandbox")
    p.add_argument("--once", action="store_true", help="run what is ready, then stop")
    for name in ("enqueue", "submit"):
        p = sub.add_parser(name); p.add_argument("spec")
        p.add_argument("--trial", action="store_true", help="queue only the trial ([trial.vars], id-trial)")
        p.add_argument("--with-trial", action="store_true", help="queue the trial, then the task after it")
        p.add_argument("--replace", action="store_true", help="queue again over a finished task of the same id")
    sub.add_parser("dump")
    sub.add_parser("status")
    for name in ("cancel", "retry"):
        p = sub.add_parser(name); p.add_argument("id"); p.add_argument("--on", help="machine (default: here)")
    p = sub.add_parser("hash"); p.add_argument("path")
    p = sub.add_parser("mkdirs"); p.add_argument("path")
    p = sub.add_parser("unpack"); p.add_argument("archive"); p.add_argument("dest"); p.add_argument("--expect", required=True)
    p = sub.add_parser("send"); p.add_argument("path"); p.add_argument("--to", required=True)
    p = sub.add_parser("start"); p.add_argument("machine")
    p = sub.add_parser("install"); p.add_argument("machine")
    p = sub.add_parser("stop"); p.add_argument("machine", nargs="?", help="machine (default: here)")
    args = parser.parse_args(argv)
    root = Path(args.root)
    args.machines = args.machines or str(root / "runs" / "machines.toml")
    try:
        if args.command == "serve":
            Runner(Queue(root), args.machine, args.sandbox).serve(args.once)
        elif args.command == "enqueue":
            text = sys.stdin.read() if args.spec == "-" else Path(args.spec).read_text(encoding="utf-8")
            ids = Queue(root).enqueue(text, args.trial, args.with_trial, args.replace)
            print("queued " + ", ".join(ids))
        elif args.command == "submit":
            submit(args)
        elif args.command == "dump":
            print(json.dumps(Queue(root).dump(), ensure_ascii=False))
        elif args.command == "status":
            status_all(args)
        elif args.command in ("cancel", "retry"):
            if args.on:
                print(machine_of(control(args), args.on).call(args.command, args.id).strip())
            elif args.command == "cancel":
                print(Queue(root).cancel(args.id))
            else:
                Queue(root).retry(args.id)
                print(f"{args.id} queued again")
        elif args.command == "hash":
            print(tree_hash(root / args.path) or "missing")
        elif args.command == "mkdirs":
            (root / args.path).mkdir(parents=True, exist_ok=True)
        elif args.command == "unpack":
            unpack(root / args.archive, root / args.dest, args.expect)
            print("ok")
        elif args.command == "send":
            send(args)
        elif args.command == "start":
            start(args)
        elif args.command == "install":
            install(args)
        elif args.command == "stop":
            if args.machine:
                print(machine_of(control(args), args.machine).call("stop").strip())
            else:
                (Queue(root).dir / "runner.stop").write_text(now(), encoding="utf-8")
                print("the runner stops after its current task")
    except TaskError as error:
        sys.exit(f"error: {error}")


if __name__ == "__main__":
    main()
