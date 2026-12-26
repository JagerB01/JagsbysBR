"""Build Averoth BR 1.1.46 from 1.1.45.

- Jagsby's Brewbook: the Quest Book renamed, with its own picture and a pulsing brew in the hand. One menu for
  quests, guide and settings; sneaking opens the quests straight away. It is the only item a new player starts with.
  The Bedrock Reimagined Book is no longer given, crafted or listed; old copies open the Brewbook menu.
- The starter kit offer is gone. The Accessory Bag is a reward of the Find Copper quest, with a safety net for anyone
  who picks up a ring, cape or talisman without owning a bag.
- Settings opens Jagsby's Cauldron's module switches (Cauldron 0.0.60).
- Steel and Obsidian Pickaxes can be crafted again (their recipes come from 1.1.15).
- Meteor showers start after the Pirate Captain, the Redwood Sentinel or Vharzul.
- BR's own furnaces give a Compact Dragonite Nugget for Compact Raw Dragonite, like the recipe.
"""
import io, json, re, zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC, OUT, ART = ROOT / "Averoth_BR_1.1.45.mcaddon", ROOT / "Averoth_BR_1.1.46.mcaddon", ROOT / "art/1.1.46"
OLD_RECIPES = ROOT / "Averoth_BR_1.1.15_HUD_v5.mcaddon"
OLD, NEW = "1.1.45", "1.1.46"
NAME = "Jagsby's Brewbook"
BOOK, GUIDE, BAG = "5fs_br:quest_book", "5fs_br:bedrock_reimagined_book", "5fs_br:common_accessory_bag"
done = {}

S = "\u00a7"
TEXT = {  # shown in every language: names, or English where a translation would now be wrong
    "item.5fs_br:quest_book": NAME,
    "tile.5fs_br:quest_book.tooltip": f"{S}7Use to open\\n{S}7Sneak and use for quests\\n\\n{S}9Jagsby's Cauldron",
    "item.5fs_br:bedrock_reimagined_book": f"Old Guide Book",
    "tile.5fs_br:bedrock_reimagined_book.tooltip": f"{S}7Opens {NAME}",
    "ui.main.title": NAME,
    "ui.main.body": "Quests, guides and settings for the whole realm.",
    "ui.welcome.settings.body": f"Set up your experience. You can change any of these later under Settings in {NAME}.",
    "tip.entity.crystalline_berserker": f"Congratulations! You have beaten {S}bVharzul, Tyrant of Madness{S}r!",
}
NEW_TEXT = {
    "ui.main.btn.about": "About Bedrock Reimagined",
    "ui.settings.btn.modules": "Jagsby's Cauldron Modules",
    "ui.msg.meteor_unlocked": f"{S}bMeteor Showers{S}r have begun! Meteorites will now fall on some nights. A Charm Beacon with a Meteor Charm protects your base.",
}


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


def reworded(key, value):
    """English text that named the old book or the old meteor unlock"""
    if key == "ui.quest.completed_msg":
        return value.replace("the Quest Book", NAME)
    if key == "guide.event.meteor_shower.desc":
        new = re.sub(r"1\. Defeat the Crystalline Berserker boss(\\n|\n)2\. After defeating the boss, meteor showers will(?:\\n|\n) *happen randomly in the world",
                     r"1. Defeat the Pirate Captain or the\g<1>   Redwood Sentinel\g<1>2. After that, meteor showers will\g<1>   happen randomly in the world", value)
        assert new != value
        return new
    if key == "guide.how_to_play.bosses.crystalline_berserker.info":
        return re.sub(r" ?(?:\u00a7|\\xA7)6Defeating unlocks the Meteor Event!(?:\u00a7|\\xA7)r", "", value)
    return value


REWORD = ("ui.quest.completed_msg", "guide.event.meteor_shower.desc", "guide.how_to_play.bosses.crystalline_berserker.info")


def lang(name, data, english):
    text = data.decode("utf-8-sig")
    if "\nui.main.title=" not in text and not text.startswith("ui.main.title="):
        return data
    eol = "\r\n" if "\r\n" in text else "\n"
    lines, seen = text.split(eol), set()
    for i, line in enumerate(lines):
        key, eq, value = line.partition("=")
        if not eq:
            continue
        tail = "\t" + value.split("\t", 1)[1] if "\t" in value else ""
        if key in TEXT:
            lines[i] = f"{key}={TEXT[key]}{tail}"; seen.add(key)
        elif key in REWORD:
            lines[i] = f"{key}={reworded(key, english[key])}"; seen.add(key)
    lines = [l for l in lines if l.partition("=")[0] not in ("ui.welcome.settings.starter_kit", "ui.admin.settings.starter_kit_prompt")]
    lines += [f"{k}={v}" for k, v in {**TEXT, **NEW_TEXT}.items() if k not in seen]
    count("language files")
    return eol.join(lines).encode()


STRING = r'(?:"(?:\\.|[^"\\])*"|`(?:\\.|[^`\\])*`)'


def tables(js):
    """The script keeps its own copy of the texts, once per language"""
    first = {}
    for key in (*TEXT, *REWORD):
        pat = re.compile(rf'({re.escape(json.dumps(key))}: )({STRING})')
        def swap(m, key=key):
            if key in TEXT:
                value = json.dumps(TEXT[key].replace("\\n", "\n"))
            else:
                if key not in first:  # English comes first
                    first[key] = reworded(key, m.group(2))
                assert m.group(2) != first[key]
                value = first[key]
            count("script texts")
            return m.group(1) + value
        js = pat.sub(swap, js)
    new = "".join(f"{json.dumps(k)}: {json.dumps(v)}, " for k, v in NEW_TEXT.items())
    js, n = re.subn(r'("ui\.main\.title": )', lambda m: new + m.group(1), js)
    assert n == 8 or n == 9, n
    return js


BREWBOOK = r'''
// Jagsby's Brewbook: early Accessory Bag, and the door to Jagsby's Cauldron's switches
import { world as brewWorld, system as brewSystem, ItemStack as BrewStack, ItemLockMode as BrewLock } from "@minecraft/server";
var BREW_START = "jagsby:brewbook_start", BREW_BAG = "jagsby:bag_given", brewCauldron = false;
function brewHasBag(player) {
  if (player.getDynamicProperty(BREW_BAG) === true || Wl(player) || a8(player)) return true;
  // everyone who joined before the Brewbook was handed a bag then
  if (player.hasTag("itemsGiven") && player.getDynamicProperty(BREW_START) !== true) return true;
  let bag = player.getComponent("minecraft:inventory")?.container;
  if (!bag) return true;
  for (let i = 0; i < bag.size; i++) if (Dn.includes(bag.getItem(i)?.typeId)) return true;
  return false;
}
function brewGiveBag(player) {
  if (!player?.isValid || brewHasBag(player)) return false;
  let item = new BrewStack("5fs_br:common_accessory_bag", 1), bag = player.getComponent("minecraft:inventory").container;
  item.lockMode = BrewLock.inventory, item.keepOnDeath = true;
  player.setDynamicProperty(BREW_BAG, true);
  let left = bag.addItem(item);
  if (left) player.dimension.spawnItem(left, player.location);
  return true;
}
var BREW_WORN = /^5fs_br:(cape_of_(?!.*_(banner|flag)$)|talisman_of_|(rusted|cracked|worn|chipped|pristine)_ring_of_)/;
brewWorld.afterEvents.playerInventoryItemChange.subscribe(({ player, itemStack }) => {
  if (itemStack && BREW_WORN.test(itemStack.typeId) && !brewHasBag(player)) brewSystem.run(() => brewGiveBag(player));
});
brewSystem.afterEvents.scriptEventReceive.subscribe((e) => {
  if (e.id === "jagsby:cauldron_ready") brewCauldron = true;
}, { namespaces: ["jagsby"] });
function brewCanSwitch(player) {
  try { return brewCauldron && player.isOp(); } catch { return false; }
}
function brewOpenSwitches(player) {
  brewSystem.sendScriptEvent("jagsby:open_cauldron", player.id);
}
'''


def script(js):
    js = tables(js)
    # the book
    js = once(js, 'a && a.typeId === "5fs_br:bedrock_reimagined_book" && Xy.run(() => _c(t)), a && a.typeId === "5fs_br:quest_book" && Xy.run(() => hg(t));',
              'if (a?.typeId !== "5fs_br:quest_book" && a?.typeId !== "5fs_br:bedrock_reimagined_book") return;\n  let i = t.isSneaking && jt(t);\n  Xy.run(() => i ? hg(t) : _c(t));')
    a = js.index("function _c(e12) {"); b = js.index("function a7(e12) {", a)
    js = js[:a] + '''function _c(e12) {
  let t = new Ti().title(c("ui.main.title")).body(c("ui.main.body")), a = [];
  jt(e12) && (t.button(c("ui.main.btn.quests"), "textures/items/misc/quest_book"), a.push(() => hg(e12)));
  t.button(c("ui.main.btn.guide"), "textures/ui/guidebook/Searching"), a.push(() => a7(e12));
  t.button(c("ui.main.btn.how_to_play"), "textures/items/misc/eye_of_iris"), a.push(() => Yr(e12, _c));
  t.button(c("ui.main.btn.settings"), "textures/ui/guidebook/Settings"), a.push(() => da(e12));
  t.button(c("ui.main.btn.about"), "textures/ui/guidebook/Discord"), a.push(() => Ffe(e12));
  t.show(e12).then((i) => a[i.selection]?.());
}
function Ffe(e12) {
  new Ti().title(c("ui.main.btn.about")).body(c("ui.discord.body")).button(c("ui.main.btn.whats_new"), "textures/ui/guidebook/Advancements").button(c("ui.main.btn.back"), "textures/ui/guidebook/Back").show(e12).then((a) => {
    a.selection === 0 && Promise.resolve().then(() => (W8(), U8)).then((i) => i.showChangelog(e12, Ffe)), a.selection === 1 && _c(e12);
  });
}
''' + js[b:]
    count("script edits")
    js = once(js, 'a.button(c("ui.settings.btn.back"), "textures/ui/guidebook/Back"), i.push(() => _c(e12)), a.show(e12)',
              'brewCanSwitch(e12) && (a.button(c("ui.settings.btn.modules"), "textures/items/misc/quest_book"), i.push(() => brewOpenSwitches(e12))), a.button(c("ui.settings.btn.back"), "textures/ui/guidebook/Back"), i.push(() => _c(e12)), a.show(e12)')
    # what a new player starts with
    m = re.search(r'n = new oz\("5fs_br:bedrock_reimagined_book", 1\);\s*n\.keepOnDeath = true, i\(n\);\s*let r = new oz\("5fs_br:quest_book", 1\);\s*r\.keepOnDeath = true, i\(r\);\s*let s = new oz\("5fs_br:common_accessory_bag", 1\);\s*s\.lockMode = _Pe\.inventory, s\.keepOnDeath = true, i\(s\), e12\.addTag\("itemsGiven"\);', js)
    js = once(js, m.group(0), 'n = new oz("5fs_br:quest_book", 1);\n    n.keepOnDeath = true, i(n), e12.setDynamicProperty("jagsby:brewbook_start", true), e12.addTag("itemsGiven");')
    js = once(js, "ItemStack as oz, ItemLockMode as _Pe }", "ItemStack as oz }")
    # no starter kit
    js = once(js, ', r && (g.toggle(c("ui.welcome.settings.starter_kit"), { defaultValue: true }), p.push("starterKit"))', "")
    js = once(js, ", starterKit: !i && r ? !!w.starterKit : false", "")
    js = once(js, ", includeStarterKit: r", "")
    js = once(js, ", includeStarterKit: !n && i", "")
    js = once(js, ", starterKitEnabled: i, isCreative: n }) {", ", isCreative: n }) {")
    js = once(js, ", starterKitEnabled: n, isCreative: r }", ", isCreative: r }")
    js = once(js, ", n = Ss.getDynamicProperty(cW) ?? true;", ";")
    js = once(js, ", i.starterKit && !a && FCe(e12)", "")
    js = once(js, 'var cW = "5fs_br:welcome_starter_kit_enabled";\n', "")
    for name, after in (("_W", "oe();"), ("FCe", "function VCe(")):
        a = js.index(f"function {name}(e12) {{"); b = js.index(after, a); js = js[:a] + js[b:]; count("script edits")
    js = once(js, ', a = pe.getDynamicProperty("5fs_br:welcome_starter_kit_enabled") ?? true, i = !Vh()', ", i = !Vh()")
    js = once(js, '.toggle(c("ui.admin.settings.starter_kit_prompt"), { defaultValue: a })', "")
    js = once(js, "let [, u, m, _, g, p, f, b] = d.formValues;\n    F3(f)", "let [, u, _, g, p, f, b] = d.formValues;\n    F3(f)")
    js = once(js, ', pe.setDynamicProperty("5fs_br:welcome_starter_kit_enabled", m)', "")
    # the bag as a reward of the existing Find Copper quest
    js = once(js, 'text: "Obtain some copper ingots" }] }, rewards: { xp: 40, items: [{ id: "raw_copper", amount: [3, 6] }] }',
              f'text: "Obtain some copper ingots" }}] }}, rewards: {{ xp: 40, items: [{{ id: "{BAG}", amount: 1 }}, {{ id: "raw_copper", amount: [3, 6] }}] }}')
    js = once(js, "if (o <= 0) continue;\n    let l = new Sge(s.id, o);",
              f'if (o <= 0) continue;\n    if (s.id === "{BAG}") {{\n      brewGiveBag(e12) && (e12.sendMessage(`>>> \\xA7b\\xA7fx1 ${{wg(s.id, a)}}\\xA7r`), r = true);\n      continue;\n    }}\n    let l = new Sge(s.id, o);')
    # furnaces
    js = once(js, '"5fs_br:compact_raw_dragonite": "5fs_br:compact_dragonite_ingot"', '"5fs_br:compact_raw_dragonite": "5fs_br:compact_dragonite_nugget"')
    # meteor showers
    a = js.index('On.afterEvents.entityDie.subscribe((e12) => {\n  let { deadEntity: t } = e12;\n  if (t?.typeId !== "5fs_br:crystalline_berserker") return;')
    b = js.index("import { Player as U1e }", a)
    js = js[:a] + '''var METEOR_BOSSES = ["pirate_captain", "redwood_sentinel", "crystalline_berserker"];
function unlockMeteors() {
  let e12 = !Mp;
  Mp = true, On.setDynamicProperty("5fs_br:defeated_berserker", true);
  if (e12) for (let t of On.getAllPlayers()) bt(t, c("ui.msg.meteor_unlocked"));
  wo.runTimeout(() => {
    pG() && !n2() && !Fc ? Zw() : Tp || Qw();
  }, e12 ? L1e : 100);
}
On.afterEvents.entityDie.subscribe(({ deadEntity: e12 }) => {
  let t = e12?.typeId;
  (t === "5fs_br:crystalline_berserker" || !Mp && METEOR_BOSSES.some((a) => t === `5fs_br:${a}`)) && unlockMeteors();
});
// someone who beat one of them before this rule existed
On.afterEvents.playerSpawn.subscribe(({ player: e12, initialSpawn: t }) => {
  if (!t || Mp) return;
  let a = pg(e12, true).killed ?? {};
  METEOR_BOSSES.some((i) => a[i] > 0) && unlockMeteors();
});
''' + js[b:]
    count("script edits")
    return js + BREWBOOK


def attachable(slingshot):
    """The book in the hand: BR's flat item pose with six frames of glow"""
    doc = json.loads(slingshot)
    d = doc["minecraft:attachable"]["description"]
    keep = ("flat_item_first_person", "flat_item_third_person", "flat_item_first_person_attack")
    glow = {f"glow_{i}": f"textures/entity/gears/brewbook/glow_{i}" for i in range(6)}
    d.update(identifier=BOOK, materials={"default": "entity_alphatest"},
             textures={"default": glow["glow_3"], "flat_item": "textures/entity/gears/brewbook/shape", **glow},
             geometry={"default": "geometry.5fs_br.flat_item"}, render_controllers=["controller.render.jagsby.brewbook"],
             animations={k: v for k, v in d["animations"].items() if k in keep})
    d["scripts"]["animate"] = [x for x in d["scripts"]["animate"] if isinstance(x, dict) and next(iter(x)) in keep]
    assert len(d["scripts"]["animate"]) == 3 and len(d["animations"]) == 3
    return dump(doc)


RENDER = {"format_version": "1.10.0", "render_controllers": {"controller.render.jagsby.brewbook": {
    "arrays": {"textures": {"Array.glow": [f"Texture.glow_{i}" for i in (0, 1, 2, 3, 4, 5, 4, 3, 2, 1)]}},
    "geometry": "Geometry.default", "materials": [{"*": "Material.default"}],
    "textures": ["Array.glow[math.floor(math.mod(q.life_time * 5.0, 10.0))]"]}}}


def edit(pack, name, data, english):
    if name == "manifest.json":
        return manifest(data)
    if pack == "BR_BP.mcpack":
        if name == "scripts/imports.js":
            return script(data.decode()).encode()
        if name == "recipes/items/misc/bedrock_reimagined_book.json":
            count("old book"); return None
        if name.startswith("items/") and b'"5fs_br:bedrock_reimagined_book"' in data:
            doc = json.loads(data); doc["minecraft:item"]["description"]["menu_category"] = {"category": "none"}
            count("old book"); return dump(doc)
        if name == "item_catalog/crafting_item_catalog.json":
            text = data.decode(); new = re.sub(r',\s*"5fs_br:bedrock_reimagined_book"', "", text); assert new != text
            json.loads(new); count("old book"); return new.encode()
    if pack == "BR_RP.mcpack":
        if name.startswith("texts/") and name.endswith(".lang"):
            return lang(name, data, english)
        if name == "textures/items/misc/quest_book.png":
            count("art"); return (ART / "brewbook.png").read_bytes()
    return data


def main():
    source = zipfile.ZipFile(SRC)
    old = zipfile.ZipFile(io.BytesIO(zipfile.ZipFile(OLD_RECIPES).read("BR_BP.mcpack")))
    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_STORED) as out:
        for pack in source.namelist():
            inner, buf = zipfile.ZipFile(io.BytesIO(source.read(pack))), io.BytesIO()
            english = {}
            if pack == "BR_RP.mcpack":
                english = dict(l.split("=", 1) for l in inner.read("texts/en_US.lang").decode("utf-8-sig").splitlines() if "=" in l)
            with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
                for name in inner.namelist():
                    data = edit(pack, name, inner.read(name), english)
                    if data is not None:
                        z.writestr(name, data)
                if pack == "BR_BP.mcpack":
                    for metal in ("steel", "obsidian"):
                        found = [n for n in old.namelist() if re.fullmatch(rf"recipes/.*/{metal}_pickaxe\.json", n)]
                        assert len(found) == 1 and found[0] not in inner.namelist(), found
                        z.writestr(found[0], old.read(found[0])); count("pickaxe recipes")
                if pack == "BR_RP.mcpack":
                    z.writestr("attachables/brewbook.json", attachable(inner.read("attachables/slingshot.json")))
                    z.writestr("render_controllers/brewbook.render_controllers.json", dump(RENDER))
                    for f in ("shape", *(f"glow_{i}" for i in range(6))):
                        z.writestr(f"textures/entity/gears/brewbook/{f}.png", (ART / f"{f}.png").read_bytes()); count("art")
            out.writestr(pack, buf.getvalue())
    print(done)
    assert (done["manifest"], done["old book"], done["pickaxe recipes"], done["art"]) == (3, 3, 2, 8)


if __name__ == "__main__":
    main()
