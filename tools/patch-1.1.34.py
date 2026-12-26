"""Build Averoth BR 1.1.34 from 1.1.33.

- Removes the 576 letter and number blocks and the steel caution block, stairs and slab.
- Ancient Bark counts the repairs left, down to 0/3.
- Removes the Cobalt and Obsidian armour art. Weapons and tools keep theirs.
- Pulls the shroud head icons back inside their inventory slot.

Pass a folder as the first argument to also copy the removed art into it.
"""
import io, json, re, struct, sys, zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC, OUT = ROOT / "Averoth_BR_1.1.33.mcaddon", ROOT / "Averoth_BR_1.1.34.mcaddon"

COLOURS = "white|light_gray|gray|black|brown|red|orange|yellow|lime|green|cyan|light_blue|blue|purple|magenta|pink"
BLOCK = rf"(?:(?:letter|number)_[a-z0-9]_(?:{COLOURS})|steel_caution_block(?:_slab|_stairs)?)"
ID = rf"5fs_br:{BLOCK}"
GROUPS = {"5fs_br:itemGroup.name.letterBlocks", "5fs_br:itemGroup.name.numberBlocks"}
ARMOUR = re.compile(r"helmet|chestplate|leggings|boots|armou?r|/capes?/|_cape|layer")

def removed_art(path):
    name = path.rsplit("/", 1)[-1]
    if path.startswith("textures/blocks/letter_blocks_and_numbers/"):
        return True
    if path.startswith("textures/blocks/cst/st/steel_caution_block"):
        return True
    if path.startswith("textures/ui/waila_icons/") and re.fullmatch(BLOCK + r"\.png", name):
        return True
    return bool(re.search("cobalt|obsidian", path) and ARMOUR.search(path)
                and path.startswith(("textures/", "models/entity/")))

def removed_file(name, data):
    if name.startswith("recipes/letter_number_swap/") or re.fullmatch(r"(recipes|loot_tables)/.*steel_caution_block[a-z_]*\.json", name):
        return True
    if name.startswith(("blocks/", "items/")) and name.endswith(".json"):
        return re.search(rf'"identifier"\s*:\s*"{ID}"'.encode(), data) is not None
    return False

def read_json(data):
    return json.loads(re.sub(r"(?m)^\s*//.*$", "", data.decode("utf-8-sig")))

def write_json(value):
    return json.dumps(value, indent="\t", ensure_ascii=False).encode()

def swap(text, old, new, count=1):
    assert text.count(old) == count, (text.count(old), old)
    return text.replace(old, new)

def patch_script(data):
    text = data.decode("utf-8")
    text, removed = re.subn(rf'"{ID}",\s*|,\s*"{ID}"(?=\s*\])', "", text)
    assert removed >= 582, removed
    text = swap(text, 'Mn = { 0: "\\xA7r\\xA76Ancient Bark 0/3 Repairs Left", 1: "\\xA7r\\xA76Ancient Bark 1/3 Repairs Left", 2: "\\xA7r\\xA76Ancient Bark 2/3 Repairs Left" }',
                'Mn = { 0: "\\xA7r\\xA76Ancient Bark 3/3 Repairs Left", 1: "\\xA7r\\xA76Ancient Bark 2/3 Repairs Left", 2: "\\xA7r\\xA76Ancient Bark 1/3 Repairs Left", 3: "\\xA7r\\xA76Ancient Bark 0/3 Repairs Left" }')
    text = swap(text, "p < 3 && r.push(Mn[p] ?? Mn[0]);", "r.push(Mn[Math.min(p, 3)] ?? Mn[0]);")
    text = swap(text, "y < 3 && u.push(Mn[y] ?? Mn[0]);", "u.push(Mn[Math.min(y, 3)] ?? Mn[0]);")
    for metal in ("cobalt", "obsidian"):
        text = swap(text, f'"textures/items/armors/{metal}_chestplate"', f'"textures/items/weapons/{metal}/{metal}_sword"')
    return text.encode("utf-8")

def patch_catalog(data):
    catalog = read_json(data)
    for category in catalog["minecraft:crafting_items_catalog"]["categories"]:
        groups = []
        for group in category["groups"]:
            if group.get("group_identifier", {}).get("name") in GROUPS:
                continue
            group["items"] = [i for i in group["items"]
                              if not re.fullmatch(ID, i if isinstance(i, str) else i.get("name", ""))]
            if group["items"]:
                groups.append(group)
        category["groups"] = groups
    return write_json(catalog)

def patch_lang(data):
    lines = data.decode("utf-8").split("\n")
    keep = [l for l in lines if not re.match(rf"(tile|item)\.{ID}[.=:]|5fs_br:itemGroup\.name\.(letter|number)Blocks=", l)]
    return "\n".join(keep).encode("utf-8")

def patch_terrain(data):
    atlas = read_json(data)
    atlas["texture_data"] = {k: v for k, v in atlas["texture_data"].items() if not re.fullmatch(BLOCK, k)}
    return write_json(atlas)

def patch_item_atlas(data):
    atlas = read_json(data)
    atlas["texture_data"] = {k: v for k, v in atlas["texture_data"].items()
                             if not re.search(r"textures/items/armors/(chestplate_capes/)?(cobalt|obsidian)_", json.dumps(v))}
    return write_json(atlas)

def patch_slime(data):
    text, n = re.subn(rf'"{ID}",\s*|,\s*"{ID}"', "", data.decode("utf-8"))
    assert n == 3, n
    return text.encode("utf-8")

def patch_room(data):
    def entry(name):
        return struct.pack("<H", len(name)) + name
    old, new = entry(b"5fs_br:steel_caution_block"), entry(b"5fs_br:steel_block")
    assert data.count(old) == 1
    return data.replace(old, new)

def patch_shroud(data):
    text, n = re.subn(r'("gui"\s*:\s*\{\s*"rotation"\s*:\s*\[30, -140, 0\],\s*"translation"\s*:\s*)\[2, -1\.25, 0\](,\s*"scale"\s*:\s*)\[0\.9, 0\.9, 0\.9\]',
                      r"\g<1>[0.25, 2.5, 0]\g<2>[0.8, 0.8, 0.8]", data.decode("utf-8"))
    assert n == 1, n
    return text.encode("utf-8")

PATCHES = {
    "scripts/imports.js": patch_script,
    "item_catalog/crafting_item_catalog.json": patch_catalog,
    "textures/terrain_texture.json": patch_terrain,
    "textures/item_texture.json": patch_item_atlas,
    "spawn_rules/mobs/crystalline_slime.json": patch_slime,
    "structures/5fs_br/crystal_mineshaft/nsBossRoom_CC.mcstructure": patch_room,
    "models/blocks/mob_heads/shroud_head.geo.json": patch_shroud,
    "models/blocks/mob_heads/mushroom_shroud_head.geo.json": patch_shroud,
    "models/blocks/mob_heads/crystal_shroud_head.geo.json": patch_shroud,
}

def bump(data):
    def walk(node):
        if isinstance(node, dict):
            return {k: [1, 1, 34] if k == "version" and v == [1, 1, 33] else walk(v) for k, v in node.items()}
        return [walk(v) for v in node] if isinstance(node, list) else node
    return json.dumps(walk(json.loads(data.decode("utf-8-sig").replace("1.1.33", "1.1.34"))), indent=2, ensure_ascii=False).encode()

def main():
    keep_art = Path(sys.argv[1]) if len(sys.argv) > 1 else None
    source, done, dropped = zipfile.ZipFile(SRC), {}, {}
    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as out:
        for pack in source.namelist():
            inner, buf = zipfile.ZipFile(io.BytesIO(source.read(pack))), io.BytesIO()
            with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
                for info in inner.infolist():
                    name, data = info.filename, inner.read(info)
                    if removed_art(name) and not info.is_dir():
                        dropped["art"] = dropped.get("art", 0) + 1
                        if keep_art:
                            target = keep_art / name
                            target.parent.mkdir(parents=True, exist_ok=True)
                            target.write_bytes(data)
                        continue
                    if removed_file(name, data):
                        kind = name.split("/")[0]
                        dropped[kind] = dropped.get(kind, 0) + 1
                        continue
                    if name == "manifest.json":
                        data = bump(data)
                    elif name in PATCHES:
                        data = PATCHES[name](data)
                    elif name.startswith("texts/") and name.endswith(".lang"):
                        data = patch_lang(data)
                    done[name] = done.get(name, 0) + 1
                    z.writestr(info, data, compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)
            out.writestr(pack, buf.getvalue())
    missing = [p for p in PATCHES if p not in done]
    assert not missing, missing
    print("removed", dropped)

if __name__ == "__main__":
    main()
