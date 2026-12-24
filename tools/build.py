"""Reapply the Averoth changes to a known Bedrock Reimagined release."""

from hashlib import sha256
from io import BytesIO
from pathlib import Path
from subprocess import run
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZIP_DEFLATED
import json, shutil, sys

tools = Path(__file__).resolve().parent
root = tools.parent
source = root / "Bedrock_Reimagined_v1.1.mcaddon"
if (
    sha256(source.read_bytes()).hexdigest()
    != "6cd844e07390139fec3de688e5c10aad89b0236253f523abe2d7da0c1fe11642"
):
    sys.exit("Unknown input. Review script anchors and pack layouts before porting.")
dest = root / "dist"
dest.mkdir(exist_ok=True)
removed = {"BR_RP/ui/br_minimap_sizes.json", "BR_RP/ui/waila_hud.json"}
esbuild = tools / "node_modules/.bin/esbuild"
with TemporaryDirectory() as work, ZipFile(source) as addon:
    tmp = Path(work)

    def step(*args):
        run(args, cwd=tmp, check=True)

    packs = [Path(p).stem for p in addon.namelist()]
    for name in packs:
        with ZipFile(BytesIO(addon.read(name + ".mcpack"))) as pack:
            pack.extractall(tmp / name)
    shutil.copy(tools / "capes.json", tmp)
    step(esbuild, "BR_BP/scripts/imports.js", "--outfile=j.js")
    step(sys.executable, tools / "patch.py")
    step(esbuild, "patched.js", "--tree-shaking=true", "--outfile=out.js")
    step("node", tools / "strings.cjs")
    step("node", tools / "packs.cjs")
    step(sys.executable, tools / "worldgen.py")
    removed.update(json.loads((tmp / "removed.json").read_text()))
    assert not any((tmp / "changes" / f).exists() for f in removed)
    shutil.copy(tmp / "Placement.md", dest)
    step("node", tools / "verify.cjs")
    changes = tmp / "changes"
    script = changes / "BR_BP/scripts/imports.js"
    script.parent.mkdir(exist_ok=True)
    shutil.copy(tmp / "clean.js", script)
    paths = sorted(
        p.relative_to(changes).as_posix() for p in changes.rglob("*") if p.is_file()
    )
    target = tmp / "Averoth_BR_1.1.3.mcaddon"
    with ZipFile(target, "w") as out:
        for name in packs:
            prefix = name + "/"
            with ZipFile(BytesIO(addon.read(name + ".mcpack"))) as original, ZipFile(
                tmp / (name + ".mcpack"), "w", ZIP_DEFLATED
            ) as pack:
                for key in original.namelist():
                    if prefix + key not in removed and prefix + key not in paths:
                        pack.writestr(key, original.read(key))
                for f in paths:
                    if f.startswith(prefix):
                        pack.write(changes / f, f[len(prefix) :])
            out.write(tmp / (name + ".mcpack"), name + ".mcpack")
    with ZipFile(target) as out:
        assert out.testzip() is None
        for name in packs:
            with ZipFile(BytesIO(out.read(name + ".mcpack"))) as pack:
                assert pack.testzip() is None
                assert len(set(pack.namelist())) == len(pack.namelist())
                assert (
                    json.loads(pack.read("manifest.json"))["header"]["uuid"]
                    == json.loads((tmp / name / "manifest.json").read_bytes())[
                        "header"
                    ]["uuid"]
                )
                for f in pack.namelist():
                    assert name + "/" + f not in removed
    shutil.copy(target, dest)
    (dest / "files.txt").write_text(
        "Added or modified\n"
        + "\n".join(paths)
        + "\n\nRemoved\n"
        + "\n".join(sorted(removed))
        + "\n"
    )
    print(len(paths), "updated,", len(removed), "removed.", dest / target.name)
