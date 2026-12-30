// Runs one model outside the page's own thread, so that typing never waits for it.
import { Model } from "./model.js";

let model;
self.onmessage = ({ data: { buffer, text } }) => {
  if (buffer) {
    try { model = new Model(buffer); } catch (error) { self.postMessage({ failed: String(error) }); return; }
    self.postMessage({ ours: model.ours, close: model.close });
  } else self.postMessage({ text, result: model.read(text) });
};
self.postMessage({ ready: true });
