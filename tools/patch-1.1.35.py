"""Build Averoth BR 1.1.35 from 1.1.34.

The vanilla enchanting table particle errors unless it is told which way to drift, so the
spell book charge now passes a direction.
"""
import io, json, zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC, OUT = ROOT / "Averoth_BR_1.1.34.mcaddon", ROOT / "Averoth_BR_1.1.35.mcaddon"
OLD = 'player.dimension.spawnParticle("minecraft:enchanting_table_particle", player.getHeadLocation());'
NEW = """const drift = new BrDriftMap();
          drift.setVector3("variable.direction", { x: Math.random() - 0.5, y: 0.5, z: Math.random() - 0.5 });
          player.dimension.spawnParticle("minecraft:enchanting_table_particle", player.getHeadLocation(), drift);"""

def patch_script(data):
    text = data.decode("utf-8")
    assert text.count(OLD) == 1
    return ('import { MolangVariableMap as BrDriftMap } from "@minecraft/server";\n' + text.replace(OLD, NEW)).encode("utf-8")

def bump(data):
    def walk(node):
        if isinstance(node, dict):
            return {k: [1, 1, 35] if k == "version" and v == [1, 1, 34] else walk(v) for k, v in node.items()}
        return [walk(v) for v in node] if isinstance(node, list) else node
    return json.dumps(walk(json.loads(data.decode("utf-8-sig").replace("1.1.34", "1.1.35"))), indent=2, ensure_ascii=False).encode()

def main():
    source, done = zipfile.ZipFile(SRC), {"script": 0, "manifest": 0}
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
                    z.writestr(name, data)
            out.writestr(pack, buf.getvalue())
    assert done == {"script": 1, "manifest": 3}, done

if __name__ == "__main__":
    main()
