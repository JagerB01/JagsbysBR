"""Build Averoth BR 1.1.54 from 1.1.53: larger icons (art/1.1.54, drawn by art/tools/bigger.py). Resource pack only.

- Brewbook, Triarch Sigil and the six boss drops fill 94% of the frame instead of 70%. The drops' models are made again
  from the new outlines; their guide and look-at pictures match.
- The Brewbook in the hand gets its own model at full 64x64 detail. BR's flat item model is made for 16x16 pictures.
"""
import importlib.util, io, json, zipfile
from pathlib import Path
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
SRC, OUT, ART = ROOT / "Averoth_BR_1.1.53.mcaddon", ROOT / "Averoth_BR_1.1.54.mcaddon", ROOT / "art/1.1.54"


def tool(version):
    spec = importlib.util.spec_from_file_location("p" + version.replace(".", ""), ROOT / f"tools/patch-{version}.py")
    module = importlib.util.module_from_spec(spec); spec.loader.exec_module(module)
    return module


last, plates = tool("1.1.48"), tool("1.1.44")
last.OLD, last.NEW, plates.ART = "1.1.53", "1.1.54", ART
DROPS = plates.DROPS + plates.KEPT
BOOK, HAND = "textures/items/misc/quest_book.png", "textures/entity/gears/brewbook/"
load = lambda data: json.loads(data.decode("utf-8-sig"))


def frame(name, i):
    buf = io.BytesIO()
    Image.open(ART / f"{name}.png").crop((0, 64 * i, 64, 64 * i + 64)).save(buf, "PNG", optimize=True)
    return buf.getvalue()


def book_model(flat):
    """Same bones as the flat item. The plate stands where that model's 16x16 mesh stood: x -9 to 7, y 0 to 16, z -1 to 1."""
    shape = json.loads(json.dumps(flat))
    pose = next(b for b in shape["bones"] if b.pop("texture_meshes", None))
    shape["bones"].remove(pose)
    shape = plates.model({**shape, "bones": [pose]}, "brewbook") | {"bones": shape["bones"] + [pose]}
    pose["cubes"] = plates.model({"description": {}, "bones": [{}]}, "brewbook")["bones"][0]["cubes"]
    for c in pose["cubes"]:
        c["origin"][0] -= 1
        c["size"][2] = 2
    return shape


def main():
    source, done = zipfile.ZipFile(SRC), []
    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_STORED) as out:
        for pack in source.namelist():
            inner, buf = zipfile.ZipFile(io.BytesIO(source.read(pack))), io.BytesIO()
            new = {}
            if pack == "BR_RP.mcpack":
                for d in DROPS:
                    new[f"textures/blocks/animated_cores/{d}.png"] = (ART / f"{d}.png").read_bytes()
                    new[f"textures/items/misc/cores/{d}.png"] = new[f"textures/ui/waila_icons/{d}.png"] = frame(d, 3)
                    old = load(inner.read(f"models/entity/{d}.geo.json"))
                    old["minecraft:geometry"] = [plates.model(old["minecraft:geometry"][0], d)]
                    new[f"models/entity/{d}.geo.json"] = json.dumps(old, separators=(",", ":")).encode()
                new["textures/items/minerals/triarch_sigil.png"] = (ART / "triarch_sigil.png").read_bytes()
                new[BOOK] = frame("brewbook", 3)
                for i in range(6):
                    new[f"{HAND}glow_{i}.png"] = frame("brewbook", i)
                book = load(inner.read("attachables/brewbook.json"))
                d = book["minecraft:attachable"]["description"]
                del d["textures"]["flat_item"]
                d["geometry"] = {"default": "geometry.5fs_br.brewbook"}
                new["attachables/brewbook.json"] = (json.dumps(book, indent=2) + "\n").encode()
                assert set(new) <= set(inner.namelist()), set(new) - set(inner.namelist())
                flat = load(inner.read("models/entity/flat_item.geo.json"))
                flat["minecraft:geometry"] = [book_model(g) for g in flat["minecraft:geometry"] if g["description"]["identifier"] == "geometry.5fs_br.flat_item"]
                new["models/entity/brewbook.geo.json"] = json.dumps(flat, separators=(",", ":")).encode()
            with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
                for name in inner.namelist():
                    if name == HAND + "shape.png":
                        continue  # only the old held model used it
                    data = new.pop(name, None) or inner.read(name)
                    z.writestr(name, last.manifest(data) if name == "manifest.json" else data)
                    done.append(name)
                for name, data in new.items():
                    z.writestr(name, data)
            out.writestr(pack, buf.getvalue())


if __name__ == "__main__":
    main()
