"""Build Averoth BR 1.1.45 from 1.1.44: Optional Visuals can be imported again.

Its manifest is format 3, which only takes versions as text ("1.1.45"). Since 1.1.21 our builds
wrote them as lists ([1, 1, 44]), and the game refused the pack. Nothing else changes.
"""
import io, json, re, zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC, OUT = ROOT / "Averoth_BR_1.1.44.mcaddon", ROOT / "Averoth_BR_1.1.45.mcaddon"
OLD, NEW = "1.1.44", "1.1.45"
LIST = [int(x) for x in OLD.split(".")]


def manifest(data):
    doc = json.loads(data.decode("utf-8-sig"))
    text = doc["format_version"] >= 3

    def walk(node):
        if isinstance(node, dict):
            return {k: (NEW if text else [int(x) for x in NEW.split(".")]) if k == "version" and v in (OLD, LIST)
                    else walk(v) for k, v in node.items()}
        if isinstance(node, list):
            return [walk(v) for v in node]
        return node.replace(OLD, NEW) if isinstance(node, str) else node

    doc = walk(doc)
    if text:
        for part in (doc["header"], *doc["modules"], *doc.get("dependencies", [])):
            assert isinstance(part["version"], str), "format 3 takes versions as text only"
    return json.dumps(doc, indent=2, ensure_ascii=False).encode()


with zipfile.ZipFile(SRC) as src, zipfile.ZipFile(OUT, "w", zipfile.ZIP_STORED) as out:
    for outer in src.infolist():
        buf = io.BytesIO()
        with zipfile.ZipFile(io.BytesIO(src.read(outer))) as old, zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as new:
            for info in old.infolist():
                data = old.read(info)
                new.writestr(info, manifest(data) if info.filename == "manifest.json" else data)
        out.writestr(outer, buf.getvalue())
print(OUT.name, OUT.stat().st_size)
