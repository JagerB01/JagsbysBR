"""Build Averoth BR 1.1.25 from 1.1.24: "Spellbook of X" names, short spell tooltips,
and a guidebook that shows the current mana costs, runes and permanence."""
import io, json, re, zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "Averoth_BR_1.1.24.mcaddon"
OUT = ROOT / "Averoth_BR_1.1.25.mcaddon"
OLD, NEW = "1.1.24", "1.1.25"

# spell: (mana, unit, rune, runes per cast)
SPELLS = {
    "voidwalking": (5, "", "void", 1), "destruction": (15, "", "earth", 1), "bunkering": (25, "", "shields", 1),
    "hailstorm": (15, "", "frost", 1), "bladeworks": (3, "sword", "blades", 1), "repositioning": (12, "", "void", 1),
    "raging_fury": (35, "", "flame", 2), "ghastly_shackles": (15, "", "earth", 2), "sight": (5, "", "shadows", 1),
    "chain_lightning": (22, "", "storms", 3), "exhaustion": (3, "s", "venom", 3), "blazing_inferno": (30, "", "flame", 4),
    "trickery": (2, "s", "venom", 2), "transformation": (30, "", "knowledge", 2), "mysteries": (35, "", "light", 1),
}
# Tables in imports.js, by the variable that holds them.
TABLES = {"gR": "en", "wde": "ru", "zde": "fr", "Ode": "es", "de": "pt", "aue": "ja", "cue": "it", "wue": "zh"}
MANA = {"en": "Mana", "es": "Maná", "fr": "Mana", "it": "Mana", "pt": "Mana", "ru": "маны", "ja": "マナ", "zh": "法力"}
PER_SWORD = {"en": "per sword", "es": "por espada", "fr": "par épée", "it": "per spada", "pt": "por espada", "ru": "за меч", "ja": "（剣1本ごと）", "zh": "（每把剑）"}
PERMANENT = {
    "en": "Never wears out. Each cast uses {n} × {rune}",
    "es": "No se desgasta. Cada uso consume {n} × {rune}",
    "fr": "Ne s'use jamais. Chaque utilisation consomme {n} × {rune}",
    "it": "Non si consuma mai. Ogni uso consuma {n} × {rune}",
    "pt": "Nunca se desgasta. Cada uso consome {n} × {rune}",
    "ru": "Не изнашивается. Расход за применение: {n} × {rune}",
    "ja": "消耗しない。1回の詠唱で{rune}×{n}",
    "zh": "永不损耗。每次施法消耗{n}个{rune}",
}
WEAR_TIP = {
    "en": "Spellbooks never wear out\nEach successful cast uses runes, so keep a stock",
    "es": "Los libros de hechizos no se desgastan\nCada hechizo lanzado gasta runas, así que lleva reservas",
    "fr": "Les livres de sorts ne s'usent pas\nChaque sort réussi consomme des runes, gardez une réserve",
    "it": "I libri di incantesimi non si consumano\nOgni lancio riuscito usa rune, tienine una scorta",
    "pt": "Os livros de feitiços não se desgastam\nCada feitiço lançado gasta runas, tenha um estoque",
    "ru": "Книги заклинаний не изнашиваются\nКаждое успешное применение тратит руны, держите запас",
    "ja": "呪文書は消耗しない\n詠唱に成功するたびにルーンを使うので、蓄えておこう",
    "zh": "法术书永不损耗\n每次成功施法都会消耗符文，请备足库存",
}

COSTS_TIP = {
    "en": ("Cheap to cast", "Expensive"), "es": ("Baratos", "Caros"), "fr": ("Peu coûteux", "Coûteux"),
    "it": ("Economici", "Costosi"), "pt": ("Baratos", "Caros"), "ru": ("Дешёвые", "Дорогие"),
    "ja": ("低コスト", "高コスト"), "zh": ("低消耗", "高消耗"),
}
NAMES = {}

def costs_tip(old, lang):
    """Rebuild the mana tip from the current costs, keeping its last line about the Talisman of Moonlight."""
    def listed(spells):
        return ", ".join(f"{NAMES[s]} ({SPELLS[s][0]})" for s in spells)
    cheap, dear = COSTS_TIP[lang]
    return "\n".join([f"{cheap}: {listed(['voidwalking', 'sight'])}",
                      f"{dear}: {listed(['raging_fury', 'mysteries', 'blazing_inferno', 'transformation'])}",
                      old.split("\n")[-1]])

def lang_of(name):
    code = Path(name).name[:2]
    return code if code in MANA else "en"

def lang_entries(text):
    return dict(re.findall(r"^([^=\n#]+)=(.*?)\r?$", text, flags=re.M))

def rune_names(pack_langs):
    names = {}
    for code, text in pack_langs:
        for key, value in lang_entries(text).items():
            if key.startswith("item.5fs_br:rune_of_"):
                names.setdefault(code, {}).setdefault(key.rsplit("_", 1)[1], value)
    return names

def mana_text(lang, spell):
    mana, unit, *_ = SPELLS[spell]
    tail = "/s" if unit == "s" else " " + PER_SWORD[lang] if unit == "sword" else ""
    return f"{mana} {MANA[lang]}{tail}"

def guide_mana(lang, spell, old):
    if spell == "repositioning":
        steps = {"10": "12", "11": "13", "12": "14"}
        return re.sub(r"(?<!\d)1[012](?!\d|%)", lambda m: steps[m[0]], old)
    return mana_text(lang, spell)

def guide_value(key, old, lang, runes):
    """The new text for one guidebook entry, or the old one."""
    m = re.fullmatch(r"guide\.spell\.(\w+)\.(name|mana_cost|durability|used_for|durability_restoration|mana_management)", key)
    if not m:
        return old
    spell, field = m.groups()
    if field == "used_for" and spell in ("basic", "enchanted", "greater", "ancient", "mythic"):
        text = re.sub(r" *[(（][^()（）\n]*\d[^()（）\n]*[)）]", "", old)
        return text.replace("Spell of ", "Spellbook of ") if lang == "en" else text
    if spell == "tips" and field == "durability_restoration":
        return WEAR_TIP[lang]
    if spell == "tips" and field == "mana_management":
        return costs_tip(old, lang)
    if spell not in SPELLS:
        return old
    if field == "name":
        return old.replace("Spell of ", "Spellbook of ") if lang == "en" else old
    if field == "mana_cost":
        return guide_mana(lang, spell, old)
    if field == "durability":
        *_, rune, n = SPELLS[spell]
        return PERMANENT[lang].format(n=n, rune=runes[lang][rune])
    return old

def patch_lang(text, lang, runes):
    entries, counts = lang_entries(text), {"names": 0, "tips": 0}
    def line(m):
        key, old = m[1], m[2]
        if key.startswith("item.5fs_br:spell_of_") and lang == "en":
            new = old.replace("Spell of ", "Spellbook of ")
            counts["names"] += new != old
        elif key.startswith("tile.5fs_br:spell_of_") and key.endswith(".tooltip"):
            item = key[len("tile.5fs_br:spell_of_"):-len(".tooltip")]
            spell = re.sub(r"_[+-]$", "", item)
            *_, rune, n = SPELLS[spell]
            title = re.sub(r"§.", "", entries[f"item.5fs_br:spell_of_{item}"]).replace("Spell of ", "").replace("Spellbook of ", "")
            new = f"§8§o{mana_text(lang, spell)} + {n} {runes[lang][rune]}§r\\n§7{title}"
            counts["tips"] += 1
        else:
            new = guide_value(key, old.replace("\\n", "\n"), lang, runes).replace("\n", "\\n")
        return f"{key}={new}{m[3]}"
    return re.sub(r"^([^=\n#]+)=(.*?)(\r?)$", line, text, flags=re.M), counts

def js_string(literal):
    simple = {"n": "\n", "t": "\t", "r": "\r"}
    return re.sub(r"\\(x[0-9A-Fa-f]{2}|u[0-9A-Fa-f]{4}|.)",
                  lambda m: chr(int(m[1][1:], 16)) if len(m[1]) > 1 else simple.get(m[1], m[1]), literal[1:-1])

def patch_script(text, runes):
    starts = []
    for m in re.finditer(r'"guide\.spell\.sight\.name": ', text):
        head = list(re.finditer(r'(\w+) = \{ "', text[:m.start()]))[-1]
        starts.append((head.start(), TABLES[head[1]]))
    assert len(starts) == 8
    out, changed = [text[:starts[0][0]]], 0
    for i, (start, lang) in enumerate(starts):
        end = starts[i + 1][0] if i + 1 < len(starts) else len(text)
        def entry(m):
            nonlocal changed
            old = js_string(m[2])
            new = guide_value(m[1], old.replace("\\n", "\n"), lang, runes).replace("\n", "\\n")
            if new == old:
                return m[0]
            changed += 1
            return f'"{m[1]}": {json.dumps(new)}'
        out.append(re.sub(r'"(guide\.spell\.[\w]+\.[\w]+)": ("(?:[^"\\]|\\.)*")', entry, text[start:end]))
    return "".join(out), changed

def bump(data):
    text = data.decode("utf-8-sig").replace(OLD, NEW)
    doc = json.loads(text)
    def walk(node):
        if isinstance(node, dict):
            return {k: [1, 1, 25] if k == "version" and v == [1, 1, 24] else walk(v) for k, v in node.items()}
        return [walk(v) for v in node] if isinstance(node, list) else node
    return json.dumps(walk(doc), indent=2, ensure_ascii=False).encode()

def main():
    NAMES.update({s: s.replace("_", " ").title() for s in SPELLS})
    source = zipfile.ZipFile(SRC)
    packs = {p: zipfile.ZipFile(io.BytesIO(source.read(p))) for p in source.namelist()}
    runes = rune_names([(lang_of(n), z.read(n).decode("utf-8-sig")) for z in packs.values()
                        for n in z.namelist() if n.startswith("texts/") and n.endswith(".lang")])
    total = {"names": 0, "tips": 0, "script": 0}
    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as out:
        for pack_file, inner in packs.items():
            buf = io.BytesIO()
            with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
                for info in inner.infolist():
                    name, data = info.filename, inner.read(info)
                    if name == "manifest.json":
                        data = bump(data)
                    elif name == "scripts/imports.js":
                        text, total["script"] = patch_script(data.decode("utf-8"), runes)
                        data = text.encode("utf-8")
                    elif name.startswith("texts/") and name.endswith(".lang"):
                        text, counts = patch_lang(data.decode("utf-8"), lang_of(name), runes)
                        data = text.encode("utf-8")
                        for k, v in counts.items():
                            total[k] += v
                    z.writestr(name, data)
            out.writestr(pack_file, buf.getvalue())
    print(total)

main()
