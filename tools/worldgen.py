"""Build-time only. One counted start per jigsaw, never per piece."""

import json, re, random, struct
from pathlib import Path
from collections import Counter
import nbtlib

bp = Path("BR_BP")


def read(f):
    return json.loads(re.sub(r"//[^\n]*", "", f.read_text(encoding="utf-8-sig")))


def write(f, data):
    out = Path("changes") / f
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(data, indent=2) + "\n")


# Remove only the pipe palette states and node helpers from this combat encounter.
tower = bp / "structures/5fs_br/copper_monster_tower.mcstructure"
nbt = nbtlib.load(tower, byteorder="little")
s = nbt["structure"]
palette = s["palette"]["default"]["block_palette"]
air = next(b for b in palette if b["name"] == "minecraft:air")
for i, b in enumerate(palette):
    if re.search(r"(pipe|item_node)", b["name"]):
        palette[i] = air
for i in reversed(range(len(s["entities"]))):
    if s["entities"][i].get("identifier") == "5fs_br:item_node_entity":
        del s["entities"][i]
out = Path("changes") / tower
out.parent.mkdir(parents=True, exist_ok=True)
nbt.save(out, byteorder="little", gzipped=False)
assert not re.search(b"item_node|pipe", out.read_bytes())
assert nbtlib.load(out, byteorder="little")["size"] == nbt["size"]

removed = set(json.loads(Path("removed.json").read_text()))


def index(folder, key):
    result = {}
    for f in sorted((bp / "worldgen" / folder).rglob("*.json")):
        obj = read(f)[key]
        result[obj["description"]["identifier"].split(":")[1]] = (f, obj)
    return result


sets = index("structure_sets", "minecraft:structure_set")
jigs = index("structures", "minecraft:jigsaw")
pools = index("template_pools", "minecraft:template_pool")


def bounds(k):
    j = jigs[k][1]
    pool = pools[j["start_pool"].split(":")[-1]][1]
    sizes = []
    for entry in pool["elements"]:
        loc = entry["element"].get("location")
        if not loc:
            continue
        file = bp / "structures" / (loc + ".mcstructure")
        with file.open("rb") as f:
            header = f.read(130)
        start = header.index(b"size\x03\x03\x00\x00\x00") + 9
        sizes.append(struct.unpack_from("<iii", header, start))
    return "×".join(map(str, map(max, zip(*sizes)))) or "composite"


# Keys in each row have the same biome filters. Weight by category within one start lottery.
# columns: chunk spacing, assumed eligible fraction, conditional success, class:name[:weight]
rows = """
33 .47 .91 S:barn:14 S:copper_house:6 S:destroyed_house:10 S:jeweling_tent:14 S:solo_tent:14 S:white_tents:13 S:enchantment_setup:3 S:stone_crater:3 M:copper_square:4 M:copper_waypoint:9 M:stone_parkour:3 M:tuff_fountain:4 M:tuff_ruins:5 A:ancient_castle:6 A:wizard_tower:5
126 .50 .90 L:castle_monster_tower L:general_monster_tower
151 .50 .88 L:spider_dungeon
136 .45 .9 L:copper_dungeon L:lava_dungeon L:tuff_dungeon L:warped_dungeon
154 .47 .90 L:copper_monster_tower
146 .76 .85 A:clouds
165 .68 .9 A:iris_tower
42 .012 .75 A:volcano
52 .012 .8 L:crystal_canyon_mineshaft
69 .065 .90 M:copper_waypoint_desert
43 .025 .85 S:crab_shack
53 .045 .9 S:desert_architecture
64 .045 .9 M:desert_circle S:desert_ruins
92 .065 .9 L:desert_monster_tower
69 .045 .82 L:desert_pyramid
40 .14 .94 S:tiny_ships:5 S:small_ships:4 M:medium_ships:3 L:large_ships:2 L:huge_ships L:galleon_ships
52 .02 .7 S:glow_drip_cave
44 .035 .85 S:goblin_camp:3 M:jungle_temple:2
44 .04 .92 S:igloo:4 M:small_snowy_tower:2 M:snowy_tower:2 L:snow_castle
58 .035 .8 L:jungle_mineshaft
38 .008 .85 S:mangrove_hut S:mangrove_pond
38 .02 .87 S:mesa_architecture
50 .02 .87 M:mesa_pillars
81 .14 .90 S:plains_house M:plains_maze
53 .015 .9 M:redwood_sentinel_statue
90 .72 .85 M:steel_waypoint
50 .035 .88 S:witch_hut
"""
# Each rail palette has its own positive and negative filters.
for k, share in zip(
    "acacia birch cherry desert frost maple mesa oak pale_oak redwood spruce".split(),
    [0.045, 0.03, 0.008, 0.045, 0.04, 0.012, 0.02, 0.25, 0.005, 0.015, 0.09],
):
    rows += f"142 {share} .80 L:rail_mine_{k}\n"
# Keep the pumpkin patch lottery separate from the two maple POIs.
rows += "36 .012 .90 M:maple_treehouse:3 A:ancient_castle_maple\n"
# Other dimensions have no 4/4 Overworld map quota.
rows += "96 0 0 N:obsidian_waypoint:4 N:gargoyle_manor:2 N:malgoreth_lair:2\n"
rows += "65 0 0 N:soulsand_valley_obsidian_waypoint\n50 0 0 N:soul_warship\n78 0 0 E:end_pillars\n"
notes = [
    "# Native placement inventory",
    "",
    "Old and new spacing/separation use chunks. S small, M medium, L large, A landmark, N Nether, E End. Dimensions are maximum starting template X×Y×Z in blocks, excluding attached pieces. The grid column names the retained set. Eligibility and success are modeling assumptions.",
    "",
    "|Start|Class|Start size|Old|Grid|New|Weight|Eligible × success|",
    "|---|---|---|---|---|---|---|---|",
]
model = []
# Reserve unchanged landscape grids, including the original maple pumpkin salt.
salts = {
    sets[k][1]["placement"]["salt"]
    for k in ("ponds", "lush_caves", "crystal_spire", "maple_jigsaws")
}
seen = set()
used = set()
for line in rows.strip().splitlines():
    space, eligible, success, *entries = line.split()
    space = int(space)
    first = entries[0].split(":")[1]
    maple = first == "maple_treehouse"
    key = "maple_jigsaws" if maple else first
    f, original = sets[key]
    new = json.loads(json.dumps(original))
    p = new["placement"]
    choices = []
    pop = []
    originals = []
    for entry in entries:
        cat, k, *w = entry.split(":")
        oldkey = key if maple else k
        path, old = sets[oldkey]
        assert oldkey not in seen or maple
        seen.add(oldkey)
        if path != f:
            removed.add(str(path))
        orig = old["placement"]
        parts = [k] if maple else [x["structure"][7:] for x in old["structures"]]
        for name in parts:
            assert name not in used
            used.add(name)
            if not maple:
                assert (
                    jigs[name][1]["biome_filters"] == jigs[first][1]["biome_filters"]
                ), (name, first)
            weight = int(w[0]) if w else 1
            choices.append(dict(structure="5fs_br:" + name, weight=weight))
            pop.extend([cat] * weight)
            originals.append((name, cat, orig, weight))
    # Scale each grid's original separation ratio, bounding jigsaw spread where specified.
    radius = max(
        jigs[n][1].get("max_distance_from_center", {}).get("horizontal", 80)
        for n, *_ in originals
    )
    sep = max(
        round(space * p["separation"] / p["spacing"]), (radius * 2 + 15) // 16 + 1
    )
    assert sep < space
    p.update(spacing=space, separation=sep)
    if maple:
        pumpkins = json.loads(json.dumps(original))
        pumpkins["structures"] = original["structures"][:1]
        assert pumpkins["structures"][0]["structure"] == "5fs_br:pumpkins"
        write(f, {"format_version": "1.21.20", "minecraft:structure_set": pumpkins})
        f = f.with_name("maple_landmarks.json")
        new["description"]["identifier"] = "5fs_br:maple_landmarks"
        p["salt"] = 82945171
    while p["salt"] in salts:
        p["salt"] += 1
    salts.add(p["salt"])
    new["structures"] = choices
    write(
        f,
        {
            "format_version": read(sets[key][0])["format_version"],
            "minecraft:structure_set": new,
        },
    )
    for name, cat, old, weight in originals:
        notes.append(
            f"|{name}|{cat}|{bounds(name)}|{old['spacing']}/{old['separation']}|{new['description']['identifier'][7:]}|{space}/{sep}|{weight}|{eligible} × {success}|"
        )
    model.append((space, float(eligible) * float(success), pop))
assert set(sets) - seen == {
    "snowy_watch_tower",
    "steampunk_tower0",
    "steampunk_tower1",
    "crystal_spire",
    "ponds",
    "lush_caves",
}, (
    set(sets) - seen
)

notes.extend(
    [
        "",
        "## Feature placements",
        "",
        "All revised rules attempt once at the indicated probability per eligible chunk. Ocean ruins split 9 small to 3 larger templates. Both nested 75-attempt pillar scatters now try once.",
        "",
        "|Rule|Class|Old iterations × chance|New chance|Eligible × success|",
        "|---|---|---|---|---|",
    ]
)
features = [
    ("statues/statues_feature", "M", 5200, 0.46, 0.45),
    ("statues/snowman_feature", "S", 2300, 0.04, 0.55),
    ("overworld/nether_portal_feature", "S", 3500, 0.94, 0.31),
    ("jungle/jungle_temple_feature", "M", 750, 0.035, 0.23),
    ("ocean/ruins_feature", "SSSM", 1100, 0.25, 0.32),
    ("crystal_canyons/scatter_mineshaft_feature", "L", 800, 0.012, 0.14),
    ("soul_sand_valley/soul_ruins", "N", 540, 0, 0),
]
for area, share in [("desert", 0.045), ("mesa", 0.02)]:
    for kind in ["arch", "pillar"]:
        features.append((f"warm/{area}/{area}_{kind}_feature", "S", 900, share, 0.32))
    f = bp / f"features/warm/{area}/scatter_{area}_pillars_feature.json"
    scatter = read(f)
    scatter["minecraft:scatter_feature"]["iterations"] = 1
    write(f, scatter)
for rule, cats, den, share, chance in features:
    f = bp / f"feature_rules/{rule}.json"
    obj = read(f)
    dist = obj["minecraft:feature_rules"]["distribution"]
    prior = dist.get("scatter_chance", {}).get("denominator", 1)
    notes.append(
        f"|{rule}|{cats}|{dist['iterations']} × 1/{prior}|1/{den}|{share} × {chance}|"
    )
    dist.update(iterations=1, scatter_chance=dict(numerator=1, denominator=den))
    write(f, obj)
    model.append((den**0.5, share * chance, list(cats)))
# Native feature collision gates cover the template volume. Never accept structural blocks.
checked = 0
for f in (bp / "features").rglob("*.json"):
    feature = read(f).get("minecraft:structure_template_feature", {})
    if not re.search(
        r"ruin|arch_|pillar_|portal|statue|snowman|golem|mine|temple",
        feature.get("structure_name", ""),
        re.I,
    ):
        continue
    allow = feature["constraints"]["block_intersection"]["block_allowlist"]
    assert allow and not any(
        re.search("chest|planks|barrel|glass|bricks|cobblestone|spawner", b)
        for b in allow
    )
    checked += 1

# Synthetic occupancy model, not Bedrock RNG. Random map origin within each placement cell.
means = Counter()
samples = Counter()
regions = 0
for space, p, pop in model:
    for cat in pop:
        means[cat] += 16384 * p / (space**2 * len(pop))
for seed in range(32):
    rng = random.Random(seed)
    for _ in range(64):
        regions += 1
        for i, (space, p, pop) in enumerate(model):
            if not p:
                continue
            if i < len(model) - len(features):
                trials = int(128 / space + rng.random()) * int(
                    128 / space + rng.random()
                )
                successes = sum(rng.random() < p for _ in range(trials))
            else:
                # Poisson approximation for rare independent feature starts.
                t = rng.expovariate(16384 * p / space**2)
                successes = 0
                while t < 1:
                    successes += 1
                    t += rng.expovariate(16384 * p / space**2)
            for _ in range(successes):
                samples[rng.choice(pop)] += 1
notes.extend(
    [
        "",
        "## Overworld estimate per 2,048 × 2,048 region",
        "",
        "Expected counts use 16,384 chunks times eligibility times success divided by spacing squared or feature denominator. Each set divides its budget by relative weight. Synthetic trials use 32 random seeds and 64 regions per seed with randomized grid phases and a Poisson approximation for rare feature starts. They test the arithmetic, not Bedrock seeds, terrain, or rates of rejection. No live map measurements are available.",
        "",
        "|Category|Expected|Synthetic mean|",
        "|---|---:|---:|",
    ]
)
for c, name in zip("SMLA", ["Small", "Medium", "Large", "Landmark"]):
    notes.append(f"|{name}|{means[c]:.2f}|{samples[c]/regions:.2f}|")
notes.append(f"|Total|{sum(means.values()):.2f}|{sum(samples.values())/regions:.2f}|")
assert all(
    lo <= means[c] <= hi
    for c, lo, hi in [("S", 8, 12), ("M", 4, 6), ("L", 2, 3), ("A", 1, 2)]
)
print(*notes[-5:], checked, "feature gates checked", sep="\n")
Path("Placement.md").write_text("\n".join(notes) + "\n")
Path("removed.json").write_text(json.dumps(sorted(removed)))
