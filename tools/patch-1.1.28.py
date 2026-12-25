"""Build Averoth BR 1.1.28 from 1.1.27: Eternal End armour in BR's armour system.

Adds the armour values, armour bar and tooltips for Enderite, Ametrine and Shulker armour (and
Cloud Boots on the bar), and the intrinsic enchantments Siphon (label only, Eternal End heals),
Finesse and Potency.
"""
import io, json, re, zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC, OUT = ROOT / "Averoth_BR_1.1.27.mcaddon", ROOT / "Averoth_BR_1.1.28.mcaddon"
PIECES = [("helmet", "Head"), ("chestplate", "Chest"), ("leggings", "Legs"), ("boots", "Feet")]
# set: intrinsic, armour Eternal End's own items give, armour wanted, toughness per piece, extra tooltip line
SETS = {
    "enderite": ("Siphon", (3, 8, 6, 3), (4, 9, 7, 4), 3, None),
    "ametrine": ("Finesse", (3, 8, 6, 3), (3, 9, 7, 3), 3, None),
    "shulker": ("Potency", (2, 6, 5, 2), (2, 6, 5, 2), 1, "Levitation Reduction: §f25%"),
}

armour, gear = {}, {}
for name, (intrinsic, native, wanted, toughness, extra) in SETS.items():
    for i, (piece, slot) in enumerate(PIECES):
        item = f"panascais_end:{name}_{piece}"
        armour[item] = {"native": native[i], "armor": wanted[i], "toughness": toughness, "name": f"{name} {piece}".title()}
        if extra:
            armour[item]["extra"] = extra
        gear[item] = {"name": intrinsic, "slot": slot}
armour["panascais_end:cloud_boots"] = {"native": 2, "armor": 2, "toughness": 0}
bar = {item: a["armor"] for item, a in armour.items()}
tip = {item: a["armor"] for item, a in armour.items() if "name" in a}

HELPERS = r'''
// Eternal End is a marketplace add-on, so its armour is adjusted here instead of in its files.
// native: armour its own items already give (Bedrock items cannot carry toughness). armor and
// toughness: the totals the piece should count for.
const endArmor = %s;
const endArmorNames = new Set(Object.values(endArmor).map((a) => a.name).filter(Boolean));
// Eternal End writes its stats into the item name. Replace that with the plain name so BR's lines
// below it read like any other armour. Names given at an anvil are kept.
function endArmorName(item) {
  const name = endArmor[item.typeId]?.name;
  if (!name) return false;
  const current = item.nameTag;
  if (current && !endArmorNames.has(current.replace(/\xA7./g, ""))) return false;
  let enchanted = false;
  try {
    enchanted = item.getComponent("minecraft:enchantable")?.getEnchantments().length > 0;
  } catch {
  }
  const wanted = (enchanted ? "\xA7r\xA7b" : "\xA7r\xA7f") + name;
  if (current === wanted) return false;
  item.nameTag = wanted;
  return true;
}
// Potency, from Shulker armour: 5%% spell damage and 10%% spell effect duration per level.
// Myths & Magic applies the same rule to its spells.
function potencyLevel(player2) {
  try {
    return intrinsicLevels(player2).Potency;
  } catch {
    return 0;
  }
}
function potencyDamage(player2, damage) {
  return damage * (1 + potencyLevel(player2) * 0.05);
}
function potencyTime(player2, time) {
  return Math.round(time * (1 + potencyLevel(player2) * 0.1));
}
// Raging Fury's blast damage comes from the game, so it is raised as it lands.
let potencyBlast;
function markPotencyBlast(player2) {
  const level = potencyLevel(player2);
  potencyBlast = level ? { id: player2.id, until: brClock.currentTick + 1, scale: 1 + level * 0.05 } : void 0;
}
// Projectiles that belong to spells, so they are not ranged weapon damage.
const spellShots = /* @__PURE__ */ new Set(["5fs_br:icicle", "5fs_br:mana_sword", "5fs_br:raging_fury_meteor", "5fs_br:frostbite_projectile", "5fs_br:shrinkify_wand_bolt", "mm:spark", "mm:hellfire", "mm:giant_snowball", "mm:meteorite", "mm:cluster_projectile", "mm:debris"]);
const directHits = /* @__PURE__ */ new Set(["entityAttack", "projectile", "maceSmash", "ramAttack", "sonicBoom"]);
// Finesse dodges hits aimed by an attacker. Poison and wither also report as magic but have no
// attacker. Bosses from add-ons deal their slams as explosions; vanilla explosions do not count.
function canDodge(source, attacker) {
  if (directHits.has(source.cause)) return true;
  if (!attacker) return false;
  return source.cause === "magic" || source.cause === "entityExplosion" && attacker.typeId !== "minecraft:player" && !attacker.typeId.startsWith("minecraft:");
}
function dodgeVisual(player2) {
  if (!player2.isValid) return;
  try {
    const p = player2.location;
    player2.dimension.spawnParticle("5fs_br:finesse_dodge", { x: p.x, y: p.y + 1, z: p.z });
    player2.dimension.playSound("wind_charge.burst", p, { volume: 0.6, pitch: 1.7 });
  } catch {
  }
}
function intrinsicHurt(event) {
  const source = event.damageSource, victim = event.hurtEntity;
  if (event.cancel || !(event.damage > 0) || !victim?.isValid) return;
  const shot = source.damagingProjectile?.isValid ? source.damagingProjectile : void 0;
  let attacker = source.damagingEntity;
  if ((!attacker || attacker.id === shot?.id) && shot) attacker = shot.getComponent("minecraft:projectile")?.owner;
  if (!attacker?.isValid) attacker = void 0;
  if (attacker?.id === victim.id) return;
  if (victim.typeId === "minecraft:player" && canDodge(source, attacker)) {
    const dodge = intrinsicLevels(victim).Finesse;
    if (dodge && Math.random() < dodge * 0.05) {
      event.cancel = true;
      brClock.run(() => dodgeVisual(victim));
      return;
    }
  }
  if (secondaryDepth || attacker?.typeId !== "minecraft:player") return;
  if (source.cause === "projectile") {
    if (!spellShots.has(shot?.typeId)) event.damage *= 1 + 0.075 * intrinsicLevels(attacker).Finesse;
    else if (shot.typeId === "5fs_br:icicle") event.damage = potencyDamage(attacker, event.damage);
  } else if (source.cause === "entityExplosion" && potencyBlast?.id === attacker.id && brClock.currentTick <= potencyBlast.until)
    event.damage *= potencyBlast.scale;
}
'''

def js(value):
    return json.dumps(value, ensure_ascii=True)

EDITS = [
    # armour bar and tooltip numbers
    ('pCe = { "5fs_br:obsidian_helmet"', "pCe = { " + js(bar)[1:-1] + ', "5fs_br:obsidian_helmet"', 1),
    ('  vg = { "minecraft:leather_helmet": 1,', "  vg = { " + js(tip)[1:-1] + ', "minecraft:leather_helmet": 1,', 1),
    # damage: count the piece's own armour as already applied, then add the difference
    ("w && (o.armor += w.armor, o.toughness += w.toughness);",
     "w && (o.armor += w.armor, o.toughness += w.toughness);\n      let end = endArmor[h.typeId];\n      end && (u = true, o.armor += end.native, l.armor += end.armor - end.native, l.toughness += end.toughness);", 1),
    # tooltips
    ("(?:Shatterpoint|Momentum) I$/", "(?:(?:Shatterpoint|Momentum|Siphon|Finesse|Potency) I|Levitation Reduction: .*)$/", 1),
    ('  if (name) lines.push("\\xA7r\\xA77" + name + " I");\n',
     '  if (name) lines.push("\\xA7r\\xA77" + name + " I");\n  const extra = endArmor[item.typeId]?.extra;\n  if (extra) lines.push("\\xA7r\\xA77" + extra);\n', 1),
    ("intrinsicLore(a, r);", "intrinsicLore(a, r);\n  const named = endArmorName(a);", 1),
    ("hc(d, o) || (l.setLore(o), e12.setItem(t, a));", "hc(d, o) && !named || (l.setLore(o), e12.setItem(t, a));", 1),
    ("hc(l, o) || (a.setLore(o), e12.setItem(t, a));", "hc(l, o) && !named || (a.setLore(o), e12.setItem(t, a));", 1),
    ("intrinsicLore(l, u);", "intrinsicLore(l, u);\n          const named = endArmorName(l);", 1),
    ("hc(p, _) || (g.setLore(_), r.setEquipment(o, l));", "hc(p, _) && !named || (g.setLore(_), r.setEquipment(o, l));", 1),
    ("hc(g, _) || (l.setLore(_), r.setEquipment(o, l));", "hc(g, _) && !named || (l.setLore(_), r.setEquipment(o, l));", 1),
    # intrinsic enchantments
    ("const intrinsicGear = { ", "const intrinsicGear = { " + js(gear)[1:-1] + ", ", 1),
    ("levels = { Shatterpoint: 0, Momentum: 0 };", "levels = { Shatterpoint: 0, Momentum: 0, Siphon: 0, Finesse: 0, Potency: 0 };", 1),
    ("brWorld.beforeEvents.entityHurt.subscribe(brCombat.before);",
     "brWorld.beforeEvents.entityHurt.subscribe(intrinsicHurt);\nbrWorld.beforeEvents.entityHurt.subscribe(brCombat.before);", 1),
    ("function intrinsicLore(item, lines) {", HELPERS.strip() % js(armour) + "\nfunction intrinsicLore(item, lines) {", 1),
    # Potency on each BR spell
    ("let We = Math.max(1, Math.round(be));", "let We = potencyDamage(g, Math.max(1, Math.round(be)));", 1),
    ("let We = 100, $e = 1, xt = 8 / We,", "let We = potencyTime(g, 100), $e = 1, xt = 8 / 100,", 1),
    ('g.applyDamage(r, { cause: "magic", damagingEntity: a });', 'g.applyDamage(potencyDamage(a, r), { cause: "magic", damagingEntity: a });', 1),
    ("o = 10, l = 9, d = 200, u = 40;", "o = 10, l = 9, d = potencyTime(a, 200), u = 40;", 1),
    ("f.addEffect?.(w.id, w.dur,", "f.addEffect?.(w.id, potencyTime(a, w.dur),", 1),
    ('f = "5fs_br:waypoint", b = 30, h = 500,', 'f = "5fs_br:waypoint", b = potencyTime(t, 30), h = 500,', 1),
    ("m = 3e4, _ = 1, { source: g, itemStack: p } = e12;", "m = potencyTime(e12.source, 3e4), _ = 1, { source: g, itemStack: p } = e12;", 1),
    ("let i = t.dimension, n = 5e3,", "let i = t.dimension, n = potencyTime(t, 5e3),", 1),
    ("  try {\n    e12.createExplosion(a, kt.EXPLOSION_POWER,", "  markPotencyBlast(t);\n  try {\n    e12.createExplosion(a, kt.EXPLOSION_POWER,", 1),
    ("let w = 120, y = 1, q = 3.5,", "let w = potencyTime(t, 120), y = 1, q = 3.5,", 1),
    ('"minecraft:slowness", 140,', '"minecraft:slowness", potencyTime(t, 140),', 1),
    ('"minecraft:weakness", 140,', '"minecraft:weakness", potencyTime(t, 140),', 1),
    ('"minecraft:mining_fatigue", 140,', '"minecraft:mining_fatigue", potencyTime(t, 140),', 1),
    ("let p = 200, f = 5, b = 12,", "let p = potencyTime(t, 200), f = 5, b = 12,", 1),
    ('$.addEffect("minecraft:slowness", w * 20,', '$.addEffect("minecraft:slowness", potencyTime(t, w * 20),', 1),
    ('$.addEffect("minecraft:weakness", w * 20,', '$.addEffect("minecraft:weakness", potencyTime(t, w * 20),', 1),
    ("s = 10, o = 500, l = 8, d = 1, u = 10,", "s = potencyTime(t, 10), o = 500, l = 8, d = potencyDamage(t, 1), u = potencyTime(t, 10),", 1),
    ("C = 1.4, S = 4, z = 5, E = 80,", "C = 1.4, S = 4, z = potencyDamage(t, 5), E = 80,", 1),
]

def patch_script(data):
    text = data.decode("utf-8")
    for old, new, count in EDITS:
        assert text.count(old) == count, (text.count(old), old)
        text = text.replace(old, new)
    return text.encode("utf-8")

def dodge_particle(burst):
    doc = json.loads(burst)
    effect = doc["particle_effect"]
    effect["description"]["identifier"] = "5fs_br:finesse_dodge"
    parts = effect["components"]
    parts["minecraft:emitter_rate_instant"]["num_particles"] = 14
    parts["minecraft:emitter_shape_sphere"]["radius"] = 0.5
    parts["minecraft:particle_initial_speed"] = "math.random(1.5,3)"
    parts["minecraft:particle_motion_dynamic"]["linear_acceleration"] = [0, 2, 0]
    parts["minecraft:particle_appearance_tinting"]["color"] = [1, 0.5, 0.15, 1]
    return json.dumps(doc, indent=2).encode()

def bump(data):
    def walk(node):
        if isinstance(node, dict):
            return {k: [1, 1, 28] if k == "version" and v == [1, 1, 27] else walk(v) for k, v in node.items()}
        return [walk(v) for v in node] if isinstance(node, list) else node
    return json.dumps(walk(json.loads(data.decode("utf-8-sig").replace("1.1.27", "1.1.28"))), indent=2, ensure_ascii=False).encode()

def main():
    source, done = zipfile.ZipFile(SRC), {"script": 0, "particle": 0, "manifest": 0}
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
                    elif name == "particles/shard_burst.particle.json":
                        z.writestr("particles/finesse_dodge.particle.json", dodge_particle(data))
                        done["particle"] += 1
                    z.writestr(name, data)
            out.writestr(pack, buf.getvalue())
    assert done == {"script": 1, "particle": 1, "manifest": 3}, done

main()
