"""python3 tests/swings/check.py <pack.mcaddon>  Every name a tool setup uses must exist, and the held rules must pick the right swing."""
import io, json, re, sys, zipfile
sys.path.insert(0, "tools/swings"); import tools as T
z = zipfile.ZipFile(sys.argv[1]); rp = zipfile.ZipFile(io.BytesIO(z.read("BR_RP.mcpack"))); ov = zipfile.ZipFile(io.BytesIO(z.read("Bedrock_Reimagined_RP.mcpack")))
def load(b):
    t = re.sub(r"/\*.*?\*/", "", b.decode("utf-8-sig"), flags=re.S); t = re.sub(r'(?m)(^|[\s,{\[])//.*$', r"\1", t)
    return json.loads(re.sub(r",(\s*[}\]])", r"\1", t))  # some of BR's own files have comments and spare commas
root = [n for n in rp.namelist() if not n.startswith("subpacks/") and n.endswith(".json")]
names = {k: {} for k in ("animations", "animation_controllers", "render_controllers")}; geo = {}
for n in root:
    top = n.split("/")[0]
    if top in names: names[top] |= load(rp.read(n)).get(top, {})
    if top == "models":
        for g in load(rp.read(n)).get("minecraft:geometry", []): geo[g["description"]["identifier"]] = g
seen = set()
for sub in "abc":
    mine = [n for n in rp.namelist() if n.startswith(f"subpacks/{sub}/attachables/picture_tools/")]; assert len(mine) == len(T.TOOLS) == 41
    for n in mine:
        d = load(rp.read(n))["minecraft:attachable"]["description"]; item = d["identifier"]; seen.add(item); assert "item" not in d and not item.endswith(".br_player")
        for a in d["animations"].values(): assert a in names["animation_controllers" if a.startswith("controller.") else "animations"], a
        for r in d["render_controllers"]: assert r in names["render_controllers"], r
        bones = {b["name"] for b in geo[d["geometry"]["flat_item"]]["bones"]}
        for a in d["animations"].values():
            if a.startswith("controller."):
                for s in names["animation_controllers"][a]["states"].values():
                    for x in s.get("animations", []): assert x in d["animations"], (item, x)
            else: assert set(names["animations"][a]["bones"]) <= bones, (a, set(names["animations"][a]["bones"]) - bones)
        for x in d["scripts"]["animate"]: assert (x if isinstance(x, str) else next(iter(x))) in d["animations"]
        if item.startswith("minecraft:"): assert d["textures"]["flat_item"] + ".png" in ov.namelist(), d["textures"]["flat_item"]
assert not any("picture_tools" in n and "actions_and_stuff" in n for n in rp.namelist())
others = {load(rp.read(n)).get("minecraft:attachable", {}).get("description", {}).get("identifier") for n in root if n.startswith("attachables/")}
assert not others & seen, others & seen

def rules(pack, name):
    d = load(pack.read(name))["minecraft:client_entity"]["description"]["scripts"]["pre_animation"]
    return {k: next(l for l in d if l.startswith(f"variable.{k} = "))[len(f"variable.{k} = "):-1] for k in ("axe_held", "shovel_held", "hoe_held")}
def held(rule, item, tags, first):
    e = re.sub(r"query\.equipped_item_any_tag\(([^()]*)\)", lambda m: str(bool(set(re.findall(r"'([^']+)'", m[1])[1:]) & tags)), rule)
    e = re.sub(r"q\.is_item_name_any\(([^()]*)\)", lambda m: str(item in re.findall(r"'([^']+)'", m[1])[1:]), e)
    return eval(e.replace("variable.is_first_person", str(first)).replace("&&", " and ").replace("||", " or ").replace("!", " not "))
cases = [("minecraft:iron_sword", {"minecraft:is_sword"}, "axe_held", 1, 1), ("minecraft:copper_pickaxe", {"minecraft:is_pickaxe"}, "axe_held", 1, 1), ("minecraft:gold_none", set(), None, 0, 0),
         ("minecraft:golden_hoe", {"minecraft:is_hoe"}, "hoe_held", 1, 1), ("mm:azsilva_shovel", {"minecraft:is_shovel"}, "shovel_held", 1, 1), ("mm:fangangler", {"minecraft:is_sword"}, "axe_held", 1, 1),
         ("locked:sword", {"minecraft:is_sword"}, "axe_held", 0, 1), ("5fs_br:iron_scythe", {"minecraft:is_sword", "5fs_br:is_scythe"}, None, 0, 0), ("5fs_br:steel_axe", {"5fs_br:axe", "minecraft:is_axe"}, "axe_held", 1, 1),
         ("mm:staff", {"minecraft:is_spear"}, None, 0, 0), ("minecraft:mace", {"minecraft:is_mace"}, None, 0, 0)]
players = [(rp, f"subpacks/{s}/entity/player.entity.json") for s in "abc"] + [(ov, f"subpacks/{s}/entity/player.json") for s in "ab"]
for pack, name in players:
    r = rules(pack, name)
    for item, tags, want, first, third in cases:
        for view, yes in ((True, first), (False, third)):
            assert {k for k in r if held(r[k], item, tags, view)} == ({want} if want and yes else set()), (name, item, view)
print(f"PASS {len(seen)} tools, {len(players)} player files")
