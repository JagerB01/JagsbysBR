"""Build Averoth BR 1.1.39 from 1.1.38.

- Mobs made by the Spell of Transformation carry the tag minescape:transformed, so MineScape gives
  them no Slayer XP.
- The toughness icon in armour tooltips is the same size as the armour icon and level with it.
- The jungle plays the game's own jungle music again.
- Mob head icons sit in the middle of their slot.
"""
import io, itertools, json, math, re, zipfile
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
SRC, OUT = ROOT / "Averoth_BR_1.1.38.mcaddon", ROOT / "Averoth_BR_1.1.39.mcaddon"

EDITS = [
    ('      if (l.success) {\n        i++;\n', '      if (l.success) {\n        i++;\n        try {\n          l.replacement?.addTag("minescape:transformed");\n        } catch {\n        }\n'),
]

# Glyph pixels draw 1:1. The game centres a cell on the text line, and its armour icon sits 1.5 above
# that centre, which is row 3 of a 16 pixel cell. Measured on Jags's screenshot.
def glyph(data):
    old = Image.open(io.BytesIO(data)).convert("RGBA")
    assert old.size == (320, 320) and old.getbbox() == (0, 1, 18, 19)
    sheet = Image.new("RGBA", (256, 256))
    sheet.paste(old.crop((0, 1, 18, 19)).resize((9, 9), Image.NEAREST), (0, 3))
    buf = io.BytesIO()
    sheet.save(buf, "PNG")
    return buf.getvalue()

def jungle(data):
    text = data.decode("utf-8")
    assert text.count('"5fs_br:music.jungle"') == 1
    return text.replace('"5fs_br:music.jungle"', '"jungle"').encode("utf-8")

# Slot position of a point p of a block model: translation + scale * R * (p - (0, 8, 0)), in 1/18 slots.
# Checked against fifteen heads in Jags's creative menu screenshot. Only the floor version of the head
# shows in the inventory; the "side" bone is the wall version. The game's own fit_to_frame is not used
# because it may count both.
def turn(point, angles, pivot):
    x, y, z = (p - q for p, q in zip(point, pivot))
    ax, ay, az = (math.radians(a) for a in angles)
    y, z = y * math.cos(ax) - z * math.sin(ax), y * math.sin(ax) + z * math.cos(ax)
    x, z = x * math.cos(ay) + z * math.sin(ay), -x * math.sin(ay) + z * math.cos(ay)
    x, y = x * math.cos(az) - y * math.sin(az), x * math.sin(az) + y * math.cos(az)
    return x + pivot[0], y + pivot[1], z + pivot[2]

def head_bounds(geo, gui):
    bones, xs, ys = {b["name"]: b for b in geo["bones"]}, [], []
    for bone in geo["bones"]:
        chain = [bone]
        while chain[-1].get("parent") in bones:
            chain.append(bones[chain[-1]["parent"]])
        if chain[-1]["name"] not in ("up", "up_0"):
            continue
        for cube in bone.get("cubes", []):
            grow = cube.get("inflate", 0)
            for corner in itertools.product((0, 1), repeat=3):
                p = [o - grow + (s + 2 * grow) * k for o, s, k in zip(cube["origin"], cube["size"], corner)]
                for part in [cube] + chain:
                    if part.get("rotation"):
                        r = part["rotation"]
                        p = turn(p, (-r[0], r[1], -r[2]), part.get("pivot", [0, 0, 0]))
                x, y, z = p[0], p[1] - 8, p[2]
                ax, ay, az = (math.radians(-a) for a in gui["rotation"])
                x, z = x * math.cos(ay) + z * math.sin(ay), -x * math.sin(ay) + z * math.cos(ay)
                y = y * math.cos(ax) - z * math.sin(ax)
                xs.append(x * math.cos(az) - y * math.sin(az))
                ys.append(x * math.sin(az) + y * math.cos(az))
    return min(xs), max(xs), min(ys), max(ys)

GUI = re.compile(r'("gui"\s*:\s*\{[^{}]*?"translation"\s*:\s*)\[[^\]]*\]([^{}]*?"scale"\s*:\s*)\[[^\]]*\]')
LARGEST = 15.5  # of 18, so nothing touches the slot's edge

def head(data):
    text = data.decode("utf-8")
    geos = json.loads(text)["minecraft:geometry"]
    assert len(geos) == 1
    gui = geos[0]["item_display_transforms"]["gui"]
    assert len(set(gui["scale"])) == 1 and gui["scale_pivot"] == [0, 0, 0]
    x0, x1, y0, y1 = head_bounds(geos[0], gui)
    scale = round(min(gui["scale"][0], LARGEST / max(x1 - x0, y1 - y0)), 3)
    move = [round(-scale * (x0 + x1) / 2, 2) + 0.0, round(-scale * (y0 + y1) / 2, 2) + 0.0, 0]
    text, n = GUI.subn(lambda m: f"{m[1]}{json.dumps(move)}{m[2]}{json.dumps([scale] * 3)}", text)
    assert n == 1
    now = json.loads(text)["minecraft:geometry"][0]["item_display_transforms"]["gui"]
    assert now == {**gui, "translation": move, "scale": [scale] * 3}
    return text.encode("utf-8")

def patch_script(data):
    text = data.decode("utf-8")
    for old, new in EDITS:
        pattern = old if isinstance(old, re.Pattern) else re.compile(re.escape(old))
        text, count = pattern.subn(lambda _: new, text)
        assert count == 1, (count, pattern.pattern[:90])
    return text.encode("utf-8")

def bump(data):
    def walk(node):
        if isinstance(node, dict):
            return {k: [1, 1, 39] if k == "version" and v == [1, 1, 38] else walk(v) for k, v in node.items()}
        return [walk(v) for v in node] if isinstance(node, list) else node
    return json.dumps(walk(json.loads(data.decode("utf-8-sig").replace("1.1.38", "1.1.39"))), indent=2, ensure_ascii=False).encode()

def main():
    source, done = zipfile.ZipFile(SRC), {"script": 0, "manifest": 0, "glyph": 0, "jungle": 0, "head": 0}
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
                    elif name == "font/glyph_F6.png":
                        data, done["glyph"] = glyph(data), done["glyph"] + 1
                    elif name == "biomes/jungle.client_biome.json":
                        data, done["jungle"] = jungle(data), done["jungle"] + 1
                    elif name.startswith("models/blocks/mob_heads/"):
                        data, done["head"] = head(data), done["head"] + 1
                    z.writestr(name, data)
            out.writestr(pack, buf.getvalue())
    assert done == {"script": 1, "manifest": 3, "glyph": 1, "jungle": 1, "head": 138}, done

if __name__ == "__main__":
    main()
