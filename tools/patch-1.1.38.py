"""Build Averoth BR 1.1.38 from 1.1.37.

Magic skill: Mysteries is reported as its own spell, not as the one it rolls, so spamming it cannot
fill MineScape's Scapedex.
"""
import io, json, re, zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC, OUT = ROOT / "Averoth_BR_1.1.37.mcaddon", ROOT / "Averoth_BR_1.1.38.mcaddon"

EDITS = [
    (re.compile(r"^var mysterySpells = .*\nvar mysteryRolls = .*\n", re.M), ""),
    ('  // Mysteries counts as the spell it rolled, and only when that spell worked.\n  let name = id === "5fs_br:spell_of_mysteries" ? mysterySpells[mysteryRolls.get(player.id)] : id.replace("5fs_br:spell_of_", "").replace(/_[+-]$/, "");\n  reportSpell(player, name, ',
     '  // Mysteries counts as itself, whatever it rolled. Both Raging Fury books are one spell.\n  reportSpell(player, id.replace("5fs_br:spell_of_", "").replace(/_[+-]$/, ""), '),
    ('  if (!name || player.getGameMode() === FY.Creative) return;', '  if (player.getGameMode() === FY.Creative) return;'),
    ('      mysteryRolls.set(t.id, s);\n', ''),
    ('      mysteryRolls.delete(t.id);\n', ''),
    (', mysteryRolls.delete(playerId);', ';'),
]

def patch_script(data):
    text = data.decode("utf-8")
    for old, new in EDITS:
        pattern = old if isinstance(old, re.Pattern) else re.compile(re.escape(old))
        text, count = pattern.subn(lambda _: new, text)
        assert count == 1, (count, pattern.pattern[:90])
    assert "mysteryRolls" not in text and "mysterySpells" not in text
    return text.encode("utf-8")

def bump(data):
    def walk(node):
        if isinstance(node, dict):
            return {k: [1, 1, 38] if k == "version" and v == [1, 1, 37] else walk(v) for k, v in node.items()}
        return [walk(v) for v in node] if isinstance(node, list) else node
    return json.dumps(walk(json.loads(data.decode("utf-8-sig").replace("1.1.37", "1.1.38"))), indent=2, ensure_ascii=False).encode()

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
