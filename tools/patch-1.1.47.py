"""Build Averoth BR 1.1.47 from 1.1.46.

- Jagsby's Brewbook gets the new quests (tools/quests: data.py is the list, book.js the code, build.py checks both).
  The old ten chapters, their code, their texts and the test tools that used them are gone.
- Quests listen to events. The old scans (a 15 block mob search and more every 5 seconds, a health, hunger, mana and
  riding check every second) are gone; one biome look every 10 seconds is left, and it stops once all are found.
- First join texts say Jagsby's Cauldron. Outdated guide text is corrected: ring values, bag slots, spell costs, boss gear.
Use with MineScape 1.6.138.
"""
import io, json, re, zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC, OUT, QUESTS = ROOT / "Averoth_BR_1.1.46.mcaddon", ROOT / "Averoth_BR_1.1.47.mcaddon", ROOT / "tools/quests"
OLD, NEW = "1.1.46", "1.1.47"
S, done = "\u00a7", {}
TIERS = ("Rusted", "Cracked", "Worn", "Chipped", "Pristine")


def tiers(name, line, values):
    return "\\n".join(f"{t} Ring of {name}: {line.format(v)}" for t, v in zip(TIERS, values))


GEAR = {  # one line each: claude/br-boss-tiers.md
    "pirate_captain": "Steel or Diamond Armor & Sword",
    "redwood_sentinel": "Steel or Diamond Armor & Sword",
    "iris_of_the_end": "Protection IV Diamond or enchanted Netherite Armor, a matching Sword and a few Golden Apples",
    "mummified_pharaoh": "Fully Enchanted Netherite Armor & Sword, multiple Shields and 10 Golden Apples",
    "ombari": "Fully Enchanted Ametrine, Enderite or Aetherium Armor, a strong Wand or Spellbook and 10 Golden Apples",
    "crystalline_berserker": "Fully Enchanted Enderite or Aetherium Armor, your best weapon, 10+ Golden Apples & Potions",
    "malgoreth": "Dragonite or Requiem Armor, your best weapon, 2 Pristine Rings of Health, 16 Golden Apples and Splash Potions of Strength II",
}
A = "guide.accessory."
TEXT = {  # shown in every language: names, or English where a translation would now be wrong
    "ui.welcome.lang.title": "Welcome to Jagsby's Cauldron",
    "ui.welcome.confirm.body": f"Welcome to {S}6Jagsby's Cauldron{S}r!\\n\\nYour {S}bBrewbook{S}r holds the quests, the guides and the settings. The first quests show you where to start.\\n\\n{S}7Built on Bedrock Reimagined by 5 Frame Studios. Their links are under About in the Brewbook.{S}r",
    "guide.how_to_play.quests.body": f"{S}l{S}6What are Quests?{S}r\\n\\nQuests are a path through the whole realm, from your first tools to Malgoreth and the End. Nothing is locked behind them: do them in any order.\\n\\n{S}l{S}eHow They Work:{S}r\\nQuests fill in by themselves when you get, place, find or beat something. Things you already did count wherever the game can tell.\\n\\n{S}l{S}eRewards:{S}r\\nEvery quest pays experience, and harder ones pay more. The Tome quest also gives your Accessory Bag. Claim rewards in {S}bJagsby's Brewbook{S}r, or turn on auto claim in its settings.",
    A + "pharaohs_rings.tiers": tiers("Pharaoh's Curse", "{} on hit", [f"{n}% chance to inflict Weakness {w}" for n, w in ((10, "I"), (15, "I"), (20, "I"), (25, "I"), (30, "II"))]),
    A + "pharaohs_rings.abilities": "Chance to apply Weakness when you hit a mob\\nHigher tiers proc more often, and Pristine applies the stronger Weakness\\nTwo rings together never go above 30%\\nThemed after the ancient pyramid loot tables",
    A + "health_rings.tiers": tiers("Health", "+{}", ["1 heart", "2 hearts", "3 hearts", "4 hearts", "5 hearts"]),
    A + "health_rings.abilities": "Raises your maximum health while in your Accessory Bag\\nStacks with other health bonuses\\nThe Legendary bag holds a second ring",
    A + "magnetism_rings.name": "Rings of Spoils",
    A + "magnetism_rings.tiers": tiers("Spoils", "Attracts mob loot within {} blocks", (2, 2.5, 3, 3.5, 4)),
    A + "magnetism_rings.abilities": "Pulls the loot of mobs toward you\\nHigher tiers extend the pull radius",
    A + "experience_rings.tiers": tiers("Experience", "+{}% XP gain", (5, 10, 15, 20, 25)),
    A + "experience_rings.abilities": "Chance to spawn a bonus XP orb alongside the ones you earn\\nHigher tiers proc more often\\nGreat for leveling up enchantments",
    A + "greed_rings.tiers": tiers("Greed", "+{}% mob drop chance", (5, 10, 15, 20, 25)),
    "guide.accessories.btn.magnetism_rings": "Spoils Rings",
    **{f"guide.how_to_play.bosses.{k}.gear.hard": v for k, v in GEAR.items()},
}
# One line inside a longer page: only that line turns English in the other languages
SPELL = f"- {S}dSpells{S}r - Hold and interact :_input_key.use: to cast a one-shot effect; each cast costs mana and runes, and the book never wears out"
LINES = {
    "guide.how_to_play.magic.body": (rf"^- {S}dSpells{S}r", SPELL),
    "guide.how_to_play.bosses.malgoreth.tips": (r"^- His lair is in the Nether", f"- His lair is in the Nether. The {S}eTalisman of the Glacier{S}r grants Fire Resistance"),
    A + "talisman_clouds.abilities": (r"Mythical bag or higher", "Must be slotted in your Accessory Bag's Talisman slot to work (Epic bag or higher)"),
    A + "talisman_healing.abilities": (r"Mythical bag or higher", "Must be slotted in your Accessory Bag's Talisman slot to work (Epic bag or higher)"),
    "guide.how_to_play.bosses.list_body": (r"gear to bring on each difficulty", f"{S}7Pick a boss to see where to find it and the gear to bring. You can go in with less, but expect a much harder fight.{S}r"),
}
GONE = re.compile(r"quest\.s\d+\.|ui\.quest\.(effect\.|broadcast_completed|completed_msg$|section_btn$|tip_prefix$|xp_reward$)|guide\.how_to_play\.bosses\.\w+\.gear\.(easy|medium|brutal)$|ui\.(admin|welcome)\.settings\.starter_kit")


def count(key, n=1):
    done[key] = done.get(key, 0) + n


def once(text, old, new, n=1):
    assert text.count(old) == n, (text.count(old), old[:120])
    count("script edits")
    return text.replace(old, new)


def dump(doc):
    return json.dumps(doc, indent=2, ensure_ascii=False).encode()


def manifest(data):
    doc = json.loads(data.decode("utf-8-sig"))
    text, was = doc["format_version"] >= 3, [int(x) for x in OLD.split(".")]

    def walk(node):
        if isinstance(node, dict):
            return {k: (NEW if text else [int(x) for x in NEW.split(".")]) if k == "version" and v in (OLD, was)
                    else walk(v) for k, v in node.items()}
        if isinstance(node, list):
            return [walk(v) for v in node]
        return node.replace(OLD, NEW) if isinstance(node, str) else node

    doc = walk(doc)
    if text:  # format 3 refuses versions written as lists
        assert all(isinstance(p["version"], str) for p in (doc["header"], *doc["modules"], *doc.get("dependencies", [])))
    count("manifest")
    return dump(doc)


def reline(key, value, english):
    pat, new = LINES[key]
    base, lines = english.split("\\n"), value.split("\\n")
    at = [i for i, l in enumerate(base) if re.search(pat, l)]
    assert len(at) == 1, (key, at)
    if len(lines) != len(base):  # the translation is laid out differently: use the English page
        lines = base[:]; count("pages turned English")
    lines[at[0]] = new
    return "\\n".join(lines)


def lang(data, english):
    text = data.decode("utf-8-sig")
    if "\nui.main.title=" not in text and not text.startswith("ui.main.title="):
        return data
    eol = "\r\n" if "\r\n" in text else "\n"
    out, seen = [], set()
    for line in text.split(eol):
        key, eq, value = line.partition("=")
        if eq and GONE.match(key):
            count("old texts"); continue
        tail = "\t" + value.split("\t", 1)[1] if "\t" in value else ""
        value = value.split("\t", 1)[0]
        if eq and key in TEXT:
            line = f"{key}={TEXT[key]}{tail}"; seen.add(key)
        elif eq and key in LINES:
            line = f"{key}={reline(key, value, english[key])}{tail}"; seen.add(key)
        out.append(line)
    out += [f"{k}={v}" for k, v in TEXT.items() if k not in seen]
    count("language files")
    return eol.join(out).encode()


STRING = r'(?:"(?:\\.|[^"\\])*"|`(?:\\.|[^`\\])*`)'


def read(literal):
    """A JS string or template literal as the text a .lang file would hold"""
    if literal[0] == "`":
        literal = '"' + literal[1:-1].replace("\\`", "`").replace("\\$", "$").replace('"', '\\"').replace("\n", "\\n") + '"'
    return json.loads(re.sub(r"\\x([0-9A-Fa-f]{2})", r"\\u00\1", literal)).replace("\n", "\\n")


def tables(js, english):
    """The script keeps its own copy of the texts, once per language"""
    for key, value in TEXT.items():
        js, n = re.subn(rf'({re.escape(json.dumps(key))}: ){STRING}', lambda m: m.group(1) + json.dumps(value.replace("\\n", "\n")), js)
        assert n >= 1 or key == "guide.accessories.btn.magnetism_rings", key
        count("script texts", n)
    for key in LINES:
        pat = re.compile(rf'({re.escape(json.dumps(key))}: )({STRING})')
        page = read(pat.search(js).group(2))  # English comes first
        js, n = pat.subn(lambda m: m.group(1) + json.dumps(reline(key, read(m.group(2)), page).replace("\\n", "\n")), js)
        count("script texts", n)
    def drop(m):
        if not GONE.match(m.group(1)):
            return m.group(0)
        count("old script texts"); return ""
    return re.sub(rf'"((?:quest\.s|ui\.quest\.|guide\.how_to_play\.bosses\.|ui\.(?:admin|welcome)\.settings\.starter_kit)[^"]*)": {STRING}(?:, ?)?', drop, js)


def cut(js, start, end, new=""):
    a = js.index(start); b = js.index(end, a)
    assert js.count(start) == 1, (js.count(start), start[:80])
    count("script edits")
    return js[:a] + new + js[b:]


def script(js, english):
    js = tables(js, english)
    book = (QUESTS / "book.js").read_text().replace("__QUESTS__", (QUESTS / "quests.json").read_text())
    # the old chapters and their code
    js = cut(js, 'var j6;\nvar G6 = A(() => {', 'import { CommandPermissionLevel as Lge }', book)
    js = once(js, "  Jh();\n  Vu();\n", "")  # settings menu
    js = once(js, "Wa();\nft();\nWa();\nFu();\nVu();\nFu();\nimport", "Wa();\nft();\nFu();\nimport")
    js = cut(js, "import { system as U9, world as Kve }", "gg();\nft();\nimport { world as Dc }")  # popup test tool
    js = once(js, "vl();\nVu();\nvar aSe", "vl();\nvar aSe")
    # the clock
    js = once(js, "qa % 100 == 0 && pN(a), qa % 20 == 0 && (fN(a), nve(a),", "qa % 200 == 0 && brewPlace(a), qa % 20 == 0 && (nve(a),")
    # the book
    js = once(js, "Xy.run(() => i ? hg(t) : _c(t));", "Xy.run(() => i ? brewOpen(t) : _c(t));")
    js = once(js, "a.push(() => hg(e12))", "a.push(() => brewOpen(e12))")
    js = cut(js, "if (Jr.set(t, b), b && !z) for (let E = 0; E < Ii.length; E++) {", "Yl.set(t, h), Qr.set(t, w)", "Jr.set(t, b), b && !z && brewClaimAll(e12);\n    ")
    # one gear line per boss instead of one per BR difficulty
    js = once(js, "n = f_e.map((l) => te(c(`ui.difficulty.btn.${l}`), \"\\xA7r: \", c(`${i}.gear.${l}`))), r =", "r =")
    js = once(js, 'c("guide.how_to_play.bosses.gear_header"), `\n`, M_(n, `\n`)]', 'c("guide.how_to_play.bosses.gear_header"), `\n`, c(`${i}.gear.hard`)]')
    js = once(js, '  f_e = ["easy", "medium", "hard", "brutal"];\n', "")
    js = once(js, "var f_e;\n", "")
    # structures: found ones count even with the messages off
    js = once(js, '|| !V6(t) || !c5(e12)) return false;\n  let a = F6(e12);\n  if (a.has(t)) return false;\n  a.add(t), sge(e12, a);\n',
              '|| !V6(t)) return false;\n  let a = F6(e12);\n  if (a.has(t)) return false;\n  a.add(t), sge(e12, a), brewHit(e12, `s:${t}`);\n  if (!c5(e12)) return true;\n')
    # accessory slots, Sky Stars
    js = once(js, 'let n = iC(e12), r = n[t] ?? null, s = a?.typeId ?? null;\n', 'let n = iC(e12), r = n[t] ?? null, s = a?.typeId ?? null;\n  s && brewHit(e12, `e:equip:${t}`);\n')
    js = once(js, '      t.setDynamicProperty("5fs:maxMana", d);\n', '      t.setDynamicProperty("5fs:maxMana", d), brewHit(t, "e:sky_star"), brewMana(t, o);\n')
    # tips and goals inside other features
    js = cut(js, "    let i = de(a, 10);\n    (t = i.history).unique ?? (t.unique = {}), i.history.unique.meteor_land", "  } catch {\n  }\n}\nfunction cG(",
             '    brewTip(a, "u:meteor_land", "A \\xA7bMeteor\\xA7r has landed nearby you. Meteors can damage terrain and entities! Craft a \\xA7bCharm Beacon\\xA7r with Charm of Meteors to protect your builds.");\n')
    js = once(js, 'function uG(e12) {\n  var t;\n', "function uG(e12) {\n")
    js = cut(js, '  let l = /* @__PURE__ */ new Map();\n  t?.typeId === "minecraft:player" && l.set(t.id, t);', "}\nfunction oCe(")
    js = once(js, "function sCe(e12) {\n  var d;\n", "function sCe(e12) {\n")
    js = cut(js, "          try {\n            let x = de(t, 7);", '        }, w = `${D.projectPrefix}.waypointSystem:leash_')
    js = cut(js, "    try {\n      let u = de(t, 7);", "  }\n};\nvar zP = class extends mn")
    js = cut(js, "  let g = de(i, 10);\n", "} };\nar();\nimport { ItemStack as lPe,",
             '  brewHit(i, "e:golem_built"), brewTip(i, "u:craft_golem", "\\xA7bMeteorite Golems\\xA7r have three modes: Follow & Protect, Protect Only, and None. Cycle through them to customize behavior!");\n')
    js = cut(js, "    let s = de(t, 10);\n    (a = s.history).unique ?? (a.unique = {}), s.history.unique.start_maple", " hRe(t, i, n);",
             '    brewHit(t, "e:maple_event"), brewTip(t, "u:start_maple", "The \\xA7bMaple Event\\xA7r has begun! For 10 minutes, Maple Spirits spawn more frequently and Maple Syrup production increases."),')
    chain = re.compile(r'let (\w) = de\((\w), 10\);\s*\((\w) = \1\.history\)\.unique \?\? \(\3\.unique = \{\}\), \1\.history\.unique\.(\w+) \|\| \(\1\.history\.unique\.\4 = true, bt\(\2, ("(?:\\.|[^"\\])*")\), me\(\2, 10, \1\)\)')
    js, n = chain.subn(lambda m: f'brewTip({m.group(2)}, "u:{m.group(4)}", {m.group(5)})', js)
    assert n == 4, n; count("script edits", n)  # Raging Fury, Chain Lightning and two more books
    js = once(js, 'y5(t, "flag_any")', 'brewPlaced(t, "flag_any")')
    # an old Pirate Captain or Sentinel win still opens the meteor showers
    js = once(js, "  let a = pg(e12, true).killed ?? {};\n  METEOR_BOSSES.some((i) => a[i] > 0) && unlockMeteors();", "  brewOldWin(e12, METEOR_BOSSES) && unlockMeteors();")
    for name in UNUSED:
        js = drop_function(js, name)
    return js


UNUSED = ("M_", "u6", "c6", "m6", "w6", "v6", "lg", "e5", "t5", "Zx", "cg", "dg", "Hh", "og")  # nothing calls these any more


def drop_function(js, name):
    a = js.index(f"\nfunction {name}(") + 1
    b = re.compile(r"\n}\n").search(js, a).end()
    count("functions removed")
    js = js[:a] + js[b:]
    assert not re.search(rf"(?<![\w$.]){re.escape(name)}\(", js), name
    return js


def screen(data):
    """Room for 45 quests in the list (it stopped at 27)"""
    doc = json.loads(data)
    rows = doc["scrollable_buttons_generic"]["controls"]
    assert len(rows) == 27 and rows[-1] == {"btn_39@quest_ui.dynamic_button": {"collection_index": 41}}
    rows += [{f"btn_{i}@quest_ui.dynamic_button": {"collection_index": i + 2}} for i in range(40, 58)]
    count("quest screen")
    return json.dumps(doc, ensure_ascii=False, separators=(",", ":")).encode()


# pictures only the old quests showed (kept in RecycledArt)
OLD_PICTURES = {
    "quest_block_renders": "birch_log blue_ice brimstone brimstone_pillar cactus cobblestone deepslate dried_ghast end_stone ice lava_sponge magenta_wool magma_block meteorite_block night_sky_flag obsidian obsidian_waypoint ochre_froglight soul_blackstone tree_flag",
    "quest_icons": "bee brown_bear fox mushroom_shroud panda pig sheep turtle zombie_villager",
}
OLD_FILES = {f"textures/ui/{folder}/{n}.png" for folder, names in OLD_PICTURES.items() for n in names.split()}


def edit(pack, name, data, english):
    if pack == "BR_RP.mcpack" and name in OLD_FILES:
        count("old pictures"); return None
    if name == "manifest.json":
        return manifest(data)
    if pack == "BR_BP.mcpack" and name == "scripts/imports.js":
        return script(data.decode(), english).encode()
    if pack == "BR_RP.mcpack" and name.startswith("texts/") and name.endswith(".lang"):
        return lang(data, english)
    if pack == "BR_RP.mcpack" and name == "ui/quest_ui.json":
        return screen(data)
    return data


def main():
    source = zipfile.ZipFile(SRC)
    rp = zipfile.ZipFile(io.BytesIO(source.read("BR_RP.mcpack")))
    english = dict(l.split("=", 1) for l in rp.read("texts/en_US.lang").decode("utf-8-sig").splitlines() if "=" in l)
    chapters = json.loads((QUESTS / "quests.json").read_text())
    assert len(chapters) == 10 and max(len(c["quests"]) for c in chapters) <= 45
    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_STORED) as out:
        for pack in source.namelist():
            inner, buf = zipfile.ZipFile(io.BytesIO(source.read(pack))), io.BytesIO()
            with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
                for name in inner.namelist():
                    data = edit(pack, name, inner.read(name), english)
                    if data is not None:
                        z.writestr(name, data)
            out.writestr(pack, buf.getvalue())
    print(done)
    assert (done["manifest"], done["quest screen"], done["old pictures"]) == (3, 1, len(OLD_FILES))


if __name__ == "__main__":
    main()
