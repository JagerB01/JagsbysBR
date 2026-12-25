"""Build Averoth BR 1.1.16 (crafting balance) from the 1.1.15 mcaddon."""
import io, json, re, sys, zipfile
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "Averoth_BR_1.1.15_HUD_v5.mcaddon"
OUT = ROOT / "Averoth_BR_1.1.16.mcaddon"

WEAPON = re.compile(r"5fs_br:\w*(sword|pickaxe|_axe|shovel|_hoe|hammer|paxel|scythe|spear|wand|mace|shield|trident)$")
KEEP = {"5fs_br:" + n for n in ("crystalline_pickaxe", "cobalt_pickaxe", "builder_wand", "torch_wand", "shrinkify_wand")}
ARMOR = re.compile(r"5fs_br:(cobalt|obsidian)_(helmet|chestplate(_cape_of_\w+)?|leggings|boots)$")
stats = Counter()

def disabled(name):
    name = re.sub(r":\d+$", "", name or "")
    return bool(WEAPON.match(name)) and name not in KEEP and not re.search("chestplate|:cape_", name)

def load(data):
    text = data.decode("utf-8-sig")
    try:
        return json.loads(text)
    except ValueError:
        text = re.sub(r'("(?:\\.|[^"\\])*")|//[^\n]*|/\*.*?\*/', lambda m: m.group(1) or "", text, flags=re.S)
        return json.loads(re.sub(r",(\s*[}\]])", r"\1", text))

def dump(obj):
    return json.dumps(obj, indent=2, ensure_ascii=False).encode()

def sub1(text, old, new, count=1):
    found = text.count(old)
    assert found == count, (old, found)
    return text.replace(old, new)

def loot(node):
    """Swap disabled items for empty entries so every other item keeps its odds."""
    changed = 0
    if isinstance(node, dict):
        if node.get("type") == "item" and disabled(node.get("name")):
            keep = {k: node[k] for k in ("weight", "quality", "conditions") if k in node}
            node.clear()
            node.update(type="empty", **keep)
            return 1
        return sum(loot(v) for v in node.values())
    if isinstance(node, list):
        return sum(loot(v) for v in node)
    return changed

def trades(doc):
    changed = 0
    for tier in doc["tiers"]:
        for holder in tier.get("groups", [tier]):
            old = holder.get("trades", [])
            new = [t for t in old if not any(disabled(g.get("item")) or any(disabled(c.get("item")) for c in g.get("choice", [])) for g in t["gives"])]
            changed += len(old) - len(new)
            holder["trades"] = new
        if "groups" in tier:
            tier["groups"] = [g for g in tier["groups"] if g["trades"]]
    return changed

def script(text):
    # Ore Grinder: no bonus without Meteorite Ingot fuel (which still doubles).
    for raw, dust, old, new in [
        ("minecraft:raw_iron", "raw_iron_dust", 2, 1), ("minecraft:raw_gold", "raw_gold_dust", 2, 1),
        ("minecraft:raw_copper", "raw_copper_dust", 2, 1), ("minecraft:quartz", "raw_quartz_dust", 6, 1),
        ("5fs_br:raw_sulfur", "raw_sulfur_dust", 6, 1), ("5fs_br:raw_crystalline", "raw_crystalline_shard", 3, 9),
        ("5fs_br:meteorite_debris", "raw_meteorite_dust", 2, 1), ("5fs_br:raw_dragonite", "raw_dragonite_dust", 3, 1),
        ("5fs_br:raw_cobalt", "raw_cobalt_dust", 3, 1)]:
        head = f'"{raw}": {{ required: 1, outputs: [{{ typeId: "5fs_br:{dust}", amount: '
        text = sub1(text, head + f"{old} }}", head + f"{new} }}")
    # Silk Touch dragonite ore smelts into a nugget, like raw dragonite.
    text = sub1(text, '"5fs_br:dragonite_ore": "5fs_br:dragonite_ingot"', '"5fs_br:dragonite_ore": "5fs_br:dragonite_nugget"')
    # Forge: one Netherite Scrap per Meteorite Ingot, matching the table recipe.
    text = sub1(text, '[["5fs_br:compact_meteorite_scrap"], ["5fs_br:compact_netherite_scrap"]]',
                      '[["5fs_br:compact_meteorite_scrap"], ["minecraft:netherite_scrap"]]')
    # Smithing Table: no more Meteorite weapon or tool upgrades (armor stays).
    line = re.search(r"^var _D = \{.*$", text, re.M).group(0)
    new = line
    for kind in ("sword", "pickaxe", "axe", "shovel", "hoe", "hammer", "spear", "scythe", "trident", "mace"):
        new, n = re.subn(rf'"5fs_br:crystalline_{kind}": "5fs_br:meteorite_{kind}"(, )?', "", new)
        stats["upgrades removed"] += n
    text = sub1(text, line, new)
    # Quest rewards that handed out disabled weapons/tools.
    for item in ("steel_hammer", "crystalline_hammer", "diamond_scythe", "obsidian_hoe"):
        text = sub1(text, f'items: [{{ id: "5fs_br:{item}", amount: 1 }}]', "items: []")
    # English guide text.
    for old, new in [
        ("Meteorite Ingot: Compact Meteorite Scrap + Compact Netherite Scrap", "Meteorite Ingot: Compact Meteorite Scrap + Netherite Scrap"),
        ("A powerful machine that multiplies ore output", "Grinds ores. Only Meteorite Ingot fuel increases the yield"),
        ("Enhanced with Ore Grinder for double output\\\\nAll vanilla iron uses", "All vanilla iron uses"),
        ("Enhanced with Ore Grinder for double output\\\\nAll vanilla gold uses", "All vanilla gold uses"),
        ("Enhanced with Ore Grinder for double output\\\\nAll vanilla copper uses", "All vanilla copper uses"),
        ("Massively enhanced with Ore Grinder (6x output!)\\\\nAll vanilla quartz uses", "All vanilla quartz uses"),
        ("Meteorite Ingot as fuel makes 3x -> 6x, 4x -> 8x, 6x -> 12x on raw ores; ingot step-downs are not doubled",
         "Without it, grinding gives no extra yield; ingot step-downs are not doubled")]:
        assert old in text, old
        text = text.replace(old, new)  # some languages reuse the English line
    for ore in ("iron", "gold", "copper", "quartz", "sulfur", "crystalline", "meteorite", "cobalt", "dragonite"):
        pat = rf'("guide\.ore\.{ore}\.crushing": `)\d+x multiplier(?: \(\d+x with Meteorite Fuel\))?'
        text, n = re.subn(pat, r"\g<1>No bonus (2x with Meteorite Fuel)", text, count=1)
        stats["guide crushing lines"] += n
    return text

def patch(pack, name, data):
    """Return new bytes, or None to delete the file."""
    if pack == "BR_BP":
        if name == "scripts/imports.js":
            return script(data.decode()).encode()
        if name.startswith("items/") and name.endswith(".json"):
            if ARMOR.match(load(data)["minecraft:item"]["description"]["identifier"]):
                stats["armor items deleted"] += 1
                return None
        if name.startswith("recipes/") and name.endswith(".json"):
            doc = load(data)
            for key, r in doc.items():
                if not key.startswith("minecraft:recipe"):
                    continue
                res = r.get("result", r.get("output"))
                res = res[0] if isinstance(res, list) else res
                out = res if isinstance(res, str) else (res or {}).get("item", "")
                if disabled(out) or ARMOR.match(out):
                    stats["recipes deleted"] += 1
                    return None
                if re.match(r"recipes/items/gear/iron/iron_(helmet|chestplate|leggings|boots)\.json$", name):
                    text = sub1(data.decode("utf-8-sig"), "5fs_br:tough_hide", "5fs_br:worn_hide", data.count(b"5fs_br:tough_hide"))
                    stats["iron recipes"] += 1
                    return text.encode()
                if name == "recipes/blocks/ores/meteorite_ingot.json":
                    scrap = next(i for i in r["ingredients"] if i["item"] == "minecraft:netherite_scrap")
                    assert scrap["count"] == 2
                    scrap["count"] = 1
                    stats["ingot recipe"] += 1
                    return dump(doc)
                if name == "recipes/items/misc/upgrades/meteorite_upgrade.json":
                    assert r["key"]["I"]["item"] == "5fs_br:meteorite_ingot"
                    r["key"]["I"]["item"] = "minecraft:diamond"
                    stats["template recipe"] += 1
                    return dump(doc)
        if name.startswith(("loot_tables/", "trading/")) and name.endswith(".json"):
            doc = load(data)
            if name.startswith("loot_tables/"):
                n = loot(doc); stats["loot entries blanked"] += n
            else:
                n = trades(doc) if "tiers" in doc else 0; stats["trades removed"] += n
            return dump(doc) if n else data
    if name.startswith("attachables/") and name.endswith(".json"):
        ident = load(data)["minecraft:attachable"]["description"]["identifier"]
        if ARMOR.match(ident.split(".")[0]):
            stats[pack + " attachables deleted"] += 1
            return None
    if name.startswith("item_catalog/"):
        doc = load(data)
        for cat in doc["minecraft:crafting_items_catalog"]["categories"]:
            for group in cat["groups"]:
                group["items"] = [i for i in group["items"] if not (isinstance(i, str) and ARMOR.match(i))]
            cat["groups"] = [g for g in cat["groups"] if g["items"]]
        return dump(doc)
    return data

def bump(data, old, new):
    doc = load(data)
    def walk(node):
        if isinstance(node, dict):
            return {k: (new if k == "version" and v == old
                        else ".".join(map(str, new)) if k == "version" and v == ".".join(map(str, old))
                        else walk(v)) for k, v in node.items()}
        return [walk(v) for v in node] if isinstance(node, list) else node
    return dump(walk(doc))

def main():
    source = zipfile.ZipFile(SRC)
    packs = {}
    for pack_file in source.namelist():
        pack = pack_file[:-len(".mcpack")]
        inner = zipfile.ZipFile(io.BytesIO(source.read(pack_file)))
        files, changed = [], False
        for info in inner.infolist():
            data = inner.read(info)
            new = data if info.is_dir() else patch(pack, info.filename, data)
            changed |= new != data
            if new is not None:
                files.append((info, new))
        packs[pack_file] = (files, changed)
    visuals_changed = packs["Bedrock_Reimagined_RP.mcpack"][1]
    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as out:
        for pack_file, (files, changed) in packs.items():
            buf = io.BytesIO()
            with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
                for info, data in files:
                    if info.filename == "manifest.json":
                        data = bump(data, [1, 1, 15], [1, 1, 16])
                        if visuals_changed:
                            data = bump(data, [1, 0, 418], [1, 0, 419])
                    z.writestr(info.filename, data)
            out.writestr(pack_file, buf.getvalue())
    print(dict(stats), "visuals changed:", visuals_changed, OUT.stat().st_size)

main()
