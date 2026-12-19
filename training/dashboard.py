"""Local dashboard: what is training where, epoch by epoch, and the scores of every report.

    .venv/bin/python training/dashboard.py            # then open http://127.0.0.1:8765

Reads, read-only:
- the Mac's runs/r*/progress.log, runs/r*/<route>.log (one JSON line per epoch),
  runs/r*/<route>/training-report.json, test-report.json and validation-report.json;
- pampam's runs\\r*\\progress.log and route logs over ssh (every few minutes, in the
  background), plus its GPU load from nvidia-smi.
- each machine's task runner (runs/machines.toml, training/runner.py `dump`): the tasks queued,
  running and finished, their steps and epochs. This is the source for all new work;
- runs/queue.json: work started before the runner (read only, no new entries).
Serves an HTML page and /api/state (JSON). Binds to 127.0.0.1 only. No sentence text is read.
"""
from __future__ import annotations

import argparse
import base64
import hashlib
import json
import os
import re
import subprocess
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RUNS = ROOT / "runs"
ROUND = re.compile(r"^r\d+$")
PROGRESS = re.compile(r"^(\S+Z) (start|end|waiting for)\s+(.*?)(?: exit=(-?\d+))?$")
REMOTE_ROOT = os.environ.get("LANGID32_REMOTE_ROOT", r"C:\langid32-native")   # project folder on the CUDA machine
QUEUE = RUNS / "queue.json"
LANGUAGES = ("hr", "nb", "nn", "da", "bg", "es", "zh")
SEPARATIONS = ("hr vs bos_Latn+srp_Latn", "nb vs nn", "da vs nb", "bg vs mkd_Cyrl",
               "es vs ast_Latn+glg_Latn+arg_Latn+ext_Latn", "zh vs yue_Hani+wuu_Hani")


def epochs_from(lines) -> list[dict]:
    keep = ("epoch", "validation_macro_f1", "validation_macro_f1_default_threshold",
            "validation_loss", "train_loss", "epoch_seconds", "learning_rate")
    out = []
    for line in lines:
        line = line.strip()
        if line.startswith('{"epoch"'):
            try:
                row = json.loads(line)
            except json.JSONDecodeError:
                continue
            if "validation_macro_f1" in row:          # skip other per-epoch notes (e.g. lean_rows)
                out.append({k: row.get(k) for k in keep})
    return out


def progress_from(lines) -> list[dict]:
    events = []
    for line in lines:
        match = PROGRESS.match(line.strip())
        if match:
            when, what, name, code = match.groups()
            events.append({"time": when, "event": what, "name": name.strip(),
                           "exit": None if code is None else int(code)})
    return events


ROUTES = ("a1", "a2", "b", "b1", "b2")


def is_route(name: str) -> bool:
    """A model route, or an experiment arm of one (e.g. a2-groups in round 5)."""
    return name in ROUTES or name.split("-", 1)[0] in ROUTES


def run_states(machine: str, round_name: str, events: list[dict], logs: dict,
               finished: set[str] = frozenset()) -> list[dict]:
    """One entry per route log, with its state from the progress log.

    A route whose training report exists (`finished`) is done whatever the progress log says
    (round 2 was restarted by hand, so its log has starts without ends).
    """
    routes = {}
    for e in events:
        if e["event"] in ("start", "end"):
            item = routes.setdefault(e["name"], {"started": None, "ended": None, "exit": None})
            if e["event"] == "start":
                item.update(started=e["time"], ended=None, exit=None)
            else:
                item.update(ended=e["time"], exit=e["exit"])
    waiting = any(e["event"] == "waiting for" for e in events) and not routes
    out = []
    for route in sorted(set(routes) | set(logs)):
        info = routes.get(route, {})
        history = logs.get(route, [])
        if not info and not history and route not in finished:
            continue                  # a log of something else (an evaluation, a re-quantisation)
        if route in finished:
            state = "done"
        elif info.get("ended"):
            state = "done" if info.get("exit") == 0 else f"failed (exit {info.get('exit')})"
        elif info.get("started"):
            state = "running"
        else:
            state = "finished earlier" if history else "queued"
        seconds = [h["epoch_seconds"] for h in history if h.get("epoch_seconds")]
        out.append({"machine": machine, "round": round_name, "route": route, "state": state,
                    "started": info.get("started"), "ended": info.get("ended"),
                    "epochs_done": len(history),
                    "mean_epoch_minutes": round(sum(seconds) / len(seconds) / 60, 1) if seconds else None,
                    "best_validation_macro_f1": max((h["validation_macro_f1"] or 0 for h in history), default=None),
                    "history": history})
    if waiting:
        last = [e for e in events if e["event"] == "waiting for"][-1]
        out.append({"machine": machine, "round": round_name, "route": "(queue)",
                    "state": f"waiting for {last['name']}", "started": last["time"], "ended": None,
                    "epochs_done": 0, "mean_epoch_minutes": None, "best_validation_macro_f1": None,
                    "history": []})
    return out


def local_runs() -> list[dict]:
    runs = []
    for folder in sorted(p for p in RUNS.iterdir() if p.is_dir() and ROUND.match(p.name)):
        # progress.log, plus progress-<machine>.log when a round's folder serves two machines.
        events = [e for progress in sorted(folder.glob("progress*.log"))
                  for e in progress_from(progress.read_text().splitlines())]
        logs = {}
        for log in folder.glob("*.log"):
            history = epochs_from(log.read_text(errors="replace").splitlines())
            if history or is_route(log.stem):
                logs[log.stem] = history
        finished = {p.parent.name for p in folder.glob("*/training-report.json") if is_route(p.parent.name)}
        runs.extend(run_states("Mac", folder.name, events, logs, finished))
    return runs


def short_command(command: str) -> str:
    """A process's command line without interpreter paths: script or module, then its options."""
    words = command.replace("\\", "/").split()
    out = []
    for w in words:
        if w.endswith(("python", "python.exe", "Python")) or w in ("sandbox-exec", "-f") or w.endswith(".sb"):
            continue
        if "/" in w and not w.endswith(".py"):
            w = "/".join(w.split("/")[-2:])
        out.append(w.split("/")[-1] if w.endswith(".py") else w)
    return " ".join(out)


def mac_chains() -> list[dict]:
    """Shell chain scripts alive on the Mac (each runs or waits for queued steps)."""
    try:
        text = subprocess.run(["ps", "-axo", "etime=,command="], capture_output=True, text=True, timeout=5).stdout
    except Exception:
        return []
    rows = []
    for line in text.splitlines():
        parts = line.strip().split(None, 2)
        if len(parts) == 3 and parts[1].endswith("zsh") and parts[2].startswith("runs/") and parts[2].endswith(".sh"):
            rows.append({"elapsed": parts[0], "script": parts[2]})
    return rows


def mac_processes() -> list[str]:
    try:
        text = subprocess.run(["ps", "-axo", "etime=,command="], capture_output=True, text=True,
                              timeout=5).stdout
    except Exception:
        return []
    keep = ("langid32-train", "evaluate_model.py", "eval_flores.py", "eval_wikipedia.py",
            "suspect_training_rows.py", "score_distributions.py", "quantize_checkpoint.py",
            "eval_external.py", "eval_wiki_pairs.py", "average_checkpoints.py", "langid32.training.train")
    rows = []
    for line in text.splitlines():
        if any(k in line for k in keep) and "sandbox-exec" not in line and "grep" not in line:
            elapsed, command = line.strip().split(" ", 1)
            short = " ".join(w for w in command.split() if not w.startswith("/") or w.endswith(".py"))
            rows.append(f"{elapsed:>11}  {short[:160]}")
    return rows


REMOTE_SCRIPT = r"""
$ErrorActionPreference = 'SilentlyContinue'
Set-Location '%s'
foreach ($d in (Get-ChildItem runs -Directory | Where-Object { $_.Name -match '^r\d+$' })) {
  foreach ($f in (Get-ChildItem $d.FullName -Filter *.log)) {
    "=== $($d.Name)/$($f.Name)"
    Get-Content $f.FullName | Where-Object { $_ -like '{"epoch"*' -or $_ -match 'Z (start|end|waiting)' }
  }
  foreach ($r in (Get-ChildItem $d.FullName -Directory)) {
    if (Test-Path (Join-Path $r.FullName 'training-report.json')) { "=== finished $($d.Name)/$($r.Name)" }
  }
}
"=== procs"
Get-CimInstance Win32_Process -Filter "Name='python.exe'" | ForEach-Object {
  "$($_.CreationDate.ToUniversalTime().ToString('yyyy-MM-ddTHH:mm:ssZ'))`t$($_.ParentProcessId)`t$($_.ProcessId)`t$($_.CommandLine)" }
%s
"=== gpu"
nvidia-smi --query-gpu=utilization.gpu,memory.used,memory.total,temperature.gpu --format=csv,noheader
"""


def remote_script(queue_files: list[str]) -> str:
    """pampam's script, with the queue's matcher files appended (their last 400 lines)."""
    extra = "\n".join(f'"=== qfile {f}"\nGet-Content \'{f}\' -Tail 400' for f in queue_files)
    return REMOTE_SCRIPT % (REMOTE_ROOT, extra)


class Remote:
    """pampam's logs, fetched in the background every `interval` seconds."""

    def __init__(self, host: str, interval: int):
        self.host, self.interval = host, interval
        self.state = {"fetched": None, "error": "not fetched yet", "runs": [], "gpu": None,
                      "processes": [], "files": {}}
        self.lock = threading.Lock()

    def loop(self):
        while True:
            self.fetch()
            time.sleep(self.interval)

    def fetch(self):
        try:
            files = sorted({m["file"] for item in load_queue() if item.get("machine") == "pampam"
                            for m in (item.get("start"), item.get("end")) if m and m.get("file")})
            encoded = base64.b64encode(remote_script(files).encode("utf-16-le")).decode()
            result = subprocess.run(
                ["ssh", "-o", "ConnectTimeout=8", "-o", "BatchMode=yes", self.host,
                 "powershell", "-NoProfile", "-EncodedCommand", encoded],
                capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=60)
            sections, current = {}, None
            for line in result.stdout.splitlines():
                if line.startswith("=== "):
                    current = line[4:].strip()
                    sections[current] = []
                elif current:
                    sections[current].append(line)
            runs = []
            rounds = sorted({k.split("/")[0] for k in sections if "/" in k and not k.startswith("finished")})
            for round_name in rounds:
                events = progress_from(sections.get(f"{round_name}/progress.log", []))
                logs = {k.split("/")[1][:-4]: epochs_from(v) for k, v in sections.items()
                        if k.startswith(round_name + "/") and k.endswith(".log")
                        and (epochs_from(v) or is_route(k.split("/")[1][:-4]))}
                finished = {k.split("/")[1] for k in sections if k.startswith(f"finished {round_name}/")}
                runs.extend(run_states("pampam", round_name, events, logs, finished))
            gpu = (sections.get("gpu") or [None])[0]
            processes = []
            for line in sections.get("procs", []):
                parts = line.split("\t", 3)
                if len(parts) == 4 and parts[3].strip():
                    processes.append({"started": parts[0], "parent": parts[1], "pid": parts[2],
                                      "command": short_command(parts[3])})
            pids = {p["pid"] for p in processes}
            # Show each job once: drop child processes whose parent is also a listed python process.
            processes = [p for p in processes if p["parent"] not in pids]
            files = {k[len("qfile "):]: "\n".join(v) for k, v in sections.items() if k.startswith("qfile ")}
            with self.lock:
                self.state = {"fetched": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                              "error": None if sections else (result.stderr.strip()[-300:] or "no output"),
                              "runs": runs, "gpu": gpu, "processes": processes, "files": files}
        except Exception as error:   # keep the last good state, note the error
            with self.lock:
                self.state = dict(self.state, error=str(error)[-300:])

    def snapshot(self) -> dict:
        with self.lock:
            return dict(self.state)


MACHINES = RUNS / "machines.toml"
DISPLAY = {"mac": "Mac"}


def load_runner():
    """runs/tasks/runner.py, the copy this machine serves with."""
    import importlib.util
    path = RUNS / "tasks" / "runner.py"
    spec = importlib.util.spec_from_file_location("langid32_task_runner", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class Tasks:
    """Every machine's runner dump (its tasks and status), fetched in the background."""

    def __init__(self, interval: int):
        self.interval, self.lock = interval, threading.Lock()
        self.state: dict[str, dict] = {}

    def loop(self):
        while True:
            self.fetch()
            time.sleep(self.interval)

    def fetch(self):
        try:
            runner = load_runner()
            found = runner.machines(MACHINES)
        except Exception as error:
            with self.lock:
                self.state = {"?": {"error": f"runner or machines file: {error}"[:300]}}
            return
        for name, item in found.items():
            try:
                machine = runner.Machine(name, item)
                data = (runner.Queue(Path(item["root"])).dump() if not machine.ssh
                        else json.loads(machine.call("dump", timeout=60)))
                data.update(error=None, fetched=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                            hardware=item.get("hardware"))
            except Exception as error:
                data = dict(self.state.get(name, {}), error=f"runner not reachable: {error}"[:300])
            with self.lock:
                self.state[name] = data

    def snapshot(self) -> dict:
        with self.lock:
            return dict(self.state)


def task_runs(tasks: dict) -> list[dict]:
    """Runner tasks as rows of the runs table and graphs (round = first part of the id)."""
    rows = []
    for name, data in tasks.items():
        for t in data.get("tasks", []):
            history = t.get("history") or []
            if not history and t["state"] != "running":
                continue
            seconds = [h["epoch_seconds"] for h in history if h.get("epoch_seconds")]
            round_name, _, route = t["id"].partition("/")
            rows.append({"machine": DISPLAY.get(name, name), "round": round_name, "route": route or round_name,
                         "state": t["state"] if t["state"] != "failed" else f"failed ({t.get('reason') or ''})",
                         "started": t.get("started"), "ended": t.get("ended"), "epochs_done": len(history),
                         "mean_epoch_minutes": round(sum(seconds) / len(seconds) / 60, 1) if seconds else None,
                         "best_validation_macro_f1": max((h["validation_macro_f1"] or 0 for h in history), default=None),
                         "history": history, "task": t["id"]})
    return rows


def task_entry(t: dict) -> dict:
    history = t.get("history") or []
    seconds = [h["epoch_seconds"] for h in history if h.get("epoch_seconds")]
    steps = t.get("steps", [])
    current = next((s for s in steps if s.get("state") == "running"), None)
    return {"name": t["title"], "detail": t.get("detail", ""), "epochs": len(history) or None,
            "best": max((h["validation_macro_f1"] or 0 for h in history), default=None),
            "last": history[-1].get("validation_macro_f1") if history else None,
            "minutes_per_epoch": round(sum(seconds) / len(seconds) / 60, 1) if seconds else None,
            "started": t.get("started"), "ended": t.get("ended"),
            "task": {"id": t["id"], "state": t["state"], "reason": t.get("reason"), "note": t.get("state_note"),
                     "attempt": t.get("attempt", 1), "after": t.get("after", []),
                     "steps": [{"name": s["name"], "state": s.get("state"), "exit": s.get("exit")} for s in steps],
                     "current": current and {"name": current["name"], "index": steps.index(current) + 1,
                                             "of": len(steps), "last_line": current.get("last_line", "")}}}


def load_queue() -> list[dict]:
    try:
        return list(json.loads(QUEUE.read_text()).get("items", []))
    except Exception:
        return []


def matched(matcher: dict | None, read) -> bool:
    """True when the matcher's file exists and contains its text (read(file) -> text or None)."""
    if not matcher:
        return False
    text = read(matcher["file"])
    want = matcher.get("contains", "")
    if text is None:
        return False
    if not want:
        return True
    # Whole-word match at the end of a name: "start branch-t3" must not match "start branch-t36".
    return any(line.rstrip().endswith(want) or (want + " ") in line for line in text.splitlines())


def machines(local: list[dict], remote: dict, tasks: dict) -> list[dict]:
    """Per machine: running and queued work from runs/queue.json, live processes, training runs."""
    def read_local(name):
        path = ROOT / name
        return path.read_text(errors="replace") if path.is_file() else None

    def read_remote(name):
        return remote.get("files", {}).get(name)

    runs = {f"{r['round']}/{r['route']}": r for r in local + remote.get("runs", [])}
    out = {"pampam": {"name": "pampam", "hardware": "RTX A2000 laptop GPU, CUDA (B routes)",
                      "load": remote.get("gpu") and f"GPU {remote['gpu']}", "fetched": remote.get("fetched"),
                      "error": remote.get("error"), "running": [], "queued": [], "done": [],
                      "processes": [p["started"].replace("T", " ").replace("Z", "") + "  " + p["command"]
                                    for p in remote.get("processes", [])]},
           "Mac": {"name": "Mac", "hardware": "Apple M3, MPS GPU (A routes) and CPU (evaluations)",
                   "load": "load average " + " / ".join(f"{x:.1f}" for x in os.getloadavg()),
                   "fetched": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "error": None,
                   "running": [], "queued": [], "done": [], "processes": mac_processes(),
                   "chains": mac_chains()}}
    for name, data in tasks.items():
        machine = out.get(DISPLAY.get(name, name))
        if machine is None:
            continue
        runner = data.get("runner") or {}
        machine["runner"] = ("runner not reachable" if data.get("error") else
                             "runner serving" if runner.get("alive") else "runner NOT running")
        machine["runner_error"] = data.get("error")
        for t in data.get("tasks", []):
            entry = task_entry(t)
            kind = {"running": "running", "queued": "queued"}.get(t["state"], "done")
            machine[kind].append(entry)
    for item in load_queue():
        machine = out.get(item.get("machine"))
        if machine is None:
            continue
        read = read_remote if item["machine"] == "pampam" else read_local
        run = runs.get(item.get("run", ""))
        run = run or {}
        history = run.get("history") or []
        entry = {"name": item["name"], "detail": item.get("detail", ""),
                 "epochs": run.get("epochs_done"), "best": run.get("best_validation_macro_f1"),
                 "minutes_per_epoch": run.get("mean_epoch_minutes"), "started": run.get("started"),
                 "last": history[-1].get("validation_macro_f1") if history else None}
        if matched(item.get("end"), read):
            machine["done"].append(entry)
        elif matched(item.get("start"), read):
            machine["running"].append(entry)
        else:
            machine["queued"].append(entry)
    for machine in out.values():   # work started before the runner first, then tasks by end time
        machine["done"].sort(key=lambda e: (e.get("ended") is not None, e.get("ended") or ""))
    return [out["pampam"], out["Mac"]]


def model_type(name: str, route: str | None = None) -> str:
    """A1, A2, B2...: from the report, else from the model's name (ft-a2-b64k is an A2)."""
    found = route if route in ROUTES else next((w for w in re.split(r"[-_]", name) if w in ROUTES), None)
    return found.upper() if found else "?"


def described(path: Path) -> dict | None:
    """What a report's file name says: the model's run and full name, which copy of it, and the test used.

        r15/a1-b64k/test-report-swa-int8.json             copy swa-int8, the test of its own run
        r9/a2-x/q3-dense8-test-report-r4data.json         copy q3-dense8, the test of round 4
        r14/compare-b2/test-report-r10_b2-d224_best.json  a model of round 10 on the test of round 14
        r15/round-14-on-this-test/a1-b64k.json            a model of round 14 on the test of round 15
    """
    parts = path.relative_to(RUNS).parts
    here, folder = parts[0], path.parent.name
    other = re.fullmatch(r"round-(\d+)-on-this-test", folder)
    if other:
        return {"run": f"r{other[1]}", "model": path.stem, "copy": "", "test": f"test of {here}"}
    if path.name == "training-report.json":
        return {"run": here, "model": folder, "copy": "best", "test": "validation"}
    name = re.fullmatch(r"(?:(.+)-)?(test|validation)-report(?:-(.+))?", path.stem)
    if not name:
        return None
    before, kind, after = name.groups()
    test = "validation" if kind == "validation" else f"test of {here}"
    moved = re.fullmatch(r"(r\d+)_(.+)_([^_]+)", after or "")
    if moved:
        return {"run": moved[1], "model": moved[2], "copy": moved[3], "test": test}
    words = after or ""
    if words == "r4data" or words.startswith("r4data-"):
        words, test = words[len("r4data-"):], "test of r4"
    return {"run": here, "model": folder, "copy": before or words or "best", "test": test}


def report_row(path: Path) -> dict | None:
    names = described(path)
    if names is None:
        return None
    try:
        data = json.loads(path.read_text())
    except Exception:
        return None
    if path.name == "training-report.json":
        full = data.get("validation_at_best_epoch") or {}
        epoch = data.get("best_epoch")
    else:
        full = data.get("full", data)
        epoch = data.get("best_epoch")
    per = full.get("per_language", {})
    pairs = full.get("confusion_pairs", {})
    separation = full.get("separation", {})
    oos = (full.get("out_of_scope") or {}).get("seen") or {}
    if not per and full.get("macro_f1") is None:
        return None
    return {
        **names, "copy": names["copy"] or Path(str(data.get("checkpoint", ""))).stem or "best",
        "type": model_type(names["model"], str(data.get("route") or "").lower()), "epoch": epoch,
        # Tuned cut-offs up to round 14; a training report without them used the fixed rule.
        "rule": "fixed" if data.get("decision") or (path.name == "training-report.json" and "thresholds" not in data) else "tuned",
        "macro_f1": full.get("macro_f1"), "exact_match": full.get("single_language_exact_match"),
        "detection": {l: (per.get(l) or {}).get("detection_rate") for l in LANGUAGES},
        "short_text": {l: (per.get(l) or {}).get("short_text_detection_rate") for l in ("hr", "nb", "nn")},
        "pairs": {p: (pairs.get(p) or {}).get("pair_accuracy") for p in ("nb/nn", "da/nb", "hr/sl", "cs/sk")},
        "separation": {s: (separation.get(s) or {}).get("auc") for s in SEPARATIONS},
        "other_detected": oos.get("other_detected"),
        "modified": time.strftime("%Y-%m-%d %H:%M", time.localtime(path.stat().st_mtime)),
    }


def reports() -> list[dict]:
    rows = []
    for folder in sorted(p for p in RUNS.iterdir() if p.is_dir() and ROUND.match(p.name)):
        paths = {*folder.glob("*/*report*.json"), *folder.glob("noclusters/*/*report*.json"),
                 *folder.glob("round-*-on-this-test/*.json")}
        rows += filter(None, map(report_row, sorted(paths)))
    return rows


PAGE = r"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><title>langid-32 runs</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<style>
:root{--surface:#ffffff;--surface-2:#f6f6f6;--text:#191919;--muted:#666666;--grid:#e6e6e6;
--s1:#257de0;--s2:#f47230;--s3:#00b894;--s4:#f2a600;--s5:#ee7fac;--s6:#008a17;--s7:#6a4ce2;--s8:#ec4647;--good:#008a17;--bad:#d62728;}
@media (prefers-color-scheme: dark){:root{--surface:#191919;--surface-2:#232323;--text:#efefef;--muted:#9c9c9c;
--grid:#333333;--s1:#338ced;--s2:#e76624;--s3:#00a888;--s4:#d28e05;--s5:#e24d8b;--s6:#0aac23;--s7:#9887ef;--s8:#eb6263;--good:#0aac23;--bad:#eb6263;}}
body{margin:0;padding:20px 28px;background:var(--surface);color:var(--text);font:14px/1.45 -apple-system,system-ui,sans-serif}
h1{font-size:20px;margin:0 0 4px} h2{font-size:16px;margin:28px 0 8px}
.muted{color:var(--muted)} table{border-collapse:collapse;width:100%;font-variant-numeric:tabular-nums}
th,td{padding:5px 8px;border-bottom:1px solid var(--grid);text-align:left;white-space:nowrap}
th{color:var(--muted);font-weight:600;font-size:12px} td.n{text-align:right}
.pill{display:inline-block;padding:1px 8px;border-radius:9px;background:var(--surface-2);font-size:12px}
.running{color:var(--s1);font-weight:600} .failed{color:var(--bad);font-weight:600}
.charts{display:grid;grid-template-columns:repeat(auto-fill,minmax(420px,1fr));gap:18px}
.card{background:var(--surface-2);border-radius:8px;padding:12px 14px}
.legend{display:flex;gap:14px;flex-wrap:wrap;font-size:12px;margin:4px 0 6px}
.legend span::before{content:"";display:inline-block;width:14px;height:2px;margin-right:5px;vertical-align:middle;background:var(--c)}
.tip{position:fixed;pointer-events:none;background:var(--surface);border:1px solid var(--grid);border-radius:6px;
padding:6px 9px;font-size:12px;box-shadow:0 2px 8px rgba(0,0,0,.15);display:none}
pre{background:var(--surface-2);padding:10px;border-radius:6px;font-size:12px;overflow:auto;margin:0}
.wrap{overflow-x:auto}
th button.col{all:unset;cursor:pointer;white-space:nowrap} th button.col:hover,th button.col.on{color:var(--text)} th button.col:focus-visible{outline:2px solid var(--s1)}
th button.col i{font-style:normal;font-size:10px;margin-left:4px} th button.col.on i{color:var(--s1)}
.menu{position:absolute;z-index:5;min-width:190px;max-width:340px;background:var(--surface);border:1px solid var(--grid);border-radius:6px;padding:8px 10px;font-size:13px;box-shadow:0 4px 16px rgba(0,0,0,.2)}
.menu button{margin:0 4px 6px 0} .menu button.on{border-color:var(--s1);color:var(--s1)} .menu label{display:block;padding:2px 0;cursor:pointer;white-space:nowrap}
.menu .values{max-height:280px;overflow:auto;border-top:1px solid var(--grid);padding-top:6px} .menu input[type=number]{width:80px;font:inherit;background:var(--surface-2);color:var(--text);border:1px solid var(--grid);border-radius:4px;padding:2px 5px}
.machines{display:grid;grid-template-columns:repeat(auto-fit,minmax(460px,1fr));gap:18px}
.machine h3{margin:0;font-size:17px} .machine h4{margin:12px 0 4px;font-size:13px;color:var(--muted);font-weight:600;text-transform:uppercase;letter-spacing:.04em}
.job{padding:6px 0;border-bottom:1px solid var(--grid)} .job:last-child{border-bottom:none}
.job b{font-weight:600} .job .meta{color:var(--muted);font-size:12px}
.dot{display:inline-block;width:8px;height:8px;border-radius:50%;margin-right:7px;vertical-align:middle}
.dot.failed{background:var(--bad)} .step{white-space:nowrap;margin-right:.5em} .step.failed{color:var(--bad)} .step.running{color:var(--s1);font-weight:600} .step.skipped,.step.pending{opacity:.6}
.dot.run{background:var(--s1)} .dot.queue{background:var(--muted)} .dot.done{background:var(--good)}
.empty{color:var(--muted);font-size:13px;padding:4px 0} button{font:inherit;font-size:13px;margin-top:6px;background:var(--surface-2);color:var(--text);border:1px solid var(--grid);border-radius:4px;padding:3px 10px;cursor:pointer} select{font:inherit;background:var(--surface-2);color:var(--text);border:1px solid var(--grid);border-radius:4px;padding:2px 6px}
</style></head><body>
<h1>langid-32 · runs</h1>
<div class="muted" id="stamp"></div>
<h2>Machines</h2>
<div class="machines" id="machines"></div>
<h2>All training runs</h2>
<div class="muted" id="runs-count"></div>
<div class="wrap"><table id="runs"></table></div>
<button id="allruns" type="button"></button>
<p class="muted" id="gpu"></p>
<pre id="procs" hidden></pre>
<h2>Validation by epoch <select id="metric">
<option value="validation_macro_f1">macro-F1 (cut-offs tuned up to round 14, fixed rule since)</option>
<option value="validation_macro_f1_default_threshold">macro-F1 with 0.5 for all (up to round 14)</option>
<option value="validation_loss">validation loss</option>
<option value="train_loss">training loss</option></select></h2>
<p class="muted">The runs of the two latest rounds (those in progress first), each next to its reference run (set in runs/queue.json). Validation sets differ between rounds, so compare loosely.</p>
<div class="charts" id="charts"></div>
<h2>Reports</h2>
<p class="muted">Detection, pair accuracy and out-of-scope rejection use each model's decision rule; separation (rank AUC) uses none.
Click a column's name to choose what it shows and to sort by it. Two models compare fairly only on the same test and with the same rule.</p>
<div class="muted" id="reports-count"></div>
<div class="wrap"><table id="reports"></table></div>
<div class="tip" id="tip"></div>
<div class="menu" id="menu" hidden></div>
<script>
const SERIES={r2:"--s1",r3:"--s2",r4:"--s3",b1:"--s4",b2:"--s5","a2-single":"--s1","a2-none":"--s2","a2-groups":"--s3","a2-none-p5":"--s4","a2-none-d64":"--s5","a2-none-b64k":"--s7"};
const css=v=>getComputedStyle(document.documentElement).getPropertyValue(v).trim();
const pct=v=>v==null?"–":(100*v).toFixed(1);
const auc=v=>v==null?"–":v.toFixed(3);
let PAGE_VERSION=null,STATE=null,SHOW_ALL=false;
function seriesKey(run){return run.route==="b1"||run.route==="b2"||run.route.includes("-")?run.route:run.round}
const colorOf=run=>SERIES[seriesKey(run)]??"--muted";
function family(route){return route.startsWith("b")?"B family (B, B1, B2)":route.includes("-")?route.split("-")[0].toUpperCase()+" variants (round 5+)":route.toUpperCase()}
function job(j,kind){
  const bits=[];
  if(j.epochs)bits.push(`epoch ${j.epochs}`);
  const num=v=>typeof v==="number";
  if(num(j.last))bits.push(`last val. ${j.last.toFixed(4)}`);
  if(num(j.best))bits.push(`best ${j.best.toFixed(4)}`);
  if(j.minutes_per_epoch)bits.push(`${j.minutes_per_epoch} min/epoch`);
  if(j.started&&kind==="run")bits.push(`since ${j.started.replace("T"," ").replace("Z","")} UTC`);
  const t=j.task;let task="";
  if(t){
    const mark=s=>({done:"✓",failed:"✗",running:"▶",skipped:"–",cancelled:"■",pending:"·"}[s.state]||"·");
    const steps=t.steps.map(s=>`<span class="step ${s.state}" title="${s.name}${s.exit!=null?" · exit "+s.exit:""}">${mark(s)} ${s.name}</span>`).join(" ");
    const state=t.state==="done"&&t.reason?"done, "+t.reason:t.state;
    task=`<div class="meta"><code>${t.id}</code> · <span class="${t.state==="failed"||t.state==="blocked"?"failed":t.state==="running"?"running":""}">${state}</span>`
      +(t.attempt>1?` · attempt ${t.attempt}`:"")+(t.after.length&&t.state==="queued"?` · after ${t.after.join(", ")}`:"")
      +(t.reason&&t.state!=="done"?` · ${t.reason}`:"")+(t.note?` · <b class="failed">${t.note}</b>`:"")+`</div>`
      +`<div class="meta steps">${steps}</div>`
      +(t.current&&t.current.last_line?`<div class="meta"><code>${t.current.last_line.replace(/</g,"&lt;")}</code></div>`:"");
    kind=t.state==="failed"||t.state==="blocked"?"failed":t.state==="cancelled"?"queue":kind;
  }
  return `<div class="job"><span class="dot ${kind}"></span><b>${j.name}</b><div class="meta">${j.detail}${bits.length?" · "+bits.join(" · "):""}</div>${task}</div>`;
}
function drawMachines(s){
  if(!s.machines)return;
  const box=document.getElementById("machines");box.innerHTML="";
  for(const m of s.machines){
    const card=document.createElement("div");card.className="card machine";
    const list=(items,kind,empty)=>items.length?items.map(j=>job(j,kind)).join(""):`<div class="empty">${empty}</div>`;
    const procs=m.processes.length?m.processes.join("\n"):"(none)";
    const chains=(m.chains||[]).map(c=>`${c.elapsed.padStart(11)}  ${c.script}`).join("\n");
    card.innerHTML=`<h3>${m.name}</h3><div class="muted">${m.hardware}${m.load?" · "+m.load:""}${m.runner?` · <span class="${m.runner==="runner serving"?"":"failed"}">${m.runner}</span>`:""}</div>
      ${m.runner_error?`<div class="failed">${m.runner_error}</div>`:""}
      ${m.error?`<div class="failed">${m.error}</div>`:""}
      <h4>Running</h4>${list(m.running,"run","nothing from the queue")}
      <h4>Queued</h4>${list(m.queued,"queue","nothing queued")}
      ${m.done.length?`<h4>Finished</h4>${m.done.slice(-5).map(j=>job(j,"done")).join("")}`:""}
      <details><summary class="muted">Processes${m.name==="pampam"?` · fetched ${(m.fetched||"never").replace("T"," ").replace("Z","")} UTC`:""}</summary><pre>${procs}${chains?"\n\nChain scripts (elapsed, script):\n"+chains:""}</pre></details>`;
    box.appendChild(card);
  }
}
// Tables with a menu on every column: choose values (or a range for numbers), and sort.
// Choices are kept in the browser. The last column sorted comes first, earlier ones break ties.
const TABLES={};
const runNo=r=>parseInt(String(r).slice(1))||0;
const esc=v=>String(v).replace(/[&<>"]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
function choices(id){
  if(!TABLES[id].choice){let c;try{c=JSON.parse(localStorage.getItem("table-"+id))}catch(e){}c=c||{only:{},range:{},sort:[]};
    // `seen`: the values that existed when the choice was made. Choices saved without it are dropped.
    if(!c.seen){c.only={};c.seen={}}TABLES[id].choice=c}
  return TABLES[id].choice;
}
function keep(id){try{localStorage.setItem("table-"+id,JSON.stringify(TABLES[id].choice))}catch(e){}drawTable(id)}
const changed=id=>{const c=choices(id);return Object.keys(c.only).length+Object.keys(c.range).length>0||c.sort.length>0};
function passes(c,columns,row,except){
  return columns.every(k=>{
    if(k.key===except)return true;
    const v=k.get(row);
    if(c.only[k.key]&&!c.only[k.key].includes(String(v??""))&&(c.seen[k.key]||[]).includes(String(v??"")))return false;   // a new value shows
    const g=c.range[k.key];if(!g)return true;
    const shown=v==null?null:v*(k.scale||1);
    return shown!=null&&(g[0]==null||shown>=g[0])&&(g[1]==null||shown<=g[1]);
  });
}
function compare(k,a,b,down){
  a=k.get(a);b=k.get(b);
  const none=v=>v==null||v==="";
  if(none(a)||none(b))return none(a)-none(b);          // empty cells last, both ways
  if(k.order){a=k.order(a);b=k.order(b)}
  return (typeof a==="number"&&typeof b==="number"?a-b:String(a).localeCompare(String(b),undefined,{numeric:true}))*(down?-1:1);
}
function table(id,columns,rows,limit){TABLES[id]={...TABLES[id],columns,rows,limit};drawTable(id)}
function drawTable(id){
  const {columns,rows,limit}=TABLES[id],c=choices(id);
  let list=rows.filter(r=>passes(c,columns,r));
  for(const [key,down] of [...c.sort].reverse()){const k=columns.find(k=>k.key===key);if(k)list=[...list].sort((a,b)=>compare(k,a,b,down))}
  const hidden=rows.filter(r=>r.state==="running"&&!list.includes(r)).length;
  if(limit&&!changed(id))list=list.slice(0,limit);
  const head=columns.map(k=>{const s=c.sort[0]?.[0]===k.key?(c.sort[0][1]?"↓":"↑"):"",on=s||c.only[k.key]||c.range[k.key];
    return `<th class="${k.num?"n":""}"><button type="button" class="col${on?" on":""}" data-table="${id}" data-key="${k.key}" aria-haspopup="true">${k.label}<i>${s}${c.only[k.key]||c.range[k.key]?"●":""}▾</i></button></th>`}).join("");
  document.getElementById(id).innerHTML=`<tr>${head}</tr>`+list.map(r=>`<tr>${columns.map(k=>{const v=k.get(r);
    return `<td class="${k.num?"n ":""}${k.cls?k.cls(r):""}">${k.show?k.show(v):v==null?"–":esc(v)}</td>`}).join("")}</tr>`).join("");
  document.getElementById(id+"-count").innerHTML=`${list.length} of ${rows.length} shown`+(hidden?` · <b class="running">${hidden} running now, hidden by your choices</b>`:"")+(changed(id)?` · <button type="button" data-clear="${id}">Show everything again</button>`:"");
}
function openMenu(button){
  const id=button.dataset.table,key=button.dataset.key,t=TABLES[id],c=choices(id),k=t.columns.find(k=>k.key===key),menu=document.getElementById("menu");
  const sorted=c.sort[0]?.[0]===key?c.sort[0][1]:null;
  let h=`<div><button type="button" data-sort="0" class="${sorted===false?"on":""}">↑ ${k.num?"Lowest":"First"} first</button><button type="button" data-sort="1" class="${sorted===true?"on":""}">↓ ${k.num?"Highest":"Last"} first</button></div>`;
  if(k.num){const g=c.range[key]||[];
    h+=`<div class="values">from <input type="number" step="any" data-end="0" aria-label="from" value="${g[0]??""}"> to <input type="number" step="any" data-end="1" aria-label="to" value="${g[1]??""}"></div>`;
  }else{
    // Values left by the other columns' choices, plus those ticked here.
    const here=t.rows.filter(r=>passes(c,t.columns,r,key)).map(r=>String(k.get(r)??""));
    const values=[...new Set([...here,...(c.only[key]||[])])];
    values.sort((a,b)=>k.order?k.order(b)-k.order(a):a.localeCompare(b,undefined,{numeric:true}));
    h+=`<div><button type="button" data-all="1">All</button><button type="button" data-all="0">None</button></div><div class="values">`+
      values.map(v=>`<label><input type="checkbox" value="${esc(v)}" ${!c.only[key]||c.only[key].includes(v)||!(c.seen[key]||[]).includes(v)?"checked":""}> ${esc(v)||"(empty)"} <span class="muted">${here.filter(x=>x===v).length}</span></label>`).join("")+"</div>";
  }
  menu.innerHTML=h;menu.hidden=false;menu.dataset.table=id;menu.dataset.key=key;
  const box=button.getBoundingClientRect();
  menu.style.left=Math.max(8,Math.min(box.left,innerWidth-menu.offsetWidth-8))+scrollX+"px";menu.style.top=box.bottom+4+scrollY+"px";
}
const seeAll=(id,key)=>{const t=TABLES[id],k=t.columns.find(k=>k.key===key);choices(id).seen[key]=[...new Set(t.rows.map(r=>String(k.get(r)??"")))]};
const closeMenu=()=>{document.getElementById("menu").hidden=true};
document.addEventListener("click",ev=>{
  const menu=document.getElementById("menu"),button=ev.target.closest("button.col"),clear=ev.target.closest("button[data-clear]");
  if(button){const same=!menu.hidden&&menu.dataset.table===button.dataset.table&&menu.dataset.key===button.dataset.key;same?closeMenu():openMenu(button);return}
  if(clear){TABLES[clear.dataset.clear].choice={only:{},range:{},sort:[],seen:{}};closeMenu();keep(clear.dataset.clear);return}
  if(!menu.contains(ev.target)){closeMenu();return}
  const {table:id,key}=menu.dataset,c=choices(id),act=ev.target.closest("button");
  if(act?.dataset.sort){c.sort=[[key,act.dataset.sort==="1"],...c.sort.filter(x=>x[0]!==key)];closeMenu();keep(id)}
  if(act?.dataset.all){if(act.dataset.all==="1")delete c.only[key];else{c.only[key]=[];seeAll(id,key)}
    menu.querySelectorAll("input").forEach(x=>x.checked=act.dataset.all==="1");keep(id)}
});
document.getElementById("menu").addEventListener("input",ev=>{
  const menu=ev.currentTarget,{table:id,key}=menu.dataset,c=choices(id);
  if(ev.target.type==="checkbox"){const all=[...menu.querySelectorAll("input")],on=all.filter(x=>x.checked).map(x=>x.value);
    if(on.length===all.length)delete c.only[key];else{c.only[key]=on;seeAll(id,key)}
  }else{const g=[...menu.querySelectorAll("input")].map(x=>x.value===""?null:+x.value);
    if(g.every(v=>v==null))delete c.range[key];else c.range[key]=g}
  keep(id);
});
document.addEventListener("keydown",ev=>{if(ev.key==="Escape")closeMenu()});
const typeOf=name=>(name.split(/[-_]/).find(w=>["a1","a2","b","b1","b2"].includes(w))||"?").toUpperCase();
const when=v=>(v||"").replace("T"," ").replace("Z","");
const four=v=>v==null?"–":v.toFixed(4);
function drawRuns(s){
  const all=[...s.local,...s.remote.runs].filter(r=>r.route!=="(queue)"||r.state.startsWith("waiting"));
  const order={running:0,"waiting":1,queued:2,done:3};
  const roundNo=r=>parseInt(r.round.slice(1))||0;
  all.sort((a,b)=>(order[a.state.split(" ")[0]]??4)-(order[b.state.split(" ")[0]]??4)||roundNo(b)-roundNo(a)||(b.started||"").localeCompare(a.started||""));
  const button=document.getElementById("allruns");
  button.textContent=SHOW_ALL?"Show the latest 5":`Show all ${all.length}`;button.hidden=all.length<=5;
  table("runs",[
    {key:"machine",label:"Machine",get:r=>r.machine},
    {key:"run",label:"Run",get:r=>r.round,order:runNo},
    {key:"type",label:"Type",get:r=>typeOf(r.route)},
    {key:"model",label:"Model",get:r=>r.route},
    {key:"state",label:"State",get:r=>r.state,cls:r=>r.state==="running"?"running":r.state.startsWith("failed")?"failed":""},
    {key:"started",label:"Started (UTC)",get:r=>when(r.started)},
    {key:"ended",label:"Ended",get:r=>when(r.ended)},
    {key:"epochs",label:"Epochs",num:true,get:r=>r.epochs_done},
    {key:"minutes",label:"Min/epoch",num:true,get:r=>r.mean_epoch_minutes},
    {key:"best",label:"Best val. macro-F1",num:true,get:r=>r.best_validation_macro_f1,show:four},
  ],all,SHOW_ALL?0:5);
  const g=s.remote.gpu?`pampam GPU: ${s.remote.gpu} (utilisation, memory used, total, °C)`:"";
  const e=s.remote.error?` · pampam: ${s.remote.error}`:"";
  document.getElementById("gpu").textContent=`${g} · pampam fetched ${s.remote.fetched||"never"}${e}`;
  document.getElementById("procs").textContent=s.processes.join("\n")||"(none)";
}
function drawCharts(s){
  const metric=document.getElementById("metric").value;
  const runs=[...s.local,...s.remote.runs].filter(r=>r.route!=="(queue)");
  // one run per round/route: prefer the one with more epochs
  const pick={};for(const r of runs){const k=r.round+"/"+r.route;if(!pick[k]||r.history.length>pick[k].history.length)pick[k]=r}
  // The two latest rounds, and any older round with a run in progress: a graph stays after its run ends.
  const rounds=new Set([...new Set(Object.values(pick).filter(r=>r.history.length||r.state==="running").map(r=>r.round))].sort((a,b)=>runNo(b)-runNo(a)).slice(0,2));
  for(const r of Object.values(pick))if(r.state==="running")rounds.add(r.round);
  const current=Object.values(pick).filter(r=>rounds.has(r.round)&&(r.history.length||r.state==="running"));
  current.sort((a,b)=>(b.state==="running")-(a.state==="running")||runNo(b.round)-runNo(a.round)||a.route.localeCompare(b.route));
  const box=document.getElementById("charts");box.innerHTML="";
  if(!current.length){box.innerHTML='<div class="empty">no training to show</div>';return}
  for(const r of current){
    const key=r.round+"/"+r.route,ref=pick[(s.references||{})[key]];
    const list=[{...r,color:"--s1"},...(ref?[{...ref,color:"--muted",reference:true}]:[])];
    const card=document.createElement("div");card.className="card";
    card.innerHTML=`<b>${r.round} ${r.route.toUpperCase()} · ${r.machine} · ${r.state}</b><div class="legend">${list.map(x=>`<span style="--c:var(${x.color})">${x.reference?"reference ":""}${x.round} ${x.route.toUpperCase()}</span>`).join("")}${ref?"":'<span class="muted">no reference set</span>'}</div>`;
    card.appendChild(chart(list,metric));box.appendChild(card);
  }
}
function chart(list,metric){
  const W=420,H=230,L=48,R=12,T=10,B=28,ns="http://www.w3.org/2000/svg";
  const pts=list.flatMap(r=>r.history.filter(h=>h[metric]!=null).map(h=>h[metric]));
  const maxE=Math.max(2,...list.flatMap(r=>r.history.map(h=>h.epoch)));
  let lo=Math.min(...pts),hi=Math.max(...pts);if(!pts.length){lo=0;hi=1}
  const pad=(hi-lo)*0.08||0.01;lo-=pad;hi+=pad;
  const x=e=>L+(e-1)/(maxE-1)*(W-L-R),y=v=>T+(hi-v)/(hi-lo)*(H-T-B);
  const svg=document.createElementNS(ns,"svg");svg.setAttribute("viewBox",`0 0 ${W} ${H}`);svg.style.width="100%";
  const add=(tag,attrs,text)=>{const el=document.createElementNS(ns,tag);for(const k in attrs)el.setAttribute(k,attrs[k]);if(text!=null)el.textContent=text;svg.appendChild(el);return el};
  for(let i=0;i<=4;i++){const v=lo+(hi-lo)*i/4;add("line",{x1:L,x2:W-R,y1:y(v),y2:y(v),stroke:css("--grid")});
    add("text",{x:L-6,y:y(v)+4,"text-anchor":"end","font-size":10,fill:css("--muted")},metric.includes("loss")?v.toFixed(4):v.toFixed(3))}
  for(let e=1;e<=maxE;e+=Math.ceil(maxE/10))add("text",{x:x(e),y:H-10,"text-anchor":"middle","font-size":10,fill:css("--muted")},e);
  add("text",{x:W-R,y:H-1,"text-anchor":"end","font-size":10,fill:css("--muted")},"epoch");
  for(const r of list){
    const h=r.history.filter(p=>p[metric]!=null);if(!h.length)continue;const c=css(r.color||colorOf(r));
    add("polyline",{points:h.map(p=>`${x(p.epoch)},${y(p[metric])}`).join(" "),fill:"none",stroke:c,"stroke-width":2,"stroke-linejoin":"round",...(r.reference?{"stroke-dasharray":"5 4"}:{})});
    for(const p of h){
      const dot=add("circle",{cx:x(p.epoch),cy:y(p[metric]),r:3,fill:c,stroke:css("--surface-2"),"stroke-width":2});
      const hit=add("circle",{cx:x(p.epoch),cy:y(p[metric]),r:9,fill:"transparent"});
      hit.addEventListener("mousemove",ev=>tip(ev,`<b>${r.round} ${r.route.toUpperCase()}</b> · epoch ${p.epoch}<br>macro-F1 ${p.validation_macro_f1?.toFixed(4)} · 0.5 for all ${p.validation_macro_f1_default_threshold?.toFixed(4)??"–"}<br>val. loss ${p.validation_loss?.toFixed(4)} · train loss ${p.train_loss?.toFixed(4)}<br>${p.epoch_seconds?(p.epoch_seconds/60).toFixed(1)+" min":""} · lr ${p.learning_rate?.toExponential(1)}`));
      hit.addEventListener("mouseleave",()=>document.getElementById("tip").style.display="none");
    }
  }
  return svg;
}
function tip(ev,html){const t=document.getElementById("tip");t.innerHTML=html;t.style.display="block";t.style.left=(ev.clientX+14)+"px";t.style.top=(ev.clientY+10)+"px"}
function drawReports(s){
  const L=["hr","nb","nn","da","bg","es","zh"],P=["nb/nn","da/nb","hr/sl","cs/sk"];
  const S=[["hr vs bos_Latn+srp_Latn","hr–bs/sr"],["nb vs nn","nb–nn"],["da vs nb","da–nb"],["bg vs mkd_Cyrl","bg–mk"],["es vs ast_Latn+glg_Latn+arg_Latn+ext_Latn","es–ast/gl"],["zh vs yue_Hani+wuu_Hani","zh–yue/wuu"]];
  const percent=(key,label,get)=>({key,label,num:true,get,show:pct,scale:100});
  const rows=[...s.reports].sort((a,b)=>runNo(b.run)-runNo(a.run)||a.type.localeCompare(b.type)||a.model.localeCompare(b.model)||a.test.localeCompare(b.test));
  table("reports",[
    {key:"run",label:"Run",get:r=>r.run,order:runNo},
    {key:"type",label:"Type",get:r=>r.type},
    {key:"model",label:"Model",get:r=>r.model},
    {key:"copy",label:"Copy",get:r=>r.copy},
    {key:"test",label:"Scored on",get:r=>r.test},
    {key:"rule",label:"Rule",get:r=>r.rule},
    {key:"epoch",label:"Epoch",num:true,get:r=>r.epoch},
    {key:"f1",label:"Macro-F1",num:true,get:r=>r.macro_f1,show:four},
    percent("exact","Exact",r=>r.exact_match),
    ...L.map(l=>percent("det-"+l,l+" det.",r=>r.detection[l])),
    percent("hr-short","hr short",r=>r.short_text.hr),
    ...P.map(p=>percent("pair-"+p,p,r=>r.pairs[p])),
    percent("other","other rej.",r=>r.other_detected),
    ...S.map(p=>({key:"auc-"+p[1],label:p[1]+" AUC",num:true,get:r=>r.separation[p[0]],show:auc})),
    {key:"modified",label:"Updated",get:r=>r.modified,cls:()=>"muted"},
  ],rows);
}
async function refresh(){
  try{STATE=await (await fetch("/api/state")).json()}catch(e){document.getElementById("stamp").textContent="server not reachable";return}
  // A page opened before the dashboard was changed reloads itself.
  if(PAGE_VERSION&&STATE.page_version!==PAGE_VERSION){location.reload();return}
  PAGE_VERSION=STATE.page_version;
  document.getElementById("stamp").textContent=`Updated ${new Date().toLocaleTimeString()} · refreshes every minute`;
  // Each section draws on its own, so one failing section never blanks the page.
  for(const draw of [drawMachines,drawRuns,drawCharts,drawReports]){try{draw(STATE)}catch(e){console.error(draw.name,e)}}
}
document.getElementById("metric").addEventListener("change",()=>STATE&&drawCharts(STATE));
document.getElementById("allruns").addEventListener("click",()=>{SHOW_ALL=!SHOW_ALL;if(STATE)drawRuns(STATE)});
refresh();setInterval(refresh,60000);
</script></body></html>"""


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--remote", default="pampam", help="ssh host of the CUDA machine ('' to skip)")
    parser.add_argument("--remote-interval", type=int, default=180, help="seconds between pampam fetches")
    parser.add_argument("--task-interval", type=int, default=30, help="seconds between runner status fetches")
    args = parser.parse_args()
    remote = Remote(args.remote, args.remote_interval) if args.remote else None
    tasks = Tasks(args.task_interval)
    threading.Thread(target=tasks.loop, daemon=True).start()
    if remote:
        threading.Thread(target=remote.loop, daemon=True).start()

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            if self.path.startswith("/api/state"):
                snapshot = remote.snapshot() if remote else {"runs": [], "error": "disabled", "fetched": None,
                                                             "gpu": None, "processes": [], "files": {}}
                task_snapshot = tasks.snapshot()
                from_tasks = task_runs(task_snapshot)
                by_task = {(r["round"], r["route"]) for r in from_tasks}
                local = [r for r in local_runs() if (r["round"], r["route"]) not in by_task]
                # Logs copied from pampam to the Mac for analysis are not Mac runs: drop a Mac row
                # with no start time when pampam reports the same round and route.
                on_pampam = {(r["round"], r["route"]) for r in snapshot.get("runs", [])}
                local = [r for r in local if r.get("started") or (r["round"], r["route"]) not in on_pampam]
                # A run started on pampam but moved to the Mac before its first epoch.
                on_mac = {(r["round"], r["route"]) for r in local if r["epochs_done"]}
                snapshot = {**snapshot, "runs": [r for r in snapshot.get("runs", [])
                                                 if r["epochs_done"] or (r["round"], r["route"]) not in on_mac]}
                try:
                    references = {i["run"]: i["reference"] for i in json.loads(QUEUE.read_text())["items"]
                                  if i.get("run") and i.get("reference")}
                except (OSError, ValueError, KeyError):
                    references = {}
                for data in task_snapshot.values():
                    for t in data.get("tasks", []):
                        if t.get("reference"):
                            references[t["id"]] = t["reference"]
                snapshot = {**snapshot, "runs": [r for r in snapshot.get("runs", [])
                                                 if (r["round"], r["route"]) not in by_task]}
                local = local + from_tasks
                state = {"page_version": hashlib.sha256(PAGE.encode()).hexdigest()[:12], "references": references, "local": local, "processes": mac_processes(), "reports": reports(),
                         "remote": snapshot, "machines": machines(local, snapshot, task_snapshot)}
                body, kind = json.dumps(state).encode(), "application/json"
            elif self.path in ("/", "/index.html"):
                body, kind = PAGE.encode(), "text/html; charset=utf-8"
            else:
                self.send_error(404)
                return
            self.send_response(200)
            self.send_header("Content-Type", kind)
            self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, *args):
            pass

    server = ThreadingHTTPServer(("127.0.0.1", args.port), Handler)
    print(f"http://127.0.0.1:{args.port}", flush=True)
    server.serve_forever()


if __name__ == "__main__":
    main()
