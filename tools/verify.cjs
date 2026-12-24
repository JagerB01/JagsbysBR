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
      return bag && ids.includes(2) ? [2] : [];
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
    ["ring_1", "gloves", "cape", "talisman", "charm", "ring_2"].slice(0, i + 1),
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
  else if (/^5fs_br:[a-z]+_(hammer|paxel)$/.test(id)) {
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
assert.match(lang, /quest.s2.q21.name=Talisman Time/);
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

const gearContext = {
  capeIds: require("./capes.json"),
  uc: {
    "5fs_br:talisman_of_healing": "heal",
    "5fs_br:talisman_of_location": "loc",
  },
  YC: "protection",
  XC: "pet",
  rhe: "unused",
  Ze: {
    component: "5fs_br:armorDefense",
    physical: ["projectile"],
    vanillaArmorStats: {},
    protection: ["projectile"],
    blastProtection: [],
    fireProtection: [],
    projectileProtection: [],
    featherFalling: [],
  },
  X7e: class {
    getEffect() {}
    hasTag() {
      return false;
    }
  },
  De: class {
    constructor(n) {
      this.n = n;
    }
    getEntireEquipment() {
      return new Map(this.n.gear.entries());
    }
  },
  ure: { Mainhand: "Mainhand", Offhand: "Offhand" },
  wM: { fall: "fall" },
  Y7e: { Enchantable: "minecraft:enchantable" },
  Ut: { clamp: (a, b, n) => Math.max(a, Math.min(b, n)) },
  capeArmor: (n) => n.cape ?? 0,
};
load(
  "bagKeys blockerId acceptsAccessory sortAccessories intrinsicGear brSlots intrinsicLevels intrinsicLore iV she secondaryDepth secondaryDamage createCombat shardBurst d_",
  gearContext,
);
const g = gearContext;
class Storage {
  constructor(items) {
    this.items = items;
    this.size = items.length;
  }
  getItem(i) {
    return this.items[i];
  }
  setItem(i, item) {
    this.items[i] = item;
  }
  moveItem(i, j, to) {
    assert.ok(this.items[i]);
    assert.equal(to.items[j], undefined);
    to.items[j] = this.items[i];
    this.items[i] = undefined;
  }
  swapItems(i, j, to) {
    [to.items[j], this.items[i]] = [this.items[i], to.items[j]];
  }
}
const objects = [
  "rusted_ring_of_mana",
  "belt_of_spawning",
  "worn_ring_of_mana",
  "cape_of_furnace",
  "talisman_of_healing",
  "talisman_of_location",
].map((id, i) => ({
  typeId: "5fs_br:" + id,
  uid: i,
  metadata: { nameTag: "custom" + i },
}));
for (let limit = 1; limit <= 6; limit++) {
  const storage = new Storage([
      ...objects.slice(0, limit),
      ...Array(6 - limit).fill(undefined),
    ]),
    inv = new Storage([{}]);
  g.sortAccessories(storage, inv, limit);
  assert.equal(storage.items.filter(Boolean).length, limit);
  const free = new Storage(new Array(6));
  for (let i = 0; i < 3; i++)
    assert.equal(g.sortAccessories(storage, free, limit), false);
  const all = [...storage.items, ...free.items].filter(Boolean);
  assert.equal(all.length, limit);
  for (const item of objects.slice(0, limit))
    assert.equal(all.filter((x) => x === item).length, 1);
  assert.equal(storage.items[1], undefined);
  if (limit >= 4) assert.equal(storage.items[2], objects[3]);
  if (limit >= 5) assert.equal(storage.items[3], objects[4]);
  if (limit === 6) assert.equal(storage.items[5], objects[2]);
}
assert(!g.acceptsAccessory("charm", { typeId: "5fs_br:charm_of_cow" }));
assert(!g.acceptsAccessory("gloves", objects[1]));
for (const kind of ["gloves", "charm"])
  assert(
    g.acceptsAccessory(kind, {
      typeId: "future:wearable",
      hasTag: (t) => t === "5fs_br:wearable_" + kind,
    }),
  );
const defs = {};
for (const f of fs.readdirSync("changes/BR_BP/items")) {
  const item = parse("BR_BP/items/" + f)["minecraft:item"];
  defs[item.description.identifier] = item;
}
const pieces = ["helmet", "chestplate", "leggings", "boots"],
  slots = ["Head", "Chest", "Legs", "Feet"];
function wear(material, i) {
  const typeId = "5fs_br:" + material + "_" + pieces[i],
    params = defs[typeId].components["5fs_br:armorDefense"];
  return {
    typeId,
    getComponent: (key) =>
      key === g.Ze.component
        ? { isValid: true, customComponentParameters: { params } }
        : undefined,
  };
}
for (const [name, armor, tough] of [
  ["steel", 17, 4],
  ["crystalline", 17, 6],
  ["meteorite", 20, 10],
  ["dragonite", 30, 20],
]) {
  const player = new g.X7e();
  player.gear = pieces.map((_, i) => wear(name, i));
  assert.equal(
    player.gear.reduce(
      (s, p) =>
        s +
        p.getComponent(g.Ze.component).customComponentParameters.params.armor,
      0,
    ),
    armor,
  );
  for (const piece of player.gear)
    assert.equal(
      piece.getComponent(g.Ze.component).customComponentParameters.params
        .toughness,
      tough / 4,
    );
  for (const damage of [10, 64, 100])
    for (const cape of [0, 1]) {
      player.cape = cape;
      const e = {
        damage,
        hurtEntity: player,
        damageSource: { cause: "projectile" },
      };
      g.d_.handleIncomingDamage(e);
      const expected =
        damage *
        (1 -
          Math.min(
            20,
            Math.max(
              (armor + cape) / 5,
              armor + cape - (4 * damage) / (8 + tough),
            ),
          ) /
            25);
      assert(Math.abs(e.damage - expected) < 0.003);
    }
}
for (const name of ["obsidian", "cobalt"])
  for (const part of pieces)
    assert.equal(
      defs["5fs_br:" + name + "_" + part].description.menu_category.category,
      "none",
    );
const playerGear = {
  Head: wear("crystalline", 0),
  Chest: wear("meteorite", 1),
  Legs: wear("crystalline", 2),
  Feet: wear("meteorite", 3),
};
const playerA = {
  id: "a",
  typeId: "minecraft:player",
  isValid: true,
  getComponent: () => ({ getEquipment: (k) => playerGear[k] }),
};
assert.deepEqual(
  { ...g.intrinsicLevels(playerA) },
  { Shatterpoint: 2, Momentum: 2 },
);
const lines = [];
g.intrinsicLore(playerGear.Head, lines);
assert.deepEqual(
  g.iV([...lines, ...lines], lines).join(),
  "§r§7Shatterpoint I",
);
const playerB = { ...playerA, id: "b" },
  enemy = { id: "e", isValid: true },
  other = { id: "f", isValid: true };
const clock = {
  currentTick: 0,
  run() {},
  runTimeout() {
    return 1;
  },
  clearRun() {},
};
const bursts = [],
  marks = [];
let testCombat = g.createCombat(
  clock,
  g.intrinsicLevels,
  (a, t, d) => bursts.push([a.id, t.id, d]),
  (t, c) => marks.push(c),
);
function strike(
  amount,
  victim = enemy,
  cause = "projectile",
  source = playerA,
  shot,
) {
  clock.currentTick++;
  const ev = {
    damage: amount,
    hurtEntity: victim,
    damageSource: { cause, damagingEntity: source, damagingProjectile: shot },
  };
  testCombat.before(ev);
  testCombat.after(ev);
  testCombat.after(ev);
  return ev.damage;
}
for (let lvl = 1; lvl <= 4; lvl++) {
  testCombat.remove("a");
  slots.forEach(
    (s, i) => (playerGear[s] = wear(i < lvl ? "crystalline" : "steel", i)),
  );
  for (const amount of [2, 6, 10, 14]) strike(amount);
  assert.equal(bursts.at(-1)[2], 4 * lvl);
  slots.forEach(
    (s, i) => (playerGear[s] = wear(i < lvl ? "meteorite" : "steel", i)),
  );
  strike(20, enemy, "entityAttack");
  assert(Math.abs(strike(20, other) - (20 + lvl)) < 1e-8);
  assert.equal(strike(20), 20);
  assert(Math.abs(strike(20, other, "entityAttack") - (20 + lvl)) < 1e-8);
}
assert.equal(bursts.length, 4);
const arrows = [1, 2, 3].map((id) => ({
  id,
  isValid: true,
  hasComponent: () => true,
}));
arrows.forEach(testCombat.spawn);
assert.equal(strike(10, enemy, "projectile", playerA, arrows[0]), 12);
assert.equal(strike(10, other, "entityAttack"), 12);
for (const shot of arrows)
  assert.equal(strike(10, other, "projectile", playerA, shot), 10);
clock.currentTick += 200;
assert.equal(strike(10), 10);
slots.forEach(
  (s, i) => (playerGear[s] = wear(i < 2 ? "crystalline" : "meteorite", i)),
);
testCombat.remove("a");
strike(10, enemy, "entityAttack");
assert.equal(strike(10), 11);
strike(0, other);
strike(1, other, "magic");
strike(10);
strike(10);
strike(4, other, "projectile", playerB);
assert.equal(bursts.length, 4);
strike(10);
assert.equal(bursts.at(-1)[2], 10.25);
strike(4);
strike(4, other);
strike(4);
strike(4);
clock.currentTick += 200;
strike(4);
strike(4);
testCombat.remove(enemy.id);
strike(4);
strike(4);
assert.equal(bursts.length, 5);
const hits = [];
function mob(id) {
  return {
    id,
    location: {},
    isValid: true,
    getComponent() {},
    applyDamage(d, o) {
      hits.push([id, d, o.cause]);
    },
  };
}
const primary = mob("primary");
primary.dimension = {
  spawnParticle() {},
  getEntities(opts) {
    assert.equal(opts.maxDistance, 3);
    return [primary, mob("splash"), mob("a")];
  },
};
g.shardBurst(playerA, primary, 8);
assert.deepEqual(hits, [
  ["primary", 8, "override"],
  ["splash", 8, "override"],
]);
console.log(
  "Six-tier migration, native BR mitigation, intrinsic levels, attack styles, multiplayer, expiry, volley and splash tests passed",
);
