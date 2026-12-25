"""Build Averoth BR 1.1.29 from 1.1.28: Myths and Magic armour in BR's armour system.

Adds armour values, toughness, the armour bar and tooltips for Azsilva, Aetherium and Requiem
(item IDs mm:azsilva_*, mm:awakened_azsilva_* and mm:demon_*), the intrinsic enchantments
Attunement and Dominion, and takes the armour bar's full mark from 31 to 36.
"""
import io, json, zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC, OUT = ROOT / "Averoth_BR_1.1.28.mcaddon", ROOT / "Averoth_BR_1.1.29.mcaddon"
PIECES = [("helmet", "Head"), ("chestplate", "Chest"), ("leggings", "Legs"), ("boots", "Feet")]
# item: intrinsic, armour the Myths and Magic item gives, armour wanted, toughness per piece, extra tooltip line
SETS = {
    "azsilva": (None, (2, 7, 5, 2), (2, 7, 5, 2), 0.5, "Mana Regeneration: §f+20%"),
    "awakened_azsilva": ("Attunement", (3, 8, 6, 3), (3, 8, 6, 3), 1.5, "Mana Regeneration: §f+33%"),
    "demon": ("Dominion", (3, 8, 6, 3), (5, 15, 11, 5), 6, None),
}

armour, gear = {}, {}
for name, (intrinsic, native, wanted, toughness, extra) in SETS.items():
    for i, (piece, slot) in enumerate(PIECES):
        item = f"mm:{name}_{piece}"
        armour[item] = {"native": native[i], "armor": wanted[i], "toughness": toughness}
        if extra:
            armour[item]["extra"] = extra
        if intrinsic:
            gear[item] = {"name": intrinsic, "slot": slot}
numbers = {item: a["armor"] for item, a in armour.items()}

HELPERS = r'''
// Attunement, from Aetherium armour: Myths & Magic charges the ward as spells are cast and reports
// it here. BR takes it off after the armour maths, so it is worth the same against every hit.
const attunementWards = /* @__PURE__ */ new Map();
brClock.afterEvents.scriptEventReceive.subscribe(({ id: id2, message }) => {
  if (id2 !== "msfm:arcane_ward") return;
  try {
    const ward = JSON.parse(message);
    if (ward.current > 0) attunementWards.set(ward.player, { current: ward.current, expires: ward.expires, used: -Infinity });
    else attunementWards.delete(ward.player);
  } catch {
  }
});
brWorld.afterEvents.playerLeave.subscribe(({ playerId }) => attunementWards.delete(playerId));
const notAttacks = /* @__PURE__ */ new Set(["fall", "fireTick", "wither", "thorns"]);
function isAttack(player2, source) {
  const attacker = source.damagingEntity ?? source.damagingProjectile;
  return !!attacker && attacker.id !== player2.id && !notAttacks.has(source.cause);
}
// One charge covers one hit. Myths & Magic clears it a tick later, once the hit is confirmed.
function wardFactor(player2, source, level) {
  const ward = attunementWards.get(player2.id), now = brClock.currentTick;
  if (!ward || !level || now >= ward.expires || now - ward.used < 2 || !isAttack(player2, source)) return 1;
  ward.used = now;
  return 1 - Math.min(ward.current, level * 5) / 100;
}
// Dominion, from Requiem armour: 10% less damage per level from attacks and anything armour stops.
function intrinsicDefense(player2, source, armorApplies) {
  const levels = intrinsicLevels(player2);
  let factor = wardFactor(player2, source, levels.Attunement);
  if (levels.Dominion && (armorApplies || isAttack(player2, source))) factor *= 1 - levels.Dominion * 0.1;
  return factor;
}
'''

def js(value):
    return json.dumps(value, ensure_ascii=True)

EDITS = [
    # armour bar and tooltip numbers
    ("var Iv = 31;", "var Iv = 36;"),
    ("pCe = { ", "pCe = { " + js(numbers)[1:-1] + ", "),
    ("  vg = { ", "  vg = { " + js(numbers)[1:-1] + ", "),
    ("const endArmor = {", "const endArmor = {" + js(armour)[1:-1] + ", "),
    ("// Eternal End is a marketplace add-on, so its armour is adjusted here instead of in its files.\n",
     "// Eternal End is a marketplace add-on, so its armour is adjusted here instead of in its files.\n// Myths & Magic armour is here too, for the toughness its items cannot carry.\n"),
    ("(?:Shatterpoint|Momentum|Siphon|Finesse|Potency) I|Levitation Reduction: .*",
     "(?:Shatterpoint|Momentum|Siphon|Finesse|Potency|Attunement|Dominion) I|(?:Levitation Reduction|Mana Regeneration): .*"),
    # intrinsic enchantments
    ("const intrinsicGear = { ", "const intrinsicGear = { " + js(gear)[1:-1] + ", "),
    ("Siphon: 0, Finesse: 0, Potency: 0 };", "Siphon: 0, Finesse: 0, Potency: 0, Attunement: 0, Dominion: 0 };"),
    ("function intrinsicLore(item, lines) {", HELPERS.strip() + "\nfunction intrinsicLore(item, lines) {"),
    ("    event.damage *= potencyBlast.scale;\n}",
     '    event.damage *= potencyBlast.scale;\n  else if (!shot && (source.cause === "entityAttack" || source.cause === "maceSmash"))\n    event.damage *= 1 + 0.15 * intrinsicLevels(attacker).Dominion;\n}'),
    ("f = this.calculateInitialDamage(i.cause, g, p, d);\n",
     "f = this.calculateInitialDamage(i.cause, g, p, d);\n    f *= intrinsicDefense(n, i, Ze.physical.includes(i.cause));\n"),
    # tell Myths & Magic about each successful book cast, which charges the ward
    ("  casts?.length && (casts.shift(), bookTakeRunes(player, id));",
     '  casts?.length && (casts.shift(), bookTakeRunes(player, id), bq.sendScriptEvent("mm:spell_cast", player.id));'),
    # Requiem armour is meant to wear out, so Ancient Bark stops at the three repairs the tooltip shows
    ("if (!u || !m || y3e.has(String(u.typeId).toLowerCase())",
     'if (!u || !m || u.typeId.startsWith("mm:demon_") && (u.getDynamicProperty("repairCount") ?? 0) >= 3 || y3e.has(String(u.typeId).toLowerCase())'),
]

def patch_script(data):
    text = data.decode("utf-8")
    for old, new in EDITS:
        assert text.count(old) == 1, (text.count(old), old)
        text = text.replace(old, new)
    return text.encode("utf-8")

def bump(data):
    def walk(node):
        if isinstance(node, dict):
            return {k: [1, 1, 29] if k == "version" and v == [1, 1, 28] else walk(v) for k, v in node.items()}
        return [walk(v) for v in node] if isinstance(node, list) else node
    return json.dumps(walk(json.loads(data.decode("utf-8-sig").replace("1.1.28", "1.1.29"))), indent=2, ensure_ascii=False).encode()

def main():
    source, done = zipfile.ZipFile(SRC), {"script": 0, "manifest": 0}
    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as out:
        for pack in source.namelist():
            inner, buf = zipfile.ZipFile(io.BytesIO(source.read(pack))), io.BytesIO()
            with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
                for info in inner.infolist():
                    name, data = info.filename, inner.read(info)
                    if name == "manifest.json":
                        data, done["manifest"] = bump(data), done["manifest"] + 1
                    elif name == "scripts/imports.js":
                        data, done["script"] = patch_script(data), done["script"] + 1
                    z.writestr(name, data)
            out.writestr(pack, buf.getvalue())
    assert done == {"script": 1, "manifest": 3}, done

main()
