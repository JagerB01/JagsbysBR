"""Build Averoth BR 1.1.40 from 1.1.39: boss tiers (see claude/br-boss-tiers.md in the Project).

- New health for the Pirate Captain, Redwood Sentinel, Iris and the four Tyrants. Other difficulties and
  the size versions change in the same proportion. Iris's phases still start at 60% and 30%.
- Harder hits from the Redwood Sentinel, the Tyrants and the Ender Dragon.
- The guide shows the new numbers in every language.
"""
import io, json, re, zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC, OUT = ROOT / "Averoth_BR_1.1.39.mcaddon", ROOT / "Averoth_BR_1.1.40.mcaddon"

# entity file: (health before, health after)
HEALTH = {
    "pirates/pirate_captain": (525, 450), "redwood_sentinel": (750, 500), "iris_of_the_end": (1500, 1000),
    "mummified_pharaoh": (2160, 1500), "ombari": (2160, 2000), "crystalline_berserker": (3200, 2800),
    "malgoreth": (3600, 4000),
}
HEALTH = {f"entities/mobs/{k}.json": v for k, v in HEALTH.items()}
DRAGON = {"4": "13", "6": "20", "7": "23", "8": "27"}  # attack per BR difficulty, 6 is normal

# script variable: damage numbers before and after, in order. Phases 2 and 3 add 3 and 5 on top.
DAMAGE = {
    # Vharzul
    "ose": ([14], [21]), "lse": ([10], [15]), "ll": ([30], [45]), "Vt": ([24, 30], [36, 45]), "dl": ([40], [58]),
    "b1": ([14], [21]), "b_": ([10], [15]), "Zd": ([30], [45]), "h1": ([42], [58]), "Tb": ([24], [36]),
    "eu": ([20], [30]), "tu": ([50], [61]),
    # Malgoreth (fire breath ticks stay at 2)
    "yse": ([36], [56]), "wse": ([36], [56]), "vse": ([48], [66]), "qse": ([42], [61]), "kse": ([42], [61]),
    "xse": ([24, 40], [37, 61]), "Cse": ([24, 40, 40], [37, 61, 61]), "Sse": ([24, 24], [37, 37]),
    "Ase": ([16], [25]), "Pse": ([16], [25]), "zse": ([16], [25]), "h_": ([12, 36], [19, 56]), "Os": ([12], [19]),
    "Bb": ([24], [37]), "cl": ([24], [37]), "Yse": ([40], [61]),
    # Sekhmar (sand burst ticks stay at 2). Only melee_slam (yoe) is used in his last phase.
    "Fb": ([40], [52]), "ooe": ([39], [52]), "loe": ([29], [38]), "doe": ([29], [38]), "uoe": ([29], [38]),
    "coe": ([29], [38]), "moe": ([35], [46]), "_oe": ([19, 39], [25, 52]), "goe": ([33], [43]), "poe": ([33], [43]),
    "foe": ([33], [43]), "boe": ([29], [38]), "hoe": ([29], [38]), "yoe": ([39], [56]), "woe": ([13], [17]),
    "voe": ([2, 29], [2, 38]), "qoe": ([35], [46]), "xoe": ([39], [52]),
    # Ombari
    "Moe": ([29], [42]), "yT": ([38], [58]), "Toe": ([13], [19]), "Roe": ([35], [51]),
}
SENTINEL = (
    "var ti = { slam: 14, haymaker: 13, special_quake: 12, special_stomp: 10, special_pound: 9, special_final: 16, splinter: 11, squeeze: 6, grab_slam: 14, root_slam: 8, root_spike: 10, root_ring: 12 };",
    "var ti = { slam: 18, haymaker: 15, special_quake: 15, special_stomp: 13, special_pound: 11, special_final: 22, splinter: 14, squeeze: 8, grab_slam: 18, root_slam: 10, root_spike: 13, root_ring: 15 };",
)
# his ordinary swing: 10 to 12, now 13 to 15
SWING = ("Math.floor(Math.random() * 3) + 10) * ju()", "Math.floor(Math.random() * 3) + 13) * ju()")

# guide page: (health before, after, {damage before: after})
GUIDE = {
    "pirate_captain": (525, 450, {}), "redwood_sentinel": (750, 500, {"13": "15", "14": "18"}),
    "iris_of_the_end": (1500, 1000, {}), "mummy_boss": (2160, 1500, {"29": "38", "25": "52"}),
    "giant_jungle_boss": (2160, 2000, {"29-34": "42-47", "29～34": "42～47", r"29\uFF5E34": r"42\uFF5E47", r"29\u301C34": r"42\u301C47", "29〜34": "42〜47"}),
    "crystalline_boss": (3200, 2800, {"30": "45", "40": "58", "42": "58"}),
}
seen = {}

def guide(text, where):
    """Works on both the script's string tables and .lang files."""
    for boss, (old, new, hits) in GUIDE.items():
        key = rf'(guide\.mob\.{boss}\.%s(?:": "|=))'
        text, n = re.subn(key % "health" + rf"{old}(?!\d)", rf"\g<1>{new}", text)
        done = [0]
        def line(m):
            def number(h):
                done[0] += 1
                return h[1] + hits[h[2]]
            return re.sub(r"(\(|（|\\u[fF][fF]08)(" + "|".join(map(re.escape, hits)) + r")(?![\d%-])", number, m[0])
        if hits:
            text = re.sub(key % "abilities" + r'(?:[^"\\\n]|\\.)*', line, text)
        seen.setdefault(boss, []).append((where, n, done[0]))
    return text

def health(name, data):
    old, new = HEALTH[name]
    text, count = data.decode("utf-8"), [0]
    def scaled(m):
        count[0] += 1
        value = round(float(m[2]) * new / old + 1e-9)
        return m[1] + str(value)
    def block(m):
        return re.sub(r'("(?:value|max)"\s*:\s*)([\d.]+)', scaled, m[0])
    text = re.sub(r'"minecraft:health"\s*:\s*\{[^{}]*\}', block, text)
    text = re.sub(r'("test"\s*:\s*"actor_health"[^{}]*?"value"\s*:\s*)([1-9]\d*)', scaled, text)
    assert f'{new}' in text and count[0] >= 8, (name, count)
    return text.encode("utf-8")

def dragon(data):
    text, n = re.subn(r'("minecraft:attack"\s*:\s*\{\s*"damage"\s*:\s*)(\d+)', lambda m: m[1] + DRAGON[m[2]], data.decode("utf-8"))
    assert n == 4
    return text.encode("utf-8")

def script(data):
    text = data.decode("utf-8")
    assert text.count(SENTINEL[0]) == 1
    text = text.replace(*SENTINEL)
    assert text.count(SWING[0]) == 1
    text = text.replace(*SWING)
    for name, (old, new) in DAMAGE.items():
        lines = re.findall(rf"(?m)^var {re.escape(name)} = \{{.*$", text)
        assert len(lines) == 1, (name, len(lines))
        numbers = iter(new)
        assert [int(x) for x in re.findall(r"damage: (\d+)", lines[0])] == old, name
        text = text.replace(lines[0], re.sub(r"damage: \d+", lambda _: f"damage: {next(numbers)}", lines[0]))
    return guide(text, "script").encode("utf-8")

def bump(data):
    def walk(node):
        if isinstance(node, dict):
            return {k: [1, 1, 40] if k == "version" and v == [1, 1, 39] else walk(v) for k, v in node.items()}
        return [walk(v) for v in node] if isinstance(node, list) else node
    return json.dumps(walk(json.loads(data.decode("utf-8-sig").replace("1.1.39", "1.1.40"))), indent=2, ensure_ascii=False).encode()

def main():
    source, done = zipfile.ZipFile(SRC), {"script": 0, "manifest": 0, "health": 0, "dragon": 0, "lang": 0}
    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as out:
        for pack in source.namelist():
            inner, buf = zipfile.ZipFile(io.BytesIO(source.read(pack))), io.BytesIO()
            with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
                for info in inner.infolist():
                    name, data = info.filename, inner.read(info)
                    if name == "manifest.json":
                        data, done["manifest"] = bump(data), done["manifest"] + 1
                    elif name == "scripts/imports.js":
                        data, done["script"] = script(data), done["script"] + 1
                    elif name in HEALTH:
                        data, done["health"] = health(name, data), done["health"] + 1
                    elif name == "entities/vanilla/ender_dragon.json":
                        data, done["dragon"] = dragon(data), done["dragon"] + 1
                    elif name.startswith("texts/") and name.endswith(".lang"):
                        new = guide(data.decode("utf-8"), name).encode("utf-8")
                        data, done["lang"] = new, done["lang"] + (new != data)
                    z.writestr(name, data)
            out.writestr(pack, buf.getvalue())
    print(done)
    for boss, rows in seen.items():
        print(boss, [r for r in rows if r[1]])
    assert {k: done[k] for k in ("script", "manifest", "health", "dragon")} == {"script": 1, "manifest": 3, "health": 7, "dragon": 1}

if __name__ == "__main__":
    main()
