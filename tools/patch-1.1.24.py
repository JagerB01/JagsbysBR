"""Build Averoth BR 1.1.24 from the 1.1.23 mcaddon: spell books are permanent and cost mana + runes
with a cast time, their names are coloured by scroll tier, and the mana bar uses BR's original design."""
import io, json, re, zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "Averoth_BR_1.1.23.mcaddon"
ORIGINAL = ROOT / "Bedrock_Reimagined_v1.1.mcaddon"
OUT = ROOT / "Averoth_BR_1.1.24.mcaddon"
OLD, NEW = (1, 1, 23), (1, 1, 24)

# spell: (scroll tier, rune, runes per cast, cast seconds, lowest mana needed). The mana itself is charged in MANA below.
BOOKS = {
    "voidwalking": ("basic", "void", 1, 0.5, 5),
    "destruction": ("basic", "earth", 1, 1.5, 15),
    "bunkering": ("basic", "shields", 1, 0.5, 25),
    "hailstorm": ("basic", "frost", 1, 1.5, 15),
    "bladeworks": ("basic", "blades", 1, 1, 3),
    "repositioning": ("enchanted", "void", 1, 0, 0),
    "raging_fury_+": ("enchanted", "flame", 2, 2, 35),
    "raging_fury_-": ("enchanted", "flame", 2, 2, 35),
    "ghastly_shackles": ("enchanted", "earth", 2, 1, 15),
    "sight": ("greater", "shadows", 1, 0.5, 5),
    "chain_lightning": ("greater", "storms", 3, 1, 22),
    "exhaustion": ("greater", "venom", 3, 0, 0),
    "blazing_inferno": ("ancient", "flame", 4, 1.5, 30),
    "trickery": ("ancient", "venom", 2, 0, 0),
    "transformation": ("mythic", "knowledge", 2, 1, 30),
    "mysteries": ("mythic", "light", 1, 1, 35),
}
COLOURS = {"basic": "§f", "enchanted": "§a", "greater": "§9", "ancient": "§u", "mythic": "§6"}

def load(data):
    return json.loads(data.decode("utf-8-sig"))

def dump(obj):
    return json.dumps(obj, indent=2, ensure_ascii=False).encode()

def bump(data):
    def walk(node):
        if isinstance(node, dict):
            return {k: (list(NEW) if k == "version" and v == list(OLD)
                        else ".".join(map(str, NEW)) if k == "version" and v == ".".join(map(str, OLD))
                        else walk(v)) for k, v in node.items()}
        return [walk(v) for v in node] if isinstance(node, list) else node
    doc = walk(load(data))
    doc["header"]["name"] = doc["header"]["name"].replace("1.1.23", "1.1.24")
    return dump(doc)

def original_mana_bar():
    pack = zipfile.ZipFile(ORIGINAL)
    for name in pack.namelist():
        if not name.endswith(".mcpack"):
            continue
        inner = zipfile.ZipFile(io.BytesIO(pack.read(name)))
        if "ui/bars_hud.json" in inner.namelist():
            text = inner.read("ui/bars_hud.json").decode("utf-8-sig")
            return json.loads(re.sub(r"//[^\n]*", "", text))["bar_mana"]
    raise SystemExit("original bars_hud.json not found")

# The simplified mana bar never filled. The original works the same way as the hunger and health bars,
# but ran right to left; this HUD fills from the left like the hunger bar.
def fix_mana(data):
    doc, bar = load(data), original_mana_bar()
    body = bar["controls"][0]["mana_bar"]
    assert body.pop("$direction") == 1
    for part in (bar, body):
        part["anchor_from"] = part["anchor_to"] = "top_left"
    body["controls"][0]["container_image"]["$min"] = 1
    doc["bar_mana"] = bar
    return dump(doc)

def colour_names(data):
    text = data.decode("utf-8")
    for spell, (tier, *_) in BOOKS.items():
        text, n = re.subn(rf"^(item\.5fs_br:spell_of_{re.escape(spell)}=)(?!§)", lambda m: m[1] + COLOURS[tier], text, flags=re.M)
        assert n <= 1
    return text.encode("utf-8")

HELPERS = """
// Spell books: each cast needs runes, and most need a moment to cast. Books never wear out.
var bookCosts = %s;
var bookCasting = /* @__PURE__ */ new Map(), bookLocked = /* @__PURE__ */ new Map(), bookPending = /* @__PURE__ */ new Map();
function bookHeld(player) {
  return player.getComponent("minecraft:equippable")?.getEquipment("Mainhand");
}
function bookHasRunes(player, id) {
  let cost = bookCosts[id];
  if (!cost || player.getGameMode() === FY.Creative) return true;
  let container = player.getComponent("minecraft:inventory")?.container, count = 0;
  for (let i = 0; container && i < container.size; i++) {
    let item = container.getItem(i);
    if (item?.typeId === cost.rune) count += item.amount;
  }
  if (count >= cost.count) return true;
  try {
    player.setActionBar?.({ rawtext: [{ text: `\\xA7cNeeds ${cost.count} ` }, { translate: `item.${cost.rune}` }] }), player.dimension.playSound("random.fizz", player.location);
  } catch {
  }
  return false;
}
function bookTakeRunes(player, id) {
  let cost = bookCosts[id];
  if (!cost || player.getGameMode() === FY.Creative) return;
  let container = player.getComponent("minecraft:inventory")?.container, left = cost.count;
  for (let i = 0; container && i < container.size && left > 0; i++) {
    let item = container.getItem(i);
    if (item?.typeId !== cost.rune) continue;
    let take = Math.min(left, item.amount);
    left -= take, take === item.amount ? container.setItem(i, void 0) : (item.amount -= take, container.setItem(i, item));
  }
}
// Every spell reports a successful cast through ca(). That is when its runes are used, once per cast.
function bookPay(player, id) {
  let key = `${player.id} ${id}`, casts = bookPending.get(key);
  casts?.length && (casts.shift(), bookTakeRunes(player, id));
}
async function bookCast(cast, player, id, spell) {
  if (!bookHasRunes(player, id)) return;
  let key = `${player.id} ${id}`, casts = bookPending.get(key) ?? [], token = {};
  casts.push(token), bookPending.set(key, casts);
  try {
    await spell.onUse(cast);
  } finally {
    let i = casts.indexOf(token);
    i >= 0 && casts.splice(i, 1), casts.length || bookPending.get(key) !== casts || bookPending.delete(key);
  }
}
function bookSpell(spell) {
  return { onUse({ source: player, itemStack }) {
    let id = itemStack?.typeId, cost = bookCosts[id];
    if (!player || !cost) return;
    if (bookCasting.has(player.id) || bq.currentTick < (bookLocked.get(player.id) ?? 0)) return;
    bookLocked.set(player.id, bq.currentTick + 5);
    let cast = { source: player, itemStack }, mana = id === "5fs_br:spell_of_mysteries" ? cost.mana : fq(player, cost.mana);
    if (!bookHasRunes(player, id)) return;
    if (!cost.ticks) return bookCast(cast, player, id, spell);
    if ((Number(player.getDynamicProperty("5fs:mana")) || 0) < mana) return Qe(player, mana);
    // Nothing is paid until the cast completes. Changing item, dying or leaving cancels it. Being hit does not.
    let slot = player.selectedSlotIndex, end = bq.currentTick + cost.ticks, timer = bq.runInterval(() => {
      let done = () => (bq.clearRun(timer), bookCasting.delete(player.id));
      try {
        if (!player.isValid) return done();
        if (player.selectedSlotIndex !== slot || bookHeld(player)?.typeId !== id || !(player.getComponent("minecraft:health")?.currentValue > 0)) {
          done(), player.dimension.playSound("random.fizz", player.location);
          return;
        }
        if (bq.currentTick < end) {
          player.dimension.spawnParticle("minecraft:enchanting_table_particle", player.getHeadLocation());
          return;
        }
        done(), bookLocked.set(player.id, bq.currentTick + 5), bookCast(cast, player, id, spell);
      } catch {
        done();
      }
    }, 2);
    bookCasting.set(player.id, timer);
    try {
      player.dimension.playSound("block.enchanting_table.use", player.location, { volume: 0.4, pitch: 1.6 });
    } catch {
    }
  } };
}
qf.afterEvents.playerLeave.subscribe(({ playerId }) => {
  bookCasting.has(playerId) && bq.clearRun(bookCasting.get(playerId)), bookCasting.delete(playerId), bookLocked.delete(playerId);
  for (let key of [...bookPending.keys()]) key.startsWith(`${playerId} `) && bookPending.delete(key);
});
"""

# (what to find, what to write, how many times it appears)
MANA = [
    ("z = sb(g, 20), E = Number", "z = sb(g, 22), E = Number", 1),
    ("let n = t.dimension, r = 10, s = 25, o = _ae;", "let n = t.dimension, r = 12, s = 25, o = _ae;", 1),
    ("L = sb(g, 3), T = Number", "L = sb(g, 5), T = Number", 1),
    ("var kt = { MANA_COST: 30,", "var kt = { MANA_COST: 35,", 1),
    ('r = 6, s = 8, o = 5, l = { castRing: "5fs_br:spell_of_ghastly', 'r = 6, s = 8, o = 15, l = { castRing: "5fs_br:spell_of_ghastly', 1),
    ("m = A0(t, 5), _ = Number", "m = A0(t, 15), _ = Number", 1),
    ("p = A0(t, 15), f = Number", "p = A0(t, 30), f = Number", 1),
    ("let n = FD(t, 50), r = Number", "let n = FD(t, 30), r = Number", 1),
    ('if ((Number(t.getDynamicProperty("5fs:mana")) || 0) < 50) {\n      Qe(t, 50);', 'if ((Number(t.getDynamicProperty("5fs:mana")) || 0) < 35) {\n      Qe(t, 35);', 1),
    # Exhaustion drains twice a second: 3 mana a second. Trickery: 2 a second.
    ("r = 1, s = fq(a, 1), o = 10, l = 9,", "r = 1, s = fq(a, 3) / 2, o = 10, l = 9,", 1),
    ("n = 9, r = fq(t, 1);", "n = 9, r = fq(t, 3) / 2;", 1),
    ("r = 6.5, s = fq(a, 1), o = 40;", "r = 6.5, s = fq(a, 2), o = 40;", 1),
    ("let i = t.dimension, r = fq(t, 1);", "let i = t.dimension, r = fq(t, 2);", 1),
]
RUNES = [
    # Held spells: runes are used when the spell first takes hold.
    ("      if (Wn.has(t.id)) return;\n", "      if (Wn.has(t.id) || !bookHasRunes(t, dE)) return;\n", 1),
    ("      if (Is.has(t.id)) return;\n", "      if (Is.has(t.id) || !bookHasRunes(t, uE)) return;\n", 1),
    ("        if (p) {\n          t.targetId = p.id, g = p,",
     "        if (p) {\n          if (!t.paid) {\n            if (!bookHasRunes(a, dE)) {\n              Id(a);\n              return;\n            }\n            t.paid = true, bookTakeRunes(a, dE);\n          }\n          t.targetId = p.id, g = p,", 1),
    ('        a.setDynamicProperty("5fs:mana", Math.max(0, l - s));\n        let d = n.getEntities',
     '        if (!t.paid) {\n          if (!bookHasRunes(a, uE)) {\n            Dd(a);\n            return;\n          }\n          t.paid = true, bookTakeRunes(a, uE);\n        }\n        a.setDynamicProperty("5fs:mana", Math.max(0, l - s));\n        let d = n.getEntities', 1),
    ('function ca(e12, t) {\n  try {\n', 'function ca(e12, t) {\n  try {\n    bookPay(e12, t);\n', 1),
]

def patch_script(data):
    text = data.decode("utf-8")
    for old, new, count in MANA + RUNES:
        assert text.count(old) == count, (text.count(old), old)
        text = text.replace(old, new)
    costs = {f"5fs_br:spell_of_{spell}": {"rune": f"5fs_br:rune_of_{rune}", "count": count, "ticks": round(cast * 20), "mana": mana}
             for spell, (_, rune, count, cast, mana) in BOOKS.items()}
    anchor = "function ca(e12, t) {"
    assert text.count(anchor) == 1
    text = text.replace(anchor, (HELPERS % json.dumps(costs)).strip() + "\n" + anchor)
    text, n = re.subn(r'registerCustomComponent\("(5fs_br:(?:spellOf\w+|chainLightning|ghastlyShackles))", (\w+\.\w+)\)',
                      r'registerCustomComponent("\1", bookSpell(\2))', text)
    assert n == 14, n
    return text.encode("utf-8")

def main():
    source, done = zipfile.ZipFile(SRC), {"mana": 0, "names": 0, "script": 0, "books": 0}
    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as out:
        for pack_file in source.namelist():
            inner = zipfile.ZipFile(io.BytesIO(source.read(pack_file)))
            buf = io.BytesIO()
            with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
                for info in inner.infolist():
                    name, data = info.filename, inner.read(info)
                    if name == "ui/bars_hud.json":
                        data, done["mana"] = fix_mana(data), done["mana"] + 1
                    elif name == "manifest.json":
                        data = bump(data)
                    elif name == "scripts/imports.js":
                        data, done["script"] = patch_script(data), done["script"] + 1
                    elif name.startswith("texts/") and name.endswith(".lang"):
                        new = colour_names(data)
                        done["names"] += new != data
                        data = new
                    elif name.startswith("items/") and b'"5fs_br:spell_of_' in data:
                        doc = load(data)
                        if doc["minecraft:item"]["description"]["identifier"].startswith("5fs_br:spell_of_"):
                            del doc["minecraft:item"]["components"]["minecraft:durability"]
                            data, done["books"] = dump(doc), done["books"] + 1
                    z.writestr(name, data)
            out.writestr(pack_file, buf.getvalue())
    assert done == {"mana": 1, "names": 8, "script": 1, "books": 16}, done

main()
