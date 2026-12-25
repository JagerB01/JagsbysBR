"""Build Averoth BR 1.1.23 (mana bar shows its fill) from the 1.1.22 mcaddon."""
import io, json, zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "Averoth_BR_1.1.22.mcaddon"
OUT = ROOT / "Averoth_BR_1.1.23.mcaddon"
OLD, NEW = (1, 1, 22), (1, 1, 23)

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
    doc["header"]["name"] = doc["header"]["name"].replace("1.1.22", "1.1.23")
    return dump(doc)

# The fill ignored its size binding. Drive a panel the way the hunger bar does, with the image inside it.
def fix_mana(data):
    doc = load(data)
    old = doc["bar_mana"]["controls"][0]["mana_fill"]
    assert old["type"] == "image" and "use_anchored_offset" not in old
    doc["bar_mana"]["controls"][0]["mana_fill"] = {
        "type": "panel",
        "anchor_from": "left_middle",
        "anchor_to": "left_middle",
        "size": ["100%", "100%"],
        "use_anchored_offset": True,
        "property_bag": {"#size_binding_x": 0},
        "bindings": old["bindings"],
        "controls": [{"mana_image": {
            "type": "image", "texture": old["texture"], "size": ["100%", "100%"], "keep_ratio": False,
            "anchor_from": "left_middle", "anchor_to": "left_middle"}}],
    }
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
                    if info.filename == "ui/bars_hud.json":
                        data, fixed = fix_mana(data), fixed + 1
                    if info.filename == "manifest.json":
                        data = bump(data)
                    z.writestr(info.filename, data)
            out.writestr(pack_file, buf.getvalue())
    assert fixed == 1, fixed

main()
