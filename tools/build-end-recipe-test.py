"""Small behavior pack that tries to replace Eternal End's Ametrine and Enderite armour recipes.

Eternal End's files are locked, so the recipe ids are a guess: the same as the item ids. Put this pack above
Eternal End. If the old recipes are gone the guess is right; if both show, the ids are different.
"""
import json, zipfile
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "tests/end-recipes/Eternal_End_Recipe_Test_0.0.1.mcpack"
END = "panascais_end:"
KEY = {"I": END + "ametrine_ingot", "C": END + "ametrine_crystal", "U": "mm:unobtanium_ingot",
       "H": "5fs_br:hardened_hide", "W": "jagsby_nether:weeping_soul"}
# ingots, Unobtanium, crystals, hide, Weeping Soul
SHAPES = {"helmet": (["CUC", "IWI"], (2, 1, 2, 0, 1)), "chestplate": (["CWC", "IHI", "UIU"], (3, 2, 2, 1, 1)),
          "leggings": (["UCU", "IWI", "I H"], (3, 2, 1, 1, 1)), "boots": (["CWU", "I H"], (1, 1, 1, 1, 1))}
files = {"manifest.json": {"format_version": 2, "header": {
    "name": "Eternal End Recipe Test 0.0.1", "description": "Test only. Place above Eternal End.",
    "uuid": "5e6c1c0e-7f0b-4b43-9a52-3d0c8b1f6a11", "version": [0, 0, 1], "min_engine_version": [1, 21, 110]},
    "modules": [{"type": "data", "uuid": "c1b7a7f4-26c8-4c6e-8a7e-90f3d2e45b22", "version": [0, 0, 1]}]}}
for piece, (pattern, amounts) in SHAPES.items():
    cells = "".join(pattern)
    assert tuple(cells.count(k) for k in "IUCHW") == amounts, piece
    used = {k: {"item": v} for k, v in KEY.items() if k in cells}
    files[f"recipes/ametrine_{piece}.json"] = {"format_version": "1.21.110", "minecraft:recipe_shaped": {
        "description": {"identifier": f"{END}ametrine_{piece}"}, "tags": ["crafting_table"], "pattern": pattern, "key": used,
        "unlock": [{"item": END + "ametrine_ingot"}], "result": {"item": f"{END}ametrine_{piece}", "count": 1}}}
    files[f"recipes/enderite_{piece}.json"] = {"format_version": "1.21.110", "minecraft:recipe_smithing_transform": {
        "description": {"identifier": f"{END}enderite_{piece}"}, "tags": ["smithing_table"],
        "template": END + "enderite_upgrade", "base": f"minecraft:netherite_{piece}", "addition": END + "enderite_ingot",
        "result": f"{END}enderite_{piece}"}}
with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as z:
    for name, data in files.items():
        z.writestr(name, json.dumps(data, indent=2))
print(len(files), "files")
