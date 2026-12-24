# Averoth — Bedrock Reimagined 1.1.2 test build

Use an exported copy of the Realm. Back up the world and installed packs before import. The original UUIDs are retained, so importing this build can update the packs used by other worlds on the device. The base packs require Bedrock 1.26.50 or newer and the server API declared in the original manifest. Enable the main BR resource and behavior packs together. Use the BR custom UI and player definitions for visual testing.

## Changes

- Version 1.1.2 aligns armor and health with hunger and mana, joins the left frames and corrects the mana icon edge. Mana fill follows current mana as a percentage of maximum. Check controller prompt clearance in Minecraft.

- Removed the minimap and marker render path, cursor jobs, player and waypoint overlay refresh, WAILA identification, item-label caches and clustering, temperature processing, and thirst logic. Removed their active settings and HUD panels. Physical dropped items, vanilla pickup and stacking, waypoints, magnetism and inventory lore remain separate.
- The HUD used Bedrock titles to transmit internal state. A final standalone preset message could appear as literal hudmode:0. The preset now occupies field Q of the existing fixed-width data title. No extra title is sent. Presets are full custom, vanilla with mana and vanilla only. Mana uses the original numeric bindings and textures under hunger, with armor over health on the right. The central experience bar and hotbar are unchanged.
- Converted 15 hammers and 14 paxels to melee weapons. Removed diggers, gathering tags, hammer break handler, tree-felling entries and custom resource components. Enchantable variants use the sword slot. Original damage, durability, recipes and art are retained. This does not strip enchantments from previously saved stacks.
- Removed the hit tags, delayed cleanup, death hook and head chance from all 14 scythes. Kept sweep damage, harvest volume, durability and drop collection. The old beetroot check used only the singular ID and growth 3. Both ID spellings now require growth 7. Wheat, carrots and potatoes still require growth 7, nether wart age 3. No new crop families were added.
- Removed the weather listener, environmental calculations, damage, warning and temperature HUD polling, water replenishment, thirst decay and consumable stat writes. The shared HUD and mana interval still runs. Food, container return, chalice speed and Glacier fire resistance remain. Former climate and thirst-only accessories remain collectible so old stacks and recipes still resolve. The temperature recovery quest now requires an Epic Accessory Bag, keeping its position and reward. Existing completion credit should be checked in a migrated world.
- Updated the guide, tooltips, settings and bundled dictionaries. Revised strings use English fallback across the affected locales. Full translation review is outstanding.

## Atlas and performance

Previously the minimap render generator queued terrain jobs. The Atlas read their world properties independently. Discovery now uses the existing player interval, staggered by player ID every 20 ticks. It checks a 5 by 5 chunk neighborhood and queues uncached work independently of the HUD. Each chunk has 16 samples. Existing basic and detailed samplers, dimension keys, map glyphs, block-change refresh, cache and write budget remain. The Atlas can read queued data before disk flush. The old br:basic_minimap_v3 prefix and world settings keys remain for compatibility. No Frontier behavior was added.

Terrain rays for unexplored chunks, Atlas tile generation, inventory lore checks and the shared title transport remain potential costs. Discovery radius is fixed at two chunks for this build. Detailed mode can be expensive. The existing world dynamic-property byte cap can prevent queued changes from surviving a restart. No measured Realm performance data is available. Some original graphics including shared WAILA icon paths for the armor HUD remain in the archive.

## Accessory migration

The six physical positions unlock in order, one per tier from Common to Legendary. They hold ring, belt, ring, cape, talisman and talisman. The Epic slot is index 3, previously keyed ring_1. Index 2 is the Rare ring and is preserved. Spawn reconciliation clears the former third ring bonus once. Open the bag to recover the physical ring. A native slot move uses an empty inventory space. With a full inventory the item remains in the bag for manual retrieval. The physical bag is required. Existing bag storage, upgrade identity, keep-on-death handling and backup format are retained.

All 68 standalone capes use a synced player property and original geometry, animation and texture frames. The scripted damage and numeric armor paths add one armor and zero toughness. Legacy fused chestplates are left intact and suppress the bag cape to prevent stacking. Remove any previously worn standalone cape before upgrading if possible. Test old chest equipment on a backup. The removed climate mechanics no longer supply climate benefits. No other independent standalone cape effects were identified in the provided scripts. The Actions & Stuff compatibility subpack and other packs replacing the player, HUD or render controllers may hide the cape or HUD. MineScape and the remaining Jagsby packs were not supplied.

## Evidence and release checklist

Automated checks exercise generated JavaScript with simulated Bedrock objects. They cover mature and immature crop states, a basic Atlas chunk sampled and read before and after simulated storage reload, logical ring migration, cape changes, bag eligibility and legacy suppression. Static checks cover all six slot layouts, item properties, changed JSON, JavaScript parsing, pack UUIDs and archive integrity. See files.txt for every changed or removed pack path.

No Bedrock world or client was run. The official download endpoint returned HTTP 403. Before deployment test the following on a copy.

1. Load and rejoin with content logging enabled. Check both mobile and desktop GUI scales, presets and other add-ons' titles. Verify no old overlays, title leaks or blank icons.
2. Compare old Atlas tiles, travel into unmapped chunks in each dimension, test detailed mode, allow writes to flush, restart and revisit. Check waypoints and normal item pickup.
3. Test melee, enchanting, mining and tree cutting, mature and mixed-age crop plots, sweep damage, automatic drop collection and vanilla head loot.
4. Open old bags with empty and full inventories. Count items, upgrade, swap capes under armor, remove them, die, disconnect during a change and reload. Verify actual armor, visible cape motion, full-set effects and absence of duplication or loss.
5. Check hot and cold biomes, vanilla powder snow, fire, food, drinks, quest credit and mana recovery. Repeat with the full Averoth pack order.

## Rebuild

From the checkout run `npm ci --prefix tools` and `python3 tools/build.py` with Node 24 and Python 3.12. Output goes to dist. The build checks the source digest, formats the original bundled script with pinned esbuild, applies guarded line edits, prunes unused functions, updates resources, runs tests and repacks all three archives. For an upstream update, review the formatted script anchors and data formats before changing the input digest. Keep the cape ordering stable.
