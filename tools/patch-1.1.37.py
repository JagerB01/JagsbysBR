"""Build Averoth BR 1.1.37 from 1.1.36.

Spell books work with MineScape's Magic skill: every successful cast is reported with the mana it
really cost, spell damage is marked as a spell's, and the Runic Thrift perk can keep the runes.
Without MineScape nothing listens and nothing changes.
"""
import io, json, zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC, OUT = ROOT / "Averoth_BR_1.1.36.mcaddon", ROOT / "Averoth_BR_1.1.37.mcaddon"

HELPERS = '''// MineScape's Magic skill. A tag on the caster marks damage as a spell's: every pack can see it while
// the hurt event runs, which a script event could not promise.
var mysterySpells = { spellOfRagingFuryPlus: "raging_fury", spellOfRagingFuryMinus: "raging_fury", ghastlyShackles: "ghastly_shackles", spellOfHailstorm: "hailstorm", spellOfSight: "sight", spellOfBlazingInferno: "blazing_inferno", chainLightning: "chain_lightning", spellOfTransformation: "transformation", spellOfVoidwalking: "voidwalking", spellOfBunkering: "bunkering", spellOfDestruction: "destruction", spellOfRepositioning: "repositioning", spellOfBladeworks: "bladeworks" };
var mysteryRolls = /* @__PURE__ */ new Map();
function spellStrike(player, hit) {
  let tagged = false;
  try {
    tagged = player.addTag("minescape:spell");
  } catch {
  }
  try {
    return hit();
  } finally {
    if (tagged) try {
      player.removeTag("minescape:spell");
    } catch {
    }
  }
}
// An explosion's hits may land a tick later, so this mark stays a little longer.
function markSpellBlast(player) {
  try {
    player.addTag("minescape:spell_blast");
  } catch {
    return;
  }
  bq.runTimeout(() => {
    try {
      player.removeTag("minescape:spell_blast");
    } catch {
    }
  }, 2);
}
function bookMana(player) {
  return Number(player.getDynamicProperty("5fs:mana")) || 0;
}
function reportSpell(player, name, mana) {
  if (!name || player.getGameMode() === FY.Creative) return;
  bq.sendScriptEvent("msfm:magic_cast", JSON.stringify({ playerId: player.id, id: `5fs_br:${name}`, mana: Math.round(Math.max(0, mana) * 100) / 100 }));
}
'''

EDITS = [
    ('function bookHeld(player) {', HELPERS + 'function bookHeld(player) {'),
    ('  let cost = bookCosts[id];\n  if (!cost || player.getGameMode() === FY.Creative) return;\n',
     '  let cost = bookCosts[id];\n  if (!cost || player.getGameMode() === FY.Creative) return;\n'
     '  // Runic Thrift, from MineScape: a 25% chance to keep the runes.\n'
     '  if (player.hasTag("minescape:runic_thrift") && Math.random() < 0.25) return void bq.sendScriptEvent("msfm:magic_cast", JSON.stringify({ playerId: player.id, thrift: true }));\n'),
    ('  casts?.length && (casts.shift(), bookTakeRunes(player, id), bq.sendScriptEvent("mm:spell_cast", player.id));',
     '  if (!casts?.length) return;\n  let before = casts.shift().mana;\n'
     '  bookTakeRunes(player, id), bq.sendScriptEvent("mm:spell_cast", player.id);\n'
     '  // Mysteries counts as the spell it rolled, and only when that spell worked.\n'
     '  let name = id === "5fs_br:spell_of_mysteries" ? mysterySpells[mysteryRolls.get(player.id)] : id.replace("5fs_br:spell_of_", "").replace(/_[+-]$/, "");\n'
     '  reportSpell(player, name, before - bookMana(player));'),
    ('casts = bookPending.get(key) ?? [], token = {};', 'casts = bookPending.get(key) ?? [], token = { mana: bookMana(player) };'),
    # Exhaustion and Trickery drain while held, so they report as they drain.
    ('        let p = Math.max(0, m - s);\n        a.setDynamicProperty("5fs:mana", p);\n',
     '        let p = Math.max(0, m - s);\n        a.setDynamicProperty("5fs:mana", p), reportSpell(a, "exhaustion", m - p);\n'),
    ('        a.setDynamicProperty("5fs:mana", Math.max(0, l - s));\n', '        a.setDynamicProperty("5fs:mana", Math.max(0, l - s)), reportSpell(a, "trickery", Math.min(l, s));\n'),
    ('            g.applyDamage(potencyDamage(a, r), { cause: "magic", damagingEntity: a });', '            spellStrike(a, () => g.applyDamage(potencyDamage(a, r), { cause: "magic", damagingEntity: a }));'),
    ('          H.applyDamage(We, { cause: "magic", damagingEntity: g });', '          spellStrike(g, () => H.applyDamage(We, { cause: "magic", damagingEntity: g }));'),
    ('  markPotencyBlast(t);\n  try {\n    e12.createExplosion', '  markPotencyBlast(t), markSpellBlast(t);\n  try {\n    e12.createExplosion'),
    ('      r.applyDamage(kt.BONUS_DAMAGE, { cause: "entityExplosion", damagingEntity: t });', '      spellStrike(t, () => r.applyDamage(kt.BONUS_DAMAGE, { cause: "entityExplosion", damagingEntity: t }));'),
    ('          S.applyDamage(d, { cause: "fire", damagingEntity: t });', '          spellStrike(t, () => S.applyDamage(d, { cause: "fire", damagingEntity: t }));'),
    ('            secondaryDamage(Z.target, ne, { cause: "entityAttack", damagingEntity: t }), H(Z.target)', '            spellStrike(t, () => secondaryDamage(Z.target, ne, { cause: "entityAttack", damagingEntity: t })), H(Z.target)'),
    ('      try {\n        await o.onUse(e12);\n      } catch {\n      }\n    }\n    ca(t, a.typeId);',
     '      mysteryRolls.set(t.id, s);\n      try {\n        await o.onUse(e12);\n      } catch {\n      }\n      mysteryRolls.delete(t.id);\n    }\n    ca(t, a.typeId);'),
    ('bookCasting.delete(playerId), bookLocked.delete(playerId);\n', 'bookCasting.delete(playerId), bookLocked.delete(playerId), mysteryRolls.delete(playerId);\n'),
]

def patch_script(data):
    text = data.decode("utf-8")
    for old, new in EDITS:
        assert text.count(old) == 1, (text.count(old), old[:90])
        text = text.replace(old, new)
    return text.encode("utf-8")

def bump(data):
    def walk(node):
        if isinstance(node, dict):
            return {k: [1, 1, 37] if k == "version" and v == [1, 1, 36] else walk(v) for k, v in node.items()}
        return [walk(v) for v in node] if isinstance(node, list) else node
    return json.dumps(walk(json.loads(data.decode("utf-8-sig").replace("1.1.36", "1.1.37"))), indent=2, ensure_ascii=False).encode()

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

if __name__ == "__main__":
    main()
