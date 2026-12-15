#!/usr/bin/env python3
"""Small local GUI to try the trained models on any text.

Serves one page on http://127.0.0.1:<port>: a text field, a picker for test-split sentences,
the 34 language scores as a matrix, a model and epoch choice, and timing and memory figures.
Only the Python standard library is added on top of the training dependencies.

    .venv/bin/python evaluation/langid_gui.py [--runs runs] [--data runs/training-data]
"""
from __future__ import annotations

import argparse
import gc
import json
import os
import re
import sys
import threading
import time
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path


def rss_bytes() -> int:
    """Resident memory of this process."""
    try:
        import psutil
        return psutil.Process(os.getpid()).memory_info().rss
    except ImportError:
        import resource
        peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
        return peak if sys.platform == "darwin" else peak * 1024


RSS_START = rss_bytes()
import numpy as np  # noqa: E402
import pyarrow.compute as pc  # noqa: E402
import pyarrow.parquet as pq  # noqa: E402
import torch  # noqa: E402

RSS_LIBRARIES = rss_bytes()

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from langid32.common.baselines import BASELINES, BaselineIdentifier, model_file  # noqa: E402
from langid32.training.inference import LanguageIdentifier  # noqa: E402

NAMES = {
    "bg": "Bulgarian", "hr": "Croatian", "cs": "Czech", "da": "Danish", "nl": "Dutch",
    "en": "English", "et": "Estonian", "fi": "Finnish", "fr": "French", "de": "German",
    "el": "Greek", "hu": "Hungarian", "ga": "Irish", "it": "Italian", "lv": "Latvian",
    "lt": "Lithuanian", "mt": "Maltese", "pl": "Polish", "pt": "Portuguese", "ro": "Romanian",
    "sk": "Slovak", "sl": "Slovenian", "es": "Spanish", "sv": "Swedish",
    "nb": "Norwegian Bokmål", "nn": "Norwegian Nynorsk", "ru": "Russian", "ja": "Japanese",
    "zh": "Chinese", "ko": "Korean", "ar": "Arabic", "tr": "Turkish", "ca": "Catalan",
    "is": "Icelandic", "other": "Out of scope: a language outside the 34",
}
ROUTE_NAMES = {"a1": "A1 · n-gram linear", "a2": "A2 · n-gram EmbeddingBag",
               "b": "B · byte Transformer", "b1": "B1 · byte Transformer + words",
               "b2": "B2 · larger byte Transformer"}
CHECKPOINT = re.compile(r"^(best|epoch-\d+)\.pt$")


class State:
    def __init__(self, runs: Path, data: Path, device: str):
        self.runs, self.data, self.device = runs, data, device
        self.lock = threading.Lock()
        self.model = None           # the one loaded LanguageIdentifier
        self.model_key = None       # (route, file, mtime)
        self.load_seconds = 0.0
        self.sentences = None       # {choice: [{"text", "languages", "source"}]}
        self.classes = self._classes()

    def _classes(self) -> list[str]:
        manifest = self.data / "dataset-manifest.json"
        if manifest.is_file():
            return json.loads(manifest.read_text(encoding="utf-8"))["language_order"]
        return list(NAMES)

    def models(self) -> dict:
        found = {}
        for route in ("a1", "a2", "b", "b1", "b2"):
            folder = self.runs / route
            files = sorted(p.name for p in folder.glob("*.pt") if CHECKPOINT.match(p.name)) if folder.is_dir() else []
            if not files:
                continue
            files.sort(key=lambda n: (n != "best.pt", n))
            found[route] = {"name": ROUTE_NAMES[route],
                            "checkpoints": [{"file": n, "label": "best" if n == "best.pt"
                                             else "epoch " + str(int(n[6:-3]))} for n in files]}
        # Other language-ID tools, mapped onto our columns (langid32.common.baselines).
        for name, spec in BASELINES.items():
            found["baseline-" + name] = {"name": "Baseline · " + name,
                                         "checkpoints": [{"file": "tuned", "label": "our thresholds"},
                                                         {"file": "top1", "label": "top-1 label only"}]}
        return found

    def load(self, route: str, file: str):
        if route.startswith("baseline-") and route[9:] in BASELINES and file in ("tuned", "top1"):
            key = (route, file, 0)
            if key != self.model_key:
                self.model = self.model_key = None
                gc.collect()
                started = time.perf_counter()
                self.model = BaselineIdentifier(route[9:], self.classes, file)
                self.model.use_cache, self.model.unload_after_scoring = False, False
                self.model._load()
                self.load_seconds = time.perf_counter() - started
                self.model_key = key
            return self.model
        if route not in ROUTE_NAMES or not CHECKPOINT.match(file):
            raise ValueError("unknown model")
        path = self.runs / route / file
        key = (route, file, path.stat().st_mtime)
        if key != self.model_key:
            # Keep a single model in memory so the footprint shown is that model's.
            self.model = self.model_key = None
            gc.collect()
            started = time.perf_counter()
            self.model = LanguageIdentifier(path, device=self.device)
            self.load_seconds = time.perf_counter() - started
            self.model_key = key
        return self.model

    def score(self, route: str, file: str, text: str) -> dict:
        with self.lock:
            model = self.load(route, file)
            started = time.perf_counter()
            scores = model.scores([text])[0] if text.strip() else np.zeros(len(model.classes))
            seconds = time.perf_counter() - started
            if isinstance(model, BaselineIdentifier):
                parameters = None
                weight_bytes = model_file(model.name).stat().st_size if model.spec["kind"] == "fasttext" else 0
                route_name = "Baseline · " + model.spec["about"]
                size = ""
            else:
                parameters = sum(p.numel() for p in model.model.parameters())
                weight_bytes = sum(t.numel() * t.element_size()
                                   for t in list(model.model.parameters()) + list(model.model.buffers()))
                route_name = ROUTE_NAMES[route]
                h = model.hyper
                size = (f" {h['layers']} layers × {h['dimension']}" if route in ("b", "b1", "b2")
                        else f" {h['ngram_buckets']} buckets")
            return {
                "classes": model.classes, "scores": [float(s) for s in scores],
                "thresholds": [float(t) for t in model.thresholds],
                "route": route, "route_name": route_name, "size": size, "file": file,
                "epoch": model.epoch, "hyper": model.hyper,
                "seconds": seconds, "load_seconds": self.load_seconds,
                "characters": len(text), "bytes": len(text.encode("utf-8")),
                "parameters": parameters, "weight_bytes": weight_bytes,
                "device": str(model.device), "torch": torch.__version__,
                "rss_python": RSS_START, "rss_libraries": RSS_LIBRARIES - RSS_START,
                "rss_now": rss_bytes(),
            }

    def corpus(self) -> dict:
        if self.sentences is None:
            self.sentences = load_test_sentences(self.data, self.classes)
        return self.sentences


def load_test_sentences(data: Path, classes: list[str]) -> dict:
    """Test-split sentences, grouped by language for single-language rows and by size for mixes."""
    groups: dict[str, list] = {c: [] for c in classes}
    for name in ["monolingual.parquet"] + [f"multilingual_{k}.parquet" for k in (2, 3, 4, 5)]:
        path = data / name
        if not path.is_file():
            continue
        columns = [c for c in ("text", "split", "labels", "source") if c in pq.ParquetFile(path).schema_arrow.names]
        table = pq.read_table(path, columns=columns)
        table = table.filter(pc.equal(table.column("split"), "test"))
        texts = table.column("text").to_pylist()
        labels = np.asarray(table.column("labels").combine_chunks().flatten(), dtype=np.int8)
        labels = labels.reshape(table.num_rows, len(classes))
        sources = table.column("source").to_pylist() if "source" in columns else [""] * table.num_rows
        for text, row, source in zip(texts, labels, sources):
            languages = [classes[i] for i in np.flatnonzero(row)]
            key = languages[0] if len(languages) == 1 else f"mix{len(languages)}"
            groups.setdefault(key, []).append({"text": text, "languages": languages, "source": source})
    return groups


class Handler(BaseHTTPRequestHandler):
    state: State

    def log_message(self, *args):
        pass

    def send(self, body, status=200, kind="application/json"):
        data = body if isinstance(body, bytes) else json.dumps(body, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", kind + "; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        path, _, query = self.path.partition("?")
        try:
            if path == "/":
                self.send(PAGE.encode("utf-8"), kind="text/html")
            elif path == "/api/models":
                self.send({"models": self.state.models(), "classes": self.state.classes, "names": NAMES})
            elif path == "/api/sentences":
                choice = dict(p.split("=", 1) for p in query.split("&") if "=" in p).get("choice", "")
                corpus = self.state.corpus()
                self.send({"choices": {k: len(v) for k, v in corpus.items()},
                           "sentences": corpus.get(choice, [])})
            else:
                self.send({"error": "not found"}, 404)
        except Exception as error:  # report to the page instead of dropping the connection
            self.send({"error": f"{type(error).__name__}: {error}"}, 500)

    def do_POST(self):
        try:
            length = int(self.headers.get("Content-Length", 0))
            request = json.loads(self.rfile.read(length) or b"{}")
            if self.path == "/api/score":
                self.send(self.state.score(request["route"], request["file"], request.get("text", "")))
            else:
                self.send({"error": "not found"}, 404)
        except Exception as error:
            self.send({"error": f"{type(error).__name__}: {error}"}, 500)


PAGE = r"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>langid-32 tester</title>
<style>
:root { --bg:#f6f7f9; --panel:#fff; --ink:#1d2330; --muted:#6b7280; --line:#dde1e7; --accent:#2563eb; }
* { box-sizing:border-box; }
body { margin:0; font:14px/1.4 -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif; background:var(--bg); color:var(--ink); }
main { max-width:1180px; margin:0 auto; padding:20px; display:flex; flex-direction:column; gap:14px; }
h1 { font-size:16px; margin:0; font-weight:600; }
.panel { background:var(--panel); border:1px solid var(--line); border-radius:8px; padding:12px; }
.input-row { display:flex; gap:10px; align-items:stretch; }
textarea { flex:1; min-height:110px; resize:vertical; font-size:15px; line-height:1.45; font-family:inherit; padding:10px;
           border:1px solid var(--line); border-radius:6px; }
textarea:focus { outline:2px solid #bfd3fb; border-color:var(--accent); }
button, select { font:inherit; padding:6px 10px; border:1px solid var(--line); border-radius:6px; background:#fff; cursor:pointer; }
button.primary { background:var(--accent); color:#fff; border-color:var(--accent); }
.side { display:flex; flex-direction:column; gap:8px; width:170px; }
.meta { color:var(--muted); font-size:12px; }
.score-row { display:flex; gap:14px; align-items:flex-start; }
.selectors { display:flex; flex-direction:column; gap:8px; width:170px; flex:none; }
.selectors label { font-size:12px; color:var(--muted); display:flex; flex-direction:column; gap:3px; }
.matrix { flex:1; overflow-x:auto; }
table.m { border-collapse:separate; border-spacing:3px; width:100%; table-layout:fixed; }
table.m th { font-size:12px; font-weight:600; padding:3px 0; color:#374151; position:relative; cursor:default; }
table.m td { text-align:center; font-variant-numeric:tabular-nums; font-size:13px; padding:7px 0; border-radius:4px;
             border:2px solid transparent; position:relative; }
table.m td.hit { border-color:#111827; font-weight:700; }
.bubble { position:relative; }
.bubble:hover::after { content:attr(data-tip); position:absolute; left:50%; bottom:calc(100% + 6px); transform:translateX(-50%);
  background:#111827; color:#fff; padding:4px 8px; border-radius:6px; font-size:12px; font-weight:400; white-space:nowrap; z-index:5; }
.bubble:hover::before { content:""; position:absolute; left:50%; bottom:calc(100% + 1px); transform:translateX(-50%);
  border:5px solid transparent; border-top-color:#111827; z-index:5; }
.detected { margin-top:8px; font-size:13px; }
.status { font-size:12px; color:var(--muted); white-space:pre-wrap; font-family:ui-monospace, Menlo, monospace; }
.error { color:#b91c1c; }
/* sentence chooser */
#chooser { position:fixed; inset:0; background:rgba(17,24,39,.35); display:none; align-items:center; justify-content:center; z-index:10; }
#chooser.open { display:flex; }
#chooser .box { background:#fff; width:min(900px, 92vw); height:min(640px, 86vh); border-radius:10px; display:flex; flex-direction:column; overflow:hidden; }
#chooser header { display:flex; gap:10px; align-items:center; padding:10px 12px; border-bottom:1px solid var(--line); }
#chooser header .grow { flex:1; }
#list { flex:1; overflow-y:auto; margin:0; padding:0; list-style:none; }
#list li { padding:7px 12px; border-bottom:1px solid #f0f2f5; cursor:pointer; user-select:none; }
#list li:hover { background:#eef4ff; }
#list li .tag { color:var(--muted); font-size:11px; margin-left:6px; }
</style></head>
<body><main>
<h1>langid-32 tester</h1>

<div class="panel input-row">
  <textarea id="text" placeholder="Type or paste text here…" autofocus></textarea>
  <div class="side">
    <button class="primary" id="open-chooser">Test corpus…</button>
    <div class="meta" id="text-meta">0 characters</div>
  </div>
</div>

<div class="panel score-row">
  <div class="selectors">
    <label>Model <select id="route"></select></label>
    <label>Epoch <select id="epoch"></select></label>
    <div class="meta">Outlined cells: score at or above that language's threshold.</div>
  </div>
  <div class="matrix"><table class="m" id="matrix"></table><div class="detected" id="detected"></div></div>
</div>

<div class="panel status" id="status">Loading…</div>
</main>

<div id="chooser"><div class="box">
  <header>
    <strong>Test sentences</strong>
    <select id="choice"></select>
    <span class="meta grow" id="choice-meta"></span>
    <span class="meta">Double-click a sentence to use it</span>
    <button id="close-chooser">Close</button>
  </header>
  <ul id="list"></ul>
</div></div>

<script>
const $ = id => document.getElementById(id);
let MODELS = {}, CLASSES = [], NAMES = {}, timer = null, seq = 0;
let PER_ROW = 17;

function color(p) {           // white → blue with the score
  const t = Math.max(0, Math.min(1, p));
  const r = Math.round(255 - t * (255 - 37)), g = Math.round(255 - t * (255 - 99)), b = Math.round(255 - t * (255 - 235));
  return `rgb(${r},${g},${b})`;
}
function mb(bytes) { return (bytes / 1048576).toFixed(1) + " MB"; }

function drawMatrix(scores, thresholds) {
  const table = $("matrix"); table.innerHTML = "";
  for (let start = 0; start < CLASSES.length; start += PER_ROW) {
    const codes = CLASSES.slice(start, start + PER_ROW);
    const head = table.insertRow(), body = table.insertRow();
    codes.forEach((code, j) => {
      const i = start + j, th = document.createElement("th");
      th.textContent = code; th.className = "bubble"; th.dataset.tip = NAMES[code] || code;
      head.appendChild(th);
      const td = body.insertCell();
      if (scores) {
        const p = scores[i];
        td.textContent = Math.round(p * 100) + "%";
        td.style.background = color(p); td.style.color = p > 0.55 ? "#fff" : "#1d2330";
        td.className = "bubble" + (p >= thresholds[i] ? " hit" : "");
        td.dataset.tip = `${NAMES[code]}: ${(p * 100).toFixed(1)}% · threshold ${Math.round(thresholds[i] * 100)}%`;
      } else { td.textContent = "–"; }
    });
  }
}

function fillEpochs() {
  const route = $("route").value, sel = $("epoch"); sel.innerHTML = "";
  (MODELS[route]?.checkpoints || []).forEach(c => sel.add(new Option(c.label, c.file)));
}

async function score() {
  const text = $("text").value, mine = ++seq;
  $("text-meta").textContent = `${[...text].length} characters · ${new TextEncoder().encode(text).length} bytes`;
  if (!$("route").value) return;
  try {
    const res = await fetch("/api/score", {method: "POST", headers: {"Content-Type": "application/json"},
      body: JSON.stringify({route: $("route").value, file: $("epoch").value, text})});
    const r = await res.json();
    if (mine !== seq) return;
    if (r.error) throw new Error(r.error);
    // The epoch list says "best"; show which epoch that is once loaded.
    const opt = $("epoch").selectedOptions[0];
    if (opt && r.file === "best.pt" && r.epoch != null) opt.textContent = `best (epoch ${r.epoch})`;
    // Models trained with the out-of-scope set have a 35th column, "other".
    if (r.classes.join() !== CLASSES.join()) { CLASSES = r.classes; }
    PER_ROW = Math.ceil(CLASSES.length / 2);
    drawMatrix(text.trim() ? r.scores : null, r.thresholds);
    const hits = r.classes.map((c, i) => [c, r.scores[i], r.thresholds[i]]).filter(x => text.trim() && x[1] >= x[2])
      .sort((a, b) => b[1] - a[1]);
    $("detected").innerHTML = text.trim()
      ? (hits.length ? "Detected: " + hits.map(([c, p]) => `<b>${c}</b> ${NAMES[c]} ${Math.round(p * 100)}%`).join(" · ")
                     : "Detected: none (no score reaches its threshold)") : "";
    const size = r.size;
    $("status").className = "panel status";
    $("status").textContent =
      `Model     ${r.route_name}${size} · ${r.file}${r.epoch != null ? " (epoch " + r.epoch + ")" : ""} · ${r.device} · torch ${r.torch}\n` +
      `Time      ${(r.seconds * 1000).toFixed(1)} ms to score ${r.characters} characters` +
      ` (model load ${(r.load_seconds * 1000).toFixed(0)} ms)\n` +
      `Memory    model weights ${r.weight_bytes ? mb(r.weight_bytes) : "bundled in the library"}` +
      `${r.parameters ? " (" + r.parameters.toLocaleString() + " parameters)" : ""} · ` +
      `PyTorch + NumPy + Arrow libraries ${mb(r.rss_libraries)} · Python ${mb(r.rss_python)} · ` +
      `whole process now ${mb(r.rss_now)}`;
  } catch (e) {
    $("status").className = "panel status error"; $("status").textContent = String(e);
  }
}
function later() { clearTimeout(timer); timer = setTimeout(score, 200); }

async function openChooser() {
  $("chooser").classList.add("open");
  if (!$("choice").options.length) {
    $("list").innerHTML = "<li>Loading test split…</li>";
    const r = await (await fetch("/api/sentences")).json();
    if (r.error) { $("list").innerHTML = `<li class="error">${r.error}</li>`; return; }
    Object.entries(r.choices).forEach(([k, n]) => {
      const label = k.startsWith("mix") ? `${k.slice(3)}-language mixes` : `${k} — ${NAMES[k] || k}`;
      $("choice").add(new Option(`${label} (${n})`, k));
    });
  }
  loadChoice();
}
async function loadChoice() {
  const k = $("choice").value, list = $("list");
  list.innerHTML = "<li>Loading…</li>";
  const r = await (await fetch("/api/sentences?choice=" + encodeURIComponent(k))).json();
  list.innerHTML = "";
  $("choice-meta").textContent = `${r.sentences.length} sentences`;
  const frag = document.createDocumentFragment();
  r.sentences.forEach(s => {
    const li = document.createElement("li");
    li.textContent = s.text;
    const tag = document.createElement("span"); tag.className = "tag";
    tag.textContent = (k.startsWith("mix") ? s.languages.join("+") + " · " : "") + (s.source || "");
    li.appendChild(tag);
    li.ondblclick = () => { $("text").value = s.text; closeChooser(); score(); };
    frag.appendChild(li);
  });
  list.appendChild(frag); list.scrollTop = 0;
}
function closeChooser() { $("chooser").classList.remove("open"); $("text").focus(); }

async function init() {
  const r = await (await fetch("/api/models")).json();
  MODELS = r.models; CLASSES = r.classes; NAMES = r.names;
  Object.entries(MODELS).forEach(([k, m]) => $("route").add(new Option(m.name, k)));
  if (!Object.keys(MODELS).length) { $("status").textContent = "No checkpoints found under the runs folder."; }
  fillEpochs(); drawMatrix(null); score();
}
$("text").addEventListener("input", later);
$("route").addEventListener("change", () => { fillEpochs(); score(); });
$("epoch").addEventListener("change", score);
$("open-chooser").onclick = openChooser;
$("close-chooser").onclick = closeChooser;
$("choice").onchange = loadChoice;
$("chooser").addEventListener("click", e => { if (e.target.id === "chooser") closeChooser(); });
document.addEventListener("keydown", e => { if (e.key === "Escape") closeChooser(); });
init();
</script>
</body></html>
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--runs", type=Path, default=Path("runs"), help="Folder with a1/, a2/, b/ checkpoints")
    parser.add_argument("--data", type=Path, default=Path("runs/training-data"),
                        help="Prepared training data (its test split feeds the sentence picker)")
    parser.add_argument("--device", default="cpu", help="cpu (default), mps or auto")
    parser.add_argument("--port", type=int, default=8732)
    parser.add_argument("--no-browser", action="store_true")
    args = parser.parse_args()
    torch.set_num_threads(max(1, min(4, os.cpu_count() or 1)))
    Handler.state = State(args.runs, args.data, args.device)
    try:
        server = ThreadingHTTPServer(("127.0.0.1", args.port), Handler)
    except OSError:
        sys.exit(f"Port {args.port} is already in use (another tester still running?). "
                 f"Stop it, or pass --port <other>.")
    url = f"http://127.0.0.1:{args.port}/"
    print("langid-32 tester on " + url, flush=True)
    if not args.no_browser:
        webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
