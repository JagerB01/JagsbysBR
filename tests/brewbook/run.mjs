// Loads BR's whole script against a stand-in for the game and plays a new and an old player.
// node tests/brewbook/run.mjs <path to imports.js>
import assert from "node:assert/strict"; import fs from "node:fs"; import path from "node:path"; import os from "node:os"; import { pathToFileURL } from "node:url";
const src = fs.readFileSync(process.argv[2], "utf8"), dir = fs.mkdtempSync(path.join(os.tmpdir(), "br-"));
const names = {};
for (const m of src.matchAll(/import \{([^}]+)\} from "(@minecraft\/[^"]+)"/g)) for (const n of m[1].split(",")) (names[m[2]] ??= new Set()).add(n.trim().split(" as ")[0].trim());
const G = globalThis.G = { subs: {}, timers: [], props: new Map(), forms: [], sent: [], players: [], tick: 0, time: 6000 };
const any = (name) => new Proxy(function () {}, { get: (_, k) => k === Symbol.toPrimitive ? () => name : k === "prototype" ? {} : k === "then" ? undefined : k === Symbol.iterator ? function* () {} : any(`${name}.${String(k)}`), apply: () => undefined, construct: () => any(name), set: () => true, defineProperty: () => true });
G.any = any;
const events = (when) => new Proxy({}, { get: (_, e) => ({ subscribe: (cb) => { (G.subs[`${when}.${e}`] ??= []).push(cb); return cb; }, unsubscribe() {} }) });
const props = (m) => ({ getDynamicProperty: (k) => m.get(k), setDynamicProperty: (k, v) => { v === undefined ? m.delete(k) : m.set(k, v); }, getDynamicPropertyIds: () => [...m.keys()] });
class Item { constructor(typeId, amount = 1) { Object.assign(this, { typeId: typeId.includes(":") ? typeId : "minecraft:" + typeId, amount, maxAmount: 64 }); } getComponent() {} getLore() { return []; } setLore() {} hasTag() { return false; } getTags() { return []; } getDynamicProperty() {} setDynamicProperty() {} clone() { return this; } }
const dim = { id: "minecraft:overworld", spawnItem: (i) => G.dropped.push(i), getEntities: () => [], getPlayers: () => G.players, runCommand() {}, spawnParticle() {}, playSound() {}, getBlock() {} }; G.dropped = [];
G.world = { ...props(G.props), afterEvents: events("after"), beforeEvents: events("before"), getAllPlayers: () => G.players, getPlayers: () => G.players, getDimension: () => dim, getTimeOfDay: () => G.time, setTimeOfDay() {}, getAbsoluteTime: () => 0, getDay: () => 0, getEntity: () => undefined, scoreboard: { getObjective() {}, addObjective: () => ({ getParticipants: () => [] }) }, tickingAreaManager: any("ta"), gameRules: {}, structureManager: any("sm"), sendMessage() {} };
const later = (cb, t = 1) => (G.timers.push({ cb, at: G.tick + t }), G.timers.length);
G.system = { get currentTick() { return G.tick; }, run: (cb) => later(cb, 1), runTimeout: later, runInterval: () => 0, runJob: () => 0, clearRun() {}, clearJob() {}, waitTicks: (t) => new Promise((r) => later(r, t)), afterEvents: events("after"), beforeEvents: events("before"), sendScriptEvent: (...a) => G.sent.push(a), isEditorWorld: false };
const form = (kind) => class { constructor() { this.kind = kind; this.buttons = []; this.toggles = []; return new Proxy(this, { get: (t, k, p) => k in t ? t[k] : (...a) => { if (k === "button") t.buttons.push(a); else if (k === "title") t.titleText = a[0]; else t.toggles.push([k, ...a]); return p; } }); } show(player) { G.forms.push(this); const s = G.answer?.(this, player); return Promise.resolve(s ?? { canceled: true, cancelationReason: "UserClosed" }); } };
G.special = { world: G.world, system: G.system, ItemStack: Item, ItemLockMode: { inventory: "inventory", none: "none", slot: "slot" }, ActionFormData: form("action"), ModalFormData: form("modal"), MessageFormData: form("message"), Player: class {}, GameMode: { Survival: "Survival", Creative: "Creative", survival: "survival", creative: "creative" }, CommandPermissionLevel: { Any: 0, GameDirectors: 1, Admin: 2 } };
let js = src;
for (const [mod, set] of Object.entries(names)) { const f = mod.replace(/\W/g, "_") + ".mjs"; fs.writeFileSync(path.join(dir, f), `const G=globalThis.G;\n` + [...set].map((n) => `export const ${n}=G.special[${JSON.stringify(n)}]??G.any(${JSON.stringify(n)});`).join("\n")); js = js.replaceAll(`"${mod}"`, `"./${f}"`); }
fs.writeFileSync(path.join(dir, "main.mjs"), js);
const warn = console.warn; console.warn = () => {}; const say = (t) => process.stdout.write(t + "\n");
await import(pathToFileURL(path.join(dir, "main.mjs")));
const errors = [];
const fire = (name, e) => { for (const cb of G.subs[name] ?? []) try { cb(e); } catch (x) { errors.push(`${name}: ${x.message}`); } };
const step = async (n = 80) => { for (let i = 0; i < n; i++) { G.tick++; for (const t of G.timers.filter((t) => t.at <= G.tick)) { G.timers.splice(G.timers.indexOf(t), 1); try { t.cb(); } catch (x) { errors.push(`timer: ${x.message}`); } } await new Promise((r) => setImmediate(r)); } };
function player(id, { op = false, items = [], tags = [], saved = {} } = {}) {
  const m = new Map(Object.entries(saved)), slots = Array(36).fill(undefined), tagset = new Set(tags);
  const p = { id, name: id, typeId: "minecraft:player", isValid: true, isSneaking: false, location: { x: 0, y: 64, z: 0 }, dimension: dim, ...props(m), commandPermissionLevel: op ? 2 : 0, isOp: () => op, hasTag: (t) => tagset.has(t), addTag: (t) => tagset.add(t), removeTag: (t) => tagset.delete(t), getTags: () => [...tagset], getGameMode: () => "Survival", messages: [], sendMessage: (x) => p.messages.push(x), playSound() {}, runCommand() {}, addExperience() {}, addEffect() {}, removeEffect() {}, getEffect() {}, getEffects: () => [], getProperty: () => 0, setProperty() {}, triggerEvent() {}, getViewDirection: () => ({ x: 0, y: 0, z: 1 }), clientSystemInfo: { locale: "en_US" }, onScreenDisplay: any("osd"), setActionBar() {}, inputPermissions: any("ip"), selectedSlotIndex: 0, level: 0,
    getComponent: (n) => /inventory/.test(String(n)) ? { container: box } : undefined, items: () => slots.filter(Boolean).map((i) => i.typeId.replace(/.*:/, "")), slots, saved: m };
  const box = { size: 36, isValid: true, get emptySlotsCount() { return slots.filter((x) => !x).length; }, getItem: (i) => slots[i], setItem: (i, x) => { slots[i] = x; }, addItem: (x) => { const i = slots.findIndex((s) => !s); if (i < 0) return x; slots[i] = x; fire("after.playerInventoryItemChange", { player: p, itemStack: x, slot: i }); } };
  for (const i of items) slots[slots.findIndex((s) => !s)] = new Item(i);
  G.players.push(p); return p;
}
const join = async (p) => { fire("after.playerSpawn", { player: p, initialSpawn: true }); await step(); };
const use = async (p, id = "5fs_br:quest_book", sneak = false) => { G.forms = []; p.isSneaking = sneak; fire("after.itemUse", { source: p, itemStack: new Item(id) }); await step(12); return G.forms; };
const txt = (x) => typeof x === "string" ? x : x?.translate ?? JSON.stringify(x), keys = (f) => f.buttons.map((b) => txt(b[0])), count = (p, i) => p.items().filter((x) => x === i).length;
fire("after.worldLoad", {}); await step(5);

// a new player: only the Brewbook, no starter kit question
const fresh = player("fresh"); G.answer = (f) => f.kind === "modal" ? { formValues: f.toggles.map(() => true) } : { selection: 0 }; G.forms = [];
await join(fresh);
assert.deepEqual(fresh.items(), ["quest_book"]);
assert.ok(G.forms.length > 0, "the welcome setup still shows"); assert.ok(!JSON.stringify(G.forms).includes("starter_kit"));
await join(fresh); assert.deepEqual(fresh.items(), ["quest_book"]);
say("PASS new player starts with the Brewbook only");

// the menu
G.answer = undefined;
let f = await use(fresh); assert.equal(txt(f[0].titleText), "ui.main.title"); assert.deepEqual(keys(f[0]), ["ui.main.btn.quests", "ui.main.btn.guide", "ui.main.btn.how_to_play", "ui.main.btn.settings", "ui.main.btn.about"]);
f = await use(fresh, "5fs_br:quest_book", true); assert.match(txt(f[0].titleText), /^br\.quest:/);
f = await use(fresh, "5fs_br:bedrock_reimagined_book"); assert.equal(txt(f[0].titleText), "ui.main.title");
f = await use(fresh, "minecraft:stick"); assert.equal(f.length, 0);
const walk = async (p, ...picks) => { let i = 0; G.answer = () => i < picks.length ? { selection: picks[i++] } : undefined; const r = await use(p); G.answer = undefined; return r; };
for (const [n, want] of [[0, /^br\.quest:/], [1, /guide\.menu\.title/], [2, /how_to_play/], [3, /ui\.settings\.title/], [4, /ui\.main\.btn\.about/]]) { f = await walk(fresh, n); assert.match(txt(f[1].titleText), want); }
f = await walk(fresh, 4, 0); assert.match(txt(f[2].titleText), /changelog/); f = await walk(fresh, 4, 1); assert.equal(txt(f[2].titleText), "ui.main.title");
fresh.setDynamicProperty("5fs:quests_disabled", true); f = await use(fresh); assert.equal(keys(f[0])[0], "ui.main.btn.guide"); f = await use(fresh, undefined, true); assert.equal(txt(f[0].titleText), "ui.main.title");
f = await walk(fresh, 2); assert.match(txt(f[1].titleText), /ui\.settings\.title/); fresh.setDynamicProperty("5fs:quests_disabled", undefined);
say("PASS one menu, sneaking opens the quests, old book opens the same menu");

// Cauldron's switches: operators only, and only when Cauldron answered
const boss = player("boss", { op: true, tags: ["itemsGiven"], items: ["5fs_br:common_accessory_bag"], saved: { "5fs_br:welcome_seen": true } });
f = await walk(boss, 3); assert.ok(!keys(f[1]).includes("ui.settings.btn.modules"));
fire("after.scriptEventReceive", { id: "jagsby:cauldron_ready", message: "" });
f = await walk(boss, 3); const at = keys(f[1]).indexOf("ui.settings.btn.modules"); assert.ok(at > 0);
G.sent = []; await walk(boss, 3, at); assert.deepEqual(G.sent.filter((x) => x[0].startsWith("jagsby:")), [["jagsby:open_cauldron", "boss"]]);
f = await walk(boss, 3, keys((await walk(boss, 3))[1]).indexOf("ui.settings.btn.back")); assert.equal(txt(f[2].titleText), "ui.main.title");
f = await walk(fresh, 3); assert.ok(!keys(f[1]).includes("ui.settings.btn.modules"));
say("PASS module switches for operators only");

// admin form: the toggles still land on the right settings after one was removed
let values; f = await (async () => { let i = 0; G.answer = (x) => x.kind === "modal" ? { formValues: (values = x.toggles.map(([k, l]) => k === "dropdown" ? 0 : k === "label" || k === "submitButton" ? undefined : /quests_enabled/.test(txt(l)) ? false : true)) } : { selection: [3, 0, 2][i++] ?? 4 }; const r = await use(boss); G.answer = undefined; return r; })();
const admin = f.find((x) => txt(x.titleText) === "ui.admin.settings.title"); assert.ok(admin); assert.ok(!JSON.stringify(admin.toggles).includes("starter_kit"));
assert.equal(G.world.getDynamicProperty("5fs_br:welcome_intro_enabled"), true); assert.equal(G.world.getDynamicProperty("5fs_br:quests_disabled_global"), true); G.world.setDynamicProperty("5fs_br:quests_disabled_global", undefined);
say("PASS admin settings");

// the bag from Find Copper
const claim = async (p) => { let done = false; G.answer = (x) => !done && /^br\.quest:/.test(txt(x.titleText)) ? (done = true, { selection: 12 }) : undefined; p.setDynamicProperty("quest_section", 0); p.setDynamicProperty("quest_index", 3); await use(p, undefined, true); G.answer = undefined; };
fire("after.playerInventoryItemChange", { player: fresh, itemStack: new Item("minecraft:copper_ingot"), slot: 5 }); await step(3);
await claim(fresh); assert.equal(count(fresh, "common_accessory_bag"), 1); assert.equal(count(fresh, "raw_copper"), 1);
const bag = fresh.slots.find((i) => i?.typeId === "5fs_br:common_accessory_bag"); assert.equal(bag.lockMode, "inventory"); assert.equal(bag.keepOnDeath, true);
await claim(fresh); assert.equal(count(fresh, "common_accessory_bag"), 1);
fire("after.playerInventoryItemChange", { player: boss, itemStack: new Item("minecraft:copper_ingot"), slot: 5 }); await step(3); await claim(boss); assert.equal(count(boss, "common_accessory_bag"), 1); assert.equal(count(boss, "raw_copper"), 1);
say("PASS bag comes with the Find Copper reward, never twice");

// safety net
const gives = async (id, p) => { fire("after.playerInventoryItemChange", { player: p, itemStack: new Item(id), slot: 3 }); await step(3); return count(p, "common_accessory_bag"); };
let n = 0; const late = () => player("late" + n++, { tags: ["itemsGiven"], saved: { "jagsby:brewbook_start": true, "5fs_br:welcome_seen": true } });
for (const id of ["cape_of_bee", "talisman_of_healing", "rusted_ring_of_health", "pristine_ring_of_greed"]) { const p = late(); assert.equal(await gives("5fs_br:" + id, p), 1, id); assert.equal(await gives("5fs_br:" + id, p), 1); }
for (const id of ["cape_of_bee_banner", "cape_of_bee_flag", "ring_band", "quest_book"]) assert.equal(await gives("5fs_br:" + id, late()), 0, id);
assert.equal(await gives("5fs_br:cape_of_bee", player("veteran", { tags: ["itemsGiven"] })), 0); // had one before this version
const off = late(); off.setDynamicProperty("5fs_br:accessory_bag_disabled", true); assert.equal(await gives("5fs_br:cape_of_bee", off), 0);
const full = late(); full.slots.fill(new Item("stone")); G.dropped = []; await gives("5fs_br:cape_of_bee", full); assert.equal(G.dropped.length, 1);
say("PASS safety net for rings, capes and talismans");

// meteor showers
if (process.argv[3] === "beaten") {
  await join(player("slayer", { tags: ["itemsGiven"], saved: { "5fs_br:welcome_seen": true, killed: JSON.stringify({ killed: { zombie: 4 } }) } })); assert.equal(G.world.getDynamicProperty("5fs_br:defeated_berserker"), undefined);
  await join(player("captain", { tags: ["itemsGiven"], saved: { "5fs_br:welcome_seen": true, killed: JSON.stringify({ killed: { pirate_captain: 1 } }) } })); assert.equal(G.world.getDynamicProperty("5fs_br:defeated_berserker"), true);
  say("PASS an earlier win counts on joining"); process.exit(0);
}
const key = "5fs_br:defeated_berserker", die = async (t) => { fire("after.entityDie", { deadEntity: { typeId: t, isValid: true, location: dim, dimension: dim, getComponent() {}, hasTag: () => false, getTags: () => [], id: "x", getDynamicProperty() {} }, damageSource: {} }); await step(3); };
await die("minecraft:zombie"); await die("5fs_br:ombari"); assert.equal(G.world.getDynamicProperty(key), undefined);
const told = () => fresh.messages.filter((x) => JSON.stringify(x).includes("meteor_unlocked")).length;
await die("5fs_br:pirate_captain"); assert.equal(G.world.getDynamicProperty(key), true); assert.equal(told(), 1);
await die("5fs_br:redwood_sentinel"); await die("5fs_br:crystalline_berserker"); assert.equal(told(), 1);
say("PASS meteor showers start with the first of the three bosses");
console.warn = warn; say(`other handler errors in the stand-in: ${new Set(errors).size}`); if (process.env.SHOW) say([...new Set(errors)].join("\n"));
process.exit(0);
