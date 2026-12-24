# Averoth BR 1.1.3 • Second customization pass

[Download the add-on](https://raw.githubusercontent.com/JagerB01/JagsbysBR/main/Averoth_BR_1.1.3.mcaddon) · [Pack changes since 1.1.2](Pass2-files.txt) · [Structure inventory and settings](Placement.md) · [All changes from upstream](files.txt)

## Fresh-world build

Use a new Bedrock 1.26.50+ test world. The pack UUIDs are unchanged. Importing can update the installed copy. The project has no existing worlds, so no player or world migration ran. **Do not install over a world containing the retired machines.** A resource pack cannot recover items once their container definitions disappear.

For an unexpected legacy world, back up and keep 1.1.2 active. Stop extraction and routing, drain node buffers into receiving inventories, empty quarries and reclaim fuel where possible. Check contents and item totals before dismantling. Record loader coordinates, dimension, configured area names and the output of `/tickingarea list all-dimensions`. The old code used `LoaderBase_<dimension>_<x>_<y>_<z>` and a second, configurable area. Only after verifying ownership, switch off and dismantle each loader in the old version, then compare the lists. If ownership is ambiguous or an inventory will not drain, keep the backup on 1.1.2. Names can collide with administrator areas. This build issues no cleanup commands and never clears unrelated areas. It does not purge legacy dynamic properties or claim recovery on existing saves.

## Gameplay and workload

- Removed the difficulty face, its settings and the HUD difficulty read. The shared title packet keeps a zero placeholder to preserve field offsets. Difficulty selection and gameplay scaling remain.
- Removed the separate durability UI and gear title, its four-slot equipment pass and positioning controls. The protection meter, scripted armor and cape bonus, inventory item overlays and actual durability mechanics remain.
- Removed the five quarry tiers, loader, all node, pipe and joint variants, helper entities, recipes, filters, interfaces and dedicated resources. The copper monster tower template now contains air at former pipe and node positions. Its other blocks and loot remain. The Ore Grinder retains its shared progress control. The Charm Beacon retains its warning texture. Quarry-themed flags, banners, bed and cape remain as cosmetics.
- Removed the two machine quests and shifted later chapter-three strings into place without adding quests. Updated guides, creative groups, tips and tooltips. Some revised messages use English fallback. The first pass and the 1.1.2 HUD layout remain in the build.
- Removed steel network traversal every 10 ticks, copper routing and loader updates every 20 ticks, their entity searches, neighbor checks, caches, filter and fuel handling, loader area renewal, quarry restoration and placement handlers, mining ticks, drill intervals, inventory checks and nearby drop searches. No new runtime generation loop or listener was added.

The table counts call sites in the two shipped JavaScript bundles. It cannot predict milliseconds per tick or the number of active machines.

|Call|1.1.2|1.1.3|
|---|---:|---:|
|Scheduler register|43|40|
|Event subscribe|361|358|
|runInterval|57|56|
|getEntities|159|149|
|getEntitiesAtBlockLocation|10|8|
|getBlock|241|215|
|getEquipment|108|105|

Atlas discovery rays, retained machine ticks, title updates, inventory lore and complex mine or volcano generation remain potential costs. No Realm profiling was available.

## Generation audit

Removed the snowy watchtower (spacing/separation 60/18) and steampunk towers 0 and 1 (90/42 each), including their pools, templates, loot tables and discovery names. No dedicated locator map or exclusive boss was found. The BR item IDs in those loot tables also occur in retained loot, crafting or trading data, including balloon, glider and rune items. No rewards were relocated. Availability may still decrease.

Kept the separate snowy tower and small snowy tower, sandstone and mesa monuments, magic and monster towers, copper square, trader house, mines and dungeons. These have separate identities or encounters. The copper monster tower was the ambiguous industrial case. Removing its transport parts preserves the combat site. Habitations files were never edited.

[Placement.md](Placement.md) lists all counted starts, category, dimensions, former and revised settings, weights, and assumptions. A grid name such as barn identifies a set shared by multiple entries. The 11 rail mine palettes use their own biome filters. Pumpkins stay on the original 8/3 grid, with treehouses and castles in a separate lottery. Landscape sets for ponds (80/30), lush caves (30/12) and crystal spires (19/8) remain outside the discovery budget. Plants, geological decoration, wildlife dens, resources, runestone blocks and scripted meteor events are excluded. Nether and End entries are separate from the Overworld estimate.

The estimated Overworld average is **19.09**. Synthetic sampling produced **19.24** across 2,048 modeled regions. Adding Habitations' stated target gives about 27.1 before vanilla and other packs. Biome coverage and placement success are assumptions. The synthetic model has no terrain or real world seeds. Changes to biome distribution, terrain rejection or engine retries can move the actual mean substantially.

## Overlap safeguards and limits

Mojang's [structure set schema](https://github.com/Mojang/bedrock-samples/blob/main/metadata/json_schemas/client_server/world/1.21.20/Structure%20Set.json) exposes weighted choices and [random spread](https://github.com/Mojang/bedrock-samples/blob/main/metadata/json_schemas/client_server/world/1.21.20/RandomSpreadPlacement.json). It has no cross-set bounding-box veto. The [jigsaw schema](https://github.com/Mojang/bedrock-samples/blob/main/metadata/json_schemas/client_server/world/1.21.20/JigsawStructure.json) defines a default 80-block horizontal extent.

- Rows sharing a grid compete for one start per cell. Padding uses the original grid ratio with a floor based on twice the largest declared horizontal jigsaw extent in that group, rounded up to chunks with a chunk for alignment. Mines and the volcano can reach 128 blocks from center. Different salts reduce identical placement patterns. Connected pieces keep their original pools, depth, vertical placement and foundations.
- The build checks 105 existing template-feature allowlists for common building blocks. Native intersection checks can reject disallowed blocks present at placement. They cannot distinguish natural stone from construction using that same stone, or predict later generation.
- Independent grids, feature rules, vanilla and external add-ons can still intersect or stack. There is no verified complete 3D collision test. Independent underground starts remain possible. No scanning, ticking areas, retroactive terrain changes or global spacing rule were introduced. Stronger Habitations coordination needs its pack metadata and compatible biome filters, shared placement sets where appropriate, and joint terrain testing.

## Evidence and next tests

Archive, UUID, JavaScript and reference checks passed. Generated-code simulations covered Atlas sampling and storage reload, mana updates, crops, cape and bag behavior. Bedrock, Realms, MineScape, Frontier and Habitations were not run. The official server download service returned HTTP 403. World loading, HUD rendering, equipment behavior, hopper transfers, exploration performance, actual density and collisions remain unverified.

For live validation, use fresh worlds across multiple seeds and preselect non-overlapping 2,048-square regions before exploration. Count each start once by its origin, record failed or overlapping placements separately, and compare per-category means. Include coast, snow, forest, desert and rare custom biomes. Check connected underground pieces and foundations, boss access, hopper input/output, Atlas reload, armor damage, difficulty, and controller HUD clearance. Repeat with the full pack order, comparing chunk travel time and server tick time against 1.1.2.
