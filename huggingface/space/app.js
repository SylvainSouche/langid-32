// The page: sign-in, download of the gated model with the visitor's own access, and the live display.
import { Model } from "./model.js";

const REPO = "SylvainSouche/langid-32-a2", REVISION = "895dba3c2b744a0826e0d3abc962be79bae0809d", FILE = "a2-int8.safetensors";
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
  if (window.self !== window.top) { window.open(`${HOME}?sign-in=1`, "_blank", "noopener"); return; }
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

let waiting = false;                     // for the visitor to accept the model's conditions in another tab

async function load(token) {
  waiting = false;
  say("Loading the model (4.5 MB)");
  let answer;
  try {
    answer = await fetch(`${HUB}/${REPO}/resolve/${REVISION}/${FILE}`, { headers: { Authorization: `Bearer ${token}` } });
    if (answer.ok) { start(await answer.arrayBuffer()); return; }
  } catch (error) {
    console.error(error);
    say("The model could not be loaded. Check your connection.", "retry");
    return;
  }
  if (answer.status === 401) { sessionStorage.removeItem("token"); say("Your sign-in has expired.", "sign-in"); }
  else if (answer.status === 403) {
    waiting = true;
    say("One step left, only once: open the model page and agree to its conditions. Access is immediate, and the demo starts when you come back to this tab.", "conditions", "retry");
  }
  else say(`Hugging Face answered with error ${answer.status}.`, "retry");
}

// --- the live display ---
/** Shows the demo with the bytes of the model file. */
export function start(buffer) {
  const model = new Model(buffer), rows = {};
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
  const update = () => {
    const text = $("text").value.trim();
    const { answer, fits, scores } = text ? model.read(text) : { answer: {}, fits: {}, scores: {} };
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
  $("examples").replaceChildren(...EXAMPLES.map((text) => {
    const button = make("button", "", text);
    button.addEventListener("click", () => { $("text").value = text; update(); });
    return button;
  }));
  $("text").addEventListener("input", update);
  $("copy").addEventListener("click", () => navigator.clipboard.writeText($("json").textContent));
  update();
  $("gate").hidden = true;
  $("demo").hidden = false;
}

async function main() {
  $("sign-in").addEventListener("click", signIn);
  $("retry").addEventListener("click", () => load(sessionStorage.getItem("token")));
  document.addEventListener("visibilitychange", () => {
    if (waiting && document.visibilityState === "visible") load(sessionStorage.getItem("token"));
  });
  const invitation = "The model runs in your browser. It is open to everyone with a Hugging Face account who accepts its conditions, so sign in first. This page only asks for the right to read gated models you have access to.";
  try {
    const token = await returned();
    if (token) sessionStorage.setItem("token", token);
  } catch (error) {
    console.error(error);
    say("The sign-in did not complete. Please try again.", "sign-in");
    return;
  }
  const token = sessionStorage.getItem("token");
  if (token) await load(token);
  else if (new URLSearchParams(location.search).has("sign-in") && window.self === window.top) await signIn();
  else say(invitation, "sign-in");
}

main();
