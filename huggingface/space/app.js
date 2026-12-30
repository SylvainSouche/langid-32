// The page: sign-in, choice of the model, its download with the visitor's own access, and the live display.
const MODELS = {
  a2: { name: "A2", repo: "SylvainSouche/langid-32-a2", revision: "895dba3c2b744a0826e0d3abc962be79bae0809d", file: "a2-int8.safetensors", size: "4.5 MB" },
  b2: { name: "B2", repo: "SylvainSouche/langid-32-b2", revision: "9350d6a8dfcf5e8af7ce09e73ee41b968971da33", file: "b2-int8.safetensors", size: "3.3 MB" },
};
const HUB = "https://huggingface.co", HOME = location.origin + location.pathname;
const NAMES = {
  ar: "Arabic", bg: "Bulgarian", ca: "Catalan", cs: "Czech", da: "Danish", de: "German", el: "Greek", en: "English",
  es: "Spanish", et: "Estonian", fi: "Finnish", fr: "French", ga: "Irish", hr: "Croatian", hu: "Hungarian", is: "Icelandic",
  it: "Italian", ja: "Japanese", ko: "Korean", lt: "Lithuanian", lv: "Latvian", mt: "Maltese", nb: "Norwegian Bokmål",
  nl: "Dutch", nn: "Norwegian Nynorsk", pl: "Polish", pt: "Portuguese", ro: "Romanian", ru: "Russian", sk: "Slovak",
  sl: "Slovenian", sv: "Swedish", tr: "Turkish", zh: "Chinese", other: "Other or unclear",
  bos_Latn: "Bosnian", srp_Latn: "Serbian (Latin script)", glg_Latn: "Galician", ast_Latn: "Asturian", arg_Latn: "Aragonese",
  oci_Latn: "Occitan", fao_Latn: "Faroese", yue_Hani: "Cantonese",
  "nb|nn": "Norwegian, Bokmål or Nynorsk", "hr|bos_Latn|srp_Latn": "Croatian, Bosnian or Serbian",
};
const EXAMPLES = [
  "Bonjour, je voudrais réserver une table pour deux personnes.",
  "Der Zug hat Verspätung. The train is late, sorry about that.",
  "Sutra ćemo ići na more.",
  "Tijekom sljedećeg tjedna očekuje se kiša u cijeloj zemlji.",
  "Jeg vet ikke hvor hun bor.",
  "明日は雨が降るでしょう。",
  "Kesho tutakwenda sokoni kununua matunda.",
];
const $ = (id) => document.getElementById(id);

function make(tag, className, text = "") {
  const element = document.createElement(tag);
  element.className = className;
  element.textContent = text;
  return element;
}
function say(message, ...shown) {
  $("message").textContent = message;
  for (const id of ["sign-in", "conditions", "retry"]) $(id).hidden = !shown.includes(id);
}

// --- sign-in (OAuth with PKCE; only the right to read gated repositories the visitor has access to) ---
const base64url = (bytes) => btoa(String.fromCharCode(...bytes)).replace(/\+/g, "-").replace(/\//g, "_").replace(/=+$/, "");
const random = () => base64url(crypto.getRandomValues(new Uint8Array(32)));

async function signIn() {
  // Sign-in is refused inside the frame of huggingface.co: it starts in a tab of its own.
  if (window.self !== window.top) { window.open(`${HOME}?sign-in=1&model=${chosen}`, "_blank", "noopener"); return; }
  const client = window.huggingface?.variables?.OAUTH_CLIENT_ID;
  if (!client) { say("Sign-in is not available on this copy of the page."); return; }
  const verifier = random(), state = random();
  sessionStorage.setItem("sign-in", JSON.stringify({ verifier, state }));
  const challenge = base64url(new Uint8Array(await crypto.subtle.digest("SHA-256", new TextEncoder().encode(verifier))));
  location.href = `${HUB}/oauth/authorize?` + new URLSearchParams({
    client_id: client, redirect_uri: HOME, response_type: "code", scope: "openid profile gated-repos", state,
    code_challenge: challenge, code_challenge_method: "S256" });
}

/** The access token after a return from Hugging Face; null when this is not one. */
async function returned() {
  const query = new URLSearchParams(location.search);
  if (!query.has("code") && !query.has("error")) return null;
  const started = JSON.parse(sessionStorage.getItem("sign-in") ?? "null");
  sessionStorage.removeItem("sign-in");
  history.replaceState(null, "", HOME);
  if (query.has("error") || !started || started.state !== query.get("state")) throw new Error("sign-in");
  const answer = await fetch(`${HUB}/oauth/token`, { method: "POST", body: new URLSearchParams({
    client_id: window.huggingface.variables.OAUTH_CLIENT_ID, grant_type: "authorization_code", code: query.get("code"),
    redirect_uri: HOME, code_verifier: started.verifier }) });
  if (!answer.ok) throw new Error("sign-in");
  return (await answer.json()).access_token;
}

// --- the models ---
let chosen = "a2";
let waiting = false;                     // for the visitor to accept the model's conditions in another tab
const loaded = {};                       // models already started, by key: { worker, ours, close }

function choose(key) {
  chosen = key in MODELS ? key : "a2";
  sessionStorage.setItem("model", chosen);
  $("model").value = chosen;
  for (const id of ["page", "conditions"]) $(id).href = `${HUB}/${MODELS[chosen].repo}`;
  $("page").textContent = `${MODELS[chosen].name}: model page and its limits`;
}

/** Starts a model in a worker of its own, from the bytes of its file. */
function run(buffer) {
  return new Promise((done, failed) => {
    const worker = new Worker(new URL("worker.js", import.meta.url), { type: "module" });
    worker.onerror = (event) => failed(new Error(event.message || "worker"));
    worker.onmessage = ({ data }) => {
      if (data.ready) worker.postMessage({ buffer }, [buffer]);
      else if (data.failed) failed(new Error(data.failed));
      else done({ worker, ...data });
    };
  });
}

/** Shows the chosen model, after its download the first time. */
async function load() {
  const key = chosen, { name, repo, revision, file, size } = MODELS[key], token = sessionStorage.getItem("token");
  const stop = (...message) => { if (key === chosen) say(...message); };       // the visitor may have changed model meanwhile
  waiting = false;
  $("demo").hidden = true;
  $("gate").hidden = false;
  if (loaded[key]) { show(loaded[key]); return; }
  if (!token) { say(INVITATION, "sign-in"); return; }
  say(`Loading ${name} (${size})`);
  let answer;
  try {
    answer = await fetch(`${HUB}/${repo}/resolve/${revision}/${file}`, { headers: { Authorization: `Bearer ${token}` } });
    if (answer.ok) {
      const model = await run(await answer.arrayBuffer());
      loaded[key] ??= model;
      if (key === chosen) show(loaded[key]);
      return;
    }
  } catch (error) {
    console.error(error);
    stop(`${name} could not be loaded. Check your connection.`, "retry");
    return;
  }
  if (answer.status === 401) { sessionStorage.removeItem("token"); stop("Your sign-in has expired.", "sign-in"); }
  else if (answer.status === 403) {
    waiting = key === chosen;
    stop(`One step left, only once for ${name}: open the model page and agree to its conditions. Access is immediate, and the demo starts when you come back to this tab.`, "conditions", "retry");
  }
  else stop(`Hugging Face answered with error ${answer.status}.`, "retry");
}

// --- the live display ---
let update = () => {};

function show(model) {
  const rows = {};
  const byName = (codes) => [...codes].sort((a, b) => NAMES[a].localeCompare(NAMES[b], "en"));
  for (const [place, codes] of [["ours", [...byName(model.ours), "other"]], ["close", byName(model.close)]]) {
    $(place).replaceChildren(...codes.map((code) => {
      const row = make("div", "row"), track = make("span", "track"), bar = make("span", "bar"), value = make("span", "value", "0");
      track.append(bar);
      row.append(make("span", "name", NAMES[code]), track, value);
      rows[code] = { row, bar, value };
      return row;
    }));
  }
  const chips = (place, found, nothing) => {
    const codes = Object.keys(found).sort((a, b) => found[b] - found[a]);
    $(place).replaceChildren(...(codes.length ? codes.map((c) => make("span", "chip", NAMES[c] ?? c)) : [make("span", "quiet", nothing)]));
  };
  const display = (text, { answer, fits, scores }) => {
    const nothing = text ? "No language is clear enough" : "Waiting for a text";
    chips("answer", answer, nothing);
    chips("fits", fits, nothing);
    for (const [code, { row, bar, value }] of Object.entries(rows)) {
      const score = scores[code] ?? 0;
      row.className = code in answer || code in fits ? "row named" : "row";
      row.title = `${code}: ${score.toFixed(4)}`;
      bar.style.width = `${100 * score}%`;
      value.textContent = Math.round(100 * score);
    }
    const order = [...model.ours, "other", ...model.close];
    $("json").textContent = JSON.stringify(Object.fromEntries(order.map((c) => [c, Number((scores[c] ?? 0).toFixed(4))])), null, 1);
  };
  const current = () => $("text").value.trim();
  const ask = () => { model.busy = true; model.worker.postMessage({ text: current() }); };
  update = () => {                       // one text at a time: what is typed meanwhile is read next
    if (!current()) display("", { answer: {}, fits: {}, scores: {} });
    else if (!model.busy) ask();
  };
  model.worker.onmessage = ({ data: { text, result } }) => {
    model.busy = false;
    if (model !== loaded[chosen]) return;
    if (current()) display(text, result);
    if (current() && current() !== text) ask();
  };
  display("", { answer: {}, fits: {}, scores: {} });
  update();
  $("gate").hidden = true;
  $("demo").hidden = false;
}

const INVITATION = "The models run in your browser. They are open to everyone with a Hugging Face account who accepts their conditions, so sign in first. This page only asks for the right to read gated models you have access to.";

async function main() {
  $("sign-in").addEventListener("click", signIn);
  $("retry").addEventListener("click", load);
  $("model").addEventListener("change", () => { choose($("model").value); load(); });
  $("text").addEventListener("input", () => update());
  $("copy").addEventListener("click", () => navigator.clipboard.writeText($("json").textContent));
  $("examples").replaceChildren(...EXAMPLES.map((text) => {
    const button = make("button", "", text);
    button.addEventListener("click", () => { $("text").value = text; update(); });
    return button;
  }));
  document.addEventListener("visibilitychange", () => {
    if (waiting && document.visibilityState === "visible") load();
  });
  const query = new URLSearchParams(location.search);
  choose(query.get("model") ?? sessionStorage.getItem("model"));
  try {
    const token = await returned();
    if (token) sessionStorage.setItem("token", token);
  } catch (error) {
    console.error(error);
    say("The sign-in did not complete. Please try again.", "sign-in");
    return;
  }
  if (!sessionStorage.getItem("token") && query.has("sign-in") && window.self === window.top) await signIn();
  else await load();
}

main();
