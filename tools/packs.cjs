const fs = require("fs"),
  jc = require("jsonc-parser"),
  assert = require("assert"),
  path = require("path");
const read = (f) => fs.readFileSync(f, "utf8"),
  files = (d) =>
    fs
      .readdirSync(d, { recursive: true })
      .filter((f) => f.endsWith(".json"))
      .map((f) => d + "/" + f);
function save(f, o) {
  let dest = "changes/" + f;
  fs.mkdirSync(path.dirname(dest), { recursive: true });
  fs.writeFileSync(
    dest,
    typeof o === "string" ? o : JSON.stringify(o, null, 2) + "\n",
  );
}
function parse(f) {
  let errors = [],
    o = jc.parse(read(f).replace(/^\uFEFF/, ""), errors, {
      allowTrailingComma: true,
    });
  if (errors.length) throw Error(f + JSON.stringify(errors[0]));
  return o;
}
const ids = require("./capes.json"),
  stats = {};
for (let f of files("BR_BP/items")) {
  let o = parse(f),
    item = o["minecraft:item"],
    id = item.description.identifier,
    c = item.components,
    kind = id.split("_").pop();
  if (c["5fs_br:solstice_sweet"]) {
    delete c["5fs_br:solstice_sweet"];
    save(f, o);
    continue;
  }
  if (/^5fs_br:[a-z]+_(hammer|paxel)$/.test(id)) {
    for (let k of Object.keys(c))
      if (
        k === "minecraft:digger" ||
        (k.startsWith("5fs_br:") && k !== "5fs_br:tool_durability")
      )
        delete c[k];
    c["5fs_br:tool_durability"] = {};
    if (c["minecraft:enchantable"]) c["minecraft:enchantable"].slot = "sword";
    let tags = c["minecraft:tags"].tags;
    c["minecraft:tags"].tags = [
      ...tags.filter((x) => x.endsWith("_tier")),
      "minecraft:is_sword",
      "5fs_br:sword",
      "5fs_apt:compatibility.sword",
    ];
  } else if (c["5fs_br:scythe"]) delete c["5fs_br:scythe"].decapitator_chance;
  else if (ids.includes(id)) {
    kind = "cape";
    delete c["minecraft:wearable"];
    delete c["minecraft:enchantable"];
  } else if (c["5fs_br:thirst"]) {
    kind = "drink";
    c["5fs_br:beverage"] = {};
    delete c["5fs_br:thirst"];
  } else continue;
  stats[kind] = (stats[kind] || 0) + 1;
  save(f, o);
}
console.log(stats);
const player = "BR_BP/entities/player.json",
  bp = parse(player);
bp["minecraft:entity"].description.properties["5fs_br:bag_cape"] = {
  type: "int",
  range: [0, ids.length],
  default: 0,
  client_sync: true,
};
save(player, bp);
const attachments = {},
  controllers = {},
  textures = {},
  renders = {},
  staticTextures = [];
for (const f of files("BR_RP/attachables")) {
  if (!read(f).includes("5fs_br:cape_of_")) continue;
  let d = parse(f)["minecraft:attachable"].description;
  attachments[d.identifier] = d;
}
for (const f of files("BR_RP/render_controllers"))
  if (read(f).includes("controller.render.cape_of_"))
    Object.assign(controllers, parse(f).render_controllers);
const prop = "q.property('5fs_br:bag_cape')",
  visible = "!v.is_first_person && !q.is_invisible && ";
let staticIndices = [];
for (let [i, id] of ids.entries()) {
  const d = attachments[id],
    rc = d.render_controllers[0],
    key = "brbag" + (i + 1);
  if (rc === "controller.render.armor") {
    textures[key] = d.textures.default;
    assert(textures[key]);
    staticTextures.push("Texture." + key);
    staticIndices.push(i + 1);
  } else {
    let orig = controllers[rc],
      array = Object.values(orig.arrays.textures)[0];
    let frames = array.map((ref, j) => {
      let alias = ref.split(".")[1],
        name = key + "f" + j;
      textures[name] = d.textures[alias] || d.textures[alias.toLowerCase()];
      assert(textures[name], id + alias);
      return "Texture." + name;
    });
    renders["controller.render." + key] = {
      geometry: "Geometry.brbag",
      materials: [{ "*": "Material.brbag" }],
      arrays: { textures: { ["Array." + key]: frames } },
      textures: [orig.textures[0].replace(/array\.\w+/gi, "Array." + key)],
    };
  }
}
renders["controller.render.brbag"] = {
  geometry: "Geometry.brbag",
  materials: [{ "*": "Material.brbag" }],
  arrays: { textures: { "Array.brbag": staticTextures } },
  textures: ["Array.brbag[v.brbag_index]"],
};
save("BR_RP/render_controllers/bag_capes.json", {
  format_version: "1.20.0",
  render_controllers: renders,
});
for (let root of ["BR_RP", "Bedrock_Reimagined_RP"])
  for (let f of files(root + "/subpacks").filter((x) =>
    /\/entity\/player(\.entity)?\.json$/.test(x),
  )) {
    let o = parse(f),
      d = o["minecraft:client_entity"].description;
    Object.assign(d.textures, textures);
    d.geometry.brbag = "geometry.custom_cape";
    d.materials.brbag = "armor";
    d.animations.brbag = "animation.custom_cape";
    d.scripts.animate.push({ brbag: prop + " > 0" });
    d.scripts.pre_animation ??= [];
    assert(staticIndices.every((n, i) => n === i + 1));
    d.scripts.pre_animation.push("v.brbag_index = " + prop + " - 1;");
    for (const rc of Object.keys(renders))
      d.render_controllers.push({
        [rc]:
          visible +
          (rc.endsWith("brbag")
            ? "v.brbag_index >= 0 && v.brbag_index < " + staticIndices.length
            : prop + " == " + rc.split("brbag")[1]),
      });
    save(f, o);
  }
for (const t of Object.values(textures))
  if (
    !fs.existsSync("BR_RP/" + t + ".png") &&
    !fs.existsSync("BR_RP/" + t + ".tga")
  )
    throw Error("Missing cape texture " + t);
const ui = "BR_RP/ui/";
for (const f of files("BR_RP/ui").filter((x) =>
  x.includes("accessory_screen_"),
)) {
  let o = parse(f);
  save(
    f,
    JSON.parse(
      JSON.stringify(o)
        .replace(/"ring_2@[^"]+":\{[^{}]*\}/g, (x) =>
          x.replace("ring_2", "cape").replace("slot_ring", "slot_cape"),
        )
        .replace("ring_3@", "ring_2@"),
    ),
  );
}
let common = parse(ui + "accessory_common.json");
common["slot_cape@accessory_common.accessories_slots"] = {
  texture: "textures/items/armors/capes/cape_of_furnace",
};
save(ui + "accessory_common.json", common);
let defs = parse(ui + "_ui_defs.json");
defs.ui_defs = defs.ui_defs.filter((x) => !/minimap|waila/.test(x));
save(ui + "_ui_defs.json", defs);
let h = parse(ui + "hud_screen.json"),
  b = parse(ui + "bars_hud.json"),
  x = h.new_feedback_elements.controls,
  bottom = x[0].bottom.controls;
for (let k in h)
  if (/minimap|map_label|_columns|player_indicator/.test(k)) delete h[k];
for (let m of h.root_panel.modifications)
  if (Array.isArray(m.value))
    m.value = m.value.filter((z) => !Object.keys(z)[0].includes("minimap"));
let data = x[5].data_hmmm;
for (let k in data.property_bag)
  if (/^#(temp|thirst)/.test(k)) delete data.property_bag[k];
data.bindings = data.bindings.filter(
  (z) => !/^#(temp|thirst)/.test(z.target_property_name),
);
x.splice(6);
x.splice(3, 1);
bottom.splice(4, 1);
bottom.splice(2, 1);
for (let z of bottom[2].mana_only_wrap.bindings)
  if (z.source_control_name === "hud_mode_control") {
    z.source_control_name = "data_control";
    z.source_property_name = "(#text17)";
  }
delete h.hud_title_text.$update_string;
h.hud_title_text.visible = false;
for (let k of [
  "text_svdata_value",
  "text_panel_bar_value",
  "text_panel_bar_value_small",
  "text_panel_bar_value_large",
])
  delete h[k];
save(
  ui + "hud_screen.json",
  JSON.parse(
    JSON.stringify(h).replace(
      / and \(\(#text - '(?:hudmode|inspecting|minimap\w*):'\) = #text\)/g,
      "",
    ),
  ),
);
// Both sides use the original hunger panel's 208 x 64 coordinate system.
const left = b.hunger_and_drink_panel.controls;
const right = b.mana_and_life_panel.controls;
const contents = (entry) => Object.values(entry)[0];
const hudX = (px) => (100 * px) / 208 + "%";
const hudY = (px) => (100 * px) / 64 + "%";
const dimensions = ["25%", "30.76923076923077%x"];
for (const panel of [
  b.hunger_and_drink_panel,
  b.mana_and_life_panel,
  b.mana_only_panel,
])
  panel.size = dimensions;

delete b.bar_drink;
delete b.thirst_only_panel;
delete b["thirst_only_image@image_template"];

// Title field G is current mana as a percentage. The old animation rendered
// min(previous points, current percent) without rendering the remainder.
b.bar_mana = {
  type: "panel",
  anchor_from: "top_left",
  anchor_to: "top_left",
  layer: 20,
  controls: [
    {
      mana_fill: {
        type: "image",
        texture: "textures/gui/hud/status_mana_full",
        anchor_from: "left_middle",
        anchor_to: "left_middle",
        size: ["0%", "100%"],
        bindings: [
          {
            binding_type: "view",
            source_control_name: "data_control",
            source_property_name: "(#text7)",
            target_property_name: "#mana_percent",
          },
          {
            binding_type: "view",
            source_property_name: "((1 * (#mana_percent - ':')) * 0.01)",
            target_property_name: "#size_binding_x",
          },
        ],
      },
    },
  ],
};
function slice(texture, u, v, w, h, dx, dy, width = w, height = h, layer = 0) {
  return {
    type: "image",
    texture: "textures/gui/hud/" + texture,
    uv: [u, v],
    uv_size: [w, h],
    anchor_from: "top_left",
    anchor_to: "top_left",
    offset: [hudX(dx), hudY(dy)],
    size: [hudX(width), hudY(height)],
    layer,
  };
}
const frame = (controls) => ({
  frame: { type: "panel", size: ["100%", "100%"], controls },
});
const fill = (inset, top) => ({
  size: [hudX(139), hudY(8)],
  offset: [hudX(inset), hudY(top)],
  layer: 100,
});
// Use the original continuous left bevel. Only the star and empty mana
// pips come from the right-facing artwork, excluding its slanted end cap.
const manaRow = [
  { lower_frame: slice("bar_food_and_drink_empty", 34, 32, 174, 17, 34, 32) },
  { star: slice("mana_only", 159, 47, 17, 14, 42, 32, 17, 14, 1) },
  { mana_track: slice("mana_only", 13, 50, 141, 10, 64, 35, 141, 10, 1) },
  { "mana@bars_commons.bar_mana": fill(65, 36) },
];
left[0] = frame([
  { hunger_back: slice("bar_food_and_drink_empty", 0, 16, 208, 16, 0, 16) },
  ...manaRow,
  { "hunger_bar@bars_commons.bar_hunger": fill(51, 21) },
]);
contents(left[2]).$visible_binding_max = "#hunger_max";
left[3] = {
  "mana_text@hud.text_panel_bar_data": JSON.parse(
    JSON.stringify(contents(left[3])).replaceAll("thirst", "mana"),
  ),
};
Object.assign(b.mana_only_panel, {
  anchor_from: "bottom_left",
  anchor_to: "bottom_left",
  controls: [frame(manaRow), left[3]],
});

// Keep the two tracks at native width. Extend the icon end to match
// the opposite edge and finish the red border before the old third row.
const art = "bar_health_armor_mana_empty";
const effects = contents(right[0]).controls[3];
Object.assign(contents(effects), {
  size: [hudX(16), hudY(15)],
  offset: [hudX(-27), hudY(32)],
});
right[0] = frame([
  { tracks: slice(art, 24, 16, 148, 29, 0, 16) },
  { icons: slice(art, 172, 16, 34, 29, 148, 16, 38) },
  { red_edge: slice(art, 24, 45, 148, 1, 0, 45, 148, 4) },
  { heart_edge: slice(art, 172, 45, 34, 1, 148, 45, 38, 4) },
  { "bar_armor@bars_commons.bar_armor": fill(-51, 21) },
  { "bar_life@bars_commons.bar_life": fill(-65, 36) },
  effects,
]);
right.splice(2, 1);
for (const [entry, inset, top] of [
  [left[2], 53, 21],
  [left[3], 67, 36],
  [right[2], -53, 21],
  [right[1], -67, 36],
]) {
  Object.assign(contents(entry), {
    offset: [hudX(inset), hudY(top)],
    size: [hudX(50), hudY(8)],
  });
}
for (let k of [
  "hunger_and_drink_image@image_template",
  "mana_and_life_image@image_template",
  "mana_only_image@image_template",
])
  delete b[k];
save(ui + "bars_hud.json", b);
let fake = parse(ui + "bars_hud_fake.json");
fake.bar_mana = JSON.parse(
  JSON.stringify(fake.bar_mana).replaceAll("top_right", "top_left"),
);
delete fake.bar_drink;
fake.hunger_and_drink_panel = {
  ...b.hunger_and_drink_panel,
  controls: [left[0]],
};
fake.mana_and_life_panel = { ...b.mana_and_life_panel, controls: [right[0]] };
save(
  ui + "bars_hud_fake.json",
  JSON.stringify(fake, null, 2)
    .replaceAll("@bars_commons.bar_hunger", "@bars_commons_fake.bar_hunger")
    .replaceAll("@bars_commons.bar_mana", "@bars_commons_fake.bar_mana")
    .replaceAll("@bars_commons.bar_life", "@bars_commons_fake.bar_life"),
);
for (const name of ["BR_BP", "BR_RP", "Bedrock_Reimagined_RP"]) {
  let f = name + "/manifest.json",
    o = parse(f);
  o.header.version =
    name === "BR_BP" ? [1, 1, 3] : name === "BR_RP" ? "1.1.3" : "1.0.409";
  for (let dep of o.dependencies ?? [])
    if (dep.uuid) dep.version = o.header.version;
  save(f, o);
}

// Pass 2. Match identifiers because the original block and recipe filenames are numeric.
const removed = new Set();
const obsolete = (s) =>
  /quarr|chunk_?loader|item_node|itemGroup.name.nodes|pipe|steampunk_tower|snowy_?watch_?tower|armor_hud/i.test(
    s,
  ) &&
  !/cape_of_quarry|quarry_(flag|banner|bed)|(?:flag|banner|bed)_quarry/i.test(
    s,
  );
for (const d of ["blocks", "items", "entities", "recipes"]) {
  for (const f of files("BR_BP/" + d)) {
    const source = read(f);
    if (!/quarr|chunk_?loader|item_node|pipe/i.test(source)) continue;
    const id = Object.values(parse(f)).find((v) => v?.description)?.description
      .identifier;
    if (obsolete(id)) removed.add(f);
  }
}
for (const f of fs.readdirSync("BR_RP", { recursive: true })) {
  if (
    f.includes("capes/quarry/") ||
    !obsolete(f) ||
    !path.extname(f) ||
    f === "textures/particles/quarry_warning.png"
  )
    continue;
  removed.add("BR_RP/" + f);
}
for (const f of fs.readdirSync("BR_BP", { recursive: true }))
  if (/steampunk_tower|snowy_?watch_?tower/i.test(f) && path.extname(f))
    removed.add("BR_BP/" + f);
function current(f) {
  return fs.existsSync("changes/" + f) ? parse("changes/" + f) : parse(f);
}
function prune(v) {
  if (Array.isArray(v))
    return v
      .filter(
        (o) =>
          !obsolete(
            typeof o === "string"
              ? o
              : o?.group_identifier?.name ||
                  o?.requires ||
                  o?.name ||
                  o?.["#name"] ||
                  o?.target_property_name ||
                  "",
          ) &&
          o?.target_property_name !== "#text16" &&
          !o?.["hud_armor_custom@armor_hud_screen.element_data"],
      )
      .map(prune);
  if (!v || typeof v !== "object") return v;
  for (const k of Object.keys(v)) {
    if (
      obsolete(k) ||
      k === "#text16" ||
      k === "difficulty_indicator" ||
      k === "side_slot_1" ||
      k === "side_slot_2"
    )
      delete v[k];
    else v[k] = prune(v[k]);
  }
  return v;
}
for (const f of [
  ...files("BR_BP/item_catalog"),
  "BR_RP/blocks.json",
  "BR_RP/sounds.json",
  "BR_RP/local_lighting/local_lighting.json",
  ...["a", "b", "c", "actions_and_stuff"].map(
    (name) => `BR_RP/subpacks/${name}/local_lighting/local_lighting.json`,
  ),
  "BR_RP/textures/item_texture.json",
  "BR_RP/textures/terrain_texture.json",
  "BR_RP/ui/_ui_defs.json",
  "BR_RP/ui/hud_screen.json",
  "BR_RP/ui/chest_screen.json",
  "BR_RP/subpacks/c/ui/chest_screen.json",
]) {
  const obj = current(f);
  if (f.endsWith("hud_screen.json")) {
    const cleaned = JSON.stringify(obj).replace(
      " and ((#text - 'armor_hud') = #text)",
      "",
    );
    save(f, prune(JSON.parse(cleaned)));
  } else save(f, prune(obj));
}
// This shared slot is used by the grinder too.
for (const f of [
  "BR_RP/ui/dynamic_ui_common.json",
  "BR_RP/ui/ore_grinder_ui.json",
])
  save(f, read(f).replaceAll("quarry_drill", "grinder_progress"));
fs.writeFileSync("removed.json", JSON.stringify([...removed]));
