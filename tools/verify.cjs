// Exercise selected functions from the actual generated bundle with simulated Bedrock objects.
const fs = require("fs"),
  assert = require("node:assert/strict"),
  vm = require("vm");
const read = (f) => fs.readFileSync(f, "utf8"),
  code = read("clean.js"),
  parse = (f) => JSON.parse(read("changes/" + f));
const ast = require("acorn").parse(code, {
  ecmaVersion: "latest",
  sourceType: "module",
});
function load(names, ctx) {
  let nodes = names
    .split(" ")
    .map((name) =>
      ast.body.find(
        (n) =>
          (n.type === "FunctionDeclaration" && n.id.name === name) ||
          (n.type === "VariableDeclaration" &&
            n.declarations[0].id.name === name),
      ),
    );
  vm.runInNewContext(
    nodes.map((n) => code.slice(n.start, n.end)).join("\n"),
    ctx,
    { timeout: 2000 },
  );
}
assert.doesNotMatch(
  code,
  /hudmode:|minimap_cursor:|wailaTicks|itemTag:|decapitator|scytheDeath|5fs:thirst|5fs:temperature|5fs_br:hammers|temperatureSystem|playerHudTempPoll/,
);
const crops = {};
load("L7e ere", crops);
for (let id of [
  "wheat",
  "beetroots",
  "beetroot",
  "carrots",
  "potatoes",
  "nether_wart",
]) {
  let wart = id === "nether_wart",
    max = wart ? 3 : 7;
  for (let i = 0; i <= max + 1; i++)
    assert.equal(
      crops.ere({
        type: { id: "minecraft:" + id },
        getState: (key) => (key === (wart ? "age" : "growth") ? i : undefined),
      }),
      i === max,
    );
}
let disk = new Map(),
  atlas = {
    fa: {
      getDynamicProperty: (k) => disk.get(k),
      setDynamicProperty: (k, v) => disk.set(k, v),
      getDynamicPropertyTotalByteCount: () => 0,
    },
    ga: 4,
    Lt: 4,
    Ek: 2,
    aO: 16,
    Tke: 16,
    Vce: 2048,
    Jce: 8192,
    Hce: 8,
    Cl: 4,
    sxe: 4194304,
    jce: { y: -1 },
    x3: [],
    oh: new Map(),
    kl: new Map(),
    Au: new Set(),
    or: new Map(),
    Tu: new Map(),
    yh: new Set(),
    hh: [],
    iO: "br:basic_minimap_v3:",
  };
load(
  "Rke Yk Xk Ch qh pa Ck X3 lh Tk dO nme Lk ome sme rme dme cme Zke oxe",
  atlas,
);
let block = {
  typeId: "minecraft:stone",
  isValid: true,
  getComponent: () => ({ tintedColor: { red: 1, green: 0, blue: 0 } }),
};
let dim = {
  id: "minecraft:overworld",
  isChunkLoaded: () => true,
  getBlockFromRay: () => ({ block }),
};
for (let i = 0; i < 2; i++) atlas.Lk(dim, atlas.Yk(dim), -1, 3, "basic", {});
assert.equal(atlas.hh.length, 1);
Array.from(atlas.dme(atlas.hh.shift()));
let render = () =>
  atlas.oxe(
    { chunkCache: new Map(), reads: 0, modeKey: "basic", dimId: "ow" },
    -1,
    3,
  );
let pixels = render();
assert.equal(pixels.length, 16);
atlas.cme();
atlas.or.clear();
atlas.Au.clear();
assert.equal(atlas.kl.size, 0);
assert.equal(render(), pixels);
assert.equal(disk.get("br:basic_minimap_v3:basic:ow:-1:3"), pixels);
let props = new Map(),
  chest = "minecraft:iron_chestplate",
  bag = true,
  actor = {
    id: "player",
    getDynamicProperty: (k) => props.get(k),
    setDynamicProperty: (k, v) => props.set(k, v),
    getProperty: (k) => props.get(k),
    setProperty: (k, v) => props.set(k, v),
    getComponent: () => ({ getEquipment: () => ({ typeId: chest }) }),
  };
const acc = {
  Rg: new Map(),
  Vy: new Map(),
  y8: "5fs_br:logical_slots",
  uc: {},
  ufe() {},
  Jpe() {},
  lfe() {},
  Dn: [0, 1, 2, 3, 4, 5],
  De: class {
    hasItems(ids) {
      return bag && ids.includes(3) ? [3] : [];
    }
  },
  Mi: "5fs_br:",
  ife: [],
  nfe: { old_ring_test: { mana_points: 1 } },
};
load("capeIds eligibleBags rfe p8 iC sfe wy syncCape capeArmor", acc);
props.set(
  acc.y8,
  JSON.stringify({ ring_0: "keep", ring_1: "old_ring_test", ring_2: "keep2" }),
);
props.set("5fs_br:mana_points", 2);
for (let i = 0; i < 2; i++) acc.wy(actor, "ring_1", null, null);
assert.equal(props.get("5fs_br:mana_points"), 1);
for (let typeId of require("./capes.json")) {
  acc.wy(actor, "cape", { typeId });
  acc.Vy.clear();
  acc.syncCape(actor);
  assert.equal(acc.capeArmor(actor), 1);
  assert.equal(acc.iC(actor).cape, typeId);
}
bag = false;
acc.syncCape(actor);
assert.equal(acc.capeArmor(actor), 0);
bag = true;
acc.syncCape(actor);
assert.equal(acc.capeArmor(actor), 1);
chest = "5fs_br:iron_chestplate_cape_of_furnace";
acc.syncCape(actor);
assert.equal(acc.capeArmor(actor), 0);
acc.wy(actor, "cape", null);
assert.deepEqual(JSON.parse(props.get(acc.y8)), {
  ring_0: "keep",
  ring_2: "keep2",
});
for (const [i, tier] of [
  "common",
  "uncommon",
  "rare",
  "epic",
  "mythical",
  "legendary",
].entries()) {
  let o = parse("BR_RP/ui/accessory_screen_" + tier + ".json"),
    slots = o.accessories_top.controls.filter((x) =>
      Object.keys(x)[0].endsWith("@common.container_item"),
    );
  assert.deepEqual(
    slots.map((x) => Object.values(x)[0].collection_index),
    Array.from({ length: i + 1 }, (_, j) => j),
  );
  assert.deepEqual(
    slots.map((x) => Object.keys(x)[0].split("@")[0]),
    ["ring_1", "belt", "ring_2", "cape", "talisman_1", "talisman_2"].slice(
      0,
      i + 1,
    ),
  );
}
for (let f of fs.readdirSync("changes/BR_BP/items")) {
  let path = "BR_BP/items/" + f,
    o = parse(path)["minecraft:item"],
    c = o.components,
    id = o.description.identifier,
    old = require("jsonc-parser").parse(read(path))["minecraft:item"]
      .components;
  for (let k of ["minecraft:damage", "minecraft:durability", "minecraft:icon"])
    assert.deepEqual(c[k], old[k]);
  if (id.startsWith("5fs_br:cape_of_")) assert.ok(!c["minecraft:wearable"]);
  else if (/_(hammer|paxel)$/.test(id)) {
    assert.doesNotMatch(
      JSON.stringify(c),
      /treeCapitator|is_pickaxe|is_axe|is_shovel|minecraft:digger|5fs_br:hammers/,
    );
    assert.ok(
      !c["minecraft:enchantable"] ||
        c["minecraft:enchantable"].slot === "sword",
    );
  }
  if (c["5fs_br:scythe"]) {
    delete old["5fs_br:scythe"].decapitator_chance;
    assert.deepEqual(c, old);
  }
}
console.log(
  "Crop maturity, simulated Atlas, cape and ring state, six bag layouts and equipment checks passed",
);
// Check migration without copying metadata or losing an item to a full inventory.
const slotCode = code.slice(
  code.indexOf("ic = class extends Xt"),
  code.indexOf("\n  };", code.indexOf("ic = class extends Xt")) + 5,
);
const slotContext = { capeIds: require("./capes.json"), Xt: class {}, wy() {} };
vm.runInNewContext(slotCode, slotContext, { timeout: 1000 });
const capeSlot = new slotContext.ic("cape");
const ring = { typeId: "5fs_br:rusted_ring_of_mana", customName: "preserve" };
let inventory = [{}],
  stored = ring;
const event = {
  slotIndex: 3,
  item: ring,
  player: {
    getComponent: () => ({
      container: { size: 1, getItem: (i) => inventory[i] },
    }),
  },
  inGameEntity: {
    getComponent: () => ({
      container: {
        moveItem(from, to) {
          assert.equal(from, 3);
          assert.equal(inventory[to], undefined);
          inventory[to] = stored;
          stored = undefined;
        },
      },
    }),
  },
};
capeSlot.onItemChange({}, event);
assert.equal(stored, ring);
inventory[0] = undefined;
capeSlot.onItemChange({}, event);
assert.equal(inventory[0], ring);
assert.equal(stored, undefined);
console.log("Full inventory and available slot migration passed");

// Run the real HUD encoder through depletion, regen and a max mana change.
const hudContext = {
  Na: class {
    props = new Map([["5fs:prev_mana", 15]]);
    getComponent() {}
    getEffect() {}
    getDynamicProperty(k) {
      return this.props.get(k);
    }
    setDynamicProperty(k, v) {
      this.props.set(k, v);
    }
  },
  nm: {},
  sP: class {},
  rP: class {},
  Li: 15,
  cP: () => 0,
  tt: () => "medium",
  FC: () => false,
};
load("nW Ie JU dCe uCe", hudContext);
const hudPlayer = new hudContext.Na();
for (const [mana, max, percent] of [
  [0, 15, 0],
  [1, 15, 7],
  [3, 15, 20],
  [7, 15, 47],
  [15, 15, 100],
  [15, 30, 50],
  [30, 30, 100],
  [0, 30, 0],
]) {
  hudPlayer.setDynamicProperty("5fs:mana", mana);
  hudPlayer.setDynamicProperty("5fs:maxMana", max);
  const payload = hudContext.nW(hudPlayer);
  assert.equal(payload.length, 164);
  assert.equal(payload.slice(52, 60).trim(), "G" + percent);
}
const bars = parse("BR_RP/ui/bars_hud.json");
const lhs = bars.hunger_and_drink_panel,
  rhs = bars.mana_and_life_panel;
assert.deepEqual(lhs.size, rhs.size);
const frames = (panel) =>
  Object.assign({}, ...panel.controls[0].frame.controls);
const lFrame = frames(lhs),
  rFrame = frames(rhs);
for (const [l, r] of [
  ["hunger_bar", "bar_armor"],
  ["mana", "bar_life"],
]) {
  const a =
    lFrame[l + "@bars_commons.bar_" + (l === "mana" ? "mana" : "hunger")];
  const b = rFrame[r + "@bars_commons." + r];
  assert.deepEqual(a.size, b.size);
  assert.equal(a.offset[1], b.offset[1]);
  assert.equal(parseFloat(a.offset[0]), -parseFloat(b.offset[0]));
}
assert.equal(
  parseFloat(lFrame.hunger_back.offset[1]) +
    parseFloat(lFrame.hunger_back.size[1]),
  parseFloat(lFrame.lower_frame.offset[1]),
);
const manaBindings = bars.bar_mana.controls[0].mana_fill.bindings;
assert.equal(manaBindings[0].source_property_name, "(#text7)");
assert.equal(manaBindings.at(-1).target_property_name, "#size_binding_x");
console.log("Mirrored HUD, adjoining rows and mana percentage checks passed");

// The original HUD data protocol still includes a reserved P slot. Protection
// remains a separate value. Never read the icon settings or armor durability.
assert.doesNotMatch(
  code,
  /armor_hud|5fs:armor_(offset|size|opacity)|diff_icon|world:nodes:|quarry_(component|dummy|locations)|item_node|chunkLoader|chunk_loader|known_dimensions|5fs_br:pipe|steampunk_tower|snowy_watch_tower/i,
);
assert.match(code, /armor_v:/);
assert.match(code, /function tt\(/);
assert.match(code, /function cP\(/);
const uiJson = JSON.stringify(parse("BR_RP/ui/hud_screen.json"));
assert.doesNotMatch(uiJson, /difficulty_indicator|armor_hud|#text16/);
assert.match(uiJson, /armor_v:/);
const removed = new Set(JSON.parse(read("removed.json")));
assert(removed.has("BR_RP/ui/armor_hud.json"));
assert(removed.has("BR_RP/ui/quarry_ui.json"));
for (const f of removed) {
  assert(
    !/capes?\/|cape_of_|quarry_(banner|bed|flag)|charm_beacon|ore_grinder|particles\/quarry_warning.png|atlas_/i.test(
      f,
    ),
    f,
  );
}
const lang = read("changes/BR_RP/texts/en_US.lang");
assert.match(lang, /quest.s3.q3.name=Marking Territory/);
assert.match(lang, /item.5fs_br:cape_of_quarry=Cape of Quarry/);
assert.doesNotMatch(
  lang,
  /Quarry Fuel|Item Node|chunk_loader|diff_icon|armor_hud/,
);
for (const f of [
  "BR_RP/ui/_ui_defs.json",
  "BR_RP/ui/chest_screen.json",
  "BR_RP/subpacks/c/ui/chest_screen.json",
])
  assert.doesNotMatch(JSON.stringify(parse(f)), /armor_hud|quarry/);
console.log(
  "Retired HUD, machinery references, retained cosmetics and quest index checks passed",
);
