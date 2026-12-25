"""Build Averoth BR 1.1.22 (rune copy recipe fits the plus-shaped Rune Table) from the 1.1.21 mcaddon."""
import io, json, zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "Averoth_BR_1.1.21.mcaddon"
OUT = ROOT / "Averoth_BR_1.1.22.mcaddon"
OLD, NEW = (1, 1, 21), (1, 1, 22)

def load(data):
    return json.loads(data.decode("utf-8-sig"))

def dump(obj):
    return json.dumps(obj, indent=2, ensure_ascii=False).encode()

def bump(data):
    def walk(node):
        if isinstance(node, dict):
            return {k: (list(NEW) if k == "version" and v == list(OLD)
                        else ".".join(map(str, NEW)) if k == "version" and v == ".".join(map(str, OLD))
                        else walk(v)) for k, v in node.items()}
        return [walk(v) for v in node] if isinstance(node, list) else node
    doc = walk(load(data))
    doc["header"]["name"] = doc["header"]["name"].replace("1.1.21", "1.1.22")
    return dump(doc)

def fix_copy(data):
    doc = load(data)
    recipe = doc["minecraft:recipe_shaped"]
    assert recipe["pattern"] == ["SLS", " R ", "S S"]
    recipe["pattern"] = [" L ", "SRS", " S "]
    return dump(doc)

def main():
    source, fixed = zipfile.ZipFile(SRC), 0
    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as out:
        for pack_file in source.namelist():
            inner = zipfile.ZipFile(io.BytesIO(source.read(pack_file)))
            buf = io.BytesIO()
            with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
                for info in inner.infolist():
                    data = inner.read(info)
                    if info.filename.startswith("recipes/rune_table/runes/") and info.filename.endswith(".json"):
                        data, fixed = fix_copy(data), fixed + 1
                    if info.filename == "manifest.json":
                        data = bump(data)
                    z.writestr(info.filename, data)
            out.writestr(pack_file, buf.getvalue())
    assert fixed == 17, fixed

main()
