"""Build Averoth BR 1.1.31 from 1.1.30.

BR's own armour wrote "+N Armor / +N Armor Toughness" as tooltip text. That text becomes the single
[armour] | [toughness] line, and the script no longer adds a second line for those pieces.
"""
import io, json, re, zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC, OUT = ROOT / "Averoth_BR_1.1.30.mcaddon", ROOT / "Averoth_BR_1.1.31.mcaddon"
SETS = ("steel", "cobalt", "obsidian", "crystalline", "meteorite", "dragonite")
PIECES = ("helmet", "chestplate", "leggings", "boots")
IDS = [f"5fs_br:{s}_{p}" for s in SETS for p in PIECES]
LINE = re.compile(r"(?m)^(tile\.(5fs_br:\w+)\.tooltip=)(?:§.)*\+([\d.]+) [^\\\r\n]*\\n(?:§.)*\+([\d.]+) [^\\\r\n]*")

def patch_lang(data):
    done = []
    def line(m):
        if m.group(2) not in IDS:
            return m.group(0)
        done.append(m.group(2))
        return f"{m.group(1)}§7\ue101 §f{m.group(3)} §7| §f\uf600 {m.group(4)}"
    text = LINE.sub(line, data.decode("utf-8"))
    return text.encode("utf-8"), done

def patch_script(data):
    text = data.decode("utf-8")
    old = "function armourLine(item) {\n  const armor = vg[item.typeId];\n  if (typeof armor !== \"number\") return;"
    new = ("// BR's own armour already carries this line in its tooltip text.\n"
           f"const textArmour = new Set({json.dumps(IDS)});\n"
           "function armourLine(item) {\n  const armor = vg[item.typeId];\n"
           "  if (typeof armor !== \"number\" || textArmour.has(item.typeId)) return;")
    assert text.count(old) == 1
    return text.replace(old, new).encode("utf-8")

def bump(data):
    def walk(node):
        if isinstance(node, dict):
            return {k: [1, 1, 31] if k == "version" and v == [1, 1, 30] else walk(v) for k, v in node.items()}
        return [walk(v) for v in node] if isinstance(node, list) else node
    return json.dumps(walk(json.loads(data.decode("utf-8-sig").replace("1.1.30", "1.1.31"))), indent=2, ensure_ascii=False).encode()

def main():
    source, done = zipfile.ZipFile(SRC), {"script": 0, "manifest": 0, "lang": {}}
    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as out:
        for pack in source.namelist():
            inner, buf = zipfile.ZipFile(io.BytesIO(source.read(pack))), io.BytesIO()
            with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
                for info in inner.infolist():
                    name, data = info.filename, inner.read(info)
                    if name == "manifest.json":
                        data, done["manifest"] = bump(data), done["manifest"] + 1
                    elif name == "scripts/imports.js":
                        data, done["script"] = patch_script(data), done["script"] + 1
                    elif pack == "BR_RP.mcpack" and name.startswith("texts/") and name.endswith(".lang"):
                        data, changed = patch_lang(data)
                        if changed:
                            assert sorted(changed) == sorted(IDS), (name, len(changed))
                            done["lang"][name] = len(changed)
                    z.writestr(name, data)
            out.writestr(pack, buf.getvalue())
    assert done["script"] == 1 and done["manifest"] == 3 and "texts/en_US.lang" in done["lang"], done
    print(done["lang"])

main()
