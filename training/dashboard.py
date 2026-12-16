"""Local dashboard: what is training where, epoch by epoch, and the scores of every report.

    .venv/bin/python training/dashboard.py            # then open http://127.0.0.1:8765

Reads, read-only:
- the Mac's runs/r*/progress.log, runs/r*/<route>.log (one JSON line per epoch),
  runs/r*/<route>/training-report.json, test-report.json and validation-report.json;
- pampam's runs\\r*\\progress.log and route logs over ssh (every few minutes, in the
  background), plus its GPU load from nvidia-smi.
- runs/queue.json: the work queued on each machine (shown at the top, with what is running now).
Serves an HTML page and /api/state (JSON). Binds to 127.0.0.1 only. No sentence text is read.
"""
from __future__ import annotations

import argparse
import base64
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


def machines(local: list[dict], remote: dict) -> list[dict]:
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
    return [out["pampam"], out["Mac"]]


def report_row(path: Path) -> dict | None:
    try:
        data = json.loads(path.read_text())
    except Exception:
        return None
    if path.name == "training-report.json":
        full, kind = data.get("validation_at_best_epoch") or {}, "validation (best epoch)"
        epoch = data.get("best_epoch")
    else:
        full = data.get("full", data)
        kind = "test" if "test" in path.name else "validation"
        epoch = data.get("best_epoch")
    per = full.get("per_language", {})
    pairs = full.get("confusion_pairs", {})
    separation = full.get("separation", {})
    oos = (full.get("out_of_scope") or {}).get("seen") or {}
    relative = path.relative_to(RUNS)
    return {
        "run": str(relative.parent), "report": kind, "epoch": epoch,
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
        for path in sorted(folder.glob("*/*report.json")):
            if path.name in ("training-report.json", "test-report.json", "validation-report.json"):
                row = report_row(path)
                if row:
                    rows.append(row)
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
.machines{display:grid;grid-template-columns:repeat(auto-fit,minmax(460px,1fr));gap:18px}
.machine h3{margin:0;font-size:17px} .machine h4{margin:12px 0 4px;font-size:13px;color:var(--muted);font-weight:600;text-transform:uppercase;letter-spacing:.04em}
.job{padding:6px 0;border-bottom:1px solid var(--grid)} .job:last-child{border-bottom:none}
.job b{font-weight:600} .job .meta{color:var(--muted);font-size:12px}
.dot{display:inline-block;width:8px;height:8px;border-radius:50%;margin-right:7px;vertical-align:middle}
.dot.run{background:var(--s1)} .dot.queue{background:var(--muted)} .dot.done{background:var(--good)}
.empty{color:var(--muted);font-size:13px;padding:4px 0} button{font:inherit;font-size:13px;margin-top:6px;background:var(--surface-2);color:var(--text);border:1px solid var(--grid);border-radius:4px;padding:3px 10px;cursor:pointer} select{font:inherit;background:var(--surface-2);color:var(--text);border:1px solid var(--grid);border-radius:4px;padding:2px 6px}
</style></head><body>
<h1>langid-32 · runs</h1>
<div class="muted" id="stamp"></div>
<h2>Machines</h2>
<div class="machines" id="machines"></div>
<h2>All training runs</h2>
<div class="wrap"><table id="runs"></table></div>
<button id="allruns" type="button"></button>
<p class="muted" id="gpu"></p>
<pre id="procs" hidden></pre>
<h2>Validation by epoch <select id="metric">
<option value="validation_macro_f1">macro-F1 (cut-offs tuned up to round 14, fixed rule since)</option>
<option value="validation_macro_f1_default_threshold">macro-F1 with 0.5 for all (up to round 14)</option>
<option value="validation_loss">validation loss</option>
<option value="train_loss">training loss</option></select></h2>
<p class="muted">The current round's runs, each next to its reference run (set in runs/queue.json). Validation sets differ between rounds, so compare loosely.</p>
<div class="charts" id="charts"></div>
<h2>Reports</h2>
<p class="muted">Detection, pair accuracy and out-of-scope rejection use each model's decision rule; separation (rank AUC) uses none.</p>
<div class="wrap"><table id="reports"></table></div>
<div class="tip" id="tip"></div>
<script>
const SERIES={r2:"--s1",r3:"--s2",r4:"--s3",b1:"--s4",b2:"--s5","a2-single":"--s1","a2-none":"--s2","a2-groups":"--s3","a2-none-p5":"--s4","a2-none-d64":"--s5","a2-none-b64k":"--s7"};
const css=v=>getComputedStyle(document.documentElement).getPropertyValue(v).trim();
const pct=v=>v==null?"–":(100*v).toFixed(1);
const auc=v=>v==null?"–":v.toFixed(3);
let STATE=null,SHOW_ALL=false;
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
  return `<div class="job"><span class="dot ${kind}"></span><b>${j.name}</b><div class="meta">${j.detail}${bits.length?" · "+bits.join(" · "):""}</div></div>`;
}
function drawMachines(s){
  if(!s.machines)return;
  const box=document.getElementById("machines");box.innerHTML="";
  for(const m of s.machines){
    const card=document.createElement("div");card.className="card machine";
    const list=(items,kind,empty)=>items.length?items.map(j=>job(j,kind)).join(""):`<div class="empty">${empty}</div>`;
    const procs=m.processes.length?m.processes.join("\n"):"(none)";
    const chains=(m.chains||[]).map(c=>`${c.elapsed.padStart(11)}  ${c.script}`).join("\n");
    card.innerHTML=`<h3>${m.name}</h3><div class="muted">${m.hardware}${m.load?" · "+m.load:""}</div>
      ${m.error?`<div class="failed">${m.error}</div>`:""}
      <h4>Running</h4>${list(m.running,"run","nothing from the queue")}
      <h4>Queued</h4>${list(m.queued,"queue","nothing queued")}
      ${m.done.length?`<h4>Finished (from the queue)</h4>${m.done.slice(-4).map(j=>job(j,"done")).join("")}`:""}
      <details><summary class="muted">Processes${m.name==="pampam"?` · fetched ${(m.fetched||"never").replace("T"," ").replace("Z","")} UTC`:""}</summary><pre>${procs}${chains?"\n\nChain scripts (elapsed, script):\n"+chains:""}</pre></details>`;
    box.appendChild(card);
  }
}
function drawRuns(s){
  const all=[...s.local,...s.remote.runs].filter(r=>r.route!=="(queue)"||r.state.startsWith("waiting"));
  const order={running:0,"waiting":1,queued:2,done:3};
  const roundNo=r=>parseInt(r.round.slice(1))||0;
  all.sort((a,b)=>(order[a.state.split(" ")[0]]??4)-(order[b.state.split(" ")[0]]??4)||roundNo(b)-roundNo(a)||(b.started||"").localeCompare(a.started||""));
  let h="<tr><th>Machine</th><th>Round</th><th>Route</th><th>State</th><th>Started (UTC)</th><th>Ended</th><th class=n>Epochs</th><th class=n>Min/epoch</th><th class=n>Best val. macro-F1</th></tr>";
  const shown=SHOW_ALL?all:all.slice(0,5);
  const button=document.getElementById("allruns");
  button.textContent=SHOW_ALL?"Show the latest 5":`Show all ${all.length}`;button.hidden=all.length<=5;
  for(const r of shown){
    const cls=r.state==="running"?"running":r.state.startsWith("failed")?"failed":"";
    h+=`<tr><td>${r.machine}</td><td>${r.round}</td><td>${r.route.toUpperCase()}</td><td class="${cls}">${r.state}</td>
    <td>${(r.started||"").replace("T"," ").replace("Z","")}</td><td>${(r.ended||"").replace("T"," ").replace("Z","")}</td>
    <td class=n>${r.epochs_done}</td><td class=n>${r.mean_epoch_minutes??"–"}</td><td class=n>${r.best_validation_macro_f1==null?"–":r.best_validation_macro_f1.toFixed(4)}</td></tr>`;
  }
  document.getElementById("runs").innerHTML=h;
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
  const live=Object.values(pick).filter(r=>r.state==="running");
  const rounds=new Set(live.map(r=>r.round));
  // current trainings: every run of a round that has one running, with epochs to show
  const current=Object.values(pick).filter(r=>rounds.has(r.round)&&(r.history.length||r.state==="running"));
  current.sort((a,b)=>a.route.localeCompare(b.route));
  const box=document.getElementById("charts");box.innerHTML="";
  if(!current.length){box.innerHTML='<div class="empty">no training running</div>';return}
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
  let h=`<tr><th>Run</th><th>Report</th><th class=n>Epoch</th><th class=n>Macro-F1</th><th class=n>Exact</th>${L.map(l=>`<th class=n>${l} det.</th>`).join("")}<th class=n>hr short</th>${P.map(p=>`<th class=n>${p}</th>`).join("")}<th class=n>other rej.</th>${S.map(p=>`<th class=n>${p[1]} AUC</th>`).join("")}<th>Updated</th></tr>`;
  for(const r of s.reports){
    h+=`<tr><td>${r.run}</td><td>${r.report}</td><td class=n>${r.epoch??"–"}</td><td class=n>${r.macro_f1==null?"–":r.macro_f1.toFixed(4)}</td><td class=n>${pct(r.exact_match)}</td>
    ${L.map(l=>`<td class=n>${pct(r.detection[l])}</td>`).join("")}<td class=n>${pct(r.short_text.hr)}</td>${P.map(p=>`<td class=n>${pct(r.pairs[p])}</td>`).join("")}
    <td class=n>${pct(r.other_detected)}</td>${S.map(p=>`<td class=n>${auc(r.separation[p[0]])}</td>`).join("")}<td class=muted>${r.modified}</td></tr>`;
  }
  document.getElementById("reports").innerHTML=h;
}
async function refresh(){
  try{STATE=await (await fetch("/api/state")).json()}catch(e){document.getElementById("stamp").textContent="server not reachable";return}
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
    args = parser.parse_args()
    remote = Remote(args.remote, args.remote_interval) if args.remote else None
    if remote:
        threading.Thread(target=remote.loop, daemon=True).start()

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            if self.path.startswith("/api/state"):
                snapshot = remote.snapshot() if remote else {"runs": [], "error": "disabled", "fetched": None,
                                                             "gpu": None, "processes": [], "files": {}}
                local = local_runs()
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
                state = {"references": references, "local": local, "processes": mac_processes(), "reports": reports(),
                         "remote": snapshot, "machines": machines(local, snapshot)}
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
