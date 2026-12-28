/* Jagsby's realm atlas: biome map. One value per 8x8 block cell, 64x64 cells per saved region. */
var AM_PREFIX = "jagsby:map1:", AM_BIOMES = "jagsby:map_biomes", AM_OLD = "br:basic_minimap_v3:";
var AM_SIDE = 64, AM_CELLS = AM_SIDE * AM_SIDE, AM_MAX_BYTES = 4e6, AM_CACHE = 256, AM_VOID = "jagsby:void";
var AM_VANILLA = { "minecraft:overworld": "ow", "minecraft:nether": "ne", "minecraft:the_end": "end" };
var amRegions = new Map(), amKnown = new Set(), amLast = new Map(), amBiomes = [], amIndex = new Map(), amGlyphs = ["\uF21F"], amReady = false, amFull = false;
var AM_COLORS = {
  plains: 0x7FB238, sunflower_plains: 0x9CC43A, forest: 0x4C802A, flower_forest: 0x6FA04A, birch_forest: 0x74A55A, birch_forest_mutated: 0x74A55A, birch_forest_hills: 0x74A55A,
  roofed_forest: 0x2C541C, roofed_forest_mutated: 0x2C541C, pale_garden: 0xA9B0A2, cherry_grove: 0xF0A8C8, meadow: 0x6CBF6A, dappled_forest: 0xC48A34,
  taiga: 0x486E4E, taiga_hills: 0x486E4E, taiga_mutated: 0x486E4E, mega_taiga: 0x5C6A34, mega_taiga_hills: 0x5C6A34, redwood_taiga_mutated: 0x7A4A28, redwood_taiga_hills_mutated: 0x7A4A28,
  cold_taiga: 0xB4CCC4, cold_taiga_hills: 0xB4CCC4, cold_taiga_mutated: 0xB4CCC4, ice_plains: 0xF0F6FA, ice_plains_spikes: 0xA8E0F4, ice_mountains: 0xF0F6FA, grove: 0xD0E2DC, snowy_slopes: 0xE4ECF4,
  jagged_peaks: 0xC8CCD4, frozen_peaks: 0xBCD8EC, stony_peaks: 0xA49C90, extreme_hills: 0x888C80, extreme_hills_edge: 0x888C80, extreme_hills_mutated: 0x9A9A94, extreme_hills_plus_trees: 0x6C8460, extreme_hills_plus_trees_mutated: 0x9A9A94, stone_beach: 0x8C8C8C,
  jungle: 0x2C9C18, jungle_hills: 0x2C9C18, jungle_mutated: 0x2C9C18, jungle_edge: 0x58AC34, jungle_edge_mutated: 0x58AC34, bamboo_jungle: 0x84C428, bamboo_jungle_hills: 0x84C428,
  savanna: 0xB8A850, savanna_mutated: 0xB8A850, savanna_plateau: 0xA89848, savanna_plateau_mutated: 0xA89848, savanna_wetlands: 0x8C9C3C, desert: 0xE2CA80, desert_hills: 0xE2CA80, desert_mutated: 0xE2CA80,
  mesa: 0xD07434, mesa_bryce: 0xE48444, mesa_plateau: 0xC06830, mesa_plateau_mutated: 0xC06830, mesa_plateau_stone: 0xA06434, mesa_plateau_stone_mutated: 0xA06434,
  swampland: 0x5C6834, swampland_mutated: 0x5C6834, mangrove_swamp: 0x4C7444, mushroom_island: 0xA8748C, mushroom_island_shore: 0xB88C9C,
  beach: 0xF6E8A2, cold_beach: 0xF0ECD0, river: 0x4870EC, frozen_river: 0xA0BCF4,
  ocean: 0x3858D4, deep_ocean: 0x283CA8, warm_ocean: 0x30B4D8, deep_warm_ocean: 0x2090BC, lukewarm_ocean: 0x3080D8, deep_lukewarm_ocean: 0x2460B0, cold_ocean: 0x3C4C9C, deep_cold_ocean: 0x2C3478, frozen_ocean: 0x8CACE8, deep_frozen_ocean: 0x6888C8, legacy_frozen_ocean: 0x8CACE8,
  dripstone_caves: 0x88644C, lush_caves: 0x68A434, deep_dark: 0x14303C, sulfur_caves: 0xC8C044,
  crystal_canyons: 0x9C64E0, maple_forest: 0xD8501C, volcano: 0x5C2418,
  hell: 0x8C2424, crimson_forest: 0xC81C34, warped_forest: 0x189C8C, soulsand_valley: 0x6C5444, basalt_deltas: 0x54505C,
  the_end: 0xDCDC9C, void: 0x0C0818
};
/* For biomes no list knows, such as Eternal End's: the first word that fits, shifted a little by name so neighbours differ. */
var AM_WORDS = [["void", 0x0C0818], ["deep", 0x283CA8], ["ocean", 0x3858D4], ["river", 0x4870EC], ["lake", 0x4870EC], ["beach", 0xF6E8A2], ["shore", 0xF6E8A2], ["snow", 0xF0F6FA], ["ice", 0xC0E4F8], ["frost", 0xC0E4F8], ["frozen", 0xC0E4F8], ["crystal", 0xA878E8], ["amethyst", 0x9C64E0], ["chorus", 0x9C5C9C], ["mushroom", 0xA8748C], ["fung", 0xA8748C], ["swamp", 0x5C6834], ["marsh", 0x5C6834], ["bog", 0x5C6834], ["jungle", 0x2C9C18], ["dark", 0x2C3448], ["shadow", 0x2C3448], ["ash", 0x54505C], ["basalt", 0x54505C], ["lava", 0xD8501C], ["magma", 0xD8501C], ["volcan", 0x5C2418], ["desert", 0xE2CA80], ["sand", 0xE2CA80], ["dune", 0xE2CA80], ["mesa", 0xD07434], ["canyon", 0xD07434], ["savanna", 0xB8A850], ["taiga", 0x486E4E], ["forest", 0x4C802A], ["wood", 0x4C802A], ["grove", 0x6FA04A], ["peak", 0xA4A4A4], ["mountain", 0x888C80], ["hill", 0x6C8460], ["meadow", 0x6CBF6A], ["garden", 0x6CBF6A], ["plain", 0x7FB238], ["barren", 0xDCDC9C], ["highland", 0xC8C884], ["island", 0xDCDC9C], ["end", 0xDCDC9C]];
function amGlyph(id) {
  const name = id.slice(id.indexOf(":") + 1);
  let color = AM_COLORS[name];
  if (color === void 0) {
    let hash = 7;
    for (const c of id) hash = hash * 31 + c.charCodeAt(0) >>> 0;
    const word = AM_WORDS.find(([w]) => name.includes(w));
    const nudge = (shift) => (hash >>> shift) % 3 * 17 - 17;
    const base = word ? word[1] : 0x808080 + (hash & 0x3F3F3F);
    color = [16, 8, 0].reduce((sum, bits, i) => sum | Math.min(255, Math.max(0, (base >> bits & 255) + nudge(i * 5))) << bits, 0);
  }
  return X3({ red: (color >> 16 & 255) / 255, green: (color >> 8 & 255) / 255, blue: (color & 255) / 255 });
}
function amLearn(id) {
  let index = amIndex.get(id);
  if (index === void 0) {
    amBiomes.push(id), index = amBiomes.length, amIndex.set(id, index), amGlyphs[index] = amGlyph(id);
    fa.setDynamicProperty(AM_BIOMES, JSON.stringify(amBiomes));
  }
  return index;
}
/* Runs of the same biome are saved as two characters, value and length (1 to 78). Codes 127 to 166 are skipped. */
function amEncode(cells) {
  let text = "";
  for (let i = 0; i < AM_CELLS; ) {
    const value = cells[i];
    let run = 1;
    for (; run < 78 && i + run < AM_CELLS && cells[i + run] === value; ) run++;
    text += String.fromCharCode(value < 79 ? 48 + value : 88 + value, 48 + run), i += run;
  }
  return text;
}
function amDecode(text) {
  const cells = new Uint16Array(AM_CELLS);
  let at = 0;
  for (let i = 0; i + 1 < text.length; i += 2) {
    const code = text.charCodeAt(i), run = text.charCodeAt(i + 1) - 48, value = code < 127 ? code - 48 : code - 88;
    if (value < 0 || run < 1 || at + run > AM_CELLS) return;
    cells.fill(value, at, at + run), at += run;
  }
  return at === AM_CELLS ? cells : void 0;
}
function amRegion(key, create) {
  let region = amRegions.get(key);
  if (region) return region;
  if (!create && !amKnown.has(key)) return;
  const saved = amKnown.has(key) ? fa.getDynamicProperty(AM_PREFIX + key) : void 0;
  region = { cells: typeof saved == "string" && amDecode(saved) || new Uint16Array(AM_CELLS), dirty: false };
  if (amRegions.size >= AM_CACHE) for (const [old, r] of amRegions) if (!r.dirty) {
    amRegions.delete(old);
    break;
  }
  return amRegions.set(key, region), region;
}
function amDim(dimension) {
  return AM_VANILLA[dimension.id] ?? dimension.id;
}
/* The End has one biome for land and void alike, so there the void is told apart by looking for a block. */
function amLook(dimension, x, z) {
  if (dimension.id === "minecraft:the_end" && !dimension.getTopmostBlock({ x, z })) return AM_VOID;
  return dimension.getBiome({ x, y: dimension.id === "minecraft:overworld" ? dimension.heightRange.max - 1 : 64, z }).id;
}
function amChunk(dimension, dim, chunkX, chunkZ) {
  const cx = chunkX * 2, cz = chunkZ * 2, rx = Math.floor(cx / AM_SIDE), rz = Math.floor(cz / AM_SIDE), at = (cz - rz * AM_SIDE) * AM_SIDE + cx - rx * AM_SIDE;
  const key = `${dim}:${rx}:${rz}`, region = amRegion(key, true), { cells } = region;
  if (cells[at] && cells[at + 1] && cells[at + AM_SIDE] && cells[at + AM_SIDE + 1]) return true;
  const x = chunkX * 16, z = chunkZ * 16;
  try {
    if (!dimension.isChunkLoaded({ x, y: 64, z })) return false;
    const found = [amLook(dimension, x + 4, z + 4), amLook(dimension, x + 12, z + 4), amLook(dimension, x + 4, z + 12), amLook(dimension, x + 12, z + 12)].map(amLearn);
    cells[at] = found[0], cells[at + 1] = found[1], cells[at + AM_SIDE] = found[2], cells[at + AM_SIDE + 1] = found[3];
  } catch {
    return false;
  }
  return region.dirty = true, amKnown.add(key), true;
}
function amRecord(player) {
  if (!amReady) return;
  const { dimension, location } = player, dim = amDim(dimension), cx = Math.floor(location.x / 16), cz = Math.floor(location.z / 16), at = `${dim}:${cx}:${cz}`;
  if (amLast.get(player.id) === at) return;
  let done = true;
  for (let dx = -2; dx <= 2; dx++) for (let dz = -2; dz <= 2; dz++) amChunk(dimension, dim, cx + dx, cz + dz) || (done = false);
  done && amLast.set(player.id, at);
}
function amSave() {
  let total;
  for (const [key, region] of amRegions) {
    if (!region.dirty) continue;
    total ??= fa.getDynamicPropertyTotalByteCount();
    const text = amEncode(region.cells);
    if (total + text.length > AM_MAX_BYTES) {
      amFull || (amFull = true, console.warn("Atlas: the map storage is full, new land will not be kept."));
      return;
    }
    fa.setDynamicProperty(AM_PREFIX + key, text), region.dirty = false, total += text.length;
  }
}
function* amForget(ids) {
  let n = 0;
  for (const id of ids) fa.setDynamicProperty(id, void 0), ++n % 20 === 0 && (yield);
}
fa.afterEvents.worldLoad.subscribe(() => {
  try {
    const saved = JSON.parse(fa.getDynamicProperty(AM_BIOMES) ?? "[]");
    if (Array.isArray(saved)) for (const id of saved) amBiomes.push(id), amIndex.set(id, amBiomes.length), amGlyphs[amBiomes.length] = amGlyph(id);
  } catch (error) {
    console.warn("Atlas biome list", error);
  }
  const old = [];
  for (const id of fa.getDynamicPropertyIds()) id.startsWith(AM_PREFIX) ? amKnown.add(id.slice(AM_PREFIX.length)) : id.startsWith(AM_OLD) && old.push(id);
  amReady = true, old.length && Sn.runJob(amForget(old));
});
fa.afterEvents.playerLeave.subscribe(({ playerId }) => amLast.delete(playerId));
Sn.runInterval(amSave, 100);
Sn.beforeEvents.shutdown.subscribe(() => {
  try {
    amSave();
  } catch {
  }
});
