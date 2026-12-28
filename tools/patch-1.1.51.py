"""Build Averoth BR 1.1.51 from 1.1.50: the Atlas becomes the realm map.

- Terrain is drawn from biomes, four per chunk, saved about 20 times smaller than the old top block colours. Biomes never
  change, so placing and breaking blocks no longer queues map work. The old map data is deleted a little at a time.
- Site icons with a tooltip under the cursor. Frontier 0.0.174 keeps the list (tools/atlas/pins.js).
- BR's own structures carry a hidden marker that reports them to Frontier when a player first comes near
  (tools/atlas/site_markers.py, br_sites.py). Newly generated land only.
Without Frontier the map still works, with no icons.
"""
import importlib.util, io, json, re, sys, zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC, OUT = ROOT / "Averoth_BR_1.1.50.mcaddon", ROOT / "Averoth_BR_1.1.51.mcaddon"
ART = ROOT / "tools/atlas"
sys.path.insert(0, str(ART))
import site_markers  # noqa: E402
from br_sites import SITES  # noqa: E402
spec = importlib.util.spec_from_file_location("last", ROOT / "tools/patch-1.1.48.py")
last = importlib.util.module_from_spec(spec); spec.loader.exec_module(last)
last.OLD, last.NEW = "1.1.50", "1.1.51"
ICONS = (ART / "icons.txt").read_text().split()


def cut(js, start, end, new):
    assert js.count(start) == 1 and js.count(end) == 1, (start, end)
    a, b = js.index(start), js.index(end)
    assert a < b
    return js[:a] + new + js[b:]


def script(js, table):
    # The old recorder and its colour helpers. The two init stubs are still called from elsewhere in the bundle.
    x3 = re.search(r"function pa\(e12, t, a\) \{.*?\n\}\n", js, re.S).group(0) + re.search(r"function Ck\(e12\) \{.*?\n\}\n", js, re.S).group(0) + re.search(r"function X3\(e12\) \{.*?\n\}\n", js, re.S).group(0)
    js = cut(js, 'import { world as z3 } from "@minecraft/server";\n', 'import { world as Gs } from "@minecraft/server";\n', "var N_ = A(() => {\n});\n")
    js = cut(js, 'import { system as Sn, world as fa } from "@minecraft/server";\n', 'import { Player as bO } from "@minecraft/server";\n',
             'import { system as Sn, world as fa } from "@minecraft/server";\n' + x3 + (ART / "map.js").read_text() + "var Zk = A(() => {\n});\n")
    js = last.swap(js, [
        ('''      const dim = a.dimension, id2 = Yk(dim), settings = sr(), mode = xu(settings);
      const { sampleX, sampleZ } = Ch(a.location.x, a.location.z);
      const { chunkX, chunkZ } = qh(sampleX, sampleZ);
      for (let dx2 = -2; dx2 <= 2; dx2++) for (let dz = -2; dz <= 2; dz++)
        Lk(dim, id2, chunkX + dx2, chunkZ + dz, mode, settings);
''', "      amRecord(a);\n"),
        ("var jn = 4;\nvar Tke = jn * jn;\nvar Rke = \"br:basic_minimap_v3:\";\n", ""),
        ('''  switch (e12.id) {
    case "minecraft:nether":
      return "ne";
    case "minecraft:the_end":
      return "end";
    default:
      return "ow";
  }
}
function Zke(e12, t, a, i) {
  return Rke + e12 + ":" + t + ":" + a + ":" + i;
}
''', "  return amDim(e12);\n}\n"),
        ("function tU() {\n  return xu(sr());\n}", 'function tU() {\n  return "biome";\n}'),
        ("var bxe = 2048;\n", "var bxe = 256;\n"),
        ("    r[o] = Math.floor(l / jn), s[o] = (l % jn + jn) % jn;\n", "    let c = Math.floor(l / 2);\n    r[o] = Math.floor(c / AM_SIDE), s[o] = c - r[o] * AM_SIDE;\n"),
        ('''m = Math.floor(u / jn), _ = (u % jn + jn) % jn * jn, g = Uke, p, f = null;
    for (let b = 0; b < s; b++) n[b] !== p && (p = n[b], f = oxe(e12, p, m)), g += f?.[_ + r[b]] ?? Gke;''',
         '''c = Math.floor(u / 2), m = Math.floor(c / AM_SIDE), _ = (c - m * AM_SIDE) * AM_SIDE, g = Uke, p, f;
    for (let b = 0; b < s; b++) n[b] !== p && (p = n[b], f = oxe(e12, p, m)), g += amGlyphs[f ? f[_ + r[b]] : 0];'''),
        ("var Gke = \"\\uF21F\";\n", ""),
        ("  let s = mxe(t, a, i), o = vxe(r, wxe(s))", "  let s = mxe(t, a, i);\n  apOpen(e12, s, t.location, n, r);\n  let o = vxe(r, wxe(s))"),
        ("?? { lores: [] }, l = pxe(a), d = V2(i?.renderSpeed), u = fxe * d", "?? { lores: [] }, l = pxe(a), d = V2(i?.renderSpeed), u = fxe * d"),
        ('Me("atlas:portableTick", zxe, 1);\n', (ART / "pins.js").read_text().replace("__ICONS__", json.dumps(ICONS)) + 'Me("atlas:portableTick", zxe, 1);\n'),
        ('var sxe = 4194304;\n', ""),
        ('"Hold the Atlas in your main hand to open a map of the terrain you have explored", ', '"Hold the Atlas in your main hand to open a map of the terrain you have explored", "Point at an icon to see what is there. Sites appear once someone has been near them", '),
    ])
    js, n = re.subn(r"function oxe\(e12, t, a\) \{\n.*?\n\}\n", '''function oxe(e12, t, a) {
  let { chunkCache: i } = e12, n = t + ":" + a;
  if (i.has(n)) return i.get(n);
  let r = amRegion(e12.dimId + ":" + n, false)?.cells;
  return r && e12.reads++, i.set(n, r), r;
}
''', js, flags=re.S)
    assert n == 1
    marker = site_markers.script("5fs_br", table, ("smSystem", "smTypes"))
    return js.rstrip("\n") + '\nimport { system as smSystem, BlockTypes as smTypes } from "@minecraft/server";\n' + marker


def guide(text):
    old = "guide.item.atlas.abilities=Hold the Atlas in your main hand to open a map of the terrain you have explored\\n"
    assert text.count(old) == 1
    return text.replace(old, old + "Point at an icon to see what is there. Sites appear once someone has been near them\\n")


def bound(view, target, **extra):
    """A property read from the slot's text."""
    return [{"binding_type": "collection_details", "binding_collection_name": "container_items"},
            {"binding_name": "#hover_text", "binding_type": "collection", "binding_collection_name": "container_items"},
            {"binding_type": "view", "source_property_name": view, "target_property_name": target}]


FLAG = [f"\u00a7{i % 10}\u00a7{'ab'[i // 10]}" for i in range(19)]
def has(i): return f"(not ((#hover_text - '{FLAG[i]}') = #hover_text))"


def pin():
    def spaces(first, count, wide):
        return [{f"space_{i}": {"type": "panel", "size": [2 ** i, 1] if wide else [1, 2 ** i], "bindings": bound(has(first + i), "#visible")}} for i in range(count)]

    def art(size, layer):
        return {"type": "custom", "renderer": "inventory_item_renderer", "size": [size, size], "anchor_from": "center", "anchor_to": "center", "layer": layer,
                "property_bag": {"#item_id_aux": 0},
                "bindings": [{"binding_type": "collection_details", "binding_collection_name": "container_items"},
                             {"binding_name": "#item_id_aux", "binding_type": "collection", "binding_collection_name": "container_items"}]}

    def tip(left):
        return {"type": "image", "texture": "textures/ui/atlas/tooltip", "size": [112, "100%cm + 10px"], "offset": [-5, 0] if left else [5, 0],
                "anchor_from": "left_middle" if left else "right_middle", "anchor_to": "right_middle" if left else "left_middle",
                "layer": 60, "keep_ratio": False, "bilinear": False, "allow_clipping": False, "nineslice_size": 7,
                "bindings": bound(has(17) if left else has(17)[5:-1], "#visible"),
                "controls": [{"text": {"type": "label", "text": "#hover_text", "size": [100, "default"], "offset": [6, 5], "anchor_from": "top_left", "anchor_to": "top_left",
                                       "layer": 8, "color": [0.88, 0.91, 0.86], "font_scale_factor": 0.65, "localize": False, "bindings": bound("", "")[:2]}}]}

    def state(controls): return {"type": "panel", "size": [11, 11], "allow_clipping": False, "controls": controls}

    button = {"type": "button", "size": [11, 11], "allow_clipping": False, "anchor_from": "center", "anchor_to": "center", "focus_enabled": True, "hover_enabled": True,
              "button_mappings": [], "default_control": "idle", "hover_control": "info", "pressed_control": "info",
              "bindings": [{"binding_type": "collection_details", "binding_collection_name": "container_items"}],
              "controls": [{"idle": state([{"art": art(13, 1)}])}, {"info": state([{"art": art(18, 20)}, {"tip_right": tip(False)}, {"tip_left": tip(True)}])}]}
    stack = {"type": "stack_panel", "anchor_from": "top_left", "anchor_to": "top_left", "allow_clipping": False, "size": [300, 216]}
    across = {**stack, "orientation": "horizontal", "controls": spaces(0, 9, True) + [{"spot": {"type": "panel", "size": [1, 1], "allow_clipping": False, "controls": [{"button": button}]}}]}
    return {"type": "panel", "size": [0, 0], "anchor_from": "top_left", "anchor_to": "top_left", "allow_clipping": False, "layer": 26, "bindings": bound(has(18), "#visible"),
            "controls": [{"down": {**stack, "orientation": "vertical", "controls": spaces(9, 8, False) + [{"across": across}]}}]}


def common(text):
    doc = site_markers.loads(text); assert "atlas_pin" not in doc
    doc["atlas_pin"] = pin()
    return (json.dumps(doc, indent=2, ensure_ascii=False) + "\n").encode()


def screen(text):
    doc = site_markers.loads(text)
    doc["atlas_top"]["controls"] += [{f"pin_{i}@brCommon.atlas_pin": {"collection_index": i}} for i in range(100, 200)]
    return (json.dumps(doc, indent=2, ensure_ascii=False) + "\n").encode()


def item(icon):
    return json.dumps({"format_version": "1.20.80", "minecraft:item": {
        "description": {"identifier": f"5fs_br:poi_{icon}", "menu_category": {"category": "none", "is_hidden_in_commands": True}},
        "components": {"minecraft:icon": f"5fs_br:poi_{icon}", "minecraft:tags": {"tags": ["5fs_br:ui_element"]}}}}, indent=2).encode()


def behaviour(files):
    table = site_markers.mark(files, "", "5fs_br", SITES)
    files["blocks/site_marker.json"] = json.dumps(site_markers.block_json("5fs_br", "geometry.empty", "empty_texture"), indent=2).encode()
    files["scripts/imports.js"] = script(files["scripts/imports.js"].decode(), table).encode()
    for icon in ICONS: files[f"items/atlas/poi_{icon}.json"] = item(icon)


def resource(files):
    files["ui/dynamic_ui_common.json"] = common(files["ui/dynamic_ui_common.json"])
    for name in ("atlas_ui", "atlas_small_ui", "atlas_big_ui"): files[f"ui/{name}.json"] = screen(files[f"ui/{name}.json"])
    files["textures/ui/atlas/tooltip.png"] = (ART / "tooltip.png").read_bytes()
    names = site_markers.loads(files["textures/item_texture.json"])
    for icon in ICONS:
        files[f"textures/items/atlas/{icon}.png"] = (ART / "icons" / f"{icon}.png").read_bytes()
        names["texture_data"][f"5fs_br:poi_{icon}"] = {"textures": f"textures/items/atlas/{icon}"}
    files["textures/item_texture.json"] = json.dumps(names, indent=2, ensure_ascii=False).encode()
    for lang in ("en_US", "en_GB"):
        files[f"texts/{lang}.lang"] = guide(files[f"texts/{lang}.lang"].decode("utf-8-sig")).encode()
    for index in ("textures/textures_list.json",):
        if index in files:
            files[index] = json.dumps(site_markers.loads(files[index]) + [f"textures/items/atlas/{i}" for i in ICONS] + ["textures/ui/atlas/tooltip"], indent=2).encode()


def main():
    source = zipfile.ZipFile(SRC)
    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_STORED) as out:
        for pack in source.namelist():
            inner, buf = zipfile.ZipFile(io.BytesIO(source.read(pack))), io.BytesIO()
            files = {n: inner.read(n) for n in inner.namelist() if not n.endswith("/")}
            files["manifest.json"] = last.manifest(files["manifest.json"])
            if pack == "BR_BP.mcpack": behaviour(files)
            if pack == "BR_RP.mcpack": resource(files)
            with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
                for name, data in files.items(): z.writestr(name, data)
            out.writestr(pack, buf.getvalue())
    print(OUT.name, OUT.stat().st_size)


if __name__ == "__main__":
    main()
