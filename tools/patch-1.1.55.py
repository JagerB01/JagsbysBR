"""Build Averoth BR 1.1.55 from 1.1.54: the vanilla and Myths and Magic tool swings now reach first person.

The setups of 1.1.53 are made again from tools/swings/tools.py under the plain item names. Resource pack only.
"""
import importlib.util, io, json, sys, zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC, OUT = ROOT / "Averoth_BR_1.1.54.mcaddon", ROOT / "Averoth_BR_1.1.55.mcaddon"
sys.path.insert(0, str(ROOT / "tools/swings"))
spec = importlib.util.spec_from_file_location("p53", ROOT / "tools/patch-1.1.53.py")
p53 = importlib.util.module_from_spec(spec); spec.loader.exec_module(p53)
p53.last.OLD, p53.last.NEW = "1.1.54", "1.1.55"


def main():
    source, count = zipfile.ZipFile(SRC), 0
    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_STORED) as out:
        for pack in source.namelist():
            inner, buf = zipfile.ZipFile(io.BytesIO(source.read(pack))), io.BytesIO()
            new = {n: d for n, d in p53.added(inner).items() if "/picture_tools/" in n} if pack == "BR_RP.mcpack" else {}
            assert set(new) <= set(inner.namelist())
            with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
                for name in inner.namelist():
                    data = new.get(name) or inner.read(name)
                    count += name in new
                    z.writestr(name, p53.last.manifest(data) if name == "manifest.json" else data)
            out.writestr(pack, buf.getvalue())
    assert count == 41 * 3, count


if __name__ == "__main__":
    main()
