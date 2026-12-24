const fs = require("fs"),
  read = (f) => fs.readFileSync(f, "utf8"),
  dir = "BR_RP/texts/",
  edits = new Map();
const bag =
  "Keep the Accessory Bag in your inventory. Open it to equip accessories.\\nCommon adds a ring. Uncommon adds a belt. Rare adds a second ring. Epic adds a cape. Mythical and Legendary each add a talisman.\\nA cape grants 1 armor and 0 toughness alongside chest armor. Remove any old ring from the cape slot to reclaim it.";
const replacements = {
  "tip.block_placed.jeweling_station":
    "Rare bags hold two rings. Epic bags add a cape slot.",
  "tip.item.talisman_of_location":
    "Equip this talisman in a Mythical or Legendary bag to see your biome.",
  "quest.s2.q22.desc": "Unlock the cape slot at Epic tier.",
  "ui.settings.gameplay.body":
    "Configure quests, auto-refill, tips, structure discovery and sleep effects.",
  "guide.how_to_play.accessories.body": bag,
  "guide.accessory.accessory_bags.desc": bag,
  "guide.accessory.accessory_bags.abilities":
    "Ring, belt, ring, cape, talisman, talisman.",
  "quest.s2.q26.desc": "Craft an iron or higher tier Paxel for melee combat.",
  "quest.s3.q18.desc": "Forge a melee weapon from Meteorite.",
  "quest.s5.q23.name": "Matching Capes",
  "quest.s5.q23.summary": "Collect both capes",
  "quest.s5.q23.desc": "Collect the Capes of Furnace and Ice Spikes.",
  "quest.s5.q24.name": "Cape Carrier",
  "quest.s5.q24.summary": "Obtain an Epic Accessory Bag",
  "quest.s5.q24.desc": "Unlock the cape slot with an Epic Accessory Bag.",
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
      s = "Epic+ Accessory Bag • Cape slot\\n§7+1 armor • 0 toughness";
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
    else if (/^(epic|mythical|legendary)_accessory_bag/.test(id))
      s =
        "2 rings, 1 belt, 1 cape" +
        (id.startsWith("epic")
          ? ""
          : id.startsWith("mythical")
            ? ", 1 talisman"
            : ", 2 talismans");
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
  if (out) edits.set(k, out);
}
console.log(
  "edited",
  edits.size,
  [...edits.keys()].filter((x) => x.includes(":cape_of")).length,
);
const shift = (s) =>
  s.replace(/quest\.s3\.q(\d+)\./g, (key, n) =>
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
        /"(?:quest\.s3\.q[34]\.|structure\.|item\.|tip\.|waila\.|ui\.|guide\.)[^"]+": ""(?:, )?/g,
        "",
      ),
  ),
);
