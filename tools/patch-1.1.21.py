"""Build Averoth BR 1.1.20 (all three packs share one new version) from the 1.1.20 mcaddon."""
import io, json, re, zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "Averoth_BR_1.1.20.mcaddon"
OUT = ROOT / "Averoth_BR_1.1.21.mcaddon"
OLD, NEW = (1, 1, 20), (1, 1, 21)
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
    name = doc["header"]["name"]
    name, count = re.subn(r"Averoth BR [\d.]+", "Averoth BR " + ".".join(map(str, NEW)), name)
    assert count == 1, name
    doc["header"]["name"] = name
    # The optional visuals pack had its own numbering (1.0.418), so it never looked new.
    if "Optional Visuals" in name:
        doc["header"]["version"] = list(NEW)
        for module in doc["modules"]:
            module["version"] = list(NEW)
    return dump(doc)

def main():
    source = zipfile.ZipFile(SRC)
    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as out:
        for pack_file in source.namelist():
            inner = zipfile.ZipFile(io.BytesIO(source.read(pack_file)))
            buf = io.BytesIO()
            with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
                for info in inner.infolist():
                    data = inner.read(info)
                    if info.filename == "manifest.json":
                        data = bump(data)
                    z.writestr(info.filename, data)
            out.writestr(pack_file, buf.getvalue())

main()
