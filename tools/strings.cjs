const fs = require("fs"),
  read = (f) => fs.readFileSync(f, "utf8"),
  dir = "BR_RP/texts/",
  edits = new Map();
const armorSets = require("./equipment.json");
const pieces = ["helmet", "chestplate", "leggings", "boots"];
const bagTiers = [
  "common",
  "uncommon",
  "rare",
  "epic",
  "mythical",
  "legendary",
];
const bagSlots = [
  "Ring",
  "Gloves*",
  "Cape",
  "Talisman",
  "Charm*",
  "Second Ring",
];
const bag =
  "Keep the Accessory Bag in your inventory. Each tier adds one slot.\\nCommon • Ring\\nUncommon • Gloves (reserved)\\nRare • Cape\\nEpic • Talisman\\nMythical • Charm (reserved)\\nLegendary • Second Ring\\nCapes grant 1 armor and 0 toughness. Mob charms still work in the Charm Beacon.";
const replacements = {
  "tip.block_placed.jeweling_station":
    "Rare bags add the cape slot. Legendary bags hold a second ring.",
  "tip.item.talisman_of_location":
    "Equip this talisman in an Epic or better bag to see your biome.",
  "quest.s2.q22.desc": "Unlock the talisman slot at Epic tier.",
  "ui.settings.gameplay.body":
    "Configure quests, auto-refill, tips, structure discovery and sleep effects.",
  "guide.how_to_play.accessories.body": bag,
  "guide.accessory.accessory_bags.desc": bag,
  "guide.accessory.accessory_bags.abilities":
    "Ring, Gloves, Cape, Talisman, Charm, Second Ring. Gloves and Charm are reserved.",
  "quest.s2.q26.desc": "Craft an iron or higher tier Paxel for melee combat.",
  "quest.s3.q18.desc": "Forge a melee weapon from Meteorite.",
  "quest.s5.q23.name": "Matching Capes",
  "quest.s5.q23.summary": "Collect both capes",
  "quest.s5.q23.desc": "Collect the Capes of Furnace and Ice Spikes.",
  "quest.s5.q24.name": "Cape Carrier",
  "quest.s5.q24.summary": "Obtain an Epic Accessory Bag",
  "quest.s5.q24.desc": "Obtain an Epic Accessory Bag. Capes unlock at Rare.",
  "quest.s5.q24.req.0": "Obtain an Epic Accessory Bag",
  "ui.settings.hud_preset.opt_vanilla_mt": "Vanilla + Mana",
  "ui.settings.hud_preset.body":
    "Choose the full custom HUD, vanilla with mana, or vanilla only.",
  "ui.difficulty.body":
    "Choose the difficulty for Bedrock Reimagined mobs and bosses.",
  "tip.item.hammer_any": "Hammers are melee weapons.",
  "tip.item.coconut_half": "Coconut halves restore hunger.",
  "tip.item.ender_chalice": "The Ender Chalice grants a burst of speed.",
  "tip.item.steel_canteen_empty": "Steel Canteens hold 24 drinks.",
  "tip.discovered.hot_biome": "Explore the desert for new discoveries.",
  "guide.accessory.talisman_glacier.abilities":
    "Grants Fire Resistance while equipped.",
  "guide.accessory.talisman_flames.abilities": "Collectible. No active bonus.",
  "ui.settings.hud_display.body": "Choose visible bars and numeric values.",
};
function retired(k) {
  if (k.startsWith("quest.s2.q21.")) return true;
  if (
    /^guide\.(?:item\.(?:obsidian|cobalt)\.|items_tools\.(?:armor\.btn\.(?:obsidian|cobalt)|btn\.obsidian_armor)$)/.test(
      k,
    )
  )
    return true;
  if (
    !/cape_of_quarry|quarry_(banner|flag|bed)|(?:flag|banner)_quarry/i.test(
      k,
    ) &&
    /quarr|chunk_loader|item_node|(?:[:_.])pipe|nodes_and_pipes|itemGroup.name.nodes|diff_icon|armor_hud|hud_positions.section_armor|steampunk_tower|snowy_watch_tower|^quest\.s3\.q[34]\./i.test(
      k,
    )
  )
    return true;
  return /^(waila\.|ui\..*(?:minimap|waila|temperature|thirst|item_name|hide_players_on_maps|vanilla_mt_temp|welcome\.temp\.|settings\.survival\.|settings\.btn\.survival|settings\.accessory_bag\.(toggle|tooltip))|guide\.(?:how_to_play\.(btn\.)?thirst|label\.thirst|food\.\w+\.thirst))/.test(
    k,
  );
}
for (let line of read(dir + "en_US.lang").split(/\r?\n/)) {
  let [k, ...rest] = line.split("="),
    v = rest.join("="),
    out = replacements[k];
  if (k === "guide.how_to_play.progression.body")
    out = v
      .split("\\n")
      .filter((x) => !x.includes("WAILA"))
      .join("\\n");
  if (/^guide.item.\w+_(paxel|hammer)\.abilities$/.test(k))
    out = "Melee weapon";
  if (/^guide.item.\w+_scythe\.abilities$/.test(k))
    out = v
      .split("\\n")
      .filter((x) => !/decapitat|mob head/i.test(x))
      .join("\\n");
  if (
    /^guide.accessory.(thirst|lava|frostbite)_rings\.(tiers|abilities)$/.test(k)
  )
    out = k.endsWith("tiers")
      ? "Rusted, Cracked, Worn, Chipped, Pristine"
      : "Collectible. No active bonus.";
  if (k.startsWith("tile.5fs_br:") && k.endsWith(".tooltip")) {
    let id = k.slice(12, -8),
      s;
    if (id.startsWith("cape_of_"))
      s = "Rare+ Accessory Bag • Cape slot\\n§7+1 armor • 0 toughness";
    else if (/_(hammer|paxel)$/.test(id) && !id.includes("chestplate"))
      s = [
        "Melee weapon",
        ...v.split("\\n").filter((t) => /fire immune|trade|cannot be/i.test(t)),
      ].join("\\n");
    else if (id.endsWith("_scythe")) s = "Sweep attack • Harvest mature crops";
    else if (
      /_ring_of_(lava|frostbite|thirst)$|talisman_of_the_flames/.test(id)
    )
      s = "Collectible. No active bonus.";
    else if (id === "talisman_of_the_glacier")
      s = "Grants Fire Resistance while equipped.";
    else if (id === "talisman_of_rejuvination")
      s = "Bonus saturation and healing from potions.";
    else if (id === "solstice_sweet") s = "Sweet snack";
    else if (/^(fiery|frosty)_chalice$/.test(id))
      s = "Never needs to be refilled.";
    else if (id.endsWith("_accessory_bag")) {
      const tier = bagTiers.indexOf(id.split("_")[0]);
      if (tier >= 0)
        s =
          bagSlots.slice(0, tier + 1).join(" • ") +
          (tier > 0 ? "\\n§8* Reserved for future wearables" : "");
    } else if (/^belt_of_(de)?spawning$/.test(id))
      s = "Legacy belt • No equipment slot. Open to recover stored mob charms.";
    const piece = /^(\w+?)_(helmet|chestplate|leggings|boots)$/.exec(id);
    if (piece && armorSets[piece[1]]) {
      const set = armorSets[piece[1]];
      s =
        "§9+" +
        set.armor[pieces.indexOf(piece[2])] +
        " Armor\\n§9+" +
        set.toughness +
        " Armor Toughness" +
        (v.includes("Fire immune") ? "\\n§7Fire immune" : "");
    }
    if (s) out = "§7" + s + "\\n\\n§9Bedrock Reimagined";
  }
  if (
    k.startsWith("changelog.v11.") &&
    /minimap|thirst|temperature|waila|decapitat|paxel|scythe|3x3x3|5x5x5/i.test(
      v,
    )
  )
    out =
      v
        .split("\\n")
        .filter(
          (x) =>
            !/minimap|thirst|temperature|waila|decapitat|paxel|scythe|3x3x3|5x5x5/i.test(
              x,
            ),
        )
        .join("\\n") || "Averoth edition";
  if (/^guide\.how_to_play\.crystalline\.body$/.test(k))
    out =
      "Mine Crystalline Ore with diamond tools in Crystal Canyons. Use the Forge and Ore Grinder for advanced materials.";
  else if (
    /quarry|item nodes?|quarries|chunk loader|steampunk tower|watchtower|pipes/i.test(
      v,
    ) &&
    !retired(k) &&
    !/quarr/i.test(k)
  )
    out =
      (out || v)
        .replace(/ (?:and|or) item nodes?( networks)?/gi, "")
        .split("\\n")
        .filter(
          (t) =>
            !/quarry|item nodes?|quarries|chunk loader|steampunk tower|watchtower|pipes/i.test(
              t,
            ),
        )
        .join("\\n") || "Averoth";
  const guide = /^guide\.item\.(\w+)\.(pieces|abilities|toughness)$/.exec(k);
  if (guide && armorSets[guide[1]]) {
    const set = armorSets[guide[1]],
      total = set.armor.reduce((a, b) => a + b);
    if (guide[2] === "pieces")
      out = v.replace(
        /(Helmet|Chestplate|Leggings|Boots): \d+ protection/gi,
        (_, piece) =>
          piece +
          ": " +
          set.armor[pieces.indexOf(piece.toLowerCase())] +
          " protection",
      );
    if (guide[2] === "toughness")
      out =
        Array(4).fill(set.toughness).join(" / ") + " = " + 4 * set.toughness;
    if (guide[2] === "abilities") {
      out =
        set.role +
        " • " +
        total +
        " armor • " +
        4 * set.toughness +
        " toughness";
      if (set.intrinsic === "Shatterpoint")
        out +=
          "\\nShatterpoint I per piece. Four projectile hits on one target within 10 seconds of each other burst for 50% of average hit damage per level in a 3-block radius.";
      if (set.intrinsic === "Momentum")
        out +=
          "\\nMomentum I per piece. Alternate direct melee and projectile hits within 10 seconds for +5% damage per level.";
      if (v.includes("FIRE RESISTANT")) out += "\\nFire resistant equipment.";
    }
  }
  if (
    k.startsWith("guide.machine.advanced_smithing_table.") ||
    k === "guide.ore.cobalt_alloy.uses"
  )
    out = v
      .split("\\n")
      .filter((line) => !/cobalt.*(upgrade|armor)|upgrade.*cobalt/i.test(line))
      .join("\\n");
  if (k.includes(".gear.") && /(Obsidian|Cobalt) Armor/i.test(v))
    out = v
      .replace(/Obsidian Armor/g, "Steel Armor")
      .replace(/Cobalt Armor/g, "Meteorite Armor");
  if (k === "guide.accessory.charms.abilities")
    out =
      "Mob charms work through the Charm Beacon. The bag Charm slot is reserved for future wearable charms.";
  if (
    /^guide\.accessory\.belt_.*\.(abilities|desc|crafting)$/.test(k) ||
    k === "tip.item.pet_belt_any"
  )
    out = "Legacy belt. Recover stored contents before putting the belt away.";
  if (/^tile\.5fs_br:charm_of_.*\.tooltip$/.test(k))
    out = v.replace(/a Belt or Charm Beacon/g, "a Charm Beacon");
  if (k === "guide.machine.jeweling_station.purpose")
    out = v.replace(
      "the Belt of Spawning or Belt of Despawning",
      "the Charm Beacon",
    );
  if (k === "tip.item.charm_any")
    out = "Mob charms work with the Charm Beacon.";
  if (k === "tile.5fs_br:cape_upgrade.tooltip")
    out = "§7Legacy template. Equip a cape in a Rare or better Accessory Bag.";
  if (k === "guide.accessories.btn.belts") out = "Legacy Belts";
  if (k === "ui.settings.accessory_bag.msg_equipped")
    out = "Remove all accessories from the bag first.";
  if (k === "guide.ore.hardened_hide.uses")
    out = v.replace(
      "Diamond, Crystalline, and Obsidian gear",
      "Diamond and Crystalline gear",
    );
  if (out) edits.set(k, out);
}
console.log(
  "edited",
  edits.size,
  [...edits.keys()].filter((x) => x.includes(":cape_of")).length,
);
const shift = (s) =>
  s
    .replace(/quest\.s2\.q(\d+)\./g, (key, n) =>
      n >= 22 ? "quest.s2.q" + (n - 1) + "." : key,
    )
    .replace(/quest\.s3\.q(\d+)\./g, (key, n) =>
      n >= 5 ? "quest.s3.q" + (n - 2) + "." : key,
    );
fs.mkdirSync("changes/" + dir, { recursive: true });
for (let f of fs.readdirSync(dir).filter((f) => f.endsWith(".lang"))) {
  const raw = read(dir + f),
    s = raw.replace(/^([^=\r\n]+)=([^\r\n]*)(\r?\n|$)/gm, (line, k, v, end) =>
      retired(k) ? "" : edits.has(k) ? k + "=" + edits.get(k) + end : line,
    );
  if (s !== raw) fs.writeFileSync("changes/" + dir + f, shift(s));
}
let code = read("out.js"),
  changes = [];
const ast = require("acorn").parse(code, {
  sourceType: "module",
  ecmaVersion: "latest",
});
function visit(n) {
  if (!n || typeof n !== "object") return;
  if (n.type === "Property" && typeof n.key.value === "string") {
    let k = n.key.value;
    if (retired(k) || edits.has(k)) {
      changes.push([
        n.value.start,
        n.value.end,
        JSON.stringify(retired(k) ? "" : edits.get(k).replaceAll("\\n", "\n")),
      ]);
      return;
    }
  }
  for (let v of Object.values(n)) visit(v);
}
visit(ast);
let result = [],
  pos = 0;
for (const [a, b, s] of changes) {
  result.push(code.slice(pos, a), s);
  pos = b;
}
result.push(code.slice(pos));
fs.writeFileSync(
  "clean.js",
  shift(
    result
      .join("")
      .replace(
        /"(?:quest\.s2\.q21\.|quest\.s3\.q[34]\.|structure\.|item\.|tip\.|waila\.|ui\.|guide\.)[^"]+": ""(?:, )?/g,
        "",
      ),
  ),
);
