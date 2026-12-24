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
let left = b.hunger_and_drink_panel.controls,
  right = b.mana_and_life_panel.controls,
  lc = Object.values(left[0])[0],
  rc = Object.values(right[0])[0];
delete b.bar_drink;
delete b.thirst_only_panel;
delete b["thirst_only_image@image_template"];
let mana = b.bar_mana;
mana.anchor_from = mana.anchor_to = "top_left";
let inner = mana.controls[0].mana_bar;
inner.anchor_from = inner.anchor_to = "top_left";
inner.$direction = 0;
lc.controls[1] = {
  "mana@bars_commons.bar_mana": Object.values(lc.controls[1])[0],
};
right.splice(2, 1);
rc.controls.splice(2, 1);
function slice(texture, uv, uv_size, x, y, w, h) {
  return {
    type: "image",
    texture: "textures/gui/hud/" + texture,
    uv,
    uv_size,
    anchor_from: "top_left",
    anchor_to: "top_left",
    offset: [x + "%", y + "%"],
    size: [w + "%", h + "%"],
  };
}
function panel(c, parts) {
  let p = Object.values(c[0])[0];
  c[0] = {
    frame: { ...p, type: "panel", controls: [...parts, ...p.controls] },
  };
}
panel(left, [
  {
    hunger_back: slice(
      "bar_food_and_drink_empty",
      [0, 0],
      [208, 32],
      0,
      0,
      100,
      50,
    ),
  },
  {
    mana_back: slice(
      "mana_only",
      [10, 46],
      [147, 17],
      29,
      53.125,
      70.67,
      26.5625,
    ),
  },
  {
    star: slice(
      "mana_only",
      [157, 46],
      [24, 17],
      17.46,
      53.125,
      11.54,
      26.5625,
    ),
  },
]);
panel(right, [
  {
    health_back: slice(
      "bar_health_armor_mana_empty",
      [0, 0],
      [240, 46],
      0,
      0,
      100,
      57.5,
    ),
  },
]);
Object.values(left[2])[0].$visible_binding_max = "#hunger_max";
let text = Object.values(left[3])[0];
left[3] = {
  "mana_text@hud.text_panel_bar_data": JSON.parse(
    JSON.stringify(text).replaceAll("thirst", "mana"),
  ),
};
let solo = b.mana_only_panel;
Object.assign(solo, {
  anchor_from: "bottom_left",
  anchor_to: "bottom_left",
  size: b.hunger_and_drink_panel.size,
  controls: [
    {
      frame: {
        type: "panel",
        size: ["100%", "100%"],
        controls: left[0].frame.controls.filter((_, i) => i !== 0 && i !== 3),
      },
    },
    left[3],
  ],
});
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
    name === "BR_BP" ? [1, 1, 1] : name === "BR_RP" ? "1.1.1" : "1.0.407";
  for (let dep of o.dependencies ?? [])
    if (dep.uuid) dep.version = o.header.version;
  save(f, o);
}
