"""Build Averoth BR 1.1.19 (rune copying, and shared mana for Myths and Magic spells) from the 1.1.18 mcaddon."""
import io, json, re, zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "Averoth_BR_1.1.18.mcaddon"
OUT = ROOT / "Averoth_BR_1.1.19.mcaddon"
OLD, NEW = (1, 1, 18), (1, 1, 19)
RUNES = ("beasts blades decay earth eternity flame frost growth knowledge light "
         "shadows shields souls storms tides venom void").split()

# Other packs cannot read BR's saved player data, so mana goes through scoreboards (x100).
# "5fs_br.mana" is what a player has. Another pack adds what it spends to "5fs_br.spend".
BRIDGE = '''
var sharedManaSent = /* @__PURE__ */ new Map();
function sharedManaBoard(id) {
  return xr.scoreboard.getObjective(id) ?? xr.scoreboard.addObjective(id, id);
}
Ao.runInterval(() => {
  let manaBoard = sharedManaBoard("5fs_br.mana"), spendBoard = sharedManaBoard("5fs_br.spend");
  for (let player of lt()) try {
    let mana = Number(player.getDynamicProperty("5fs:mana"));
    if (player.getDynamicProperty("5fs:mana") === void 0 || !Number.isFinite(mana)) continue;
    let spent = spendBoard.hasParticipant(player) ? spendBoard.getScore(player) ?? 0 : 0;
    if (spent !== 0) {
      let max = Math.max(Number(player.getDynamicProperty("5fs:maxMana")) || 0, Li, mana);
      mana = Math.min(max, Math.max(0, mana - spent / 100));
      player.setDynamicProperty("5fs:mana", mana), spendBoard.setScore(player, 0);
      try {
        Po(player);
      } catch {
      }
    }
    let shown = Math.floor(mana * 100 + 1e-6);
    (spent !== 0 || sharedManaSent.get(player.id) !== shown || !manaBoard.hasParticipant(player)) && (manaBoard.setScore(player, shown), sharedManaSent.set(player.id, shown));
  } catch (error) {
    console.warn("shared mana error:", player?.name, error);
  }
}, 1);
xr.afterEvents.playerLeave.subscribe(({ playerId }) => {
  sharedManaSent.delete(playerId);
});
'''

def load(data):
    return json.loads(data.decode("utf-8-sig"))

def dump(obj):
    return json.dumps(obj, indent=2, ensure_ascii=False).encode()

def script(text):
    anchor = "\n}, aW);\nfunction Po(e12) {\n"
    assert text.count(anchor) == 1
    return text.replace(anchor, "\n}, aW);" + BRIDGE + "function Po(e12) {\n")

def copy_recipe(rune):
    item = f"5fs_br:rune_of_{rune}"
    return dump({"format_version": "1.20.80", "minecraft:recipe_shaped": {
        "description": {"identifier": f"5fs_br:copy_rune_of_{rune}"},
        "tags": ["runetable"],
        "key": {"S": {"item": "minecraft:stone"}, "L": {"item": "minecraft:lapis_lazuli"}, "R": {"item": item}},
        "pattern": ["SLS", " R ", "S S"],
        "result": {"item": item, "count": 4},
        "unlock": {"context": "AlwaysUnlocked"}}})

def bump(data):
    def walk(node):
        if isinstance(node, dict):
            return {k: (list(NEW) if k == "version" and v == list(OLD)
                        else ".".join(map(str, NEW)) if k == "version" and v == ".".join(map(str, OLD))
                        else walk(v)) for k, v in node.items()}
        return [walk(v) for v in node] if isinstance(node, list) else node
    return dump(walk(load(data)))

def main():
    source = zipfile.ZipFile(SRC)
    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as out:
        for pack_file in source.namelist():
            inner = zipfile.ZipFile(io.BytesIO(source.read(pack_file)))
            buf = io.BytesIO()
            with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
                for info in inner.infolist():
                    data = inner.read(info)
                    if pack_file == "BR_BP.mcpack" and info.filename == "scripts/imports.js":
                        data = script(data.decode()).encode()
                    if info.filename == "manifest.json":
                        data = bump(data)
                    z.writestr(info.filename, data)
                if pack_file == "BR_BP.mcpack":
                    for rune in RUNES:
                        z.writestr(f"recipes/rune_table/runes/copy_rune_of_{rune}.json", copy_recipe(rune))
            out.writestr(pack_file, buf.getvalue())
    print(OUT.stat().st_size)

main()
