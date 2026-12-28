// Jagsby's Brewbook: the quests. The table comes from tools/quests/data.py.
// Everything here runs when something happens; the only timer is the biome check, which stops for a player who found them all.
import { world as bqWorld, system as bqSystem } from "@minecraft/server";
import { ActionFormData as BqForm } from "@minecraft/server-ui";
var BREW_BOOK = __QUESTS__;
var BQ_DONE = "jagsby:q_done", BQ_PART = "jagsby:q_part", BQ_CLAIMED = "jagsby:q_claimed", BQ_TIPS = "jagsby:q_tips", BQ_SYNC = "jagsby:q_synced", BQ_SYNC_NOW = 2, BQ_MOVED = "jagsby:q_moved";
var BQ_ICON = "textures/items/misc/quest_book", BQ_BOSS_RANGE = 150;
var bqQuests = new Map(), bqKeys = new Map(), bqStates = new Map(), bqBosses = new Set(), bqBiomes = [], bqItemTips = new Map(), bqQuiet = new Map(), bqTipWord = { o: "obtained", p: "placed", m: "mined", i: "interacted", d: "discovered" };
for (let [s, chapter] of BREW_BOOK.entries()) for (let [n, quest] of chapter.quests.entries()) {
  quest.s = s, quest.n = n, bqQuests.set(quest.id, quest);
  for (let [i, [, keys]] of quest.needs.entries()) for (let key of keys) {
    bqKeys.has(key) || bqKeys.set(key, []), bqKeys.get(key).push([quest, i]);
    if (quest.id.startsWith("boss_") && key.startsWith("k:")) bqBosses.add(key.slice(2));
    if (key.startsWith("b:")) bqBiomes.push(key);
  }
}
for (let id of ["5fs_br:iris_of_the_end", "minecraft:ender_dragon", "panascais_end:void_dragon", "mm:revoid"]) bqBosses.add(id);

function bqRead(holder, key) {
  let raw = holder.getDynamicProperty(key);
  return new Set(typeof raw === "string" && raw ? raw.split(",") : []);
}
function bqWrite(holder, key, set) {
  holder.setDynamicProperty(key, set.size ? [...set].join(",") : void 0);
}
// With shared quests on, the world holds what is done and each player still claims alone.
function bqState(player) {
  let holder = zn() ? bqWorld : player, id = zn() ? "world" : player.id, state = bqStates.get(id);
  if (!state) {
    let part = {};
    try { part = JSON.parse(holder.getDynamicProperty(BQ_PART) ?? "{}"); } catch {}
    state = { holder, done: bqRead(holder, BQ_DONE), part }, bqStates.set(id, state);
    for (let q of bqQuests.values()) q.needs.length || state.done.add(q.id);
  }
  return state;
}
function bqClaimed(player) {
  let id = `claimed ${player.id}`, set = bqStates.get(id);
  return set || (set = bqRead(player, BQ_CLAIMED), bqStates.set(id, set)), set;
}
function bqStatus(player, quest) {
  if (bqClaimed(player).has(quest.id)) return "claimed";
  let state = bqState(player);
  return state.done.has(quest.id) ? "completed" : state.part[quest.id]?.length ? "started" : "locked";
}
// Something happened. quiet: credit for things done before this book, shown as one message instead of many.
function brewHit(player, key, quiet) {
  let hits = bqKeys.get(key);
  if (!hits || !player?.isValid || !jt(player)) return 0;
  let state = bqState(player), changed = false, finished = [];
  for (let [quest, need] of hits) {
    if (state.done.has(quest.id)) continue;
    let part = state.part[quest.id] ?? [];
    if (part.includes(need)) continue;
    changed = true, part = [...part, need];
    if (part.length < quest.needs.length) state.part[quest.id] = part;
    else delete state.part[quest.id], state.done.add(quest.id), finished.push(quest);
  }
  if (!changed) return 0;
  if (finished.length) bqWrite(state.holder, BQ_DONE, state.done);
  state.holder.setDynamicProperty(BQ_PART, Object.keys(state.part).length ? JSON.stringify(state.part) : void 0);
  if (!quiet) for (let quest of finished) for (let one of zn() ? bqWorld.getAllPlayers() : [player]) bqAnnounce(one, quest), Jr.get(one.id) && bqSystem.runTimeout(() => brewClaim(one, quest), 30);
  quiet && finished.length && bqCredit(player, finished.length);
  return finished.length;
}
function bqAnnounce(player, quest) {
  let chapter = BREW_BOOK[quest.s];
  player.setDynamicProperty("quest_section", quest.s), player.setDynamicProperty("quest_index", quest.n);
  player.playSound("player.advancement", { volume: 1, pitch: 1 });
  ur(player, { texture: quest.icon, text: `${chapter.color}[${chapter.title}]\xA7r\n${M(ze(player), "ui.quest.completed_toast", quest.name)}`, sound: false });
}
// Many quests credited at once: one line in chat, one claim
function bqCredit(player, count) {
  let had = bqQuiet.get(player.id);
  bqQuiet.set(player.id, (had ?? 0) + count), had === void 0 && bqSystem.runTimeout(() => bqCredited(player), 60);
}
function bqCredited(player) {
  let count = bqQuiet.get(player.id);
  bqQuiet.delete(player.id);
  if (!player.isValid) return;
  ur(player, { texture: BQ_ICON, text: `You already finished ${count} of the new quests.` });
  Jr.get(player.id) && brewClaimAll(player);
}
function brewClaim(player, quest) {
  if (!player.isValid || player.hasTag("mm:exp_member") || bqStatus(player, quest) !== "completed") return false;
  let claimed = bqClaimed(player);
  claimed.add(quest.id), bqWrite(player, BQ_CLAIMED, claimed);
  player.sendMessage(c("ui.quest.rewards_header"));
  if (quest.xp) player.addExperience(quest.xp), player.sendMessage(`>>> \xA7b${quest.xp} XP\xA7r`);
  if (quest.bag && brewGiveBag(player)) player.sendMessage(te(">>> \xA7b\xA7f", c("item.name.common_accessory_bag"), "\xA7r"));
  player.sendMessage(c("ui.quest.rewards_footer")), player.playSound("random.levelup", { volume: 0.7, pitch: 1.2 });
  return true;
}
// During an Alterrealm run rewards wait: a lost run takes back experience and items
bqSystem.afterEvents.scriptEventReceive.subscribe(({ id, message }) => {
  let player = id === "mm:exp_done" && bqWorld.getAllPlayers().find((one) => one.id === message);
  player && Jr.get(player.id) && brewClaimAll(player);
}, { namespaces: ["mm"] });
function brewClaimAll(player) {
  if (player.hasTag("mm:exp_member")) return;
  for (let mastery of bqMasteries.values()) bqMasteryClaim(player, mastery);
  let ready = [...bqQuests.values()].filter((quest) => bqStatus(player, quest) === "completed");
  if (ready.length < 4) return ready.forEach((quest) => brewClaim(player, quest));
  let claimed = bqClaimed(player), xp = 0;
  for (let quest of ready) claimed.add(quest.id), xp += quest.xp, quest.bag && brewGiveBag(player);
  bqWrite(player, BQ_CLAIMED, claimed), xp && player.addExperience(xp), player.playSound("random.levelup", { volume: 0.7, pitch: 1.2 });
  player.sendMessage(`\xA7a${ready.length} quest rewards claimed: \xA7b${xp} XP\xA7r`);
}

// One look through what a player carries, when the book is opened. Tomes and other containers are never opened.
function bqInventory(player, quiet) {
  let bag = player.getComponent("minecraft:inventory")?.container, worn = player.getComponent("minecraft:equippable");
  for (let i = 0; bag && i < bag.size; i++) {
    let id = bag.getItem(i)?.typeId;
    if (id) brewHit(player, `i:${id}`, quiet);
  }
  for (let slot of ["Head", "Chest", "Legs", "Feet", "Offhand"]) {
    let id = worn?.getEquipment?.(slot)?.typeId;
    if (id) brewHit(player, `i:${id}`, quiet);
  }
}
function brewMana(player, most) {
  for (let n of [50, 100]) most >= n && brewHit(player, `e:mana:${n}`);
}

// Tips: each shown once per player
function bqTips(player) {
  let id = `tips ${player.id}`, set = bqStates.get(id);
  return set || (set = bqRead(player, BQ_TIPS), bqStates.set(id, set)), set;
}
function brewTip(player, id, text, sound) {
  if (!text || !player?.isValid || !jt(player)) return;
  let seen = bqTips(player);
  if (seen.has(id)) return;
  seen.add(id), bqWrite(player, BQ_TIPS, seen), bt(player, text, sound);
}
function bqTipOf(player, id, tip) {
  (tip?.tipKey || tip?.tip) && brewTip(player, id, tip.tipKey ? c(tip.tipKey) : tip.tip, tip.sound);
}
function brewPlaced(player, name) {
  bqTipOf(player, `p:${name}`, P6[name]);
}
function bt(player, text, sound = "random.toast_recipe_unlocking_in") {
  player.getDynamicProperty("5fs:tips_disabled") !== true && (player.sendMessage(te("\xA7l[\xA7c!\xA7r\xA7l]\xA7r ", text)), player.playSound(sound));
}

// Every 10 seconds, only for players who still have a biome to find
function brewPlace(player) {
  if (!jt(player)) return;
  let state = bqState(player);
  if (state.places ??= bqBiomes.every((key) => bqKeys.get(key).every(([quest]) => state.done.has(quest.id)))) return;
  let dimension = player.dimension;
  if (!dimension.isChunkLoaded(player.location)) return;
  let name = zi(dimension.getBiome(player.location))?.split(":")[1];
  if (!name || state.lastBiome?.[player.id] === name) return;
  (state.lastBiome ??= {})[player.id] = name;
  if (brewHit(player, `b:${name}`)) state.places = void 0;
  if (name === "volcano") _g(player, "volcano");
  let near = [name];
  name.includes("redwood") && near.push("redwood"), (name.includes("desert") || name.includes("mesa")) && near.push("hot_biome"), (name.includes("deep") || name.includes("ocean")) && near.push("deep_ocean");
  for (let id of near) bqTipOf(player, `d:${id}`, I6[id]);
}

// Players who used the old book: credit what it recorded, then clear its records
function bqMove(player) {
  if (player.getDynamicProperty(BQ_MOVED)) return;
  player.setDynamicProperty(BQ_MOVED, true);
  let tips = bqTips(player), names = new Set();
  let old = (key) => { try { return JSON.parse(player.getDynamicProperty(key) ?? (zn() ? bqWorld.getDynamicProperty(key) : void 0) ?? "null"); } catch { return null; } };
  for (let i = 1; i <= 11; i++) {
    let history = old(`stage${i}`)?.history ?? {};
    for (let [mark, word] of Object.entries(bqTipWord)) for (let id of Object.keys(history[word] ?? {})) tips.add(`${mark}:${id}`), mark === "o" && names.add(id), mark === "d" && (brewHit(player, `b:${id === "redwood" ? "redwood_taiga_mutated" : id}`, true), brewHit(player, `d:${id}`, true));
    for (let id of Object.keys(history.unique ?? {})) tips.add(`u:${id}`);
    if (history.unique?.craft_golem) brewHit(player, "e:golem_built", true);
    if (history.unique?.start_maple) brewHit(player, "e:maple_event", true);
  }
  let kills = old("killed")?.killed ?? {};
  for (let key of [...bqKeys.keys()]) {
    let name = key.split(":")[2];
    if (key.startsWith("i:") && names.has(name) || key.startsWith("k:") && kills[name] > 0) brewHit(player, key, true);
  }
  for (let id of Object.keys(kills)) tips.add(`k:${id}`);
  for (let id of F6(player)) brewHit(player, `s:${id}`, true);
  let most = Number(player.getDynamicProperty("5fs:maxMana")) || 0;
  if (most > 15) brewHit(player, "e:sky_star", true), brewMana(player, most);
  // Only tips that exist are worth remembering
  let real = (id) => { let n = id.slice(2); return { o: Gh, p: P6, m: C6, k: E6, d: I6, i: r5 }[id[0]]?.[n] || id[0] === "u" || id[0] === "i"; };
  bqStates.set(`tips ${player.id}`, new Set([...tips].filter(real))), bqWrite(player, BQ_TIPS, bqTips(player));
  for (let id of player.getDynamicPropertyIds()) if (/^(stage\d+|qc_notify_.*|(flags|hats|rings|charms|talismans|brimstone_variants|spells|wands|saplings|flowersTypes|wools|pets|feed|biomes)_collected|boat_distance|boat_last_pos|balloon_last_pos)$/.test(id) || id.startsWith("5fs_br:breed_first_")) player.setDynamicProperty(id, void 0);
  for (let id of bqWorld.getDynamicPropertyIds()) if (/^(stage\d+|qc_bcast_.*)$/.test(id)) bqWorld.setDynamicProperty(id, void 0);
}

// Masteries: lifetime totals in five tiers, at the top of each chapter. MineScape keeps the totals (mastery.js there).
var BQ_TIERS = ["Drop", "Cup", "Flagon", "Barrel", "Cauldron"], BQ_TIER_XP = [75, 200, 500, 1000, 2000], BQ_M_TOLD = "jagsby:m_told", BQ_M_CLAIMED = "jagsby:m_claimed";
var bqMasteries = new Map(), bqTotals = new Map(), bqAsked = new Set();
for (let [s, chapter] of BREW_BOOK.entries()) for (let [n, mastery] of (chapter.masteries ??= []).entries()) mastery.s = s, mastery.n = n, bqMasteries.set(mastery.key, mastery);
function bqMarks(player, key) {
  try { return JSON.parse(player.getDynamicProperty(key) ?? "{}"); } catch { return {}; }
}
function bqReached(player, mastery) {
  let total = bqTotals.get(player.id)?.[mastery.key] ?? 0;
  return Math.max(mastery.goals.filter((goal) => total >= goal).length, bqMarks(player, BQ_M_TOLD)[mastery.key] ?? 0);
}
function bqMasteryStatus(player, mastery) {
  let reached = bqReached(player, mastery), claimed = bqMarks(player, BQ_M_CLAIMED)[mastery.key] ?? 0;
  return reached > claimed ? "completed" : claimed >= BQ_TIERS.length ? "claimed" : bqTotals.get(player.id)?.[mastery.key] ? "started" : "locked";
}
function bqMasteryName(mastery, reached) {
  return reached ? `${mastery.name}: ${BQ_TIERS[reached - 1]}` : mastery.name;
}
function bqNumber(n) {
  return String(Math.floor(n)).replace(/\B(?=(\d{3})+$)/g, ",");
}
// MineScape answers when the book opens, when a player joins and when a tier is reached
function bqMasteryTotals(player, totals) {
  bqTotals.set(player.id, totals && typeof totals === "object" ? totals : {});
  if (!jt(player)) return;
  let told = bqMarks(player, BQ_M_TOLD), fresh = [];
  for (let mastery of bqMasteries.values()) {
    let reached = bqReached(player, mastery);
    reached > (told[mastery.key] ?? 0) && (told[mastery.key] = reached, fresh.push(mastery));
  }
  if (!fresh.length) return;
  player.setDynamicProperty(BQ_M_TOLD, JSON.stringify(told));
  let mastery = fresh[0], chapter = BREW_BOOK[mastery.s];
  player.setDynamicProperty("quest_section", mastery.s), player.setDynamicProperty("quest_index", -1 - mastery.n), player.playSound("player.advancement", { volume: 1, pitch: 1 });
  for (let one of fresh) ur(player, { texture: one.icon, text: `${BREW_BOOK[one.s].color}[${BREW_BOOK[one.s].title}]\xA7r\nMastery reached: ${bqMasteryName(one, told[one.key])}`, sound: false });
  Jr.get(player.id) && bqSystem.runTimeout(() => fresh.forEach((one) => bqMasteryClaim(player, one)), 30);
}
function bqMasteryClaim(player, mastery) {
  if (!player.isValid || player.hasTag("mm:exp_member") || bqMasteryStatus(player, mastery) !== "completed") return false;
  let marks = bqMarks(player, BQ_M_CLAIMED), from = marks[mastery.key] ?? 0, reached = bqReached(player, mastery), xp = BQ_TIER_XP.slice(from, reached).reduce((sum, n) => sum + n, 0);
  marks[mastery.key] = reached, player.setDynamicProperty(BQ_M_CLAIMED, JSON.stringify(marks));
  player.sendMessage(c("ui.quest.rewards_header")), player.addExperience(xp), player.sendMessage(`>>> \xA7b${xp} XP\xA7r`);
  player.sendMessage(c("ui.quest.rewards_footer")), player.playSound("random.levelup", { volume: 0.7, pitch: 1.2 });
  return true;
}
function bqMasteryRow(player, mastery) {
  let reached = bqReached(player, mastery), total = bqTotals.get(player.id)?.[mastery.key] ?? 0, name = bqMasteryName(mastery, reached);
  let count = reached < BQ_TIERS.length ? `${bqNumber(total)} / ${bqNumber(mastery.goals[reached])}` : bqNumber(total), lines = [count, mastery.what.length <= 24 ? mastery.what : mastery.what.slice(0, 21) + "..."];
  name.length <= 29 && lines.push("");
  return te("\xA7l\xA70", name, "\xA7r\n", lines.join("\n"), "\n", c(`ui.quest.state.${bqMasteryStatus(player, mastery)}`));
}
function bqMasteryDetails(player, mastery) {
  let reached = bqReached(player, mastery), total = bqTotals.get(player.id)?.[mastery.key] ?? 0, goal = mastery.goals[Math.min(reached, BQ_TIERS.length - 1)];
  let out = [{ text: `\xA78${bqNumber(total)} ${mastery.what}\n${h6(Math.min(total, goal), goal, 8)}\n` }, c("ui.quest.requirements_title")];
  mastery.goals.forEach((n, i) => out.push({ text: `\xA78- ${BQ_TIERS[i]}: ${bqNumber(n)} \xA75(${BQ_TIER_XP[i]} XP) ` }, { text: `${i < reached ? Jx : Qx}\n` }));
  return { rawtext: out };
}

function brewOpen(player, section, index) {
  // Ask for the latest totals first; the answer is here within a tick or two
  if (section === void 0 && !bqAsked.delete(player.id)) {
    bqAsked.add(player.id), bqSystem.sendScriptEvent("jagsby:mastery_sync", player.id);
    return void bqSystem.runTimeout(() => player.isValid ? brewOpen(player) : bqAsked.delete(player.id), 3);
  }
  bqInventory(player);
  let saved = (key) => { let n = player.getDynamicProperty(key); return typeof n === "number" ? n : void 0; };
  let chosen = index !== void 0;
  section ??= saved("quest_section") ?? 0;
  let chapter = BREW_BOOK[section] ?? BREW_BOOK[section = 0], quests = chapter.quests, status = quests.map((q) => bqStatus(player, q));
  index ??= saved("quest_section") === section ? saved("quest_index") : void 0;
  // A mastery is chosen as -1, -2 and so on
  let masteries = chapter.masteries, ready = masteries.findIndex((m) => bqMasteryStatus(player, m) === "completed");
  let next = () => { let i = status.indexOf("completed"); return i < 0 && ready >= 0 ? -1 - ready : (i < 0 && (i = status.findIndex((x) => x !== "claimed")), Math.max(i, 0)); };
  let mastery = masteries[-1 - index];
  if (mastery ? !chosen && bqMasteryStatus(player, mastery) !== "completed" : !quests[index] || !chosen && status[index] === "claimed") index = next(), mastery = masteries[-1 - index];
  player.setDynamicProperty("quest_section", section), player.setDynamicProperty("quest_index", index);
  let quest = mastery ?? quests[index], state = mastery ? bqMasteryStatus(player, mastery) : status[index], form = new BqForm().title("br.quest:" + chapter.title);
  for (let i = 0; i < 10; i++) i === section ? form.button(BREW_BOOK[i].title, `textures/ui/quest_book/light_bookmark_${i + 1}`) : form.button(BREW_BOOK[i].title);
  form.button("prev"), form.button("next"), form.label(`\xA7l\xA70${quest.name}\xA7r\n\xA78${quest.text}`), form.button(c(`ui.quest.claim.${state}`));
  form.label(mastery ? bqMasteryDetails(player, mastery) : bqDetails(player, quest));
  for (let one of masteries) form.button(bqMasteryRow(player, one), one.icon);
  let order = quests.map((q, i) => i).sort((a, b) => bqRank(status[a]) - bqRank(status[b]) || a - b);
  for (let i of order) form.button(bqRow(player, quests[i], status[i]), quests[i].icon);
  form.show(player).then(({ canceled, selection: pick }) => {
    if (canceled || !player.isValid) return;
    if (pick < 10) return brewOpen(player, pick);
    if (pick < 12) return brewOpen(player, (section + (pick === 10 ? 9 : 1)) % 10);
    if (pick === 12 && player.hasTag("mm:exp_member")) return player.setActionBar("\xA7cClaim rewards after your Alterrealm run.");
    if (pick === 12) return (mastery ? bqMasteryClaim(player, mastery) : brewClaim(player, quest)) ? brewOpen(player, section) : player.setActionBar(c(state === "claimed" ? "ui.quest.claimed_msg" : "ui.quest.not_completed_msg"));
    pick -= 13;
    if (masteries[pick]) return brewOpen(player, section, -1 - pick);
    if (order[pick - masteries.length] !== void 0) brewOpen(player, section, order[pick - masteries.length]);
  });
}
function bqRank(status) {
  return status === "completed" ? 0 : status === "claimed" ? 2 : 1;
}
function bqRow(player, quest, status) {
  let have = bqState(player).part[quest.id]?.length ?? 0, about = quest.needs.length > 1 ? `${status === "completed" || status === "claimed" ? quest.needs.length : have} / ${quest.needs.length}` : quest.needs[0]?.[0] ?? "";
  about === quest.name && (about = quest.text.split(/[.\n]/)[0]);
  let lines = [""];
  for (let word of about.split(" ")) (lines.at(-1) + " " + word).trim().length <= 24 ? lines.push((lines.pop() + " " + word).trim()) : lines.push(word);
  let room = quest.name.length > 29 ? 2 : 3;
  lines.length > room && (lines.length = room, lines[room - 1] = lines[room - 1].slice(0, 21) + "...");
  while (lines.length < room) lines.push("");
  return te("\xA7l\xA70", quest.name, "\xA7r\n", lines.join("\n"), "\n", c(`ui.quest.state.${status}`));
}
function bqDetails(player, quest) {
  let state = bqState(player), all = state.done.has(quest.id), have = new Set(state.part[quest.id] ?? []), out = [c("ui.quest.requirements_title")], line = (text, ok) => out.push({ text: `\xA78- ${text} ` }, { text: `${ok ? Jx : Qx}\n` });
  let got = quest.needs.map((_, i) => all || have.has(i)), total = got.filter(Boolean).length;
  if (!quest.needs.length) out.push(c("ui.quest.no_requirements"));
  else if (quest.needs.length <= 7) quest.needs.forEach(([label], i) => line(label, got[i]));
  else {
    let left = quest.needs.filter((_, i) => !got[i]).map(([label]) => label);
    out.push({ text: `\xA78${y6(total, got.length)}\n${h6(total, got.length, 8)}\n` });
    if (left.length) out.push({ text: `\xA78Still to get: ${left.slice(0, 8).join(", ")}${left.length > 8 ? ` and ${left.length - 8} more` : ""}\n` });
  }
  out.push({ text: "\n" });
  if (quest.xp || quest.bag) out.push(c("ui.quest.rewards_title")), quest.xp && out.push({ text: `\xA78- \xA75${quest.xp} \xA78XP\n` }), quest.bag && out.push({ text: "\xA78- \xA78" }, c("item.name.common_accessory_bag"), { text: "\n" });
  return { rawtext: out };
}

var Wa = A(() => {
  "use strict";
  Lh(), Nh(), oe(), Kx(), a5(), Dl(), D6(), ft(), ug(), gg(), Fu();
  let playerById = (id) => bqWorld.getAllPlayers().find((p) => p.id === id), short = (id) => id.split(":")[1];
  bqWorld.afterEvents.playerInventoryItemChange.subscribe(({ player, itemStack }) => {
    if (!itemStack || !jt(player)) return;
    let id = itemStack.typeId;
    brewHit(player, `i:${id}`);
    // Crops & Farms' files are locked, so its seeds and processor are known by name only
    if (id.startsWith("sgs_farm:") && !id.includes("lotus")) {
      let seed = id.includes("seed");
      (id.includes("wild") || seed) && brewHit(player, "e:wild_seed"), (id.includes("process") || seed && !id.includes("wild")) && brewHit(player, "e:seed_processor");
    }
    let seen = bqTips(player), tips = bqItemTips.get(id);
    if (!tips) {
      tips = [];
      for (let name of new Set([...d6(id, z6), short(id)])) for (let tip of Gh[name] ? Oh(Gh[name]) : []) (tip.tip || tip.tipKey) && tips.push([`o:${tip.id ?? name}`, tip]);
      bqItemTips.set(id, tips);
    }
    for (let [tipId, tip] of tips) seen.has(tipId) || itemStack.amount < (tip.minAmount ?? 1) || tipId === "o:potion_any" && bqWater(itemStack) || bqTipOf(player, tipId, tip);
    if (!seen.has("o:bundle_any") && player.getComponent("minecraft:inventory")?.container?.emptySlotsCount === 0) bqTipOf(player, "o:bundle_any", Oh(Gh.bundle_any)[0]);
  });
  bqWorld.afterEvents.playerPlaceBlock.subscribe(({ player, block }) => {
    let id = block.typeId;
    brewHit(player, `p:${id}`), id.startsWith("sgs_farm:") && id.includes("process") && brewHit(player, "e:seed_processor");
    for (let name of [Wx(id, A6), short(id)]) name && brewPlaced(player, name);
  });
  bqWorld.afterEvents.playerBreakBlock.subscribe(({ player, brokenBlockPermutation: was }) => {
    let id = was.type.id;
    for (let name of [Wx(id, S6), short(id)]) name && bqTipOf(player, `m:${name}`, C6[name]);
  });
  bqWorld.afterEvents.entityDie.subscribe(({ damageSource, deadEntity }) => {
    let killer = damageSource?.damagingEntity, id = deadEntity?.typeId, key = `k:${id}`;
    killer = killer?.typeId === "minecraft:player" ? killer : void 0;
    if (!id || !killer && !bqBosses.has(id)) return;
    killer && bqTipOf(killer, `k:${short(id)}`, E6[short(id)]);
    if (!bqKeys.has(key)) return;
    killer && brewHit(killer, key);
    if (bqBosses.has(id)) for (let player of deadEntity.dimension.getPlayers({ location: deadEntity.location, maxDistance: BQ_BOSS_RANGE })) player.id !== killer?.id && brewHit(player, key);
  });
  bqWorld.beforeEvents.playerInteractWithEntity.subscribe(({ player, target, itemStack }) => {
    if (!jt(player)) return;
    let id = target.typeId, name = short(id), held = itemStack ? short(itemStack.typeId) : "", tip = k6[id] ?? x6.find((x) => x.test(id)), fed = Oh(r5[name] ?? []).find((x) => (x.tip || x.tipKey) && (!x.test || held && x.test(held)));
    if (tip || fed) bqSystem.run(() => { bqTipOf(player, `u:${tip?.questId ?? name}`, tip), fed && bqTipOf(player, `i:${fed.id}`, fed); });
    if (id === "minecraft:villager_v2" && ["weaponsmith", "toolsmith"].some((job) => target.getComponent("type_family")?.hasTypeFamily(job))) bqSystem.run(() => brewTip(player, "u:smith", "\xA7bWeaponsmiths\xA7r and \xA7bToolsmiths\xA7r offer exclusive \xA7bEmerald Tools and Weapons\xA7r through trades. Keep an eye on their trade levels to unlock stronger gear."));
    if (id === "5fs_br:meteorite_golem") bqSystem.runTimeout(() => {
      try { (target.getComponent("minecraft:is_tamed") || target.getComponent("minecraft:tameable")?.isTamed) && brewHit(player, "e:golem_tamed"); } catch {}
    }, 10);
  });
  bqWorld.afterEvents.playerDimensionChange.subscribe(({ player, toDimension }) => { brewHit(player, `d:${short(toDimension.id)}`); });
  bqWorld.afterEvents.weatherChange.subscribe(({ newWeather }) => {
    if (newWeather === "Thunder") for (let player of bqWorld.getAllPlayers()) brewTip(player, "u:thunder", "\xA77During a \xA7bThunderstorm\xA7r, Creepers can become \xA7bCharged\xA7r! Any mob killed by a Charged Creeper explosion can drop its head. Use this rare opportunity wisely!");
  });
  bqWorld.afterEvents.playerSpawn.subscribe(({ player, initialSpawn }) => {
    if (!initialSpawn) return;
    bqSystem.runTimeout(() => {
      if (!player.isValid || !jt(player)) return;
      let first = !player.getDynamicProperty(BQ_MOVED), old = first && player.getDynamicPropertyIds().some((id) => /^stage\d+$/.test(id));
      bqMove(player), brewHit(player, `d:${short(player.dimension.id)}`, true);
      first && old && bqInventory(player, true);
      // MineScape answers with everything it already knows about this player
      if (player.getDynamicProperty(BQ_SYNC) !== BQ_SYNC_NOW) bqSystem.sendScriptEvent("jagsby:quest_sync", player.id);
      bqSystem.sendScriptEvent("jagsby:mastery_sync", player.id);
    }, 100);
  });
  bqWorld.afterEvents.playerLeave.subscribe(({ playerId }) => {
    for (let id of [playerId, `claimed ${playerId}`, `tips ${playerId}`]) bqStates.delete(id);
    bqTotals.delete(playerId), bqAsked.delete(playerId);
  });
  bqSystem.afterEvents.scriptEventReceive.subscribe(({ id, message, sourceType, sourceEntity }) => {
    // /scriptevent r:p clears your own quests, r:w the shared ones
    if ((id === "r:p" || id === "r:w") && sourceEntity?.typeId === "minecraft:player") {
      for (let key of [BQ_DONE, BQ_PART, BQ_CLAIMED, BQ_M_TOLD, BQ_M_CLAIMED]) (id === "r:p" ? sourceEntity : bqWorld).setDynamicProperty(key, void 0);
      return void (bqStates.clear(), id === "r:p" ? he(sourceEntity, "ui.msg.progress_reset") : Ei("ui.msg.progress_reset"));
    }
    if (sourceType !== "Server" || !["jagsby:quest", "jagsby:quest_synced", "jagsby:mastery", "msfm:magic_cast", "mm:skill_action", "jagsby_cauldron:alchemy_brewed"].includes(id)) return;
    if (id === "jagsby:quest_synced") return void playerById(message)?.setDynamicProperty(BQ_SYNC, BQ_SYNC_NOW);
    let report;
    try { report = JSON.parse(message); } catch { return; }
    let player = playerById(report?.playerId);
    if (!player) return;
    if (id === "jagsby:mastery") bqMasteryTotals(player, report.totals);
    else if (id === "jagsby:quest") for (let key of report.keys ?? []) brewHit(player, `m:${key}`, report.quiet);
    else if (id === "jagsby_cauldron:alchemy_brewed") brewHit(player, "e:alchemy");
    else if (id === "mm:skill_action") report.action === "spell_upgrade" ? brewHit(player, "e:spell_upgrade") : report.action === "booze_bottle" && brewHit(player, "e:booze");
    else if (report.id) brewHit(player, "e:cast"), brewHit(player, `e:cast:${report.id}`);
  }, { namespaces: ["jagsby", "msfm", "mm", "jagsby_cauldron", "r"] });
});
function bqWater(item) {
  if (!item.typeId.startsWith("minecraft:")) return false;
  try { return (item.getComponent("minecraft:potion")?.potionEffectType?.id ?? "").toLowerCase().includes("water"); } catch { return false; }
}
function brewOldWin(player, names) {
  try {
    let killed = JSON.parse(player.getDynamicProperty("killed") ?? "{}").killed ?? {};
    return names.some((name) => killed[name] > 0);
  } catch { return false; }
}
