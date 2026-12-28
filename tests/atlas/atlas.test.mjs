// Runs the shipped atlas code (cut out of BR_BP/scripts/imports.js) in a small stand-in world.
// node --test tests/atlas/atlas.test.mjs   with ATLAS_JS=path to imports.js; ATLAS_DUMP=file writes what the screen would show.
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, writeFileSync } from 'node:fs';

const js = readFileSync(process.env.ATLAS_JS, 'utf8');
const between = (a, b) => { const i = js.indexOf(a), j = js.indexOf(b, i); assert.ok(i >= 0 && j > i, a); return js.slice(i, j); };
const parts = [
  between('function pa(e12, t, a)', 'var Zk = A(() => {'),
  between('var L2 = 4;', 'var Kc = '),
  between('/* Jagsby\'s realm atlas: site icons', 'Me("atlas:portableTick"'),
].join('\n');
const icons = JSON.parse(js.match(/var AP_FIRST.*new Set\((\[.*?\])\)/)[1]);

function game({ props = new Map(), biome = () => 'minecraft:plains', loaded = () => true, land = () => true } = {}) {
  const on = {}, intervals = [], jobs = [], events = []; let tick = 0; const counts = { biome: 0, set: 0 };
  const signal = (n) => ({ subscribe: (f) => { (on[n] ??= []).push(f); } });
  const system = { get currentTick() { return tick; }, runInterval: (f, n) => intervals.push({ f, n, id: intervals.length + 1 }) , clearRun: (id) => { intervals[id - 1] = undefined; }, runTimeout: (f) => f(),
    runJob: (g) => jobs.push(g), sendScriptEvent: (id, m) => events.push([id, m]), beforeEvents: { shutdown: signal('shutdown') }, afterEvents: { scriptEventReceive: signal('event') } };
  const world = { getDynamicProperty: (k) => props.get(k), setDynamicProperty: (k, v) => { counts.set++; v === undefined ? props.delete(k) : (assert.ok(v.length <= 32767), props.set(k, v)); },
    getDynamicPropertyIds: () => [...props.keys()], getDynamicPropertyTotalByteCount: () => [...props].reduce((n, [k, v]) => n + k.length + Buffer.byteLength(v), 0),
    afterEvents: { worldLoad: signal('load'), playerLeave: signal('leave'), entityDie: signal('die') }, beforeEvents: { playerInteractWithEntity: signal('interact') }, getEntity() {} };
  class ItemStack { constructor(t) { this.typeId = t; } setLore(l) { this.lore = l; } }
  const src = `${parts}\nreturn {amRecord, amSave, amEncode, amDecode, amRegions, nU, Xke, apRead, apSites: () => apSites, AP_FIRST, AP_COUNT, amGlyph};`;
  const api = new Function('Sn', 'fa', 'gd', 'pd', 'UG', 'Me', 'lt', 'console', src)(system, world, system, world, ItemStack, () => {}, () => [], console);
  const dim = (id) => ({ id, heightRange: { min: -64, max: 320 }, isChunkLoaded: ({ x, z }) => loaded(x, z), getBiome: ({ x, y, z }) => { counts.biome++; return { id: biome(x, z, id, y) }; }, getTopmostBlock: ({ x, z }) => land(x, z) ? {} : undefined });
  const run = (n) => { for (let i = 0; i < n; i++) { tick++; for (const g of jobs) g.next(); for (const t of [...intervals]) t && tick % (t.n ?? 1) === 0 && t.f(); } };
  for (const f of on.load ?? []) f();
  return { api, props, counts, dim, run, events, fire: (n, e) => on[n].forEach((f) => f(e)) };
}
const walk = (g, d, x0, z0, x1, z1) => { for (let z = z0; z <= z1; z += 48) for (let x = x0; x <= x1; x += 48) g.api.amRecord({ id: 'p', dimension: d, location: { x, y: 70, z } }); };
function open(g, size, zoom, at, d = g.dim('minecraft:overworld')) {
  const slots = Array(211), config = g.api.Xke[size];
  g.api.nU({ setItem: (i, v) => { slots[i] = v; } }, { dimension: d, location: at }, config, { zoom, renderSpeed: 1 }, () => true, 'p'); g.run(400);
  return { slots, config, rows: Array.from({ length: config.lines * 16 }, (_, y) => { let s = ''; for (let c = 0; c < config.columns; c++) s += slots[c].lore[y >> 4].split('\n')[y & 15].replace('§r', ''); return s; }) };
}

test('a walked area is saved small and read back the same', () => {
  const biome = (x, z) => x < 0 ? 'minecraft:ocean' : z < 0 ? 'minecraft:desert' : '5fs_br:maple_forest';
  const g = game({ biome }), d = g.dim('minecraft:overworld'); walk(g, d, -400, -400, 400, 400); g.run(200);
  const a = open(g, 'normal', 0, { x: 0, y: 70, z: 0 }), bytes = [...g.props].filter(([k]) => k.startsWith('jagsby:map1:')).reduce((n, [k, v]) => n + k.length + v.length, 0);
  assert.ok(bytes < 2600, `${bytes} bytes for about 3,000 chunks`);
  const again = game({ props: g.props, biome: () => assert.fail('already known') });
  walk(again, again.dim('minecraft:overworld'), -300, -300, 300, 300);
  assert.deepEqual(open(again, 'normal', 0, { x: 0, y: 70, z: 0 }).rows, a.rows);
  const [cx, cy] = [208, 176]; assert.equal(a.rows[cy - 5][cx - 5], g.api.amGlyph('minecraft:ocean')); assert.equal(a.rows[cy - 5][cx + 5], g.api.amGlyph('minecraft:desert')); assert.equal(a.rows[cy + 5][cx + 5], g.api.amGlyph('5fs_br:maple_forest'));
});
test('standing still or walking known land asks the world nothing', () => {
  const g = game(), d = g.dim('minecraft:overworld'), p = { id: 'p', dimension: d, location: { x: 8, y: 70, z: 8 } };
  g.api.amRecord(p); assert.equal(g.counts.biome, 100); for (let i = 0; i < 50; i++) g.api.amRecord(p);
  p.location.x = 24; g.api.amRecord(p); assert.equal(g.counts.biome, 120, 'only the new row of chunks');
  g.run(100); const n = g.counts.set; g.run(1000); assert.equal(g.counts.set, n, 'nothing rewritten');
});
test('unloaded chunks are tried again later', () => {
  let ok = false; const g = game({ loaded: (x) => ok || x < 16 }), p = { id: 'p', dimension: g.dim('minecraft:overworld'), location: { x: 8, y: 70, z: 8 } };
  g.api.amRecord(p); const n = g.counts.biome; ok = true; g.api.amRecord(p); assert.ok(g.counts.biome > n);
});
test('the old map is deleted, other data is kept', () => {
  const props = new Map([['5fs:achievements', '{}'], ...Array.from({ length: 900 }, (_, i) => [`br:basic_minimap_v3:basic:ow:${i}:0`, 'x'.repeat(16)])]);
  const g = game({ props }); g.run(100); assert.deepEqual([...props.keys()], ['5fs:achievements']);
});
test('many biomes, random cells and damaged data survive the encoder', () => {
  const g = game(); for (const n of [2, 79, 80, 400]) { const c = Uint16Array.from({ length: 4096 }, () => Math.random() * n | 0), t = g.api.amEncode(c); assert.ok(t.length <= 8192); assert.deepEqual(g.api.amDecode(t), c); }
  assert.equal(g.api.amDecode('garbage'), undefined);
});
test('the End tells land from void, and unknown dimensions stay apart', () => {
  const g = game({ biome: () => 'minecraft:the_end', land: (x) => x < 0 }), e = g.dim('minecraft:the_end'); walk(g, e, -200, -200, 200, 200);
  const r = open(g, 'small', 0, { x: 0, y: 70, z: 0 }, e).rows[88]; assert.equal(r[90], g.api.amGlyph('minecraft:the_end')); assert.equal(r[118], g.api.amGlyph('jagsby:void'));
  walk(g, g.dim('mm:alterrealm'), 0, 0, 100, 100); assert.ok(open(g, 'small', 0, { x: 0, y: 70, z: 0 }).rows.every((s) => /^\uF21F+$/.test(s)));
});
const feed = (g, rows, h = 'a') => { const n = Math.ceil(rows.length / 30) || 1; for (let i = 0; i < n; i++) g.fire('event', { id: 'jagsby:atlas_sites', message: JSON.stringify({ h, i, n, s: rows.slice(i * 30, i * 30 + 30) }) }); };
test('icons: asked for on opening, drawn when the list arrives, only for this dimension and view', () => {
  const g = game(); walk(g, g.dim('minecraft:overworld'), -100, -100, 100, 100); const v = open(g, 'normal', 0, { x: 0, y: 70, z: 0 });
  assert.deepEqual(g.events, [['jagsby_frontier:atlas_request', '']]); assert.equal(v.slots[100], undefined);
  feed(g, [['volcano', 100, -200, 0, 'Volcano'], ['village', 40, 40, 0, 'Oakford', 'Settlement of Jags'], ['soul_warship', 0, 0, 1, 'Soul Warship'], ['volcano', 9000, 0, 0, 'Far'], ['nonsense', 0, 0, 0, 'x']]);
  const pins = v.slots.slice(100, 200).filter(Boolean); assert.equal(pins.length, 2); assert.match(pins[0].nameTag, /§r§fOakford$/); assert.equal(pins[0].typeId, '5fs_br:poi_village'); assert.match(pins[1].lore[0], /224 blocks north-east/);
  open(g, 'normal', 0, { x: 0, y: 70, z: 0 }); assert.deepEqual(g.events[1], ['jagsby_frontier:atlas_request', 'a']);
});
test('crowded icons fold into the nearest one, never more than 100', () => {
  const g = game(); feed(g, Array.from({ length: 1500 }, (_, i) => ['waypoint', (i % 50) * 30 - 750, Math.floor(i / 50) * 45 - 675, 0, `W${i}`]));
  const v = open(g, 'big', 0, { x: 0, y: 70, z: 0 }); assert.ok(v.slots.slice(100, 200).filter(Boolean).length <= 100); assert.ok(v.slots.slice(51, 100).every((s) => !s) && !v.slots[208]);
  assert.match(v.slots[100].lore.at(-1), /Also here|X /);
});
if (process.env.ATLAS_DUMP) test('dump', () => {
  const world = JSON.parse(readFileSync(process.env.ATLAS_WORLD)), H = world.length, W = world[0].length;
  const g = game({ biome: (x, z) => world[Math.min(H - 1, Math.max(0, (z >> 2) + (H >> 1)))][Math.min(W - 1, Math.max(0, (x >> 2) + (W >> 1)))] });
  walk(g, g.dim('minecraft:overworld'), -760, -600, 760, 600); feed(g, JSON.parse(readFileSync(process.env.ATLAS_SITES)));
  const out = {}; for (const [s, z] of [['small', 0], ['normal', 0], ['big', 1]]) { const v = open(g, s, z, { x: 0, y: 70, z: 0 }); out[s] = { rows: v.rows, columns: v.config.columns, pins: v.slots.slice(100, 200).filter(Boolean) }; }
  writeFileSync(process.env.ATLAS_DUMP, JSON.stringify(out));
});
