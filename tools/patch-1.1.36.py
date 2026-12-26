"""Build Averoth BR 1.1.36 from 1.1.35.

Removes six music discs (Corundum, Crab Shack, Embers, Longshore, Roots & Rainforests, Vulkan)
with their songs, including the exploration music that used them. Loot chances for every other
item are unchanged.

Pass a folder as the first argument to also copy the removed art and audio into it.
"""
import io, json, re, sys, zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC, OUT = ROOT / "Averoth_BR_1.1.35.mcaddon", ROOT / "Averoth_BR_1.1.36.mcaddon"
DISCS = "corundum|crab_shack|embers|longshore|roots_and_rainforests|vulkan"
ITEM = rf"5fs_br:music_disc_(?:{DISCS})"
SOUNDS = {"crab_shack", "music.jungle", "music.jungle.jukebox"} | {
    f"{p}.{n}" for p in ("record", "5fs_br.music") for n in ("corundum", "embers", "vulkan", "longshore")}
ASSETS = re.compile(rf"textures/items/misc/music/music_disc_(?:{DISCS})\.png|sounds/music/game/(?:corundum|embers|vulkan|longshore)\.ogg|sounds/ambient/(?:CrabShack|Roots&Rainforests)\.ogg")

def read_json(data):
    return json.loads(re.sub(r"(?m)^\s*//.*$", "", data.decode("utf-8-sig")))

def write_json(value):
    return json.dumps(value, indent="\t", ensure_ascii=False).encode()

def patch_script(data):
    text = data.decode("utf-8")
    text, n = re.subn(rf'"{ITEM}": \{{ soundId: "[^"]+", title: "[^"]+" \}}, ', "", text)
    assert n == 6, n
    for group in ("crystal_canyons", "volcano", "beach"):
        text, n = re.subn(rf'\{{ group: "{group}", biomes: \[[^\]]*\], tracks: \[[^\]]*\] \}}(?:, )?', "", text)
        assert n == 1, (group, n)
    text = text.replace(" }, ];", " } ];").replace('sd.netherbound] }, ]', 'sd.netherbound] }]')
    for key in ("corundum", "embers", "vulkan", "longshore"):
        text, n = re.subn(rf'{key}: \{{ id: "5fs_br\.music\.{key}", duration: \d+ \}}, ', "", text)
        assert n == 1, (key, n)
    return text.encode("utf-8")

def patch_loot(data):
    table, found = read_json(data), 0
    pools = []
    for pool in table["pools"]:
        entries = []
        for e in pool["entries"]:
            if re.fullmatch(ITEM, e.get("name", "")):
                found += 1
                e = {"type": "empty", "weight": e.get("weight", 1)}
            entries.append(e)
        if any(e["type"] != "empty" for e in entries):
            pools.append({**pool, "entries": entries})
    table["pools"] = pools
    return write_json(table) if found else data

def patch_catalog(data):
    cat, n = read_json(data), 0
    def walk(node):
        nonlocal n
        if isinstance(node, dict):
            return {k: walk(v) for k, v in node.items()}
        if isinstance(node, list):
            keep = [v for v in node if not (isinstance(v, str) and re.fullmatch(ITEM, v))]
            n += len(node) - len(keep)
            return [walk(v) for v in keep]
        return node
    cat = walk(cat)
    assert n >= 6, n
    return write_json(cat)

def drop_keys(data, section, test, expected):
    value = read_json(data)
    target = value.get(section, value) if section else value
    gone = [k for k, v in target.items() if test(k, v)]
    assert len(gone) == expected, (section, gone)
    for k in gone:
        del target[k]
    return write_json(value)

def bump(data):
    def walk(node):
        if isinstance(node, dict):
            return {k: [1, 1, 36] if k == "version" and v == [1, 1, 35] else walk(v) for k, v in node.items()}
        return [walk(v) for v in node] if isinstance(node, list) else node
    return json.dumps(walk(json.loads(data.decode("utf-8-sig").replace("1.1.35", "1.1.36"))), indent=2, ensure_ascii=False).encode()

def main():
    recycled = Path(sys.argv[1]) if len(sys.argv) > 1 else None
    source, done = zipfile.ZipFile(SRC), {}
    def mark(k): done[k] = done.get(k, 0) + 1
    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as out:
        for pack in source.namelist():
            inner, buf = zipfile.ZipFile(io.BytesIO(source.read(pack))), io.BytesIO()
            with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
                for info in inner.infolist():
                    name, data = info.filename, inner.read(info)
                    if ASSETS.fullmatch(name):
                        mark("asset")
                        if recycled:
                            (recycled / name).parent.mkdir(parents=True, exist_ok=True)
                            (recycled / name).write_bytes(data)
                        continue
                    if re.fullmatch(r"items/\d+\.json", name) and re.search(rf'"identifier"\s*:\s*"{ITEM}"'.encode(), data):
                        mark("item")
                        continue
                    if name == "manifest.json":
                        data = bump(data); mark("manifest")
                    elif name == "scripts/imports.js":
                        data = patch_script(data); mark("script")
                    elif name.startswith("loot_tables/") and re.search(ITEM.encode(), data):
                        data = patch_loot(data); mark("loot")
                    elif name == "item_catalog/crafting_item_catalog.json":
                        data = patch_catalog(data); mark("catalog")
                    elif name == "textures/item_texture.json":
                        data = drop_keys(data, "texture_data", lambda k, v: re.fullmatch(ITEM, k), 6); mark("textures")
                    elif name == "sounds/sound_definitions.json":
                        data = drop_keys(data, "sound_definitions", lambda k, v: k in SOUNDS, len(SOUNDS)); mark("sounds")
                    elif name == "sounds/music_definitions.json":
                        data = drop_keys(data, None, lambda k, v: v.get("event_name") == "music.jungle", 2); mark("music")
                    elif name.startswith("texts/") and name.endswith(".lang"):
                        data = re.sub(rf"(?m)^(?:item|tile)\.{ITEM}(?:\.tooltip)?=.*\n?".encode(), b"", data)
                    z.writestr(name, data)
            out.writestr(pack, buf.getvalue())
    print(done)
    assert done == {"asset": 12, "item": 6, "manifest": 3, "script": 1, "loot": 3, "catalog": 1,
                    "textures": 1, "sounds": 1, "music": 1}, done

if __name__ == "__main__":
    main()
