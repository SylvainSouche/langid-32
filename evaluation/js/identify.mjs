// JavaScript language identifiers for the benchmark (langid32.evaluation.benchmark, kind "npm").
//   node identify.mjs <module> <packages folder>            texts on stdin, one JSON string per line
//   node identify.mjs <module> <packages folder> --speed    timed: a sixth to warm up, then five more
// First line out: every label the tool can give. Then, per text, [its own single answer, [[label, score], ...]].
// "langid32:<model.js>:<model file>" is our own A2 in JavaScript; it is only timed.
import { createRequire } from "node:module";
import { createInterface } from "node:readline";
import { readFileSync } from "node:fs";
import { pathToFileURL } from "node:url";
import { join, resolve } from "node:path";

const [name, folder, mode] = process.argv.slice(2);
const require = createRequire(join(resolve(folder), "index.js"));

// CLD3's own list (github.com/google/cld3, README): the binding does not give it.
const CLD3 = ("af am ar bg bg-Latn bn bs ca ceb co cs cy da de el el-Latn en eo es et eu fa fi fil fr fy ga gd gl gu ha haw hi hi-Latn " +
  "hmn hr ht hu hy id ig is it iw ja ja-Latn jv ka kk km kn ko ku ky la lb lo lt lv mg mi mk ml mn mr ms mt my ne nl no ny pa pl ps " +
  "pt ro ru ru-Latn sd si sk sl sm sn so sq sr st su sv sw ta te tg th tr uk ur uz vi xh yi yo zh zh-Latn zu").split(" ");

/** {labels, best(text), all(text)}: best is the answer the tool gives by itself, "" for none. */
async function load() {
  if (name.startsWith("langid32:")) {
    const [, code, file] = name.split(":");
    const { Model } = await import(pathToFileURL(resolve(code)));
    const bytes = readFileSync(file);
    const model = new Model(bytes.buffer.slice(bytes.byteOffset, bytes.byteOffset + bytes.byteLength));
    return { labels: [], best: (text) => model.read(text), all: () => [] };
  }
  if (name.startsWith("tinyld")) {
    const { detect, detectAll, supportedLanguages, toISO2 } = require(name);
    return { labels: supportedLanguages.map(toISO2), best: detect, all: (text) => detectAll(text).map((r) => [r.lang, r.accuracy]) };
  }
  if (name.startsWith("eld")) {
    // eld is an ES module: resolve it from the packages folder.
    const file = { "eld/large": "static.large.js", "eld/extrasmall": "static.extrasmall.js" }[name];
    const { eld } = await import(pathToFileURL(join(resolve(folder), "node_modules/eld/src/entries", file)));
    return { labels: Object.values(eld.info().Languages), best: (text) => eld.detect(text).language,
      all: (text) => Object.entries(eld.detect(text).getScores()) };
  }
  if (name === "cld3-asm") {
    const model = (await require(name).loadModule()).create(0, 1000);
    const known = (label) => (label === "und" ? "" : label);
    return { labels: CLD3, best: (text) => known(model.findLanguage(text).language),
      // Up to three languages: probability times share of the text, as in langid32.common.cld3_remote.
      all: (text) => model.findMostFrequentLanguages(text, 3).filter((r) => known(r.language) && r.proportion > 0)
        .map((r) => [r.language, r.probability * r.proportion]) };
  }
  throw new Error(`unknown tool ${name}`);
}

const tool = await load();
const lines = createInterface({ input: process.stdin, crlfDelay: Infinity });
if (mode === "--speed") {
  const texts = [];
  for await (const line of lines) texts.push(JSON.parse(line));
  // No text is read twice: a tool that remembers n-grams would otherwise look faster than it is.
  const size = Math.floor(texts.length / 6), speeds = [];
  for (let part = 0; part < 6; part++) {
    const start = performance.now();
    for (const text of texts.slice(part * size, (part + 1) * size)) tool.best(text);
    if (part) speeds.push(size / (performance.now() - start) * 1000);
  }
  console.log(JSON.stringify(speeds.sort((a, b) => a - b)[2]));
} else {
  process.stdout.write(JSON.stringify(tool.labels) + "\n");
  for await (const line of lines) {
    const text = JSON.parse(line);
    process.stdout.write(JSON.stringify([tool.best(text) || "", text.trim() ? tool.all(text) : []]) + "\n");
  }
}
