"""Build Averoth BR 1.1.41 from 1.1.40 (see claude/crafting-overhaul.md in the Project).

- Pirate Captain's crew buff is Strength I, not III.
- The six boss cores have new names. Item ids do not change.
- Dragonite helmet, chestplate and leggings each take a Tyrant core.
- Tyrant cores and Malgoreth's core can no longer be duplicated.
- Iris no longer drops Ironclad Hide.
- Smelting Compact Raw Dragonite gives a Compact Dragonite Nugget, not an ingot.
- New item: Triarch Sigil, from the three Tyrant cores.
"""
import io, json, re, struct, zipfile, zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC, OUT = ROOT / "Averoth_BR_1.1.40.mcaddon", ROOT / "Averoth_BR_1.1.41.mcaddon"

# guide key stem: (old English name, new name, item id)
CORES = {
    "mummified_pharaoh": ("Mummified Pharaoh Core", "Cursed Scarab", "mummified_pharoah_core"),
    "ombari": ("Ombari Core", "Strangling Root", "ombari_core"),
    "crystalline_berserker": ("Crystalline Berserker Core", "Frenzied Shard", "crystalline_berserker_core"),
    "malgoreth": ("Malgoreth Core", "Infernal Brand", "malgoreth_core"),
    "pirate_captain": ("Pirate Captain Core", "Captain's Oath", "pirate_captain_core"),
    "redwood_sentinel": ("Redwood Sentinel Core", "Elder Sap", "redwood_sentinel_core"),
}
BOSS = {"mummified_pharaoh": "Sekhmar", "ombari": "Ombari", "crystalline_berserker": "Vharzul", "malgoreth": "Malgoreth"}
NO_COPY = {f"recipes/items/cores/{f}.json" for f in
           ("mummified_pharaoh_core", "ombari_core", "crystalline_berserker_core", "malgoreth_core")}
# armour recipe: (pattern, core item)
DRAGONITE = {
    "helmet": (["cHc", "cXc"], "mummified_pharoah_core"),
    "chestplate": (["cXc", "cHc", "ccc"], "crystalline_berserker_core"),
    "leggings": (["cHc", "cXc", "c c"], "ombari_core"),
}
STRING = r'(?:"(?:[^"\\\n]|\\.)*"|`(?:[^`\\]|\\.)*`)'


def dump(obj):
    return json.dumps(obj, indent=2, ensure_ascii=False).encode()


def load(data):
    return json.loads(data.decode("utf-8-sig"))


def icon():
    """16x16 Triarch Sigil: a gold ring holding three gems (dust, thorns, madness)."""
    px = [[(0, 0, 0, 0)] * 16 for _ in range(16)]
    for y in range(16):
        for x in range(16):
            r = ((x - 7.5) ** 2 + (y - 7.5) ** 2) ** 0.5
            if r <= 7.6:
                px[y][x] = (58, 40, 18, 255) if r > 6.6 else (214, 168, 62, 255) if r > 5.2 else (46, 34, 52, 255)
    for (cx, cy), main, light in (((8, 5), (232, 190, 110, 255), (255, 235, 180, 255)),
                                  ((5, 10), (86, 170, 72, 255), (170, 235, 140, 255)),
                                  ((11, 10), (176, 78, 214, 255), (232, 170, 255, 255))):
        for dx, dy in ((0, -1), (-1, 0), (0, 0), (1, 0), (0, 1)):
            px[cy + dy][cx + dx - (1 if cx == 8 else 0)] = main
        px[cy - 1][cx - (1 if cx == 8 else 0)] = light
    raw = b"".join(b"\0" + b"".join(bytes(p) for p in row) for row in px)
    chunk = lambda t, d: struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d))
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", 16, 16, 8, 6, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


def rename_lang(text, done):
    for key, (old, new, item) in CORES.items():
        text, n = re.subn(rf"(?m)^((?:item\.5fs_br:{item}|tile\.5fs_br:{item}\.name)=)[^\r\n#~\t]*", rf"\g<1>{new}", text)
        done["names"] += n
    return text


def phrases(text):
    for old, new, _ in CORES.values():
        text = re.sub(re.escape(old) + r"(?![a-z])", new, text)
    return text.replace("Malgoreth's Core", "Infernal Brand")


def script(text, done):
    text = phrases(text)
    for key, (_, new, _i) in CORES.items():
        keys = (f"guide.item.{key}_core.name", f"guide.items_tools.btn.{key}_core",
                f"guide.items_tools.boss_cores.btn.{key}", f"ui.iris_pedestal.name.{key}")
        for k in keys:
            text, n = re.subn(rf'("{re.escape(k)}": ){STRING}', lambda m: m[1] + json.dumps(new), text)
            done["keys"] += n
        if key in BOSS:
            line = f"Drops from {BOSS[key]}. Cannot be duplicated."
            text, n = re.subn(rf'("guide\.item\.{key}_core\.crafting": ){STRING}', lambda m: m[1] + json.dumps(line), text)
            done["crafting"] += n
    # Iris's guide page no longer lists the hide
    start = text.index('iris_of_the_end: { name: "Iris of the End"')
    end = text.index("pirate_captain: { name:", start)
    block, n = re.subn(r', "Drops Ironclad Hide for top-tier armor"', "", text[start:end])
    done["iris_guide"] += n
    return text[:start] + block + text[end:]


def bump(data):
    def walk(node):
        if isinstance(node, dict):
            return {k: [1, 1, 41] if k == "version" and v == [1, 1, 40] else walk(v) for k, v in node.items()}
        return [walk(v) for v in node] if isinstance(node, list) else node
    return dump(walk(json.loads(data.decode("utf-8-sig").replace("1.1.40", "1.1.41"))))


def edit(pack, name, data, done):
    if name == "manifest.json":
        done["manifest"] += 1
        return bump(data)
    if name.startswith("texts/") and name.endswith(".lang"):
        text = rename_lang(data.decode("utf-8-sig"), done)
        if name.startswith("texts/en_"):
            text = phrases(text)
        if pack in ("BR_BP.mcpack", "BR_RP.mcpack"):
            text = text.rstrip("\n") + "\nitem.5fs_br:triarch_sigil=Triarch Sigil\n"
        return text.encode()
    if pack == "BR_RP.mcpack" and name == "textures/item_texture.json":
        text = data.decode("utf-8-sig")
        text, n = re.subn(r'("texture_data"\s*:\s*\{)', r'\1\n\t\t"5fs_br:triarch_sigil": {"textures": ["textures/items/minerals/triarch_sigil"]},', text, count=1)
        done["texture"] += n
        return text.encode()
    if pack != "BR_BP.mcpack":
        return data
    if name in NO_COPY:
        done["no_copy"] += 1
        return None
    if name == "scripts/imports.js":
        return script(data.decode("utf-8"), done).encode()
    if name == "entities/mobs/pirates/pirate_captain.json":
        text = data.decode("utf-8-sig")
        assert text.count("strength 10 2 false") == 1
        done["buff"] += 1
        return text.replace("strength 10 2 false", "strength 10 0 false").encode()
    if name == "loot_tables/entities/iris_of_the_end.json":
        table = load(data)
        keep = [p for p in table["pools"] if not any(e.get("name") == "5fs_br:ironclad_hide" for e in p["entries"])]
        done["iris_loot"] += len(table["pools"]) - len(keep)
        table["pools"] = keep
        return dump(table)
    if name == "recipes/furnaces/compact_raw_dragonite.json":
        recipe = load(data)
        recipe["minecraft:recipe_furnace"]["output"] = "5fs_br:compact_dragonite_nugget"
        done["smelt"] += 1
        return dump(recipe)
    for piece, (pattern, core) in DRAGONITE.items():
        if name == f"recipes/items/gear/dragonite/dragonite_{piece}.json":
            recipe = load(data)
            body = recipe["minecraft:recipe_shaped"]
            body["pattern"] = pattern
            body["key"]["X"] = {"item": f"5fs_br:{core}"}
            body["unlock"].append({"item": f"5fs_br:{core}"})
            done["dragonite"] += 1
            return dump(recipe)
    return data


def main():
    done = dict.fromkeys("manifest names keys crafting iris_guide no_copy buff iris_loot smelt dragonite texture".split(), 0)
    source = zipfile.ZipFile(SRC)
    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as out:
        for pack in source.namelist():
            inner, buf = zipfile.ZipFile(io.BytesIO(source.read(pack))), io.BytesIO()
            with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
                for name in inner.namelist():
                    data = edit(pack, name, inner.read(name), done)
                    if data is not None:
                        z.writestr(name, data)
                if pack == "BR_BP.mcpack":
                    z.writestr("items/triarch_sigil.json", dump({"format_version": "1.26.0", "minecraft:item": {
                        "description": {"identifier": "5fs_br:triarch_sigil", "menu_category": {"category": "items"}},
                        "components": {"minecraft:icon": "5fs_br:triarch_sigil", "minecraft:fire_resistant": {}}}}))
                    cores = ["mummified_pharoah_core", "ombari_core", "crystalline_berserker_core"]
                    z.writestr("recipes/items/cores/triarch_sigil.json", dump({"format_version": "1.20.80", "minecraft:recipe_shapeless": {
                        "description": {"identifier": "5fs_br:triarch_sigil"}, "tags": ["crafting_table"],
                        "ingredients": [{"item": f"5fs_br:{c}"} for c in cores],
                        "unlock": [{"item": f"5fs_br:{c}"} for c in cores],
                        "result": {"item": "5fs_br:triarch_sigil"}}}))
                if pack == "BR_RP.mcpack":
                    z.writestr("textures/items/minerals/triarch_sigil.png", icon())
            out.writestr(pack, buf.getvalue())
    print(done)
    assert done["manifest"] == 3 and done["no_copy"] == 4 and done["buff"] == 1 and done["smelt"] == 1
    assert done["dragonite"] == 3 and done["texture"] == 1 and done["iris_loot"] == 1 and done["iris_guide"] == 1


if __name__ == "__main__":
    main()
