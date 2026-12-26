"""Build Averoth BR 1.1.33 from 1.1.32: Dominion raises melee, ranged and magic damage alike.

BR's hurt event adds the bonus to every attack credited to the wearer, including Myths and Magic
spells. Explosions are the exception, because TNT reports the same way: BR marks its own spell
blasts and Myths and Magic 1.0.37 raises its own.
"""
import io, json, zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC, OUT = ROOT / "Averoth_BR_1.1.32.mcaddon", ROOT / "Averoth_BR_1.1.33.mcaddon"
EDITS = [
    ("""  const level = potencyLevel(player2);
  potencyBlast = level ? { id: player2.id, until: brClock.currentTick + 1, scale: 1 + level * 0.05 } : void 0;""",
     """  const scale = potencyDamage(player2, 1) * dominionDamage(player2);
  potencyBlast = scale > 1 ? { id: player2.id, until: brClock.currentTick + 1, scale } : void 0;"""),
    ("""// Raging Fury's blast damage comes from the game, so it is raised as it lands.
""", """// Dominion, from Requiem armour: 15% more melee, ranged and magic damage per level.
function dominionDamage(player2) {
  try {
    return 1 + intrinsicLevels(player2).Dominion * 0.15;
  } catch {
    return 1;
  }
}
// Hits that are not an attack by the wearer. Only explosions from a shot count, because TNT reports
// the same way as a spell: BR marks its own spell blasts and Myths & Magic raises its own.
const dominionSkips = /* @__PURE__ */ new Set(["entityExplosion", "blockExplosion", "thorns", "fireTick", "override", "selfDestruct", "suicide", "void"]);
// Raging Fury's blast damage comes from the game, so it is raised as it lands.
"""),
    ("""  } else if (source.cause === "entityExplosion" && potencyBlast?.id === attacker.id && brClock.currentTick <= potencyBlast.until)
    event.damage *= potencyBlast.scale;
  else if (!shot && (source.cause === "entityAttack" || source.cause === "maceSmash"))
    event.damage *= 1 + 0.15 * intrinsicLevels(attacker).Dominion;
}""", """  }
  if (source.cause === "entityExplosion" && potencyBlast?.id === attacker.id && brClock.currentTick <= potencyBlast.until)
    event.damage *= potencyBlast.scale;
  else if (shot && source.cause === "entityExplosion" || !dominionSkips.has(source.cause))
    event.damage *= dominionDamage(attacker);
}"""),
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
            return {k: [1, 1, 33] if k == "version" and v == [1, 1, 32] else walk(v) for k, v in node.items()}
        return [walk(v) for v in node] if isinstance(node, list) else node
    return json.dumps(walk(json.loads(data.decode("utf-8-sig").replace("1.1.32", "1.1.33"))), indent=2, ensure_ascii=False).encode()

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
