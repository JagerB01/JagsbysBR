"""Build Averoth BR 1.1.48 from 1.1.47: what a lost Alterrealm run could not put back.

Myths and Magic puts a player's items back after a lost run. Bag contents are stored outside the inventory, so bags stay
closed during a run. Quest rewards wait until the run is over, because a lost run takes back experience and items.
The Talisman of the Fallen makes no grave in a run: the dungeon is removed, and the items come back anyway.
Use with Myths and Magic 1.0.47 and MineScape 1.6.139.
"""
import io, json, zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC, OUT = ROOT / "Averoth_BR_1.1.47.mcaddon", ROOT / "Averoth_BR_1.1.48.mcaddon"
OLD, NEW = "1.1.47", "1.1.48"
IN_RUN = 'hasTag("mm:exp_member")'

BOOK = [  # also applied to tools/quests/book.js
    ('''function brewClaim(player, quest) {
  if (!player.isValid || bqStatus(player, quest) !== "completed") return false;''',
     f'''function brewClaim(player, quest) {{
  if (!player.isValid || player.{IN_RUN} || bqStatus(player, quest) !== "completed") return false;'''),
    ('''function brewClaimAll(player) {
''', f'''// During an Alterrealm run rewards wait: a lost run takes back experience and items
bqSystem.afterEvents.scriptEventReceive.subscribe(({{ id, message }}) => {{
  let player = id === "mm:exp_done" && bqWorld.getAllPlayers().find((one) => one.id === message);
  player && Jr.get(player.id) && brewClaimAll(player);
}}, {{ namespaces: ["mm"] }});
function brewClaimAll(player) {{
  if (player.{IN_RUN}) return;
'''),
    ('''    if (pick === 12) return brewClaim(player, quest)''',
     f'''    if (pick === 12 && player.{IN_RUN}) return player.setActionBar("\\xA7cClaim rewards after your Alterrealm run.");
    if (pick === 12) return brewClaim(player, quest)'''),
]
SCRIPT = BOOK + [
    ('''    static itemTest(t) {
''', f'''    static itemTest(t) {{
      if (t.initiator?.{IN_RUN} || t.initiator?.hasTag("mm:exp_prepare")) return;
'''),
    ('''      }), It.afterEvents.playerLeave.subscribe((t) => {
        let a = Ye.heldBackpacks.get(t.playerId);''',
     '''      }), dF.afterEvents.scriptEventReceive.subscribe(({ id: t, message: a }) => {
        // About to enter the Alterrealm: an open bag is saved and closed first
        let i = t === "mm:exp_sync" && Ye.heldBackpacks.get(a);
        i && It.getEntity(a)?.hasTag("mm:exp_prepare") && (i.inGameEntity?.isValid && yt.saveToStructure(i), yt.removeFromWorld(i));
      }, { namespaces: ["mm"] }), It.afterEvents.playerLeave.subscribe((t) => {
        let a = Ye.heldBackpacks.get(t.playerId);'''),
    ('''  if (dA() || !en(t, "talisman_the_fallen") || FH(t)) return;''',
     f'''  if (t.{IN_RUN} || dA() || !en(t, "talisman_the_fallen") || FH(t)) return;'''),
    ('''  if (!en(t, "talisman_the_fallen") || dA()) return;''',
     f'''  if (t.{IN_RUN} || !en(t, "talisman_the_fallen") || dA()) return;'''),
]


def swap(text, pairs):
    for old, new in pairs:
        assert text.count(old) == 1, old
        text = text.replace(old, new)
    return text


def manifest(data):
    doc = json.loads(data.decode("utf-8-sig"))
    text, was = doc["format_version"] >= 3, [int(x) for x in OLD.split(".")]

    def walk(node):
        if isinstance(node, dict):
            return {k: (NEW if text else [int(x) for x in NEW.split(".")]) if k == "version" and v in (OLD, was)
                    else walk(v) for k, v in node.items()}
        if isinstance(node, list):
            return [walk(v) for v in node]
        return node.replace(OLD, NEW) if isinstance(node, str) else node

    doc = walk(doc)
    if text:  # format 3 refuses versions written as lists
        assert all(isinstance(p["version"], str) for p in (doc["header"], *doc["modules"], *doc.get("dependencies", [])))
    return json.dumps(doc, ensure_ascii=False, indent=2).encode()


def main():
    source = zipfile.ZipFile(SRC)
    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_STORED) as out:
        for pack in source.namelist():
            inner, buf = zipfile.ZipFile(io.BytesIO(source.read(pack))), io.BytesIO()
            with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
                for name in inner.namelist():
                    data = inner.read(name)
                    if name == "manifest.json":
                        data = manifest(data)
                    elif pack == "BR_BP.mcpack" and name == "scripts/imports.js":
                        data = swap(data.decode(), SCRIPT).encode()
                    z.writestr(name, data)
            out.writestr(pack, buf.getvalue())
    book = ROOT / "tools/quests/book.js"
    if IN_RUN not in book.read_text():
        book.write_text(swap(book.read_text(), BOOK))


if __name__ == "__main__":
    main()
