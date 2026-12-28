"""The tools that share BR's swings: vanilla ones, and Myths and Magic's that have no held model of their own.

Each gets an attachable that shows its normal item picture on the bones BR's own tools use, so BR's animations move it.
A copy of the setup of a BR tool of the same kind (steel) is used, minus the model.
"""
import json

FLAT, POSE = "br_flat_item", "br_flat_item_pose"
MATERIALS = {"wooden": "wood", "stone": "stone", "copper": "copper", "iron": "iron", "golden": "gold", "diamond": "diamond", "netherite": "netherite"}
KINDS = ("sword", "axe", "pickaxe", "shovel", "hoe")
# kind -> size of the picture and how far up the handle its middle sits
SIZE = {"sword": 1.7, "axe": 1.6, "pickaxe": 1.6, "shovel": 1.6, "hoe": 1.6}
TOOLS = [(f"minecraft:{name}_{kind}", kind, f"textures/items/{art}_{kind}") for name, art in MATERIALS.items() for kind in KINDS]
TOOLS += [(f"mm:azsilva_{kind}", kind, f"textures/items/tools/azsilva_{kind}") for kind in KINDS] + [("mm:fangangler", "sword", "textures/items/fangangler")]
SWITCH = "animation.5fs_br.picture_tool.switch"
FLAT_2D = "q.is_pack_setting_selected('5fs_br:item_models', 'flat_2d')"


def geometry(flat_bones):
    """The flat picture as BR has it, and the same picture standing along BR's tool bones (handle down, tip up)."""
    out = []
    for size in sorted(set(SIZE.values())):
        middle = round(-3 + 9.19 * size, 2)  # the handle's end sits at -3, where BR's tools have it
        out.append({"description": {"identifier": name(size), "texture_width": 16, "texture_height": 16, "visible_bounds_width": 4,
                                    "visible_bounds_height": 4, "visible_bounds_offset": [0, 1, 0]},
                    "bones": [*flat_bones,
                              {"name": "root", "pivot": [0, 6.5, 0], "binding": "q.item_slot_to_bone_name(c.item_slot)"},
                              {"name": "axe", "parent": "root", "pivot": [0, 6.5, 0]},
                              {"name": "shovel", "parent": "axe", "pivot": [0, 6.5, 0]},
                              {"name": "picture", "parent": "shovel", "pivot": [0, middle, 0], "texture_meshes": [
                                  {"texture": "flat_item", "position": [0, 0, 0], "rotation": [0, -45, -90], "local_pivot": [8 * size, 1, 8 * size], "scale": [size, 2, size]}]}]})
    return {"format_version": "1.16.0", "minecraft:geometry": out}


def name(size):
    return f"geometry.5fs_br.picture_tool_{str(size).replace('.', '_')}"


def switch():
    """First person uses BR's tool bones. Third person, and BR's 2D item setting, use the flat picture."""
    tool = f"(c.is_first_person && !{FLAT_2D})"
    return {"format_version": "1.10.0", "animations": {SWITCH: {"loop": True, "bones": {
        "root": {"scale": f"{tool} ? 1.0 : 0.0"}, FLAT: {"scale": f"{tool} ? 0.0 : 1.0"}}}}}


def attachable(item, kind, texture, steel):
    d = json.loads(json.dumps(steel["minecraft:attachable"]["description"]))
    first = next(k for k in d["animations"] if k.endswith("_first_person") and d["animations"][k].startswith("controller."))
    keep = {k: v for k, v in d["animations"].items() if k != "br_held_adjustment" and k != "hold_third_person" and not k.endswith("third_person") and not k.startswith("tpp_")}
    keep |= {"item_models": SWITCH, "flat_item_third_person": d["animations"]["flat_item_third_person"]}
    # The plain item name, like the game's own bow and trident. The "item" condition that worn armour uses to pick out players
    # (1.1.53 and 1.1.54 had it) did not reach first person. So mobs holding these tools use this too, in the flat third person pose.
    # Only first person needs the swing values, and mobs have no haste property to read.
    lines = [line.removeprefix("!v.actions_and_stuff ? { ").removesuffix(" };") for line in d["scripts"]["pre_animation"] if not line.startswith("v.actions_and_stuff")]
    swing = [f"c.is_first_person ? {{ {line} }};" for line in lines]
    out = {"identifier": item,
           "materials": {k: v for k, v in d["materials"].items() if k.startswith("flat_item")},
           "textures": {"flat_item": texture, "flat_item_glint": d["textures"]["flat_item_glint"]},
           "geometry": {"flat_item": name(SIZE[kind])}, "render_controllers": ["controller.render.5fs_br.flat_item"], "animations": keep,
           "scripts": {"initialize": d["scripts"]["initialize"], "pre_animation": swing, "animate": [
               "item_models", {"flat_item_first_person": "c.is_first_person"}, {"flat_item_third_person": "!c.is_first_person"},
               {"flat_item_first_person_attack": "c.is_first_person"}, {first: "c.is_first_person"}]}}
    return {"format_version": steel["format_version"], "minecraft:attachable": {"description": out}}


# Third person: the player's arm swings by the kind of tool in hand. In first person only tools with a setup above count,
# so a tool from a locked pack keeps the game's own first person swing instead of losing it.
def held(kind_tags, game_tags, kinds):
    names = ", ".join(f"'{i}'" for i, k, _ in TOOLS if k in kinds)
    slot = "'slot.weapon.mainhand'"
    ours = f"query.equipped_item_any_tag({slot}, {kind_tags})"
    other = "query.equipped_item_any_tag('slot.weapon.mainhand', '5fs_br:is_scythe', '5fs_br:hammer', '5fs_br:mace')"
    return f"({ours} || (query.equipped_item_any_tag({slot}, {game_tags}) && !{other} && (!variable.is_first_person || q.is_item_name_any({slot}, 0, {names}))));"


HELD = [
    ("variable.shovel_held = query.equipped_item_any_tag('slot.weapon.mainhand', '5fs_br:shovel');",
     "variable.shovel_held = " + held("'5fs_br:shovel'", "'minecraft:is_shovel'", ("shovel",))),
    ("variable.hoe_held = query.equipped_item_any_tag('slot.weapon.mainhand', '5fs_br:hoe');",
     "variable.hoe_held = " + held("'5fs_br:hoe'", "'minecraft:is_hoe'", ("hoe",))),
    ("variable.axe_held = query.equipped_item_any_tag('slot.weapon.mainhand', '5fs_br:axe', '5fs_br:pickaxe', '5fs_br:sword', '5fs_br:paxel');",
     "variable.axe_held = " + held("'5fs_br:axe', '5fs_br:pickaxe', '5fs_br:sword', '5fs_br:paxel'", "'minecraft:is_axe', 'minecraft:is_pickaxe', 'minecraft:is_sword'", ("axe", "pickaxe", "sword"))),
]
