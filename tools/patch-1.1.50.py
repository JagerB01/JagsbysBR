"""Build Averoth BR 1.1.50 from 1.1.49: 134 more themed quest names in Jagsby's Brewbook (THEMED in tools/quests/data.py).

Quest ids, goals and rewards are the same, so progress stays. Descriptions that leaned on the old name now say it.
"""
import importlib.util, io, re, zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC, OUT = ROOT / "Averoth_BR_1.1.49.mcaddon", ROOT / "Averoth_BR_1.1.50.mcaddon"
spec = importlib.util.spec_from_file_location("last", ROOT / "tools/patch-1.1.48.py")
last = importlib.util.module_from_spec(spec); spec.loader.exec_module(last)
last.OLD, last.NEW = "1.1.49", "1.1.50"


def script(js):
    table = (ROOT / "tools/quests/quests.json").read_text()
    js, n = re.subn(r"^var BREW_BOOK = \[.*\];$", lambda _: f"var BREW_BOOK = {table};", js, flags=re.M)
    assert n == 1
    return js


source = zipfile.ZipFile(SRC)
with zipfile.ZipFile(OUT, "w", zipfile.ZIP_STORED) as out:
    for pack in source.namelist():
        inner, buf = zipfile.ZipFile(io.BytesIO(source.read(pack))), io.BytesIO()
        with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
            for name in inner.namelist():
                data = inner.read(name)
                if name == "manifest.json":
                    data = last.manifest(data)
                elif pack == "BR_BP.mcpack" and name == "scripts/imports.js":
                    data = script(data.decode()).encode()
                z.writestr(name, data)
        out.writestr(pack, buf.getvalue())
