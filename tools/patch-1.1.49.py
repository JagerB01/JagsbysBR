"""Build Averoth BR 1.1.49 from 1.1.48: Jagsby's Brewbook speaks cauldron.

Chapters are named after parts of the cauldron and the three dimensions come last. 26 quests get a themed name.
Quest ids, goals and rewards are the same, so progress stays. The names are in tools/quests/data.py.
"""
import importlib.util, io, json, re, zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC, OUT, QUESTS = ROOT / "Averoth_BR_1.1.48.mcaddon", ROOT / "Averoth_BR_1.1.49.mcaddon", ROOT / "tools/quests"
spec = importlib.util.spec_from_file_location("last", ROOT / "tools/patch-1.1.48.py")
last = importlib.util.module_from_spec(spec); spec.loader.exec_module(last)
last.OLD, last.NEW = "1.1.48", "1.1.49"

# The longest name takes three lines in the list: give it one line less below, so the row keeps its height
ROW = [('''  lines.length > 3 && (lines.length = 3, lines[2] = lines[2].slice(0, 21) + "...");
  while (lines.length < 3) lines.push("");''', '''  let room = quest.name.length > 29 ? 2 : 3;
  lines.length > room && (lines.length = room, lines[room - 1] = lines[room - 1].slice(0, 21) + "...");
  while (lines.length < room) lines.push("");''')]


def script(js):
    table = (QUESTS / "quests.json").read_text()
    js, n = re.subn(r"^var BREW_BOOK = \[.*\];$", lambda _: f"var BREW_BOOK = {table};", js, flags=re.M)
    assert n == 1
    return last.swap(js, ROW)


def main():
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
    book = QUESTS / "book.js"
    if ROW[0][1] not in book.read_text():
        book.write_text(last.swap(book.read_text(), ROW))


if __name__ == "__main__":
    main()
