# BR structure -> (site kind, name shown on the atlas). Small common ones (barns, tents, ponds, houses) are left out on purpose.
SITES = {
    "ancient_castle": ("castle", "Ancient Castle"), "ancient_castle_maple": ("castle", "Ancient Castle"), "snow_castle": ("castle", "Snow Castle"),
    "castle_monster_tower": ("monster_tower", "Monster Tower"), "general_monster_tower": ("monster_tower", "Monster Tower"),
    "copper_monster_tower": ("monster_tower", "Copper Monster Tower"), "desert_monster_tower": ("monster_tower", "Desert Monster Tower"),
    "snowy_tower": ("monster_tower", "Snowy Tower"), "small_snowy_tower": ("monster_tower", "Snowy Tower"),
    "copper_dungeon": ("dungeon", "Copper Dungeon"), "lava_dungeon": ("dungeon", "Lava Dungeon"), "tuff_dungeon": ("dungeon", "Tuff Dungeon"), "warped_dungeon": ("dungeon", "Warped Dungeon"),
    "spider_dungeon": ("spider_dungeon", "Spider Dungeon"), "iris_tower": ("iris_tower", "Iris Tower"), "crab_shack": ("crab_shack", "Crab Shack"),
    "goblin_camp": ("goblin_camp", "Goblin Camp"), "volcano": ("volcano", "Volcano"), "redwood_sentinel_statue": ("sentinel_statue", "Redwood Sentinel Statue"),
    "crystal_spire": ("crystal_spire", "Crystal Spire"), "soul_warship": ("soul_warship", "Soul Warship"), "gargoyle_manor": ("gargoyle_manor", "Gargoyle Manor"),
    "malgoreth_lair": ("malgoreth_lair", "Malgoreth's Lair"), "wizard_tower": ("wizard_tower", "Wizard Tower"), "witch_hut": ("witch_hut", "Witch Hut"), "igloo": ("igloo", "Igloo"),
    "jungle_temple": ("jungle_temple", "Jungle Temple"), "desert_pyramid": ("desert_temple", "Desert Pyramid"),
    "crystal_canyon_mineshaft": ("mineshaft", "Crystal Mineshaft"), "jungle_mineshaft": ("mineshaft", "Jungle Mineshaft"),
    **{f"rail_mine_{w}": ("mineshaft", "Rail Mine") for w in "acacia birch cherry desert frost maple mesa oak pale_oak redwood spruce".split()},
    **{f"{s}_ships": ("pirate_ship", "Pirate Ship") for s in "tiny small medium large huge galleon".split()},
    "copper_waypoint": ("waypoint", "Copper Waypoint"), "copper_waypoint_desert": ("waypoint", "Copper Waypoint"),
    **{s: ("waypoint", "Steel Waypoint") for s in ("steel_waypoint", "steel_waypoint_mid", "steel_waypoint_high")},
    "obsidian_waypoint": ("waypoint", "Obsidian Waypoint"), "soulsand_valley_obsidian_waypoint": ("waypoint", "Obsidian Waypoint"),
}
