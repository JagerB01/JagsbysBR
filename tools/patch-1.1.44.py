"""Build Averoth BR 1.1.44 from 1.1.43: refined 64x64 art (art/1.1.44).

- Frenzied Shard, Infernal Brand, Elder Sap: new art with the slow glow and their own models, like the other three.
- Strangling Root: redrawn, so its model is made again from the new outline. Triarch Sigil: redrawn.
- The Elder Sap hologram in the ritual and the pictures in the guide book match.
- The "what am I looking at" icons of all six boss drops showed the art from before 1.1.43; they match now.
"""
import io, json, re, zipfile
from pathlib import Path
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
SRC, OUT, ART = ROOT / "Averoth_BR_1.1.43.mcaddon", ROOT / "Averoth_BR_1.1.44.mcaddon", ROOT / "art/1.1.44"
OLD, NEW = "1.1.43", "1.1.44"
DROPS = ("crystalline_berserker_core", "malgoreth_core", "redwood_sentinel_core", "ombari_core")
KEPT = ("mummified_pharoah_core", "pirate_captain_core")  # art unchanged since 1.1.43, only the look-at icon is behind
FRAMES, STEP, TICKS = 6, 64, 4
done = {}


def count(key, n=1):
    done[key] = done.get(key, 0) + n


def dump(obj):
    return json.dumps(obj, indent=2, ensure_ascii=False).encode()


def frames(name):
    strip = np.asarray(Image.open(ART / f"{name}.png").convert("RGBA"))
    assert strip.shape == (FRAMES * STEP, STEP, 4)
    solid = strip.reshape(FRAMES, STEP, STEP, 4)[..., 3] > 127
    assert (solid == solid[0]).all(), "the outline must not move between frames"
    return solid[0]


def still(folder, drop):
    """The middle frame, for places that show a still picture"""
    buf = io.BytesIO()
    Image.open(folder / f"{drop}.png").crop((0, STEP * 3, STEP, STEP * 4)).save(buf, "PNG")
    count("art")
    return buf.getvalue()


def runs(line):
    """[start, end) of every run of True"""
    edge = np.flatnonzero(np.diff(np.concatenate([[0], line.astype(int), [0]])))
    return list(zip(edge[::2].tolist(), edge[1::2].tolist()))


def model(shared, name):
    """One flat plate, front and back, plus a strip along every edge of the outline. Same size as the shared model."""
    solid, s = frames(name), 16 / STEP
    cubes = [{"origin": [-8, 0, -1], "size": [16, 16, 1],
              "uv": {"north": {"uv": [0, 0], "uv_size": [16, 16]}, "south": {"uv": [16, 0], "uv_size": [-16, 16]}}}]
    pad = np.pad(solid, 1)
    for u in range(STEP):
        for beside, at in ((pad[1:-1, u], u), (pad[1:-1, u + 2], u + 1)):
            for a, b in runs(solid[:, u] & ~beside):
                cubes.append({"origin": [-8 + at * s, 16 - b * s, -1], "size": [0, (b - a) * s, 1],
                              "uv": {"west": {"uv": [u * s, a * s], "uv_size": [s, (b - a) * s]}}})
    for v in range(STEP):
        for beside, at in ((pad[v, 1:-1], v), (pad[v + 2, 1:-1], v + 1)):
            for a, b in runs(solid[v] & ~beside):
                cubes.append({"origin": [-8 + a * s, 16 - at * s, -1], "size": [(b - a) * s, 0, 1],
                              "uv": {"up": {"uv": [a * s, v * s], "uv_size": [(b - a) * s, s]}}})
    shape = json.loads(json.dumps(shared))
    shape["description"]["identifier"] = f"geometry.5fs_br.{name}"
    shape["bones"][0]["cubes"] = cubes
    return shape


def bump(data):
    old, new = ([int(x) for x in v.split(".")] for v in (OLD, NEW))
    def walk(node):
        if isinstance(node, dict):
            return {k: new if k == "version" and v == old else walk(v) for k, v in node.items()}
        return [walk(v) for v in node] if isinstance(node, list) else node
    count("manifest")
    return dump(walk(json.loads(data.decode("utf-8-sig").replace(OLD, NEW))))


def edit(pack, name, data):
    if name == "manifest.json":
        return bump(data)
    if pack == "BR_BP.mcpack" and name.startswith("blocks/") and b"geometry.5fs_br.animated_item" in data:
        text = data.decode("utf-8-sig")
        for drop in DROPS:
            if f'"identifier": "5fs_br:{drop}"' in text:
                count("block")
                return text.replace("geometry.5fs_br.animated_item", f"geometry.5fs_br.{drop}").encode()
    if pack == "BR_RP.mcpack":
        for drop in DROPS:
            if name == f"textures/blocks/animated_cores/{drop}.png":
                count("art")
                return (ART / f"{drop}.png").read_bytes()
            if name == f"textures/items/misc/cores/{drop}.png":  # the picture in the guide book
                return still(ART, drop)
            if name == f"models/entity/{drop}.geo.json":  # made again below
                count("old model")
                return None
        for drop in DROPS + KEPT:
            if name == f"textures/ui/waila_icons/{drop}.png":
                return still(ART if drop in DROPS else ROOT / "art/1.1.43", drop)
        if name == "textures/items/minerals/triarch_sigil.png":
            count("art")
            return (ART / "triarch_sigil.png").read_bytes()
        if name == "textures/entity/pedestal_hologram/redwood_sentinel.png":
            count("art")
            return (ART / "holo_redwood_sentinel.png").read_bytes()
        if name == "textures/flipbook_textures.json":
            books = json.loads(re.sub(r"(?m)^\s*//.*$", "", data.decode("utf-8-sig")))
            for book in books:
                if book["atlas_tile"] in {f"5fs_br:{d}" for d in DROPS}:
                    book["ticks_per_frame"] = TICKS
                    book["frames"] = [0, 1, 2, 3, 4, 5, 4, 3, 2, 1]
                    count("flipbook")
            return dump(books)
    return data


def main():
    source = zipfile.ZipFile(SRC)
    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as out:
        for pack in source.namelist():
            inner, buf = zipfile.ZipFile(io.BytesIO(source.read(pack))), io.BytesIO()
            with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
                for name in inner.namelist():
                    data = edit(pack, name, inner.read(name))
                    if data is not None:
                        z.writestr(name, data)
                if pack == "BR_RP.mcpack":
                    shared = json.loads(inner.read("models/entity/animated_item.geo.json"))
                    for drop in DROPS:
                        shape = model(shared["minecraft:geometry"][0], drop)
                        print(drop, len(shape["bones"][0]["cubes"]), "parts")
                        z.writestr(f"models/entity/{drop}.geo.json", dump({"format_version": shared["format_version"], "minecraft:geometry": [shape]}))
            out.writestr(pack, buf.getvalue())
    print(done)
    assert done == {"manifest": 3, "block": 3, "art": 16, "flipbook": 4, "old model": 1}


if __name__ == "__main__":
    main()
