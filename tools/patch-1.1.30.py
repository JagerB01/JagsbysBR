"""Build Averoth BR 1.1.30 from 1.1.29.

Toughness on the armour tooltip line with its own icon, armour effects above that line, the three
Tyrant boss names, and the three-repair Ancient Bark limit enforced for all gear.
"""
import io, json, re, zipfile
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
SRC, OUT = ROOT / "Averoth_BR_1.1.29.mcaddon", ROOT / "Averoth_BR_1.1.30.mcaddon"

# Banded plate, in an unused glyph sheet (F6) so no other pack's sheet replaces it.
GLYPH = "\uf600"
COLOURS = {"k": (30, 30, 34), "c": (120, 235, 235), "b": (45, 150, 185), "y": (255, 205, 80)}
PLATE = ["kkk...kkk", "kcck.kbbk", "kccckbbbk", ".kyyyyyk.", ".kcccbbk.", ".kyyyyyk.", ".kccbbbk.", ".kcbbbbk.", "..kkkkk.."]

TITLES = {"Sekhmar, Tyrant of Dust": ("mummified_pharaoh", "mummy_boss"),
          "Vharzul, Tyrant of Madness": ("crystalline_berserker", "crystalline_boss"),
          "Ombari, Tyrant of Thorns": ("ombari", "giant_jungle_boss")}

HELPER = r'''// The armour line of a tooltip: what the piece counts for, then its toughness if it has any.
// Toughness is added up the same way the damage maths does it.
function armourLine(item) {
  const armor = vg[item.typeId];
  if (typeof armor !== "number") return;
  let params;
  try {
    params = item.getComponent("5fs_br:armorDefense")?.customComponentParameters?.params;
  } catch {
  }
  const toughness = (Ze.vanillaArmorStats[item.typeId]?.toughness ?? 0) + (endArmor[item.typeId]?.toughness ?? 0) + (params?.toughness ?? 0);
  return "\xA7r\xA77" + YC + " \xA7f" + armor + (toughness ? " \xA77| \xA7f\uF600 " + toughness : "");
}
'''

def patch_script(data):
    text = data.decode("utf-8")
    def sub(old, new, count=1):
        nonlocal text
        assert text.count(old) == count, (text.count(old), old)
        text = text.replace(old, new)
    sub("\n  intrinsicLore(a, r);\n  const named", "\n  const named")
    sub("\n          intrinsicLore(l, u);\n", "\n")
    for item, var, out in (("a", "l", "r"), ("l", "g", "u")):
        pattern = (rf"\{{\n\s*let {var} = vg\[{item}\.typeId\];\n\s*typeof {var} == \"number\" && "
                   rf"{out}\.push\(`\\xA7r\\xA77\$\{{YC\}} \\xA7f\$\{{{var}\}}`\);\n\s*\}}")
        new = f"intrinsicLore({item}, {out});\n  const {var}Line = armourLine({item});\n  {var}Line && {out}.push({var}Line);"
        text, n = re.subn(pattern, lambda m: new, text)
        assert n == 1, (item, n)
    sub("function intrinsicLevels(player2) {", HELPER + "function intrinsicLevels(player2) {")
    sub('u.typeId.startsWith("mm:demon_") && (u.getDynamicProperty("repairCount") ?? 0) >= 3',
        '(u.getDynamicProperty("repairCount") ?? 0) >= 3')
    return text.encode("utf-8")

def patch_lang(data):
    text, done = data.decode("utf-8"), 0
    for title, ids in TITLES.items():
        for ident in ids:
            for key in (f"entity.5fs_br:{ident}.name", f"guide.mob.{ident}.name", f"guide.how_to_play.bosses.{ident}.name"):
                # Boss bar names start with colour codes the UI reads, so keep those.
                text, n = re.subn(rf"(?m)^({re.escape(key)}=(?:§.)*)[^\r\n#\t]+", lambda m: m.group(1) + title, text)
                done += n
    assert done in (12, 6), done  # en_US has the entity names too
    return text.encode("utf-8")

def glyph_sheet():
    cell = 20
    sheet = Image.new("RGBA", (cell * 16, cell * 16))
    icon = Image.new("RGBA", (9, 9))
    for y, row in enumerate(PLATE):
        for x, c in enumerate(row):
            if c in COLOURS:
                icon.putpixel((x, y), COLOURS[c] + (255,))
    sheet.paste(icon.resize((18, 18), Image.NEAREST), (0, 1))
    buf = io.BytesIO()
    sheet.save(buf, "PNG")
    return buf.getvalue()

def bump(data):
    def walk(node):
        if isinstance(node, dict):
            return {k: [1, 1, 30] if k == "version" and v == [1, 1, 29] else walk(v) for k, v in node.items()}
        return [walk(v) for v in node] if isinstance(node, list) else node
    return json.dumps(walk(json.loads(data.decode("utf-8-sig").replace("1.1.29", "1.1.30"))), indent=2, ensure_ascii=False).encode()

def main():
    source, done = zipfile.ZipFile(SRC), {"script": 0, "manifest": 0, "lang": 0, "glyph": 0}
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
                    elif pack == "BR_RP.mcpack" and name in ("texts/en_US.lang", "texts/en_GB.lang"):
                        data, done["lang"] = patch_lang(data), done["lang"] + 1
                    z.writestr(name, data)
                if pack == "BR_RP.mcpack":
                    assert "font/glyph_F6.png" not in inner.namelist()
                    z.writestr("font/glyph_F6.png", glyph_sheet())
                    done["glyph"] += 1
            out.writestr(pack, buf.getvalue())
    assert done == {"script": 1, "manifest": 3, "lang": 2, "glyph": 1}, done

main()
