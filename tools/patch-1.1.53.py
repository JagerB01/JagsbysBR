"""Build Averoth BR 1.1.53 from 1.1.52: BR's hit and mining swings on vanilla and Myths and Magic tools.

The setup is in tools/swings/tools.py. No new animations: the same ones BR's own tools use. Resource pack only, no scripts.
The Actions & Stuff subpack is left as it was; that pack brings its own.
"""
import importlib.util, io, json, sys, zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC, OUT = ROOT / "Averoth_BR_1.1.52.mcaddon", ROOT / "Averoth_BR_1.1.53.mcaddon"
sys.path.insert(0, str(ROOT / "tools/swings"))
import tools as swings  # noqa: E402
spec = importlib.util.spec_from_file_location("last", ROOT / "tools/patch-1.1.48.py")
last = importlib.util.module_from_spec(spec); spec.loader.exec_module(last)
last.OLD, last.NEW = "1.1.52", "1.1.53"
load = lambda data: json.loads(data.decode("utf-8-sig"))
dump = lambda doc: (json.dumps(doc, indent=2) + "\n").encode()


def added(rp):
    flat = next(g for n in rp.namelist() if n.startswith("models/") and n.endswith(".json") and b'geometry.5fs_br.flat_item"' in rp.read(n)
                for g in load(rp.read(n))["minecraft:geometry"] if g["description"]["identifier"] == "geometry.5fs_br.flat_item")
    files = {"models/entity/5fs_br_picture_tools.geo.json": dump(swings.geometry(flat["bones"])),
             "animations/weapons/picture_tool.animation.json": dump(swings.switch())}
    steel = {k: load(rp.read(f"attachables/steel/steel_{k}.json")) for k in swings.KINDS}
    for item, kind, texture in swings.TOOLS:
        data = dump(swings.attachable(item, kind, texture, steel[kind]))
        for sub in "abc":
            files[f"subpacks/{sub}/attachables/picture_tools/{item.split(':')[1]}.json"] = data
    return files


def main():
    source, players = zipfile.ZipFile(SRC), 0
    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_STORED) as out:
        for pack in source.namelist():
            inner, buf = zipfile.ZipFile(io.BytesIO(source.read(pack))), io.BytesIO()
            new = added(inner) if pack == "BR_RP.mcpack" else {}
            assert not set(new) & set(inner.namelist())
            with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
                for name in inner.namelist():
                    data = inner.read(name)
                    if name == "manifest.json":
                        data = last.manifest(data)
                    elif b"variable.axe_held = query" in data:
                        data = last.swap(data.decode("utf-8-sig"), swings.HELD).encode(); players += 1; load(data)
                    z.writestr(name, data)
                for name, data in new.items():
                    z.writestr(name, data)
            out.writestr(pack, buf.getvalue())
    assert players == 5, players


if __name__ == "__main__":
    main()
