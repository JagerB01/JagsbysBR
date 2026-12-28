"""Build Averoth BR 1.1.52 from 1.1.51: masteries in Jagsby's Brewbook, a second perk quest for ten more skills and
132 more themed quest names. The table is tools/quests/data.py (run build.py first); the code below goes into book.js too.

Masteries are lifetime totals in five tiers. MineScape counts them and answers when asked; nothing here runs on a timer.
"""
import importlib.util, io, re, sys, zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC, OUT, BOOK = ROOT / "Averoth_BR_1.1.51.mcaddon", ROOT / "Averoth_BR_1.1.52.mcaddon", ROOT / "tools/quests/book.js"
spec = importlib.util.spec_from_file_location("last", ROOT / "tools/patch-1.1.48.py")
last = importlib.util.module_from_spec(spec); spec.loader.exec_module(last)
last.OLD, last.NEW = "1.1.51", "1.1.52"

MASTERY = '''// Masteries: lifetime totals in five tiers, at the top of each chapter. MineScape keeps the totals (mastery.js there).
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
  return String(Math.floor(n)).replace(/\\B(?=(\\d{3})+$)/g, ",");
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
  for (let one of fresh) ur(player, { texture: one.icon, text: `${BREW_BOOK[one.s].color}[${BREW_BOOK[one.s].title}]\\xA7r\\nMastery reached: ${bqMasteryName(one, told[one.key])}`, sound: false });
  Jr.get(player.id) && bqSystem.runTimeout(() => fresh.forEach((one) => bqMasteryClaim(player, one)), 30);
}
function bqMasteryClaim(player, mastery) {
  if (!player.isValid || player.hasTag("mm:exp_member") || bqMasteryStatus(player, mastery) !== "completed") return false;
  let marks = bqMarks(player, BQ_M_CLAIMED), from = marks[mastery.key] ?? 0, reached = bqReached(player, mastery), xp = BQ_TIER_XP.slice(from, reached).reduce((sum, n) => sum + n, 0);
  marks[mastery.key] = reached, player.setDynamicProperty(BQ_M_CLAIMED, JSON.stringify(marks));
  player.sendMessage(c("ui.quest.rewards_header")), player.addExperience(xp), player.sendMessage(`>>> \\xA7b${xp} XP\\xA7r`);
  player.sendMessage(c("ui.quest.rewards_footer")), player.playSound("random.levelup", { volume: 0.7, pitch: 1.2 });
  return true;
}
function bqMasteryRow(player, mastery) {
  let reached = bqReached(player, mastery), total = bqTotals.get(player.id)?.[mastery.key] ?? 0, name = bqMasteryName(mastery, reached);
  let count = reached < BQ_TIERS.length ? `${bqNumber(total)} / ${bqNumber(mastery.goals[reached])}` : bqNumber(total), lines = [count, mastery.what.length <= 24 ? mastery.what : mastery.what.slice(0, 21) + "..."];
  name.length <= 29 && lines.push("");
  return te("\\xA7l\\xA70", name, "\\xA7r\\n", lines.join("\\n"), "\\n", c(`ui.quest.state.${bqMasteryStatus(player, mastery)}`));
}
function bqMasteryDetails(player, mastery) {
  let reached = bqReached(player, mastery), total = bqTotals.get(player.id)?.[mastery.key] ?? 0, goal = mastery.goals[Math.min(reached, BQ_TIERS.length - 1)];
  let out = [{ text: `\\xA78${bqNumber(total)} ${mastery.what}\\n${h6(Math.min(total, goal), goal, 8)}\\n` }, c("ui.quest.requirements_title")];
  mastery.goals.forEach((n, i) => out.push({ text: `\\xA78- ${BQ_TIERS[i]}: ${bqNumber(n)} \\xA75(${BQ_TIER_XP[i]} XP) ` }, { text: `${i < reached ? Jx : Qx}\\n` }));
  return { rawtext: out };
}

'''

SWAPS = [
    ("function brewOpen(player, section, index) {\n  bqInventory(player);\n", MASTERY + '''function brewOpen(player, section, index) {
  // Ask for the latest totals first; the answer is here within a tick or two
  if (section === void 0 && !bqAsked.delete(player.id)) {
    bqAsked.add(player.id), bqSystem.sendScriptEvent("jagsby:mastery_sync", player.id);
    return void bqSystem.runTimeout(() => player.isValid ? brewOpen(player) : bqAsked.delete(player.id), 3);
  }
  bqInventory(player);
'''),
    ('''  let next = () => { let i = status.indexOf("completed"); return i < 0 && (i = status.findIndex((x) => x !== "claimed")), Math.max(i, 0); };
  if (!quests[index] || !chosen && status[index] === "claimed") index = next();
''', '''  // A mastery is chosen as -1, -2 and so on
  let masteries = chapter.masteries, ready = masteries.findIndex((m) => bqMasteryStatus(player, m) === "completed");
  let next = () => { let i = status.indexOf("completed"); return i < 0 && ready >= 0 ? -1 - ready : (i < 0 && (i = status.findIndex((x) => x !== "claimed")), Math.max(i, 0)); };
  let mastery = masteries[-1 - index];
  if (mastery ? !chosen && bqMasteryStatus(player, mastery) !== "completed" : !quests[index] || !chosen && status[index] === "claimed") index = next(), mastery = masteries[-1 - index];
'''),
    ('let quest = quests[index], form = new BqForm()', 'let quest = mastery ?? quests[index], state = mastery ? bqMasteryStatus(player, mastery) : status[index], form = new BqForm()'),
    ('form.button(c(`ui.quest.claim.${status[index]}`));\n  form.label(bqDetails(player, quest));\n', 'form.button(c(`ui.quest.claim.${state}`));\n  form.label(mastery ? bqMasteryDetails(player, mastery) : bqDetails(player, quest));\n  for (let one of masteries) form.button(bqMasteryRow(player, one), one.icon);\n'),
    ('if (pick === 12) return brewClaim(player, quest) ? brewOpen(player, section) : player.setActionBar(c(status[index] === "claimed" ?', 'if (pick === 12) return (mastery ? bqMasteryClaim(player, mastery) : brewClaim(player, quest)) ? brewOpen(player, section) : player.setActionBar(c(state === "claimed" ?'),
    ('    if (order[pick - 13] !== void 0) brewOpen(player, section, order[pick - 13]);\n', '    pick -= 13;\n    if (masteries[pick]) return brewOpen(player, section, -1 - pick);\n    if (order[pick - masteries.length] !== void 0) brewOpen(player, section, order[pick - masteries.length]);\n'),
    # Ten skills have a new goal: ask MineScape once more what each player already reached
    ('if (!player.getDynamicProperty(BQ_SYNC)) bqSystem.sendScriptEvent("jagsby:quest_sync", player.id);', 'if (player.getDynamicProperty(BQ_SYNC) !== BQ_SYNC_NOW) bqSystem.sendScriptEvent("jagsby:quest_sync", player.id);\n      bqSystem.sendScriptEvent("jagsby:mastery_sync", player.id);'),
    ('playerById(message)?.setDynamicProperty(BQ_SYNC, true);', 'playerById(message)?.setDynamicProperty(BQ_SYNC, BQ_SYNC_NOW);'),
    ('BQ_SYNC = "jagsby:q_synced", ', 'BQ_SYNC = "jagsby:q_synced", BQ_SYNC_NOW = 2, '),
    ('for (let id of [playerId, `claimed ${playerId}`, `tips ${playerId}`]) bqStates.delete(id);', 'for (let id of [playerId, `claimed ${playerId}`, `tips ${playerId}`]) bqStates.delete(id);\n    bqTotals.delete(playerId), bqAsked.delete(playerId);'),
    ('for (let key of [BQ_DONE, BQ_PART, BQ_CLAIMED]) (id === "r:p"', 'for (let key of [BQ_DONE, BQ_PART, BQ_CLAIMED, BQ_M_TOLD, BQ_M_CLAIMED]) (id === "r:p"'),
    ('!["jagsby:quest", "jagsby:quest_synced", ', '!["jagsby:quest", "jagsby:quest_synced", "jagsby:mastery", '),
    ('if (id === "jagsby:quest") for (let key', 'if (id === "jagsby:mastery") bqMasteryTotals(player, report.totals);\n    else if (id === "jagsby:quest") for (let key'),
    # During an Alterrealm run rewards wait, then auto claim catches up
    ('function brewClaimAll(player) {\n  if (player.hasTag("mm:exp_member")) return;\n', 'function brewClaimAll(player) {\n  if (player.hasTag("mm:exp_member")) return;\n  for (let mastery of bqMasteries.values()) bqMasteryClaim(player, mastery);\n'),
]


def script(js):
    table = (ROOT / "tools/quests/quests.json").read_text()
    js, n = re.subn(r"^var BREW_BOOK = \[.*\];$", lambda _: f"var BREW_BOOK = {table};", js, flags=re.M)
    assert n == 1
    return last.swap(js, SWAPS)


def main():
    source = zipfile.ZipFile(SRC)
    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_STORED) as out:
        for pack in source.namelist():
            inner, buf = zipfile.ZipFile(io.BytesIO(source.read(pack))), io.BytesIO()
            with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
                for name in inner.namelist():
                    data = inner.read(name)
                    if name == "manifest.json":
                        data = last.manifest(data)
                    elif pack == "BR_BP.mcpack" and name == "scripts/imports.js":
                        data = script(data.decode()).encode()
                        (ROOT.parent / "br-imports.js").write_bytes(data) if "--keep" in sys.argv else None
                    z.writestr(name, data)
            out.writestr(pack, buf.getvalue())
    if "bqMasteries" not in BOOK.read_text():
        BOOK.write_text(last.swap(BOOK.read_text(), SWAPS))


if __name__ == "__main__":
    main()
