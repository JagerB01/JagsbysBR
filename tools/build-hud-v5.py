"""Package the uploaded HUD v5 build with compact walls and heads."""

from hashlib import sha256
from io import BytesIO
from pathlib import Path
import json
import re
import subprocess
import sys
import tempfile
from zipfile import ZipFile, ZIP_DEFLATED

import nbtlib
from nbtlib import Byte, Int

TOOLS = Path(__file__).resolve().parent
PACKS = ("BR_BP", "BR_RP", "Bedrock_Reimagined_RP")
VERSION = (1, 1, 13)
VISUALS_VERSION = (1, 0, 416)
PACK_ROLES = dict(zip(PACKS, ("Behavior", "Resources", "Optional Visuals")))
HEAD_WALL = "5fs_br:head_wall"
FACE = "minecraft:block_face"
ROTATION = "minecraft:sixteen_way_rotation"
WALL_STATES = ("wall:slim", "wall:slim_bit")
REGISTER = 'registerCustomComponent("5fs_br:mob_head", {})'
HEAD_COMPONENT = """registerCustomComponent("5fs_br:mob_head", {
    beforeOnPlayerPlace(event) {
      const face = String(event.face).toLowerCase();
      const rotations = { north: 0, west: 4, south: 8, east: 12 };
      if (face === "up") return;
      if (rotations[face] === undefined) {
        event.cancel = true;
        return;
      }
      event.permutationToPlace = event.permutationToPlace
        .withState("5fs_br:head_wall", true)
        .withState("minecraft:sixteen_way_rotation", rotations[face]);
    }
  })"""


def patch_script(behavior):
    path = behavior / "scripts/imports.js"
    source = path.read_text()
    source, changes = re.subn(
        r'^    let l = t\.permutation\.getState\("wall:connect_north"\)[^\n]*\n'
        r'^    [^\n]+withState\("wall:slim"[^\n]+\n',
        "",
        source,
        flags=re.M,
    )
    assert changes == 1 and "wall:slim" not in source
    assert source.count(REGISTER) == 1
    path.write_text(source.replace(REGISTER, HEAD_COMPONENT))


def remap_templates(behavior, definitions):
    walls = set(definitions["wallIds"])
    heads = set(definitions["headIds"])
    faces = definitions["faces"]
    changed = 0
    for path in (behavior / "structures").rglob("*.mcstructure"):
        data = path.read_bytes()
        if not any(name.encode() in data for name in walls | heads):
            continue
        structure = nbtlib.File.parse(BytesIO(data), byteorder="little")
        touched = False
        for palette in structure["structure"]["palette"].values():
            for block in palette["block_palette"]:
                name = str(block["name"])
                states = block["states"]
                if name in walls:
                    for state in WALL_STATES:
                        if state in states:
                            del states[state]
                            touched = True
                if name in heads:
                    face = str(states.pop(FACE, "up"))
                    mounted = face in faces
                    states[HEAD_WALL] = Byte(mounted)
                    if mounted:
                        states[ROTATION] = Int(faces[face])
                    else:
                        states.setdefault(ROTATION, Int(0))
                    touched = True
        if touched:
            structure.save(path, gzipped=False, byteorder="little")
            changed += 1
    return changed


def repair_molang(root):
    """Scope the null fallback to the owning entity and supply player render inputs."""
    owner_fallback = re.compile(
        r"(c\.owning_entity\s*->\s*)(v\.(?:actions_and_stuff|attack_time)\s*\?\?\s*0(?:\.0)?)"
    )
    actor_property = re.compile(r"(?:q|query)\.property\('5fs_br:[^']+'\)")
    expressions = 0
    player_definitions = 0
    for pack in PACKS[1:]:
        for path in (root / pack).rglob("*.json"):
            original = path.read_text(encoding="utf-8")
            text, count = owner_fallback.subn(r"(\1(\2))", original)
            expressions += count
            if path.parent.name == "entity" and path.name in (
                "player.json",
                "player.entity.json",
            ):
                text = actor_property.sub(
                    lambda match: f"(q.is_in_ui ? 0 : {match[0]})", text
                )
                player = json.loads(text)
                scripts = player["minecraft:client_entity"]["description"]["scripts"]
                # BR has disabled maps. Vanilla still reads these render inputs.
                for name in ("offhand_map_or_photo", "two_handed_map"):
                    scripts.setdefault("initialize", []).append(f"v.{name} = 0;")
                text = json.dumps(player, indent=2) + "\n"
                player_definitions += 1
            if text != original:
                path.write_text(text)
    assert expressions and player_definitions == 5
    print(
        f"Repaired {expressions} Molang owner expressions and {player_definitions} player definitions."
    )


def font_compatible_text(data, accessory_tooltips=False):
    """Use separators covered by BR's bitmap font without altering alphabets or icons."""
    lines = data.splitlines(keepends=True)
    if accessory_tooltips:
        lines = [
            line.replace(" • ".encode(), b", ")
            if re.match(rb"(?:tile|item)\.5fs_br:\w+_accessory_bag\.tooltip=", line)
            else line
            for line in lines
        ]
    return (
        b"".join(lines)
        .replace("•".encode(), b"-")
        .replace("—".encode(), b"-")
        .replace(rb"\u2022", b"-")
        .replace(rb"\u2014", b"-")
    )


def normalize_font_text(root):
    entries = [(root / "BR_BP/scripts/imports.js", False)]
    entries += [(entry, True) for entry in (root / "BR_RP/texts").glob("*.lang")]
    for path, accessory_tooltips in entries:
        before = path.read_bytes()
        after = font_compatible_text(before, accessory_tooltips)
        if before != after:
            path.write_bytes(after)


def optional_visuals_font():
    """Use the bitmap font shipped with the original Optional Visuals pack."""
    source = TOOLS.parent / "Bedrock_Reimagined_v1.1.mcaddon"
    with ZipFile(source) as addon:
        with ZipFile(BytesIO(addon.read(PACKS[-1] + ".mcpack"))) as visuals:
            return visuals.read("font/default8.png")


def version_manifest(path):
    pack = path.parent.name
    version_parts = VISUALS_VERSION if pack == PACKS[-1] else VERSION
    manifest = json.loads(path.read_text(encoding="utf-8-sig"))
    format_version = manifest["format_version"]
    version = (
        list(version_parts)
        if format_version == 2
        else ".".join(map(str, version_parts))
    )
    manifest["header"]["version"] = version
    release = ".".join(map(str, VERSION))
    manifest["header"]["name"] = f"Averoth BR {release} | HUD v5 ({PACK_ROLES[pack]})"
    for dependency in manifest.get("dependencies", []):
        if "uuid" in dependency:
            dependency["version"] = version
    path.write_text(json.dumps(manifest, indent=2) + "\n")


def main(source, output):
    with tempfile.TemporaryDirectory() as directory, ZipFile(source) as addon:
        root = Path(directory)
        for pack in PACKS:
            with ZipFile(BytesIO(addon.read(pack + ".mcpack"))) as original:
                assert original.testzip() is None
                original.extractall(root / pack)
        subprocess.run(["node", TOOLS / "compact-blocks.cjs", root], check=True)
        behavior = root / "BR_BP"
        definitions = json.loads((root / "compacted.json").read_text())
        patch_script(behavior)
        changed = remap_templates(behavior, definitions)
        repair_molang(root)
        normalize_font_text(root)
        font = root / PACKS[-1] / "font/default8.png"
        font.parent.mkdir(exist_ok=True)
        font.write_bytes(optional_visuals_font())
        for pack in PACKS:
            version_manifest(root / pack / "manifest.json")
        staged = root / output.name
        with ZipFile(staged, "w") as result:
            for pack in PACKS:
                name = pack + ".mcpack"
                with ZipFile(BytesIO(addon.read(name))) as original, ZipFile(
                    root / name, "w", ZIP_DEFLATED
                ) as updated:
                    for file in original.infolist():
                        target = root / pack / file.filename
                        if file.is_dir():
                            updated.writestr(file, b"")
                        else:
                            updated.write(target, file.filename)
                result.write(root / name, name)
        with ZipFile(staged) as result:
            assert result.testzip() is None
            for name in result.namelist():
                with ZipFile(BytesIO(result.read(name))) as pack:
                    assert pack.testzip() is None
        output.write_bytes(staged.read_bytes())
        print(
            f"Rewrote {changed} structure templates and reduced permutations by 21,696."
        )


if __name__ == "__main__":
    source, output = map(Path, sys.argv[1:])
    if (
        sha256(source.read_bytes()).hexdigest()
        != "9b5932c9f228c9606470e598bca45e78db04f7f5c4895d005e996807b4645ba4"
    ):
        sys.exit("Expected the original uploaded HUD v5 archive.")
    main(source, output)
