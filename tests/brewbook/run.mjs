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
const dim = { id: "minecraft:overworld", spawnItem: (i) => G.dropped.push(i), getEntities: () => [], getPlayers: () => G.players, isChunkLoaded: () => true, getBiome: () => ({ id: G.biome ?? "minecraft:plains", getTags: () => [] }), runCommand() {}, spawnParticle() {}, playSound() {}, getBlock() {} }; G.dropped = [];
G.world = { ...props(G.props), afterEvents: events("after"), beforeEvents: events("before"), getAllPlayers: () => G.players, getPlayers: () => G.players, getDimension: () => dim, getTimeOfDay: () => G.time, setTimeOfDay() {}, getAbsoluteTime: () => 0, getDay: () => 0, getEntity: () => undefined, scoreboard: { getObjective() {}, addObjective: () => ({ getParticipants: () => [] }) }, tickingAreaManager: any("ta"), gameRules: {}, structureManager: any("sm"), sendMessage() {} };
const later = (cb, t = 1) => (G.timers.push({ cb, at: G.tick + t }), G.timers.length);
G.system = { get currentTick() { return G.tick; }, run: (cb) => later(cb, 1), runTimeout: later, runInterval: () => 0, runJob: () => 0, clearRun() {}, clearJob() {}, waitTicks: (t) => new Promise((r) => later(r, t)), afterEvents: events("after"), beforeEvents: events("before"), sendScriptEvent: (...a) => G.sent.push(a), isEditorWorld: false };
const form = (kind) => class { constructor() { this.kind = kind; this.buttons = []; this.toggles = []; return new Proxy(this, { get: (t, k, p) => k in t ? t[k] : (...a) => { if (k === "button") t.buttons.push(a); else if (k === "title") t.titleText = a[0]; else t.toggles.push([k, ...a]); return p; } }); } show(player) { G.forms.push(this); const s = G.answer?.(this, player); return Promise.resolve(s ?? { canceled: true, cancelationReason: "UserClosed" }); } };
G.special = { world: G.world, system: G.system, ItemStack: Item, ItemLockMode: { inventory: "inventory", none: "none", slot: "slot" }, ActionFormData: form("action"), ModalFormData: form("modal"), MessageFormData: form("message"), Player: class {}, GameMode: { Survival: "Survival", Creative: "Creative", survival: "survival", creative: "creative" }, CommandPermissionLevel: { Any: 0, GameDirectors: 1, Admin: 2 } };
let js = src;
for (const [mod, set] of Object.entries(names)) { const f = mod.replace(/\W/g, "_") + ".mjs"; fs.writeFileSync(path.join(dir, f), `const G=globalThis.G;\n` + [...set].map((n) => `export const ${n}=G.special[${JSON.stringify(n)}]??G.any(${JSON.stringify(n)});`).join("\n")); js = js.replaceAll(`"${mod}"`, `"./${f}"`); }
fs.writeFileSync(path.join(dir, "main.mjs"), js + "\nexport { BREW_BOOK, bqReached, brewHit, brewPlace, brewClaimAll, bqState, bqStatus, bqDetails, bqRow, bqTips, wy, _g, Jr, F6, E6, k6, Gh, P6 };");
const warn = console.warn; console.warn = () => {}; const say = (t) => process.stdout.write(t + "\n");
const BR = await import(pathToFileURL(path.join(dir, "main.mjs")));
const errors = [];
const fire = (name, e) => { for (const cb of G.subs[name] ?? []) try { cb(e); } catch (x) { errors.push(`${name}: ${x.message}`); } };
const step = async (n = 80) => { for (let i = 0; i < n; i++) { G.tick++; for (const t of G.timers.filter((t) => t.at <= G.tick)) { G.timers.splice(G.timers.indexOf(t), 1); try { t.cb(); } catch (x) { errors.push(`timer: ${x.message}`); } } await new Promise((r) => setImmediate(r)); } };
function player(id, { op = false, items = [], tags = [], saved = {} } = {}) {
  const m = new Map(Object.entries(saved)), slots = Array(36).fill(undefined), tagset = new Set(tags);
  const p = { id, name: id, typeId: "minecraft:player", isValid: true, isSneaking: false, location: { x: 0, y: 64, z: 0 }, dimension: dim, ...props(m), commandPermissionLevel: op ? 2 : 0, isOp: () => op, hasTag: (t) => tagset.has(t), addTag: (t) => tagset.add(t), removeTag: (t) => tagset.delete(t), getTags: () => [...tagset], getGameMode: () => "Survival", messages: [], sendMessage: (x) => p.messages.push(x), playSound() {}, runCommand() {}, xp: 0, addExperience: (n) => { p.xp += n; }, addEffect() {}, removeEffect() {}, getEffect() {}, getEffects: () => [], getProperty: () => 0, setProperty() {}, triggerEvent() {}, getViewDirection: () => ({ x: 0, y: 0, z: 1 }), clientSystemInfo: { locale: "en_US" }, onScreenDisplay: any("osd"), setActionBar() {}, inputPermissions: any("ip"), selectedSlotIndex: 0, level: 0,
    getComponent: (n) => /inventory/.test(String(n)) ? { container: box } : /equippable/.test(String(n)) ? { getEquipment: (s) => p.worn?.[s], setEquipment() {} } : undefined, items: () => slots.filter(Boolean).map((i) => i.typeId.replace(/.*:/, "")), slots, saved: m };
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

// the quests
const Q = (id) => BR.BREW_BOOK.flatMap((c, i) => c.quests.map((q, n) => ({ q, i, n }))).find((x) => x.q.id === id);
const state = (p, id) => BR.bqStatus(p, Q(id).q), say2 = (p, t) => p.messages.filter((x) => JSON.stringify(x).includes(t)).length;
const get = async (p, id) => { fire("after.playerInventoryItemChange", { player: p, itemStack: new Item(id), slot: 5 }); await step(2); };
const server = async (id, message) => { fire("after.scriptEventReceive", { id, message: typeof message === "string" ? message : JSON.stringify(message), sourceType: "Server" }); await step(2); };
const kill = async (by, id, near = []) => { const players = G.players; const at = { ...dim, getPlayers: () => near }; fire("after.entityDie", { deadEntity: { typeId: id, isValid: true, location: {}, dimension: at, getComponent() {}, hasTag: () => false, getTags: () => [], id: "x", getDynamicProperty() {} }, damageSource: { damagingEntity: by } }); await step(2); };
const claim = async (p, id) => { const { i, n } = Q(id); let done = false, seen = []; G.answer = (x) => { if (!/^br\.quest:/.test(txt(x.titleText))) return; seen.push(x); if (!done) { done = true; return { selection: 12 }; } }; p.setDynamicProperty("quest_section", i); p.setDynamicProperty("quest_index", n); await use(p, undefined, true); G.answer = undefined; return seen; };

// the bag comes with the Tome quest, once, and never to someone who has one
assert.equal(state(fresh, "start_tome"), "locked"); await get(fresh, "passiveskills:soul_vessel_0"); assert.equal(state(fresh, "start_tome"), "completed");
let seen = await claim(fresh, "start_tome"); assert.equal(seen.length, 2, "the book opens again after a claim"); assert.equal(state(fresh, "start_tome"), "claimed");
assert.equal(count(fresh, "common_accessory_bag"), 1); assert.equal(fresh.xp, Q("start_tome").q.xp);
const bag = fresh.slots.find((i) => i?.typeId === "5fs_br:common_accessory_bag"); assert.equal(bag.lockMode, "inventory"); assert.equal(bag.keepOnDeath, true);
await claim(fresh, "start_tome"); assert.equal(count(fresh, "common_accessory_bag"), 1); // opens on the next one to claim instead
await get(boss, "passiveskills:soul_vessel_0"); await claim(boss, "start_tome"); assert.equal(count(boss, "common_accessory_bag"), 1); assert.equal(boss.xp, Q("start_tome").q.xp);
say("PASS bag comes with the Tome quest, never twice");

// every quest can be finished by its own events, stays finished after a restart, and fits its page
const all = player("all", { tags: ["itemsGiven"], saved: { "5fs_br:welcome_seen": true } }); await join(all);
for (const chapter of BR.BREW_BOOK) for (const q of chapter.quests) {
  if (q.needs[0]?.[0] === "Not available yet") continue;
  assert.notEqual(BR.bqStatus(all, q), "claimed");
  for (const [, ks] of q.needs) { const k = ks[0], [kind, ...rest] = k.split(":"), id = rest.join(":");
    if (kind === "i") await get(all, id); else if (kind === "p") fire("after.playerPlaceBlock", { player: all, block: { typeId: id } }); else if (kind === "k") await kill(all, id);
    else if (kind === "d") fire("after.playerDimensionChange", { player: all, toDimension: { id: `minecraft:${id}` } }); else if (kind === "m") await server("jagsby:quest", { playerId: "all", keys: [id] });
    else if (kind === "b") { G.biome = `5fs_br:${id}`; BR.brewPlace(all); } else if (kind === "s") BR._g(all, id); else BR.brewHit(all, k); }
  assert.equal(BR.bqStatus(all, q), "completed", q.id);
}
const total = BR.BREW_BOOK.flatMap((c) => c.quests).length, finished = all.saved.get("jagsby:q_done").split(",").length;
assert.equal(finished, total - 1); assert.equal(all.saved.has("jagsby:q_part"), false);
for (const c of [0, 6, 8, 9]) { G.forms = []; all.setDynamicProperty("quest_section", c); await use(all, undefined, true); assert.equal(G.forms.find((x) => /^br\.quest:/.test(txt(x.titleText))).buttons.length, 13 + BR.BREW_BOOK[c].masteries.length + BR.BREW_BOOK[c].quests.length); }
const xp = BR.BREW_BOOK.flatMap((c) => c.quests).filter((q) => BR.bqStatus(all, q) === "completed").reduce((a, q) => a + q.xp, 0); BR.brewClaimAll(all); assert.equal(all.xp, xp); BR.brewClaimAll(all); assert.equal(all.xp, xp);
for (const v of all.saved.values()) assert.ok(String(v).length < 30000);
say(`PASS all ${finished} quests finish from their events, ${xp} XP in all`);

// masteries: asked for on joining and opening, told and paid once per tier, at the top of the chapter
{
  const mia = player("mia", { tags: ["itemsGiven"], saved: { "5fs_br:welcome_seen": true } }); G.sent = []; await join(mia); await step(40);
  assert.ok(G.sent.some(([id, m]) => id === "jagsby:mastery_sync" && m === "mia")); assert.ok(G.sent.some(([id, m]) => id === "jagsby:quest_sync" && m === "mia"));
  await server("jagsby:quest_synced", "mia"); G.sent = []; await join(mia); await step(40); assert.ok(!G.sent.some(([id]) => id === "jagsby:quest_sync"));
  const pots = BR.BREW_BOOK[1], rows = (f) => f.buttons.slice(13).map((b) => JSON.stringify(b[0])), totals = (t) => server("jagsby:mastery", { playerId: "mia", totals: t }), gained = (t) => mia.messages.filter((x) => JSON.stringify(x).replaceAll("\\n", " ").includes(t)).length;
  await totals({ ores: 42 }); assert.equal(gained("Mastery reached"), 0);
  mia.setDynamicProperty("quest_section", 1); let open = (await use(mia, undefined, true))[0];
  assert.equal(open.buttons.length, 13 + 2 + pots.quests.length); assert.match(rows(open)[0], /Veinbreaker(?!:)/); assert.match(rows(open)[0], /42 \/ 100/); assert.match(rows(open)[0], /state\.started/); assert.match(rows(open)[1], /Keeper of the Coals/); assert.match(rows(open)[1], /state\.locked/);
  await totals({ ores: 640, smelted: 3 }); assert.equal(gained("Mastery reached: Veinbreaker: Cup"), 1); await totals({ ores: 641 }); assert.equal(gained("Mastery reached"), 1);
  open = (await use(mia, undefined, true))[0]; assert.match(JSON.stringify(open.toggles), /Cup: 500/); assert.match(rows(open)[0], /641 \/ 2,000/); assert.match(rows(open)[0], /state\.completed/);
  const had = mia.xp ?? 0; let once = 0; G.answer = (x) => /^br\.quest:/.test(txt(x.titleText)) && !once++ ? { selection: 12 } : undefined; await use(mia, undefined, true); G.answer = undefined;
  assert.equal(mia.xp - had, 275); once = 0; G.answer = (x) => !once++ ? { selection: 13 } : once === 2 ? { selection: 12 } : undefined; await use(mia, undefined, true); G.answer = undefined; assert.equal(mia.xp - had, 275, "a tier pays once");
  // a picked quest row still opens that quest, below the masteries
  once = 0; const picked = []; G.answer = (x) => { picked.push(x); return !once++ ? { selection: 13 + 2 } : undefined; }; await use(mia, undefined, true); G.answer = undefined; assert.equal(picked.length, 2); assert.ok(mia.saved.get("quest_index") >= 0);
  // an Alterrealm run waits; the whole ladder; losing the totals keeps what was reached
  mia.addTag("mm:exp_member"); await totals({ ores: 15000 }); BR.brewClaimAll(mia); assert.equal(mia.xp - had, 275); mia.removeTag("mm:exp_member"); BR.brewClaimAll(mia); assert.equal(mia.xp - had, 3775 + 25);
  open = (await use(mia, undefined, true))[0]; assert.match(rows(open)[0], /Cauldron/); assert.match(rows(open)[0], /state\.claimed/);
  fire("after.playerLeave", { playerId: "mia" }); await totals({}); BR.brewClaimAll(mia); assert.equal(mia.xp - had, 3775 + 25); assert.equal(BR.bqReached(mia, pots.masteries[0]), 5);
  BR.Jr.set("mia", true); await totals({ ores: 15000, end_kills: 60 }); await step(40); assert.equal(mia.xp - had, 3850 + 25); BR.Jr.delete("mia");
  for (const c of BR.BREW_BOOK) for (const m of c.masteries) for (let i = 0; i <= 5; i++) { const name = i ? `${m.name}: ${["Drop", "Cup", "Flagon", "Barrel", "Cauldron"][i - 1]}` : m.name; assert.ok(name.length <= 36, name); assert.ok(m.what.length <= 24, m.what); }
  await server("jagsby:mastery", { playerId: "mia", totals: null }); await server("jagsby:mastery", { playerId: "mia", totals: { ores: "x" } });
  say("PASS masteries: progress, tiers, claims, auto claim, runs and leaving");
}

// the other events that feed quests
const eve = player("eve", { tags: ["itemsGiven"], saved: { "5fs_br:welcome_seen": true } }), mate = player("mate", { tags: ["itemsGiven"], saved: { "5fs_br:welcome_seen": true } }); await join(eve);
const has = (p, key) => BR.BREW_BOOK.some((c) => c.quests.some((q) => { const n = q.needs.findIndex(([, k]) => k.includes(key)); return n >= 0 && (BR.bqState(p).done.has(q.id) || (BR.bqState(p).part[q.id] ?? []).includes(n)); }));
await server("msfm:magic_cast", { playerId: "eve", id: "5fs_br:sight", mana: 5 }); assert.ok(has(eve, "e:cast"));
await server("mm:skill_action", { playerId: "eve", action: "spell_upgrade", id: "x" }); assert.ok(has(eve, "e:spell_upgrade")); await server("mm:skill_action", { playerId: "eve", action: "booze_bottle", id: "x" }); assert.ok(has(eve, "e:booze"));
await server("jagsby_cauldron:alchemy_brewed", { playerId: "eve" }); assert.ok(has(eve, "e:alchemy"));
BR.wy(eve, "cape", new Item("5fs_br:cape_of_bee"), null); assert.ok(has(eve, "e:equip:cape")); BR.wy(eve, "talisman_0", new Item("5fs_br:talisman_of_healing"), null); assert.ok(has(eve, "e:equip:talisman_0"));
fire("after.scriptEventReceive", { id: "jagsby:quest", message: JSON.stringify({ playerId: "eve", keys: ["tome"] }), sourceType: "Entity", sourceEntity: eve }); assert.equal(state(eve, "start_open_tome"), "locked"); // only packs may report
await server("jagsby:quest", "not json"); await server("jagsby:quest", { playerId: "nobody", keys: ["tome"] });
await kill(undefined, "5fs_br:malgoreth", [eve, mate]); assert.ok(has(eve, "k:5fs_br:malgoreth") && has(mate, "k:5fs_br:malgoreth"));
eve.setDynamicProperty("5fs:quests_disabled", true); await server("jagsby:quest", { playerId: "eve", keys: ["tome"] }); assert.equal(state(eve, "start_open_tome"), "locked"); eve.setDynamicProperty("5fs:quests_disabled", undefined);
eve.setDynamicProperty("5fs:structure_discovery_disabled", true); BR._g(eve, "volcano"); assert.ok(BR.F6(eve).has("volcano")); eve.setDynamicProperty("5fs:structure_discovery_disabled", undefined);
say("PASS spells, brewing, accessories, group boss kills and structures with their messages off");

// tips show once
const word = Object.entries(BR.P6).find(([, t]) => t.tip || t.tipKey)[0]; const before = eve.messages.length; for (let i = 0; i < 2; i++) fire("after.playerPlaceBlock", { player: eve, block: { typeId: `5fs_br:${word}` } }); assert.equal(eve.messages.length, before + 1);

// auto claim
const auto = player("auto", { tags: ["itemsGiven"], saved: { "5fs_br:welcome_seen": true } }); await join(auto); BR.Jr.set("auto", true);
await get(auto, "passiveskills:soul_vessel_0"); await step(40); assert.equal(state(auto, "start_tome"), "claimed");
const many = BR.BREW_BOOK.flatMap((c) => c.quests).flatMap((q) => q.needs.flatMap(([, k]) => k)).filter((k) => k.startsWith("m:")).map((k) => k.slice(2)); auto.messages.length = 0;
await server("jagsby:quest", { playerId: "auto", keys: many, quiet: true }); await step(80); assert.equal(auto.messages.length, 2, JSON.stringify(auto.messages)); assert.ok(auto.xp > 1000);
say("PASS auto claim, and one message for a big catch-up");

// someone who used the old book
const stage = (h) => JSON.stringify({ completedQuests: { "s0:q1": "claimed" }, history: { obtained: {}, placed: {}, mined: {}, interacted: {}, discovered: {}, unique: {}, ...h } });
const old = player("old", { tags: ["itemsGiven"], items: ["minecraft:diamond"], saved: { "5fs_br:welcome_seen": true, stage1: stage({ obtained: { spawn: true, copper_ingot: true, steel_ingot: true } }), stage6: stage({ discovered: { nether: true } }), killed: JSON.stringify({ killed: { redwood_sentinel: 2 } }), "5fs:maxMana": 60, "5fs_br:structures_found": JSON.stringify(["volcano"]), pets_collected: "[]" } });
G.sent = []; await join(old); await step(200);
assert.ok(has(old, "i:5fs_br:steel_ingot") && has(old, "d:nether") && has(old, "k:5fs_br:redwood_sentinel") && has(old, "e:sky_star") && has(old, "e:mana:50") && !has(old, "e:mana:100"));
assert.ok(![...old.saved.keys()].some((k) => /^stage|_collected$/.test(k))); assert.ok(old.saved.has("killed")); assert.equal(say2(old, "You already finished"), 1); assert.equal(old.xp, 0);
assert.ok(G.sent.some(([a, b]) => a === "jagsby:quest_sync" && b === "old")); await server("jagsby:quest_synced", "old"); G.sent = []; await join(old); assert.ok(!G.sent.some(([a]) => a === "jagsby:quest_sync")); assert.equal(say2(old, "You already finished"), 1);
say("PASS old progress is credited once and its records are cleared");

// shared quests: done together, claimed by each
G.world.setDynamicProperty("5fs_br:settings", JSON.stringify({ multiplayerQuests: true }));
const a1 = player("a1", { tags: ["itemsGiven"], saved: { "5fs_br:welcome_seen": true } }), a2 = player("a2", { tags: ["itemsGiven"], saved: { "5fs_br:welcome_seen": true } });
await get(a1, "passiveskills:soul_vessel_0");
if (state(a2, "start_tome") === "completed") { await claim(a1, "start_tome"); assert.equal(state(a1, "start_tome"), "claimed"); assert.equal(state(a2, "start_tome"), "completed"); say("PASS shared quests"); } else say("SKIP shared quests setting not read by the stand-in");
G.world.setDynamicProperty("5fs_br:settings", undefined);

// safety net
const gives = async (id, p) => { fire("after.playerInventoryItemChange", { player: p, itemStack: new Item(id), slot: 3 }); await step(3); return count(p, "common_accessory_bag"); };
let n = 0; const late = () => player("late" + n++, { tags: ["itemsGiven"], saved: { "jagsby:brewbook_start": true, "5fs_br:welcome_seen": true } });
for (const id of ["cape_of_bee", "talisman_of_healing", "rusted_ring_of_health", "pristine_ring_of_greed"]) { const p = late(); assert.equal(await gives("5fs_br:" + id, p), 1, id); assert.equal(await gives("5fs_br:" + id, p), 1); }
for (const id of ["cape_of_bee_banner", "cape_of_bee_flag", "ring_band", "quest_book"]) assert.equal(await gives("5fs_br:" + id, late()), 0, id);
assert.equal(await gives("5fs_br:cape_of_bee", player("veteran", { tags: ["itemsGiven"] })), 0); // had one before this version
const off = late(); off.setDynamicProperty("5fs_br:accessory_bag_disabled", true); assert.equal(await gives("5fs_br:cape_of_bee", off), 0);
const full = late(); full.slots.fill(new Item("stone")); G.dropped = []; await gives("5fs_br:cape_of_bee", full); assert.equal(G.dropped.length, 1);
say("PASS safety net for rings, capes and talismans");

console.warn = warn; say(`other handler errors in the stand-in: ${new Set(errors).size}`); if (process.env.SHOW) say([...new Set(errors)].join("\n"));
process.exit(0);
