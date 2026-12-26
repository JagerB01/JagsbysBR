"""Build Averoth BR 1.1.42 from 1.1.41 (see claude/crafting-overhaul.md and claude/next-patches.md in the Project).

- Iris ritual: Heart of the Sea, Echo Shard, Totem of Undying and Block of Emerald replace the three Tyrant
  drops and the Infernal Brand. Placing, holograms, names and guide text all follow.
- The Pirate Captain keeps at most 10 summoned pirates alive. They carry `minescape:summoned` (half Slayer XP).
- Ancient Bark no longer repairs Requiem; Myths and Magic's Hymn of Renewal does.
"""
import io, json, re, zipfile
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
SRC, OUT = ROOT / "Averoth_BR_1.1.41.mcaddon", ROOT / "Averoth_BR_1.1.42.mcaddon"
OLD, NEW = "1.1.41", "1.1.42"
STRING = r'(?:"(?:[^"\\\n]|\\.)*"|`(?:[^`\\]|\\.)*`)'

# offering that leaves: (offering that replaces it, item)
SWAP = {
    "crystalline_berserker": ("heart_of_the_sea", "minecraft:heart_of_the_sea"),
    "malgoreth": ("emerald_block", "minecraft:emerald_block"),
    "mummified_pharaoh": ("echo_shard", "minecraft:echo_shard"),
    "ombari": ("totem_of_undying", "minecraft:totem_of_undying"),
}
CORE_ITEM = {"mummified_pharaoh": "mummified_pharoah_core"}
# hologram order: flat pictures first, then blocks
FLAT = ["heart_of_the_sea", "echo_shard", "totem_of_undying", "redwood_sentinel", "pirate_captain",
        "thunderbird_feather", "phoenix_feather", "meteorite_ingot"]
BLOCKS = ["diamond_block", "crystalline_block", "steel_block", "emerald_block"]
ART = {"heart_of_the_sea": "items/heartofthesea_closed", "echo_shard": "items/echo_shard",
       "totem_of_undying": "items/totem", "emerald_block": "blocks/emerald_block"}

# language: (core phrase in the ritual guide, separator, diamond block, names of the four new offerings)
TEXT = {
    "en": ("all 6 boss §dCores§r, ", ", ", "Block of Diamond", ("Heart of the Sea", "Echo Shard", "Totem of Undying", "Block of Emerald")),
    "ru": ("все 6 §dЯдер§r боссов, ", ", ", "Алмазный блок", ("Сердце моря", "Осколок эха", "Тотем бессмертия", "Изумрудный блок")),
    "fr": ("les 6 §dNoyaux§r de boss, ", ", ", "Bloc de diamant", ("Cœur de la mer", "Éclat d'écho", "Totem d'immortalité", "Bloc d'émeraude")),
    "es": ("los 6 §dNúcleos§r de jefe, ", ", ", "Bloque de diamante", ("Corazón del mar", "Fragmento de eco", "Tótem de la inmortalidad", "Bloque de esmeralda")),
    "pt": ("os 6 §dNúcleos§r de chefe, ", ", ", "Bloco de Diamante", ("Coração do Mar", "Fragmento de Eco", "Totem da Imortalidade", "Bloco de Esmeralda")),
    "ja": ("6つのボスの§dコア§r、", "、", "ダイヤモンドブロック", ("海洋の心", "残響の欠片", "不死のトーテム", "エメラルドブロック")),
    "it": ("tutti i 6 §dNuclei§r dei boss, ", ", ", "Blocco di diamante", ("Cuore del mare", "Frammento d'eco", "Totem dell'immortalità", "Blocco di smeraldo")),
    "zh": ("全部 6 个Boss§d核心§r、", "、", "钻石块", ("海洋之心", "回响碎片", "不死图腾", "绿宝石块")),
}
TABLES = ["en", "ru", "fr", "es", "pt", "ja", "it", "zh"]  # order of the script's string tables
ORDER = ("heart_of_the_sea", "echo_shard", "totem_of_undying", "emerald_block")
USE = {k: "Used in the Triarch Sigil and Dragonite armor" for k in ("mummified_pharaoh", "ombari", "crystalline_berserker")}
USE["malgoreth"] = "Used in the Hymn of Renewal, which repairs Requiem armor"
TOOLTIP = {k: r"§7Boss drop. Used in the\n§7Triarch Sigil and in\n§7Dragonite armor." for k in USE}
TOOLTIP["malgoreth"] = r"§7Boss drop. Used in the\n§7Hymn of Renewal, which\n§7repairs Requiem armor."
TIPS = {
    "tip.item.boss_core_any": "Offer the §bCaptain's Oath§r and §bElder Sap§r with ten other items at the top of an §bIris Tower§r to summon the final boss: Iris of the End!",
}
done = {}


def count(key, n=1):
    done[key] = done.get(key, 0) + n


def dump(obj):
    return json.dumps(obj, indent=2, ensure_ascii=False).encode()


def decode(s):
    return re.sub(r"\\u([0-9A-Fa-f]{4})|\\x([0-9A-Fa-f]{2})", lambda m: chr(int(m[1] or m[2], 16)), s)


def encode(s):
    return "".join(c if ord(c) < 127 else f"\\x{ord(c):02X}" if ord(c) < 256 else f"\\u{ord(c):04X}" for c in s)


def ritual(text, lang):
    """The guide sentence listing the offerings."""
    cores, sep, diamond, names = TEXT[lang]
    assert cores in text and diamond in text, lang
    first = sep.join(("Captain's Oath", "Elder Sap") + names[:3]) + sep
    return text.replace(cores, first).replace(diamond, diamond + sep + names[3], 1)


def strip_ritual(text, key, english):
    """Abilities of an item that is no longer an offering."""
    lines = text.split("\\n") if "\\\\n" not in text else text.split("\\\\n")
    glue = "\\n" if "\\\\n" not in text else "\\\\n"
    kept = [l for l in lines[1:] if "Iris" not in l]
    return glue.join(([USE[key]] if english or not kept else []) + kept)


def lang_file(text, code):
    lang = code[:2]
    if "ui.iris_pedestal.name.ombari=" in text:
        for old, (new, _) in SWAP.items():
            text, n = re.subn(rf"(?m)^ui\.iris_pedestal\.name\.{old}=[^\r\n]*", f"ui.iris_pedestal.name.{new}=" + TEXT[lang][3][ORDER.index(new)], text)
            count("lang_names", n)
    text, n = re.subn(r"(?m)^(guide\.how_to_play\.bosses\.iris_of_the_end\.info=)([^\r\n]*)", lambda m: m[1] + ritual(m[2], lang), text)
    count("lang_info", n)
    for key in SWAP:
        item = CORE_ITEM.get(key, key + "_core")
        def tooltip(m):
            rest = m[2].split(r"\n\n", 1)[1]
            return m[1] + (TOOLTIP[key] + r"\n\n" if lang == "en" else "") + rest
        text, n = re.subn(rf"(?m)^(tile\.5fs_br:{item}\.tooltip=)([^\r\n]*)", tooltip, text)
        count("lang_tooltip", n)
        text = re.sub(rf"(?m)^(guide\.item\.{key}_core\.abilities=)([^\r\n]*)", lambda m: m[1] + strip_ritual(m[2], key, lang == "en"), text)
        if key == "malgoreth":
            text = re.sub(r"(?m)^(guide\.item\.malgoreth_core\.crafting=)[^\r\n]*", r"\g<1>Drops from Malgoreth. Cannot be duplicated.", text)
    for key, tip in TIPS.items():
        text = re.sub(rf"(?m)^({re.escape(key)}=)[^\r\n]*", lambda m: m[1] + tip, text)
    return text


def once(text, old, new):
    assert text.count(old) == 1, (text.count(old), old[:80])
    count("script")
    return text.replace(old, new)


def script(text):
    # Ritual
    old_list = '["crystalline_berserker", "malgoreth", "mummified_pharaoh", "ombari", "pirate_captain", "redwood_sentinel", "thunderbird_feather",'
    text = once(text, "var Od = " + old_list, 'var Od = ["heart_of_the_sea", "emerald_block", "echo_shard", "totem_of_undying", "pirate_captain", "redwood_sentinel", "thunderbird_feather",')
    for old, (new, _) in SWAP.items():
        i = iter(TABLES)
        text, n = re.subn(rf'"ui\.iris_pedestal\.name\.{old}": {STRING}',
                          lambda m: f'"ui.iris_pedestal.name.{new}": "' + encode(TEXT[next(i)][3][ORDER.index(new)]) + '"', text)
        assert n == 8, (old, n)
    i = iter(TABLES)
    text, n = re.subn(rf'("guide\.how_to_play\.bosses\.iris_of_the_end\.info": )({STRING})', lambda m: m[1] + encode(ritual(decode(m[2]), next(i))), text)
    assert n == 8, n
    for key in SWAP:
        i = iter(TABLES)
        text, n = re.subn(rf'("guide\.item\.{key}_core\.abilities": ")((?:[^"\\]|\\.)*)"',
                          lambda m: m[1] + encode(strip_ritual(decode(m[2]), key, next(i) == "en")) + '"', text)
        assert n == 8, (key, n)
        # the plain-English copy of the guide
        start = text.index(f"{key}_core: {{ name:")
        end = text.index("}", start)
        block = text[start:end]
        assert block.count('"One of the 12 offerings for the Iris Tower ritual"') == 1
        block = block.replace("One of the 12 offerings for the Iris Tower ritual", USE[key])
        block = re.sub(rf'crafting: {STRING}, craftingStation: "crafting_table", ', "", block)
        assert "Duplication" not in block
        text = text[:start] + block + text[end:]
    for key, tip in TIPS.items():
        tip = encode(tip)
        text, n = re.subn(rf'("{re.escape(key)}": ){STRING}', lambda m: m[1] + f'"{tip}"', text)
        text, k = re.subn(rf'(tipKey: "{re.escape(key)}", tip: ){STRING}', lambda m: m[1] + f'"{tip}"', text)
        assert n and k == 1, (key, n, k)
    text, n = re.subn(r"a key ingredient in getting to the end\.", "a key ingredient in endgame armor.", text)
    text, k = re.subn(r"which is needed to get to the End\.", "which is used in endgame armor.", text)
    assert n == 2 and k == 2, (n, k)

    # Pirate Captain: at most 10 of his own summons alive
    head = "function pJ(e12) {\n  zTe(e12);\n  let t = e12.location, a = e12.dimension, i = Math.floor(Math.random() * 3) + 2, n = PTe(t, a);\n"
    text = once(text, head, head + "  let crew = `br_crew_${e12.id}`, alive = a.getEntities({ tags: [crew] }).length;\n")
    text = once(text, "    for (let o of ITe) {\n      if (Math.random() > o.chance) continue;\n      let l = gq(a.spawnEntity(o.pirate, s)),",
                "    for (let o of ITe) {\n      if (alive >= 10) return;\n      if (Math.random() > o.chance) continue;\n      let p0 = gq(a.spawnEntity(o.pirate, s));\n"
                "      alive++, p0.addTag(crew), p0.addTag(\"minescape:summoned\");\n      let l = p0,")

    # Requiem: no Ancient Bark
    text = once(text, 'y3e = /* @__PURE__ */ new Set(["5fs_br:pet_wolf",',
                'y3e = /* @__PURE__ */ new Set(["mm:demon_helmet", "mm:demon_chestplate", "mm:demon_leggings", "mm:demon_boots", "5fs_br:pet_wolf",')
    note = r'"\xA7r\xA77Ancient Bark cannot repair this"'
    text = once(text, "r.push(Mn[Math.min(p, 3)] ?? Mn[0]);", f'r.push(String(a.typeId).startsWith("mm:demon_") ? {note} : Mn[Math.min(p, 3)] ?? Mn[0]);')
    text = once(text, "u.push(Mn[Math.min(y, 3)] ?? Mn[0]);", f'u.push(String(l.typeId).startsWith("mm:demon_") ? {note} : Mn[Math.min(y, 3)] ?? Mn[0]);')
    return text


def pedestal(data):
    root = json.loads(re.sub(r"(?m)^\s*//.*$", "", data.decode("utf-8-sig")))
    entity = root["minecraft:entity"]
    for name in ("5fs_br:boss_core", "5fs_br:hologram"):
        prop = entity["description"]["properties"][name]
        prop["values"] = [SWAP[v][0] if v in SWAP else v for v in prop["values"]]
        assert len(prop["values"]) <= 16 and len(set(prop["values"])) == len(prop["values"])
    # what a gray pedestal accepts (its tag covered every boss drop)
    place = entity["component_groups"]["5fs_br:gray_pedestal"]["minecraft:interact"]["interactions"][0]
    options = place["on_interact"]["filters"]["all_of"][1]["any_of"]
    assert options[0]["test"] == "has_equipment_tag"
    held = lambda item: {"test": "has_equipment", "subject": "other", "domain": "hand", "value": item}
    options[0:1] = [held(f"5fs_br:{i}") for i in ("pirate_captain_core", "redwood_sentinel_core", "thunderbird_feather", "phoenix_feather")]
    options += [held(item) for _, item in SWAP.values()]
    # what a gray pedestal says it holds
    steps = entity["events"]["5fs_br:gray_core_update"]["sequence"]
    for step in list(steps):
        core = step["set_property"]["5fs_br:boss_core"]
        if core not in SWAP:
            continue
        step["set_property"]["5fs_br:boss_core"] = "none"  # one left on a pedestal from before: take it back
        steps.append({"filters": {"test": "has_equipment", "domain": "hand", "operator": "==", "value": SWAP[core][1]},
                      "set_property": {"5fs_br:boss_core": SWAP[core][0]}})
        count("pedestal")
    return dump(root)


def client(data):
    root = json.loads(data.decode("utf-8-sig"))
    d = root["minecraft:client_entity"]["description"]
    for old, (new, _) in SWAP.items():
        del d["textures"]["holo_" + old]
        d["textures"]["holo_" + new] = "textures/entity/pedestal_hologram/" + new
    order = FLAT + BLOCKS
    d["scripts"]["pre_animation"][1] = "v.holo_index = " + " : ".join(f"q.property('5fs_br:hologram') == '{n}' ? {i}" for i, n in enumerate(order)) + " : -1;"
    assert all("holo_" + n in d["textures"] for n in order)
    count("client")
    return dump(root)


def controllers(data):
    root = json.loads(data.decode("utf-8-sig"))
    c = root["render_controllers"]["controller.render.pedestal_hologram"]
    c["arrays"]["textures"]["Array.hologram"] = ["Texture.holo_" + n for n in FLAT + BLOCKS]
    c["part_visibility"] = [{"holo_sprite": f"v.holo_index < {len(FLAT)}"}, {"holo_block": f"v.holo_index >= {len(FLAT)}"}]
    count("controllers")
    return dump(root)


def hologram(png):
    """Same look as the pack's other holograms: brighter and see-through."""
    im = Image.open(io.BytesIO(png)).convert("RGBA")
    assert im.size == (16, 16)
    px = im.load()
    for y in range(16):
        for x in range(16):
            r, g, b, a = px[x, y]
            px[x, y] = (min(255, r + 45), min(255, g + 45), min(255, b + 45), 179) if a else (0, 0, 0, 0)
    buf = io.BytesIO()
    im.save(buf, "PNG")
    return buf.getvalue()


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
    if name.startswith("texts/") and name.endswith(".lang"):
        code = name[6:-5]
        return lang_file(data.decode("utf-8-sig"), code).encode()
    if pack == "BR_BP.mcpack":
        if name == "scripts/imports.js":
            return script(data.decode()).encode()
        if name == "entities/misc/pedestal_entity.json":
            return pedestal(data)
    if pack == "BR_RP.mcpack":
        if name == "entity/misc/pedestal_entity.json":
            return client(data)
        if name == "render_controllers/pedestal.render_controllers.json":
            return controllers(data)
        if name in {f"textures/entity/pedestal_hologram/{old}.png" for old in SWAP}:
            count("old_art")
            return None
    return data


def main():
    source = zipfile.ZipFile(SRC)
    visuals = zipfile.ZipFile(io.BytesIO(source.read("Bedrock_Reimagined_RP.mcpack")))
    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as out:
        for pack in source.namelist():
            inner, buf = zipfile.ZipFile(io.BytesIO(source.read(pack))), io.BytesIO()
            with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
                for name in inner.namelist():
                    data = edit(pack, name, inner.read(name))
                    if data is not None:
                        z.writestr(name, data)
                if pack == "BR_RP.mcpack":
                    for new, art in ART.items():
                        z.writestr(f"textures/entity/pedestal_hologram/{new}.png", hologram(visuals.read(f"textures/{art}.png")))
            out.writestr(pack, buf.getvalue())
    print(done)
    assert done["manifest"] == 3 and done["pedestal"] == 4 and done["old_art"] == 4 and done["client"] == done["controllers"] == 1


if __name__ == "__main__":
    main()
