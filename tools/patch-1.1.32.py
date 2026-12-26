"""Build Averoth BR 1.1.32 from 1.1.31: remove the language text left over from Cobalt and Obsidian armour."""
import io, json, re, zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC, OUT = ROOT / "Averoth_BR_1.1.31.mcaddon", ROOT / "Averoth_BR_1.1.32.mcaddon"
# Armour names and tooltips only, including the combined cape names. Cobalt and Obsidian weapons and tools stay.
DEAD = re.compile(rb"^(?:item|tile)\.5fs_br:(?:cobalt|obsidian)_(?:helmet|chestplate|leggings|boots)[^=]*=")

def bump(data):
    def walk(node):
        if isinstance(node, dict):
            return {k: [1, 1, 32] if k == "version" and v == [1, 1, 31] else walk(v) for k, v in node.items()}
        return [walk(v) for v in node] if isinstance(node, list) else node
    return json.dumps(walk(json.loads(data.decode("utf-8-sig").replace("1.1.31", "1.1.32"))), indent=2, ensure_ascii=False).encode()

def main():
    source, manifests, removed = zipfile.ZipFile(SRC), 0, {}
    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as out:
        for pack in source.namelist():
            inner, buf = zipfile.ZipFile(io.BytesIO(source.read(pack))), io.BytesIO()
            with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
                for info in inner.infolist():
                    name, data = info.filename, inner.read(info)
                    if name == "manifest.json":
                        data, manifests = bump(data), manifests + 1
                    elif name.endswith(".lang"):
                        lines = data.splitlines(keepends=True)
                        kept = [l for l in lines if not DEAD.match(l)]
                        if len(kept) != len(lines):
                            removed[f"{pack}/{name}"] = len(lines) - len(kept)
                            data = b"".join(kept)
                    z.writestr(name, data)
            out.writestr(pack, buf.getvalue())
    assert manifests == 3 and removed, (manifests, removed)
    print(removed)

main()
