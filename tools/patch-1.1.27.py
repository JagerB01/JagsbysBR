"""Build Averoth BR 1.1.27 from 1.1.26: element icon beside the spell on spellbook tooltips.

The icons are Myths & Magic's (glyph page E4, which BR does not otherwise use). An identical copy
ships in BR so they show whichever pack is higher.
Usage: patch-1.1.27.py path/to/myths-magic/RP/font/glyph_E4.png
"""
import io, json, re, sys, zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC, OUT = ROOT / "Averoth_BR_1.1.26.mcaddon", ROOT / "Averoth_BR_1.1.27.mcaddon"
FIRE, ICE, EARTH, ELECTRIC, ARCANE = "\ue410", "\ue411", "\ue412", "\ue414", "\ue415"
# Follows each book's rune, grouped the way Myths & Magic groups its spells.
ICONS = {
    "voidwalking": ARCANE, "destruction": EARTH, "bunkering": EARTH, "hailstorm": ICE, "bladeworks": ARCANE,
    "repositioning": ARCANE, "raging_fury_+": FIRE, "raging_fury_-": FIRE, "ghastly_shackles": EARTH,
    "sight": ARCANE, "chain_lightning": ELECTRIC, "exhaustion": EARTH, "blazing_inferno": FIRE,
    "trickery": EARTH, "transformation": ARCANE, "mysteries": ARCANE,
}
GLYPHS = "font/glyph_E4.png"

def add_icons(data, seen):
    def line(m):
        seen.append(m[2])
        return f"{m[1]}§f{ICONS[m[2]]} §7"
    text = data.decode("utf-8")
    return re.sub(r"^(tile\.5fs_br:spell_of_([^=]+)\.tooltip=.*?\\n)§7", line, text, flags=re.M).encode("utf-8")

def bump(data):
    def walk(node):
        if isinstance(node, dict):
            return {k: [1, 1, 27] if k == "version" and v == [1, 1, 26] else walk(v) for k, v in node.items()}
        return [walk(v) for v in node] if isinstance(node, list) else node
    return json.dumps(walk(json.loads(data.decode("utf-8-sig").replace("1.1.26", "1.1.27"))), indent=2, ensure_ascii=False).encode()

def main():
    glyphs = Path(sys.argv[1]).read_bytes()
    source, added = zipfile.ZipFile(SRC), 0
    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as out:
        for pack in source.namelist():
            inner, buf = zipfile.ZipFile(io.BytesIO(source.read(pack))), io.BytesIO()
            assert GLYPHS not in inner.namelist()
            tooltips = False
            with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
                for info in inner.infolist():
                    name, data = info.filename, inner.read(info)
                    if name == "manifest.json":
                        data = bump(data)
                    elif name.startswith("texts/") and name.endswith(".lang"):
                        seen = []
                        data = add_icons(data, seen)
                        if seen:
                            assert sorted(seen) == sorted(ICONS), (pack, name, seen)
                            tooltips, added = True, added + len(seen)
                    z.writestr(name, data)
                if tooltips:
                    z.writestr(GLYPHS, glyphs)
                    print("glyphs added to", pack)
            out.writestr(pack, buf.getvalue())
    print("icons added:", added)

main()
