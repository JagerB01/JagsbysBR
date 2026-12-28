"""Draw the atlas screen from the shipped UI files and what the script put in the slots. Checks each icon lands on its site.

python3 screen.py <unpacked BR_RP> <dump.json from atlas.test.mjs> <out folder> [sites.json]
"""
import json, re, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
RP, OUT = Path(sys.argv[1]), Path(sys.argv[3]); dump = json.loads(Path(sys.argv[2]).read_text())
ui = lambda f: json.loads(re.sub(r"(?m)^\s*//.*$", "", (RP / "ui" / f).read_text("utf-8-sig")))
PIN = ui("dynamic_ui_common.json")["atlas_pin"]; fonts = {}


def colour(ch):
    page, cell = ord(ch) >> 8, ord(ch) & 255
    if page not in fonts: fonts[page] = np.array(Image.open(RP / f"font/glyph_{page:02X}.png").convert("RGBA"))
    a = fonts[page]; s = a.shape[0] // 16; return tuple(int(v) for v in a[(cell >> 4) * s + s // 2, (cell & 15) * s + s // 2])


def shown(node, text):
    for b in node.get("bindings", []):
        if b.get("target_property_name") == "#visible":
            m = re.fullmatch(r"\((not )?\((?:\()?\(?#hover_text - '([^']+)'\) = #hover_text\)\)?\)?", b["source_property_name"]) or re.search(r"(not )?.*#hover_text - '([^']+)'", b["source_property_name"])
            has = m[2] in text; return has if b["source_property_name"].startswith("(not") else not has
    return True


def place(text):
    assert shown(PIN, text); z = x = 0; down = PIN["controls"][0]["down"]
    for c in down["controls"]:
        (n, v), = c.items()
        if n.startswith("space"): z += v["size"][1] * shown(v, text)
        else:
            for c in v["controls"]:
                (n, v), = c.items()
                if n.startswith("space"): x += v["size"][0] * shown(v, text)
                else: button = v["controls"][0]["button"]
    info = next(c["info"] for c in button["controls"] if "info" in c); tips = [(n, v) for c in info["controls"] for n, v in c.items() if n.startswith("tip") and shown(v, text)]
    assert len(tips) == 1; return x + .5, z + .5, tips[0][0]


G = 4; f = lambda s: ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", s)
names = json.loads((RP / "textures/item_texture.json").read_text("utf-8-sig"))["texture_data"]
for size, d in dump.items():
    doc = ui({"small": "atlas_small_ui.json", "normal": "atlas_ui.json", "big": "atlas_big_ui.json"}[size]); top = doc["atlas_top"]
    assert sum("pin_" in next(iter(c)) for c in top["controls"]) == 100
    im = Image.new("RGB", (400 * G, 260 * G), (40, 36, 32)); O = (30 * G, 20 * G)
    bg = Image.open(RP / "textures/gui/hud/atlas_bg.png").convert("RGBA").resize((365 * G, 243 * G), 0); im.paste(bg, (O[0] + int((150 + 30 - 182.5) * G), O[1] + int((108 + 2.5 - 121.5) * G)), bg)
    rows = d["rows"]; keys = {c: colour(c)[:3] for c in set("".join(rows))}; a = np.array([[keys[c] for c in r] for r in rows], np.uint8)
    pitch = 5 if d["columns"] > 50 else 260 / d["columns"]; w, h = d["columns"] * pitch, len(rows) * pitch / 16 * .9
    im.paste(Image.fromarray(a).resize((round(w * G), round(h * G)), 0), (round(O[0] + (150 - w / 2) * G), O[1] + (7 if size == "big" else 8) * G))
    dr = ImageDraw.Draw(im); tip = None
    for p in d["pins"]:
        x, z, side = place(p["nameTag"]); icon = Image.open(RP / (names[p["typeId"]]["textures"] + ".png")).convert("RGBA"); first = tip is None; s = 18 if first else 13
        i = icon.resize((s * G, s * G), Image.LANCZOS); im.paste(i, (round(O[0] + (x - s / 2) * G), round(O[1] + (z - s / 2) * G)), i)
        if first: tip = (x, z, side, p)
    dr.ellipse([O[0] + (150 - 2) * G, O[1] + (108 - 2) * G, O[0] + 152 * G, O[1] + 110 * G], outline=(255, 0, 0), width=3)
    if tip:
        x, z, side, p = tip; lines = [re.sub("§.", "", l) for l in [p["nameTag"], *p["lore"]]]; hh = len(lines) * 7 + 10; x0 = x + 10.5 if side == "tip_right" else x - 10.5 - 112
        dr.rectangle([O[0] + x0 * G, O[1] + (z - hh / 2) * G, O[0] + (x0 + 112) * G, O[1] + (z + hh / 2) * G], fill=(24, 28, 30), outline=(150, 140, 100), width=4)
        for n, l in enumerate(lines): dr.text((O[0] + (x0 + 6) * G, O[1] + (z - hh / 2 + 5 + n * 7) * G), l, font=f(5 * G), fill=(255, 255, 255) if n == 0 else (170, 170, 170))
    im.save(OUT / f"screen_{size}.png"); print(size, len(d["pins"]), "icons")
