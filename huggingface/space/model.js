// langid-32 A2 in the browser: the same calculation as src/langid32/runtime.py, without any library.
// tests/evaluation/test_space.py compares the two.

const CONFIDENCE = 0.5, LEAD = 0.2;      // the decision rule; fixed, never tuned

// --- BLAKE2b, 8-byte digest, personalisation "langid32", one block: an n-gram has at most 20 bytes ---
// It works on 64-bit integers, which JavaScript lacks and WebAssembly has. The function is written out here,
// instruction by instruction, when the page loads: hash(start, end) reads the bytes of `memory` between the two.
const IV = [0x6a09e667f3bcc908n, 0xbb67ae8584caa73bn, 0x3c6ef372fe94f82bn, 0xa54ff53a5f1d36f1n,
  0x510e527fade682d1n, 0x9b05688c2b3e6c1fn, 0x1f83d9abfb41bd6bn, 0x5be0cd19137e2179n];
const SIGMA = [
  [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15], [14, 10, 4, 8, 9, 15, 13, 6, 1, 12, 0, 2, 11, 7, 5, 3],
  [11, 8, 12, 0, 5, 2, 15, 13, 10, 14, 3, 6, 7, 1, 9, 4], [7, 9, 3, 1, 13, 12, 11, 14, 2, 6, 5, 10, 4, 0, 15, 8],
  [9, 0, 5, 7, 2, 4, 10, 15, 14, 1, 11, 12, 6, 8, 3, 13], [2, 12, 6, 10, 0, 11, 8, 3, 4, 13, 7, 5, 15, 14, 1, 9],
  [12, 5, 1, 15, 14, 13, 4, 10, 0, 7, 6, 3, 9, 2, 8, 11], [13, 11, 7, 14, 12, 1, 3, 9, 5, 0, 15, 4, 8, 6, 2, 10],
  [6, 15, 14, 9, 11, 3, 0, 8, 12, 2, 13, 7, 1, 4, 10, 5], [10, 2, 8, 4, 7, 6, 1, 5, 15, 11, 9, 14, 3, 12, 13, 0]];

function hashModule() {
  const integer = (value) => {                             // signed LEB128
    const bytes = [];
    for (let rest = BigInt.asIntN(64, BigInt(value)); ; rest >>= 7n) {
      const low = Number(rest & 127n), last = (rest >> 6n) === 0n || (rest >> 6n) === -1n;
      bytes.push(last ? low : low | 128);
      if (last) return bytes;
    }
  };
  const count = (value) => (value < 128 ? [value] : [(value & 127) | 128, ...count(value >> 7)]);      // unsigned LEB128
  const section = (id, bytes) => [id, ...count(bytes.length), ...bytes];
  const get = (i) => [0x20, i], set = (i) => [0x21, i], long = (value) => [0x42, ...integer(value)], int = (value) => [0x41, ...integer(value)];
  const ADD = 0x7c, SUB = 0x7d, AND = 0x83, XOR = 0x85, SHL = 0x86, ROTR = 0x8a, SELECT = 0x1b, GE = 0x4e, WIDEN = 0xad, WRAP = 0xa7;
  const START = 0, END = 1, LENGTH = 2, V = 3, WORD = 19;   // the function's variables: 16 of state, 3 of message
  const code = [...get(END), ...get(START), 0x6b, ...set(LENGTH)];
  for (let w = 0; w < 3; w++) {                            // 8 bytes at a time, those after the end set to zero
    const partial = [...long(1), ...get(LENGTH), ...int(8 * w), 0x6b, ...int(8), 0x6c, WIDEN, SHL, ...long(1), SUB];
    code.push(...get(START), 0x29, 0, 8 * w,
      ...long(-1), ...partial, ...get(LENGTH), ...int(8 * w + 8), GE, SELECT,
      ...long(0), ...get(LENGTH), ...int(8 * w), GE, SELECT, AND, ...set(WORD + w));
  }
  const h = [...IV];
  h[0] ^= 0x01010008n;
  h[6] ^= new DataView(new TextEncoder().encode("langid32").buffer).getBigUint64(0, true);
  [...h, ...IV].forEach((value, i) => code.push(...long(i === 14 ? ~value : value),
    ...(i === 12 ? [...get(LENGTH), WIDEN, XOR] : []), ...set(V + i)));
  const add = (a, b, w) => [...get(V + a), ...get(V + b), ADD, ...(w < 3 ? [...get(WORD + w), ADD] : []), ...set(V + a)];   // words 3 to 15 are zero
  const turn = (a, b, bits) => [...get(V + a), ...get(V + b), XOR, ...long(bits), ROTR, ...set(V + a)];
  const mix = (a, b, c, d, x, y) => code.push(...add(a, b, x), ...turn(d, a, 32), ...add(c, d), ...turn(b, c, 24),
    ...add(a, b, y), ...turn(d, a, 16), ...add(c, d), ...turn(b, c, 63));
  for (let round = 0; round < 12; round++) {
    const s = SIGMA[round % 10];
    mix(0, 4, 8, 12, s[0], s[1]); mix(1, 5, 9, 13, s[2], s[3]); mix(2, 6, 10, 14, s[4], s[5]); mix(3, 7, 11, 15, s[6], s[7]);
    mix(0, 5, 10, 15, s[8], s[9]); mix(1, 6, 11, 12, s[10], s[11]); mix(2, 7, 8, 13, s[12], s[13]); mix(3, 4, 9, 14, s[14], s[15]);
  }
  code.push(...long(h[0]), ...get(V), XOR, ...get(V + 8), XOR, WRAP, 0x0b);
  const body = [2, 1, 0x7f, 19, 0x7e, ...code], name = (text) => [text.length, ...new TextEncoder().encode(text)];
  return new Uint8Array([0, 0x61, 0x73, 0x6d, 1, 0, 0, 0,
    ...section(1, [1, 0x60, 2, 0x7f, 0x7f, 1, 0x7f]),      // one function type: two integers to one
    ...section(3, [1, 0]), ...section(5, [1, 0, 1]),       // one function, one memory of 64 KB, which can grow
    ...section(7, [2, ...name("hash"), 0, 0, ...name("memory"), 2, 0]),
    ...section(10, [1, ...count(body.length), ...body])]);
}
const { hash, memory } = (await WebAssembly.instantiate(hashModule())).instance.exports;
const encoder = new TextEncoder();
let bytes = new Uint8Array(memory.buffer);

// --- the model file ---
function half(bits) {                                      // 16-bit float
  const sign = bits & 0x8000 ? -1 : 1, exponent = (bits >> 10) & 31, fraction = bits & 1023;
  if (exponent === 31) return fraction ? NaN : sign * Infinity;
  return exponent ? sign * 2 ** (exponent - 15) * (1 + fraction / 1024) : sign * 2 ** -14 * (fraction / 1024);
}

export class Model {
  /** buffer: the bytes of a2-int8.safetensors. */
  constructor(buffer) {
    const size = Number(new DataView(buffer).getBigUint64(0, true));
    const header = JSON.parse(new TextDecoder().decode(new Uint8Array(buffer, 8, size)));
    const meta = JSON.parse(header.__metadata__.langid32);
    const hyper = meta.hyper;
    if (meta.format !== "langid32-safetensors-1" || meta.route !== "a2" || hyper.oos_output !== "neighbours"
        || (hyper.pooling ?? "mean") !== "mean" || header["hidden.3.weight.q"]) throw new Error("not the expected model file");
    const read = (name) => {
      const { dtype, shape, data_offsets: [start, end] } = header[name];
      const bytes = buffer.slice(8 + size + start, 8 + size + end);
      if (dtype === "F32") return { shape, data: new Float32Array(bytes) };
      if (dtype === "I8") return { shape, data: new Int8Array(bytes) };
      if (dtype === "F16") return { shape, data: Float32Array.from(new Uint16Array(bytes), half) };
      throw new Error(`unexpected type ${dtype}`);
    };
    const matrix = (name) => ({ ...read(`${name}.weight.q`), scale: read(`${name}.weight.scale`).data });
    this.embedding = matrix("embedding");
    this.layers = ["hidden.0", "classifier"].map((name) => ({ ...matrix(name), bias: read(`${name}.bias`).data }));
    this.buckets = hyper.ngram_buckets;
    if (this.buckets & (this.buckets - 1)) throw new Error("the number of slots must be a power of 2");
    this.classes = meta.classes;
    this.ours = this.classes.filter((_, i) => i !== hyper.other_index);
    this.close = hyper.oos_groups;
    this.clusters = hyper.clusters;
  }

  /** Mean embedding of the character n-grams (2 to 5) of "^text$". */
  mean(text) {
    const marked = `^${text}$`, room = 3 * marked.length + 24;      // UTF-8 bytes at most, and what hash reads past the end
    if (bytes.length < room) {
      memory.grow(Math.ceil((room - bytes.length) / 65536));
      bytes = new Uint8Array(memory.buffer);
    }
    const { written } = encoder.encodeInto(marked, bytes);
    const starts = new Int32Array(written + 1);            // by character, not by UTF-16 unit
    let characters = 0;
    for (let i = 0; i < written; i++) if ((bytes[i] & 0xc0) !== 0x80) starts[characters++] = i;
    starts[characters] = written;
    const { data, scale, shape: [, width] } = this.embedding, mask = this.buckets - 1, sum = new Float64Array(width);
    let ngrams = 0;
    for (let n = 2; n <= 5; n++) {
      for (let start = 0; start + n <= characters; start++) {
        const id = hash(starts[start], starts[start + n]) & mask, factor = scale[id], row = id * width;
        for (let k = 0; k < width; k++) sum[k] += data[row + k] * factor;
        ngrams++;
      }
    }
    return sum.map((value) => value / ngrams);             // at least one: "^$"
  }

  /** The network's own outputs: our languages, close languages, then the presence of each cluster. */
  outputs(text) {
    let x = this.mean(text);
    this.layers.forEach(({ data, scale, bias, shape: [rows, columns] }, depth) => {
      const y = new Float64Array(rows), used = [];         // most values are 0 after the hidden layer
      for (let k = 0; k < columns; k++) if (x[k] !== 0) used.push(k);
      for (let r = 0; r < rows; r++) {
        const row = r * columns;
        let sum = 0;
        for (let i = 0; i < used.length; i++) sum += data[row + used[i]] * x[used[i]];
        y[r] = sum * scale[r] + bias[r];
        if (depth === 0 && y[r] < 0) y[r] = 0;
      }
      x = y;
    });
    return x.map((value) => 1 / (1 + Math.exp(-value)));
  }

  /** {answer, fits, scores}: what detect and detect_close name, and every score by language code. */
  read(text) {
    const raw = this.outputs(text), count = raw.length - this.clusters.length;
    const presence = raw.slice(count), out = raw.slice(0, count);
    this.clusters.forEach((cluster, k) => { for (const i of cluster.internal) out[i] *= presence[k]; });
    const names = [...this.ours, ...this.close], scores = {}, fits = {}, answer = {};
    names.forEach((name, i) => { scores[name] = out[i]; if (out[i] >= CONFIDENCE) fits[name] = out[i]; });
    const inScope = out.slice(0, this.ours.length), close = Math.max(...out.slice(this.ours.length));
    const none = 1 - Math.max(...inScope, close);          // "no language scores high" never competes
    scores.other = Math.max(none, close);
    // The highest close language counts as one more language that can be left out.
    const rivals = [...inScope, close], left = Math.max(-1, ...rivals.filter((s) => s < CONFIDENCE));
    const named = (s, against) => s >= CONFIDENCE && s - against >= LEAD;
    this.ours.forEach((name, i) => { if (named(inScope[i], left)) answer[name] = inScope[i]; });
    if (named(close, left) || named(none, left)) answer.other = scores.other;
    this.clusters.forEach((cluster, k) => {
      if (presence[k] >= CONFIDENCE && !cluster.public.some((i) => this.classes[i] in answer)) answer[cluster.name] = presence[k];
    });
    return { answer, fits, scores };
  }
}
