"""Build Averoth BR 1.1.17 (accessory balance) from the 1.1.16 mcaddon."""
import io, json, re, zipfile
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "Averoth_BR_1.1.16.mcaddon"
OUT = ROOT / "Averoth_BR_1.1.17.mcaddon"
OLD, NEW = (1, 1, 16), (1, 1, 17)

TIERS = ["rusted", "cracked", "worn", "chipped", "pristine"]
OFF = re.compile(r"5fs_br:(\w+_ring_of_(excavation|thirst|frostbite|lava)|talisman_of_(harvesting|the_flames)|charm_of_\w+|charm_beacon)$")
VALUES = {  # ring: (stat, old, new) from Rusted to Pristine
    "health": ("health_points", [4, 6, 8, 10, 12], [2, 4, 6, 8, 10]),
    "greed": ("mob_drops", [.1, .18, .26, .34, .45], [.05, .1, .15, .2, .25]),
    "experience": ("experience", [.5, 1, 1.4, 1.7, 2], [.05, .1, .15, .2, .25]),
    "magnetism": ("magnetism", [3, 4, 5, 6, 8], [2, 2.5, 3, 3.5, 4]),
    "pharaohs_curse": ("weakness_chance", [.2, .3, .4, .5, .6], [.1, .15, .2, .25, .3]),
}
stats = Counter()

def off(name):
    return bool(OFF.match(re.sub(r":\d+$", "", name or "")))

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

def every(text, old, new):
    """Replace a guide line everywhere (some languages reuse the English text)."""
    assert old in text, old
    return text.replace(old, new)

def num(v):
    return f"{v:g}"

def loot(node):
    if isinstance(node, dict):
        if node.get("type") == "item" and off(node.get("name")):
            keep = {k: node[k] for k in ("weight", "quality", "conditions") if k in node}
            node.clear()
            node.update(type="empty", **keep)
            return 1
        return sum(loot(v) for v in node.values())
    return sum(loot(v) for v in node) if isinstance(node, list) else 0

def trades(doc):
    changed = 0
    for tier in doc["tiers"]:
        for holder in tier.get("groups", [tier]):
            old = holder.get("trades", [])
            new = []
            for t in old:
                gives = []
                for g in t["gives"]:
                    if "choice" in g:
                        kept = [c for c in g["choice"] if not off(c.get("item"))]
                        changed += len(g["choice"]) - len(kept)
                        stats["trade choices removed"] += len(g["choice"]) - len(kept)
                        if kept:
                            g["choice"] = kept
                            gives.append(g)
                    elif not off(g.get("item")):
                        gives.append(g)
                if gives:
                    t["gives"] = gives
                    new.append(t)
                else:
                    changed += 1
                    stats["trades removed"] += 1
            for t in new:
                for w in t["wants"]:
                    if w.get("item", "").startswith("5fs_br:worn_ring_of_thirst"):
                        w["item"] = w["item"].replace("thirst", "gluttony")
                        stats["trade price swapped"] += 1
                        changed += 1
                    assert not off(w.get("item")), w
            holder["trades"] = new
        if "groups" in tier:
            tier["groups"] = [g for g in tier["groups"] if g["trades"]]
    return changed

def script(text):
    # Ring strengths.
    for ring, (stat, old, new) in VALUES.items():
        for tier, a, b in zip(TIERS, old, new):
            head = f'"5fs_br:{tier}_ring_of_{ring}": {{ {stat}: '
            text = sub1(text, head + f"{num(a)} }}", head + f"{num(b)} }}")
    # Recompute ring stats from what is equipped. Two tiers of one ring give different
    # amounts of one stat, so taking the highest stops copies of a ring from stacking.
    start = text.index("function p8(e12, t, a) {")
    end = text.index("function ofe(e12) {", start)
    text = text[:start] + '''function p8(e12, t) {
  rfe(e12);
  for (let n of ife) {
    let r = Math.max(0, nfe[t.ring_1]?.[n] ?? 0, nfe[t.ring_2]?.[n] ?? 0);
    e12.setDynamicProperty(Mi + n, r);
  }
}
''' + text[end:]
    text = sub1(text, "r && p8(e12, r, -1), s ? (p8(e12, s, 1), n[t] = s) : delete n[t], sfe(e12, n)",
                      "s ? n[t] = s : delete n[t], p8(e12, n), sfe(e12, n)")
    # Pharaoh's Curse: flat 8 seconds that resets on each proc; Weakness II at Pristine only.
    text = sub1(text, 'mu = "5fs_br:", K1 = 8, lle = 0.5, dle = 0.6', 'mu = "5fs_br:", K1 = 8, lle = 0.3, dle = 0.3')
    text = sub1(text, "let l = o.duration, d = o.amplifier, u = Math.min(l + K1 * $1, ule * $1);",
                      "let d = o.amplifier, u = K1 * $1;")
    # Ring of Spoils: pull only items dropped by a dying mob.
    text = sub1(text, 'maxDistance: t, type: "minecraft:item" }), s = 0.35',
                      'maxDistance: t, type: "minecraft:item", tags: ["5fs_br:mob_loot"] }), s = 0.35')
    text = sub1(text, "cle(_.typeId) || Math.random() < n && s.spawnItem(_, r);",
                      'cle(_.typeId) || Math.random() < n && s.spawnItem(_, r).addTag("5fs_br:mob_loot");')
    text = sub1(text, "  HT = 32;\n", '''  z_.afterEvents.entityDie.subscribe((e12) => {
    let t = e12.deadEntity;
    if (!t) return;
    let a, i, n = uu.currentTick;
    try {
      if (t.typeId === "minecraft:player" || t.typeId === "minecraft:armor_stand") return;
      a = t.location, i = t.dimension;
    } catch {
      return;
    }
    uu.run(() => {
      try {
        for (let r of i.getEntities({ type: "minecraft:item", location: a, maxDistance: 2 })) {
          let s = cu.get(r.id);
          s !== void 0 && s >= n && r.addTag("5fs_br:mob_loot");
        }
      } catch {
      }
    });
  });
  HT = 32;
''')
    # Moonlight: +25% mana regeneration at night.
    text = sub1(text, '"talisman_moonlight") && OH(e12.dimension) && (y *= 1.5);',
                      '"talisman_moonlight") && OH(e12.dimension) && (y *= 1.25);')
    text, n = re.subn(r'("guide\.[\w.]*moonlight[\w.]*\.abilities": "[^"]{0,12}?)50', r"\g<1>25", text)
    stats["moonlight guide lines"] += n
    text = every(text, "+50% mana regeneration at night", "+25% mana regeneration at night")
    # Quest rewards that handed out disabled accessories.
    for item in ("charm_of_spider", "charm_of_creeper", "talisman_of_harvesting"):
        text = sub1(text, f'items: [{{ id: "5fs_br:{item}", amount: 1 }}]', "items: []")
    # English guide text.
    for ring, (stat, old, new) in VALUES.items():
        for tier, a, b in zip(TIERS, old, new):
            T = tier.title()
            if ring == "health":
                text = every(text, f"{T} Ring of Health: +{a // 2} hearts", f"{T} Ring of Health: +{b // 2} heart{'s' if b > 2 else ''}")
            elif ring == "magnetism":
                text = every(text, f"{T} Ring of Magnetism: Attracts items within {a} extra blocks",
                                  f"{T} Ring of Spoils: Attracts mob loot within {num(b)} blocks")
            elif ring == "pharaohs_curse":
                level = "II" if tier == "pristine" else "I"
                was = "II" if tier in ("chipped", "pristine") else "I"
                text = every(text, f"{T} Ring of Pharaoh's Curse: {round(a * 100)}%% chance to inflict Weakness {was} on hit",
                                  f"{T} Ring of Pharaoh's Curse: {round(b * 100)}%% chance to inflict Weakness {level} on hit")
    for old, new in [
        ("Higher tiers proc more often, and the top two apply the stronger Weakness", "Higher tiers proc more often, and Pristine applies the stronger Weakness"),
        ("Repeat hits stack the timer, so a cursed mob stays weakened", "Weakness lasts 8 seconds and each new proc resets the timer"),
        ("Stacks with other health bonuses", "Two Health rings do not stack"),
        ("Pulls dropped items toward you from a distance", "Pulls items dropped by mobs toward you"),
        ("Great for mining and farming runs", "Great for hunting and mob farms")]:
        assert old in text, old
        text = text.replace(old, new)
    text = text.replace("Rings of Magnetism", "Rings of Spoils").replace("Ring of Magnetism", "Ring of Spoils")
    return text

def lang(text):
    lines = text.split("\n")
    done = Counter()
    for i, line in enumerate(lines):
        key = line.split("=")[0]
        m = re.match(r"tile\.5fs_br:(\w+?)_ring_of_(\w+)\.tooltip$", key)
        if m and m.group(2) in VALUES:
            tier, ring = m.groups()
            v = VALUES[ring][2][TIERS.index(tier)]
            body = {
                "health": f"§7Increases player health\\n§7by {num(v / 2)} heart{'s' if v > 2 else ''}.",
                "greed": f"§7Mob drops chance +{round(v * 100)}%",
                "experience": f"§7Increases XP gain by {round(v * 100)}%.",
                "magnetism": f"§7Attracts mob loot within\\n§7{num(v)} blocks.",
                "pharaohs_curse": f"§7{round(v * 100)}% chance to inflict\\n§7Weakness {'II' if tier == 'pristine' else 'I'} on hit.",
            }[ring]
            end = "\r" if line.endswith("\r") else ""
            lines[i] = f"{key}={body}\\n\\n§9Bedrock Reimagined{end}"
            done["tooltips"] += 1
        elif key == "tile.5fs_br:talisman_of_moonlight.tooltip":
            lines[i] = sub1(line, "+50%", "+25%")
        elif key == "tip.item.talisman_of_moonlight":
            lines[i] = sub1(line, "reduces mana costs by 20% at night", "boosts mana regeneration by 25% at night")
        lines[i] = lines[i].replace("Ring of Magnetism", "Ring of Spoils")
    assert done["tooltips"] == 25, done
    stats.update(done)
    return "\n".join(lines)

def patch(pack, name, data):
    """Return new bytes, or None to delete the file."""
    if pack == "BR_BP":
        if name == "scripts/imports.js":
            return script(data.decode()).encode()
        if name.startswith("recipes/") and name.endswith(".json"):
            doc = load(data)
            for key, r in doc.items():
                if not key.startswith("minecraft:recipe"):
                    continue
                res = r.get("result", r.get("output"))
                res = res[0] if isinstance(res, list) else res
                out = res if isinstance(res, str) else (res or {}).get("item", "")
                if off(out):
                    stats["recipes deleted"] += 1
                    return None
                m = re.match(r"5fs_br:(\w+?)_ring_of_(\w+)$", out)
                if m and m.group(1) != "rusted":
                    band = [k for k, v in r["key"].items() if v.get("item") == "5fs_br:ring_band"]
                    assert len(band) == 1, name
                    previous = TIERS[TIERS.index(m.group(1)) - 1]
                    r["key"][band[0]]["item"] = f"5fs_br:{previous}_ring_of_{m.group(2)}"
                    stats["upgrade recipes"] += 1
                    return dump(doc)
        if name.startswith(("loot_tables/", "trading/")) and name.endswith(".json"):
            doc = load(data)
            if name.startswith("loot_tables/"):
                n = loot(doc); stats["loot entries blanked"] += n
            else:
                n = trades(doc) if "tiers" in doc else 0
            return dump(doc) if n else data
    if pack == "BR_RP" and name == "texts/en_US.lang":
        return lang(data.decode("utf-8")).encode()
    return data

def bump(data):
    def walk(node):
        if isinstance(node, dict):
            return {k: (list(NEW) if k == "version" and v == list(OLD)
                        else ".".join(map(str, NEW)) if k == "version" and v == ".".join(map(str, OLD))
                        else walk(v)) for k, v in node.items()}
        return [walk(v) for v in node] if isinstance(node, list) else node
    return dump(walk(load(data)))

def main():
    source = zipfile.ZipFile(SRC)
    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as out:
        for pack_file in source.namelist():
            pack = pack_file[:-len(".mcpack")]
            inner = zipfile.ZipFile(io.BytesIO(source.read(pack_file)))
            buf = io.BytesIO()
            with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
                for info in inner.infolist():
                    data = inner.read(info)
                    if not info.is_dir():
                        data = patch(pack, info.filename, data)
                    if data is None:
                        continue
                    if info.filename == "manifest.json":
                        data = bump(data)
                    z.writestr(info.filename, data)
            out.writestr(pack_file, buf.getvalue())
    print(dict(stats), OUT.stat().st_size)

main()
