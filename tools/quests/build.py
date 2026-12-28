"""Checks data.py against the packs and writes the quest table for BR (quests.json) and the key list for MineScape.

python3 build.py <folder holding the unpacked packs>   needs n46 (BR), mm46, ids.json and Mojang's texture lists, see below
"""
import json, re, sys
from pathlib import Path
import data

S = Path(sys.argv[1]); T = S / "tools47"
RP = {"5fs_br": S/"n46/RP", "mm": S/"mm46/RP", "jagsby_nether": S/"uw14/x_Jagsbys_Underworld_RP",
      "dungeons": S/"uw14/x_Jagsbys_Underworld_RP", "jagsby": Path("/home/claude/jagerb01/jagsbyscauldron/Jagsbys_Cauldron_RP"),
      "passiveskills": Path("/home/claude/minescape/MineScape/RP"), "pskills": Path("/home/claude/minescape/MineScape/RP")}
BP = {k: Path(str(v).replace("/RP", "/BP").replace("Underworld_RP", "Underworld_BP").replace("Cauldron_RP", "Cauldron_BP")) for k, v in RP.items()}
strip = lambda t: re.sub(r"^\s*//.*$", "", t, flags=re.M)
load = lambda p: json.loads(strip(p.read_text(encoding="utf-8-sig")))
ids = json.loads((T/"ids.json").read_text()); items, mobs = set(ids["items"]), set(ids["ents"])
first = lambda t: (t if isinstance(t, str) else t.get("path") if isinstance(t, dict) else first(t[0]))
van = {}
for f in ("van_item_texture.json", "van_terrain_texture.json"):
    for k, v in load(T/f)["texture_data"].items():
        t = v["textures"]; van.setdefault(k, first(t))
        for x in (t if isinstance(t, list) else [t]): van.setdefault("path:" + first(x), 1)
vanpaths = {k[5:] for k in van if k.startswith("path:")}
atlas = {}
for ns, rp in RP.items():
    atlas[ns] = {k: first(v["textures"]) for f in ("item_texture", "terrain_texture") if (rp/f"textures/{f}.json").exists() for k, v in reversed(load(rp/f"textures/{f}.json")["texture_data"].items())}
defs = {}
for ns, bp in BP.items():
    for f in [*bp.glob("items/**/*.json"), *bp.glob("blocks/**/*.json")]:
        t = strip(f.read_text(encoding="utf-8-sig")); m = re.search(r'"identifier"\s*:\s*"([^"]+)"', t)
        if m: defs.setdefault(m[1], t)
exists = lambda ns, p: any((RP[ns]/(p + e)).exists() for e in (".png", ".tga"))
problems = []

def icon(iid):
    if iid.startswith("minecraft:"):
        n = iid[10:]; p = van.get(n) or van.get({"stone_pickaxe": "pickaxe"}.get(n, n)) or f"textures/items/{n}"
        return p if p in vanpaths else None
    ns, n = iid.split(":")
    waila = f"textures/ui/waila_icons/{n}"
    t = defs.get(iid, "")
    m = re.search(r'"minecraft:icon"\s*:\s*(?:"([^"]+)"|\{\s*"(?:texture|textures)"\s*:\s*(?:"([^"]+)"|\{\s*"default"\s*:\s*"([^"]+)"))', t)
    key = m and (m[1] or m[2] or m[3])
    if key and key in atlas[ns] and exists(ns, atlas[ns][key]): return atlas[ns][key]
    if key and van.get(key) in vanpaths: return van[key]
    if ns == "5fs_br" and exists(ns, waila): return waila
    m = re.search(r'"texture"\s*:\s*"([^"]+)"', t)
    if m and m[1] in atlas[ns] and exists(ns, atlas[ns][m[1]]): return atlas[ns][m[1]]
    return None

VAN = {"stone_pickaxe": "textures/items/stone_pickaxe", "iron_helmet": "textures/items/iron_helmet"}
def pick(quest, keys):
    given = quest["icon"]
    if given and given.startswith("textures/"):
        ok = given in vanpaths or any(exists(ns, given) for ns in RP)
        if not ok: problems.append(f"icon {quest['id']} {given}")
        return given
    if given and given.startswith("h:"):
        p = f"textures/ui/waila_icons/{given[2:]}_head"; assert exists("5fs_br", p), p
        return p
    cand = [given[2:]] if given else [k[2:] for k in keys if k.startswith("i:")]
    for c in cand[:40]:
        p = icon(c)
        if p: return p
    problems.append(f"no icon {quest['id']} {cand[:2]}")

OURS = tuple(ns + ":" for ns in RP) + ("apiary:",)
out, wanted, scr = [], set(), set()
for ch in data.CH:
    qs = []
    for x in ch["quests"]:
        needs = []
        for n in x["needs"]:
            label, keys, *least = n; keys = [keys] if isinstance(keys, str) else list(dict.fromkeys(keys)); assert keys, x["id"]
            live = []
            for k in keys:
                kind, _, rest = k.partition(":")
                if kind == "i" and rest.startswith(OURS) and rest not in items:
                    if len(keys) == 1: problems.append(f"no such item {x['id']} {rest}")
                    continue
                if kind == "k" and not rest.startswith(("minecraft:", "panascais_end:")) and rest not in mobs: problems.append(f"no such mob {x['id']} {rest}")
                if kind == "m": wanted.add(rest)
                live.append(k)
            assert live or label == "Not available yet", (x["id"], keys)
            needs.append([label, live])
        qs.append({"id": x["id"], "name": x["name"], "icon": pick(x, [k for n in needs for k in n[1]]), "text": x["text"], "xp": x["xp"], "needs": needs})
        if x["id"] == "start_tome": qs[-1]["bag"] = 1
    own = [m for m in data.MASTERY if m[0] == ch["title"]]
    out.append({"title": ch["title"], "color": "\u00a7" + ch["color"], "quests": qs,
                "masteries": [{"key": k, "name": n, "what": w, "text": x, "icon": pick({"id": k, "icon": i}, []), "goals": g} for _, k, n, w, x, i, g in own]})
print("\n".join(problems) or "no problems")
here = Path(__file__).parent
(here/"quests.json").write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")))
(here/"minescape_keys.json").write_text(json.dumps(sorted(wanted), indent=0))
assert sum(len(c["masteries"]) for c in out) == len(data.MASTERY)
assert all(len(m[6]) == len(data.TIERS) and m[6] == sorted(m[6]) for m in data.MASTERY)
(BP["passiveskills"]/"scripts/mastery_data.js").write_text("// Written by JagsbysBR's tools/quests/build.py. Goals for each Brewbook mastery, one per tier.\nexport const MASTERY_GOALS = Object.freeze(" + json.dumps({m[1]: m[6] for m in data.MASTERY}, indent=2).replace("\n    ", " ").replace("\n  ]", " ]") + ");\n")
print(sum(len(c["quests"]) for c in out), "entries,", len(wanted), "keys from MineScape,", len(json.dumps(out)) // 1024, "KB")
