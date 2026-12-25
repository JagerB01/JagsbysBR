"""Build Averoth BR 1.1.26 from 1.1.25: the mana bar plays the same white gain and loss animation as the other bars.

The bar already had the timing fields, but the script always sent "previous mana = current mana" and the
animated controls were missing, so there was never a difference to draw.
"""
import io, json, zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC, OUT = ROOT / "Averoth_BR_1.1.25.mcaddon", ROOT / "Averoth_BR_1.1.26.mcaddon"
OLD, NEW = "1.1.25", "1.1.26"

def animate_mana(data):
    doc = json.loads(data.decode("utf-8-sig"))
    def control(bar, name):
        box = doc[f"bar_{bar}"]["controls"][0][f"{bar}_bar"]["controls"][0]["container_image"]["controls"]
        return box[0][name]
    mana, armor = control("mana", "mana_bar_control"), control("armor", "armor_bar_control")
    assert mana["controls"] == []
    mana["controls"] = json.loads(json.dumps(armor["controls"]).replace("armor_bar_control", "mana_bar_control"))
    return json.dumps(doc, indent=2, ensure_ascii=False).encode()

TRAIL = """
// The mana the bar is animating from and to, in percent. A change animates once, then "from" catches up.
var manaTrail = /* @__PURE__ */ new Map();
function manaBefore(player, shown) {
  let id = player.id, trail = manaTrail.get(id);
  if (!trail) return manaTrail.set(id, { from: shown, to: shown }), shown;
  if (trail.to === shown) return trail.from;
  let next = { from: trail.to, to: shown };
  manaTrail.set(id, next);
  // A loss leaves a white trail a little longer than the bar itself takes to move.
  Ao.runTimeout(() => {
    if (manaTrail.get(id) !== next || !player.isValid) return;
    next.from = next.to, Dv.delete(id), Po(player);
  }, shown < next.from ? 15 : 10);
  return next.from;
}
// Shows a change that the display's rate limit held back.
function manaCatchUp(player, mana) {
  let trail = manaTrail.get(player.id);
  if (!trail) return;
  let max = Number(player.getDynamicProperty("5fs:maxMana"));
  max = Number.isFinite(max) ? Math.max(Math.round(max), Li) : Li;
  Math.round(Math.max(0, Math.min(mana, max)) / max * 100) !== trail.to && Po(player);
}
"""

def patch_script(text):
    for old, new in [
        ("\nfunction Po(e12) {\n", TRAIL + "function Po(e12) {\n"),
        ("C = Number.isFinite(v) ? Math.round(v) : m, z = u, E =", "C = Number.isFinite(v) ? Math.round(v) : m, z = manaBefore(e12, u), E ="),
        ("    let shown = Math.floor(mana * 100 + 1e-6);\n", "    manaCatchUp(player, mana);\n    let shown = Math.floor(mana * 100 + 1e-6);\n"),
        ("  sharedManaSent.delete(playerId);\n", "  sharedManaSent.delete(playerId), manaTrail.delete(playerId);\n"),
    ]:
        assert text.count(old) == 1, old
        text = text.replace(old, new)
    return text

def bump(data):
    def walk(node):
        if isinstance(node, dict):
            return {k: [1, 1, 26] if k == "version" and v == [1, 1, 25] else walk(v) for k, v in node.items()}
        return [walk(v) for v in node] if isinstance(node, list) else node
    return json.dumps(walk(json.loads(data.decode("utf-8-sig").replace(OLD, NEW))), indent=2, ensure_ascii=False).encode()

def main():
    source, done = zipfile.ZipFile(SRC), []
    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as out:
        for pack in source.namelist():
            inner, buf = zipfile.ZipFile(io.BytesIO(source.read(pack))), io.BytesIO()
            with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
                for info in inner.infolist():
                    name, data = info.filename, inner.read(info)
                    old = data
                    if name == "manifest.json":
                        data = bump(data)
                    elif name == "ui/bars_hud.json":
                        data = animate_mana(data)
                    elif name == "scripts/imports.js":
                        data = patch_script(data.decode("utf-8")).encode("utf-8")
                    if data != old:
                        done.append(f"{pack}/{name}")
                    z.writestr(name, data)
            out.writestr(pack, buf.getvalue())
    print("changed:", done)

main()
