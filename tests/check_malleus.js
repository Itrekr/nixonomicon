"use strict";
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");
const code = fs.readFileSync(path.resolve(__dirname, "../config/spicetify/theme.js"), "utf8");

const dataset = {};
const callbacks = new Map();
let playing = true;
let starts = 0;
const player = {
  isPlaying: () => playing,
  addEventListener(name, callback) {
    assert(!callbacks.has(name), "no duplicate listener");
    callbacks.set(name, callback);
    starts++;
  },
  removeEventListener(name, callback) {
    if (callbacks.get(name) === callback) callbacks.delete(name);
  },
};

const pending = new Map();
let next = 0;
const context = vm.createContext({
  window: {},
  document: { documentElement: { dataset } },
  setTimeout(callback) { pending.set(++next, callback); return next; },
  clearTimeout(id) { pending.delete(id); },
});
vm.runInContext(code, context);
assert.equal(pending.size, 1, "wait for API without blocking");
context.window.Spicetify = { Player: player };
for (const [id, callback] of pending) {
  pending.delete(id);
  callback();
}
assert.equal(dataset.nxPlaying, "true");
playing = false;
callbacks.get("onplaypause")();
assert.equal(dataset.nxPlaying, "false");
playing = true;
callbacks.get("songchange")();
assert.equal(dataset.nxPlaying, "true");
vm.runInContext(code, context);
assert.equal(starts, 4);
assert.equal(callbacks.size, 2);
context.window.__nixonomiconMalleusDispose();
assert.equal(callbacks.size, 0);
assert(!("nxPlaying" in dataset));
console.log("Malleus Player API mock: delayed init, play/pause, song change, reinjection and cleanup passed.");
