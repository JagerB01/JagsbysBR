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
VERSION = (1, 1, 14)
VISUALS_VERSION = (1, 0, 417)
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


OWNER_FALLBACK = re.compile(
    r"c\.owning_entity\s*->\s*v\.(actions_and_stuff|attack_time)\s*\?\?\s*0(?:\.0)?"
)
ACTOR_PROPERTY = re.compile(r"(?:q|query)\.property\(('5fs_br:[^']+')\)")


def safe_property(name, preview=False):
    missing = f"!q.has_property({name})"
    if preview:
        missing = f"q.is_in_ui || (v.is_paperdoll ?? 0) || !q.is_alive || {missing}"
    return f"(({missing}) ? 0 : q.property({name}))"


def repair_player(text, core):
    # Use one read per frame for cape visibility across all cape controllers.
    cape = "'5fs_br:bag_cape'"
    text = ACTOR_PROPERTY.sub(
        lambda match: (
            "v.br_bag_cape"
            if match[1] == cape
            else safe_property(match[1], preview=True)
        ),
        text,
    )
    player = json.loads(text)
    scripts = player["minecraft:client_entity"]["description"]["scripts"]
    initial = scripts.setdefault("initialize", [])
    # The vanilla renderer reads these even with map items disabled.
    initial.extend(
        f"v.{name} = 0;"
        for name in ("mainhand_map_or_photo", "offhand_map_or_photo", "two_handed_map")
    )
    if core and "v.br_bag_cape" in text:
        initial.append("v.br_bag_cape = 0;")
        scripts["pre_animation"].insert(
            0, f"v.br_bag_cape = {safe_property(cape, preview=True)};"
        )
    return json.dumps(player, indent=2) + "\n"


def weapon_expressions(text, actions_and_stuff):
    def replace(match):
        if match[1] == "actions_and_stuff":
            return "1.0" if actions_and_stuff else "0.0"
        # Bedrock accepts a direct query or variable on an arrow's right side.
        return (
            "(c.owning_entity -> q.is_alive ? (c.owning_entity -> v.attack_time) : 0.0)"
        )

    return OWNER_FALLBACK.sub(replace, text)


def repair_molang(root):
    expressions = 0
    player_definitions = 0
    horse_definitions = 0
    for pack in PACKS[1:]:
        resource = root / pack
        # Snapshot paths before creating compatibility overrides.
        for path in sorted(resource.rglob("*.json")):
            relative = path.relative_to(resource)
            original = path.read_text(encoding="utf-8")
            text = original
            matches = list(OWNER_FALLBACK.finditer(original))
            if matches:
                expressions += len(matches)
                in_as_subpack = "actions_and_stuff" in relative.parts
                text = weapon_expressions(text, in_as_subpack)
                if (
                    pack == "BR_RP"
                    and relative.parts[0] in ("animations", "attachables")
                    and any(match[1] == "actions_and_stuff" for match in matches)
                ):
                    override = resource / "subpacks/actions_and_stuff" / relative
                    if not override.exists():
                        override.parent.mkdir(parents=True, exist_ok=True)
                        override.write_text(weapon_expressions(original, True))
            if path.parent.name == "entity" and path.name in (
                "player.json",
                "player.entity.json",
            ):
                text = repair_player(text, core=pack == "BR_RP")
                player_definitions += 1
            if "entity" in relative.parts and path.name in (
                "horse_v4.entity.json",
                "zombie_horse.json",
                "zombie_horse.entity.json",
            ):
                text, changed = ACTOR_PROPERTY.subn(
                    lambda match: safe_property(match[1]), text
                )
                horse_definitions += bool(changed)
            if text != original:
                path.write_text(text)
    assert expressions and player_definitions == 5 and horse_definitions == 6
    print(
        f"Repaired {expressions} weapon expressions, {player_definitions} player definitions "
        f"and {horse_definitions} horse definitions."
    )


def font_compatible_text(data, accessory_tooltips=False):
    """Use separators covered by BR's bitmap font without altering alphabets or icons."""
    lines = data.splitlines(keepends=True)
    if accessory_tooltips:
        lines = [
            (
                line.replace(" • ".encode(), b", ")
                if re.match(rb"(?:tile|item)\.5fs_br:\w+_accessory_bag\.tooltip=", line)
                else line
            )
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
                    for target in sorted((root / pack).rglob("*")):
                        key = target.relative_to(root / pack).as_posix()
                        if target.is_file() and key not in original.NameToInfo:
                            updated.write(target, key)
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
