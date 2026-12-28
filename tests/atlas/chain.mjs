// Every marker of every pack -> Frontier -> the atlas icon. node chain.mjs <BR imports.js> <Frontier atlas-sites.js> <other packs' marker scripts...>
import { readFileSync } from 'node:fs';
import assert from 'node:assert/strict';
const [br, frontier, ...others] = process.argv.slice(2), brText = readFileSync(br, 'utf8');
const { recordSite, readSites, atlasRows, atlasMessages } = await import(frontier);
const icons = new Set(JSON.parse(brText.match(/var AP_FIRST.*new Set\((\[.*?\])\)/)[1]));
const scripts = [brText.slice(brText.indexOf('/* Site markers:')), ...others.map((f) => readFileSync(f, 'utf8').replace(/^import.*$/gm, ''))];
const props = new Map(); let total = 0, left = 0; const used = new Set();
for (const s of scripts) {
  let part, name; const sent = [], sys = { beforeEvents: { startup: { subscribe: (f) => f({ blockComponentRegistry: { registerCustomComponent: (n, c) => { name = n; part = c; } } }) } }, sendScriptEvent: (i, m) => sent.push([i, m]) };
  let frontierIn = true; const types = { get: () => frontierIn ? {} : undefined };
  new Function('system', 'BlockTypes', 'smSystem', 'smTypes', s)(sys, types, sys, types);
  const ns = name.split(':')[0], kinds = JSON.parse(s.match(/SITE_KINDS = (.*);/)[1]);
  for (let i = 0; i < kinds.length; i++) {
    const at = { x: total++ * 1000, y: 60, z: 0 }; let type = `${ns}:site_marker`, players = [];
    const block = { get typeId() { return type; }, setType: (t) => { type = t; }, location: at, permutation: { getState: (k) => k === `${ns}:site_a` ? i % 16 : k === `${ns}:site_b` ? i >> 4 : assert.fail(k) }, dimension: { id: 'minecraft:overworld', getPlayers: () => players } };
    const world = { getDynamicProperty: (k) => props.get(k), setDynamicProperty: (k, v) => props.set(k, v), getDimension: () => ({ getBlock: () => block }) };
    const tick = () => { part.onTick({ block }); return sent.splice(0); };
    assert.equal(tick().length, 0); players = [{ location: { x: at.x + 60, y: 60, z: 0 } }]; assert.equal(tick().length, 0); players = [{ location: { x: at.x, y: 120, z: 0 } }]; assert.equal(tick().length, 0);
    players = [{ location: { x: at.x + 30, y: -10, z: 20 } }]; frontierIn = false; assert.equal(tick().length, 0); frontierIn = true;
    const [[id, message]] = tick(); assert.equal(id, 'jagsby_frontier:site'); assert.equal(recordSite(world, message), true, message); assert.equal(type, 'minecraft:air');
    left = readSites(world).length;
  }
  console.log(ns, kinds.length, 'kinds');
}
const rows = atlasMessages(atlasRows({ villages: {} }, [], readSites({ getDynamicProperty: (k) => props.get(k) }))).flatMap((m) => JSON.parse(m).s);
assert.equal(rows.length, total); assert.equal(left, total); for (const r of rows) assert.ok(icons.has(r[0]), r[0]), used.add(r[0]); console.log(total, 'sites reach the atlas with', used.size, 'different icons');
