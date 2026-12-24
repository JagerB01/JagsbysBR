// Equipment definitions and dedicated accessory UI.
module.exports = ({ files, parse, current, save, removed, ui }) => {
  const sets = require("./equipment.json"),
    parts = ["helmet", "chestplate", "leggings", "boots"];
  const retired = (id) =>
    /^5fs_br:(?:(?:obsidian|cobalt)_(?:helmet|chestplate|leggings|boots)(?:_cape_of_\w+)?|belt_of_(?:de)?spawning)$/.test(
      id,
    );
  for (const f of files("BR_BP/items")) {
    const obj = parse(f),
      item = obj["minecraft:item"],
      id = item.description.identifier;
    const [, set, piece] =
      /^5fs_br:(\w+?)_(helmet|chestplate|leggings|boots)(?:_cape_of_\w+)?$/.exec(
        id,
      ) ?? [];
    if (retired(id))
      item.description.menu_category = {
        ...item.description.menu_category,
        category: "none",
        is_hidden_in_commands: true,
      };
    else if (sets[set]) {
      const values = sets[set];
      item.components["5fs_br:armorDefense"] = {
        armor: values.armor[parts.indexOf(piece)],
        toughness: values.toughness,
      };
    } else continue;
    save(f, obj);
  }
  for (const part of parts)
    removed.add("BR_BP/recipes/items/gear/obsidian/obsidian_" + part + ".json");
  for (const f of files("BR_BP/loot_tables")) {
    if (
      removed.has(f) ||
      !/(obsidian|cobalt)_(helmet|chestplate|leggings|boots)/.test(
        require("fs").readFileSync(f, "utf8"),
      )
    )
      continue;
    // Keep unrelated probabilities intact, including weighted pool draws.
    const obj = JSON.parse(
      JSON.stringify(parse(f), (k, v) =>
        v && retired(v.name) ? { type: "empty", weight: v.weight ?? 1 } : v,
      ),
    );
    save(f, obj);
  }
  const catalog = files("BR_BP/item_catalog")[0],
    o = current(catalog);
  for (const cat of o["minecraft:crafting_items_catalog"].categories) {
    for (const group of cat.groups ?? [])
      if (group.items) group.items = group.items.filter((id) => !retired(id));
    if (cat.groups)
      cat.groups = cat.groups.filter((g) => !retired(g.group_identifier?.icon));
  }
  save(catalog, o);
  const trades = "BR_BP/trading/economy_trades/accessory_trader.json",
    trader = parse(trades);
  for (const tier of trader.tiers) {
    for (const group of tier.groups) {
      group.trades = group.trades.filter(
        (t) => !t.gives.some((i) => retired(i.item)),
      );
      if (group.num_to_select > group.trades.length)
        group.num_to_select = group.trades.length;
    }
    tier.groups = tier.groups.filter((g) => g.trades.length);
  }
  save(trades, trader);
  const names = ["ring_1", "gloves", "cape", "talisman", "charm", "ring_2"];
  for (const f of files("BR_RP/ui").filter((f) =>
    /accessory_screen_(common|uncommon|rare|epic|mythical|legendary)\.json$/.test(
      f,
    ),
  )) {
    const screen = parse(f);
    screen.accessories_top.controls = screen.accessories_top.controls.map(
      (control, i) => {
        const [key] = Object.keys(control),
          slot = control[key],
          name = names[i];
        slot.$cell_overlay_ref =
          "accessory_common.slot_" + name.replace(/_\d$/, "");
        return { [name + "@" + key.split("@")[1]]: slot };
      },
    );
    save(f, screen);
  }
  const common = parse(ui + "accessory_common.json");
  delete common["slot_belt@accessory_common.accessories_slots"];
  common["slot_cape@accessory_common.accessories_slots"] = {
    texture: "textures/items/armors/capes/cape_of_furnace",
  };
  // Empty-slot glyphs use the HUD's solid white texture as a tintable pixel.
  for (const [key, rects] of Object.entries({
    gloves: [
      [4, 6, 10, 6],
      [4, 3, 2, 4],
      [7, 1, 2, 6],
      [10, 2, 2, 5],
      [13, 4, 1, 4],
      [2, 7, 3, 3],
      [5, 12, 8, 3],
      [6, 12, 6, 1, 1],
      [6, 7, 6, 2, 1],
    ],
    charm: [
      [6, 1, 4, 1],
      [5, 2, 1, 3],
      [10, 2, 1, 3],
      [6, 5, 4, 1],
      [5, 6, 6, 2],
      [3, 8, 10, 3],
      [5, 11, 6, 2],
      [7, 13, 2, 2],
      [6, 8, 4, 3, 1],
      [7, 7, 2, 5, 1],
    ],
  })) {
    const slot = structuredClone(common.accessories_slots);
    slot.type = "panel";
    slot.controls = rects.map(([x, y, w, h, light], i) => ({
      ["pixel" + i]: {
        type: "image",
        texture: "textures/gui/hud/status_bar_health_full_white",
        uv: [5, 4],
        uv_size: [1, 1],
        anchor_from: "top_left",
        anchor_to: "top_left",
        offset: [x, y],
        size: [w, h],
        color: light ? [0.8, 0.8, 0.8] : [0.32, 0.32, 0.32],
      },
    }));
    common["slot_" + key] = slot;
  }
  save(ui + "accessory_common.json", common);
  for (const burst of [true, false]) {
    const name = burst ? "shard_burst" : "shard_mark";
    save("BR_RP/particles/" + name + ".particle.json", {
      format_version: "1.10.0",
      particle_effect: {
        description: {
          identifier: "5fs_br:" + name,
          basic_render_parameters: {
            material: "particles_alpha",
            texture: "textures/particles/crystalline_crystals",
          },
        },
        components: {
          "minecraft:emitter_rate_instant": { num_particles: burst ? 22 : 1 },
          "minecraft:emitter_lifetime_once": { active_time: 0.05 },
          "minecraft:emitter_shape_sphere": {
            radius: burst ? 0.12 : 0,
            direction: burst ? "outwards" : [0, 1, 0],
          },
          "minecraft:particle_lifetime_expression": {
            max_lifetime: burst ? 0.38 : 0.65,
          },
          "minecraft:particle_initial_speed": burst ? "math.random(3,8)" : 0.22,
          "minecraft:particle_motion_dynamic": {
            linear_acceleration: [0, burst ? -8 : 0, 0],
          },
          "minecraft:particle_appearance_tinting": {
            color: burst ? [1, 0.54, 0.96, 1] : [0.94, 0.48, 1, 1],
          },
          "minecraft:particle_appearance_billboard": {
            size: burst ? [0.13, 0.13] : [0.095, 0.095],
            facing_camera_mode: "lookat_xyz",
            uv: {
              texture_width: 15,
              texture_height: 10,
              uv: [
                "math.floor(v.particle_random_1*3)*5",
                "math.floor(v.particle_random_2*2)*5",
              ],
              uv_size: [5, 5],
            },
          },
        },
      },
    });
  }
};
