"""Every quest in Jagsby's Brewbook. build.py turns this into the script's table.

q(id, name, text, needs, xp, icon)
  needs: one need or a list. A need is (label, keys) or (label, keys, at_least). A quest is done when all needs are met.
  keys:  i: item in the inventory   k: kill   b: biome   s: BR structure   d: dimension
         m: message from MineScape   e: something BR itself sees happen
"""
E, N, H, B = 25, 75, 200, 500
COLORS = "white orange magenta light_blue yellow lime pink gray light_gray cyan purple blue brown green red black".split()
BR, MM, NE, EE, CF = "i:5fs_br:", "i:mm:", "i:jagsby_nether:", "i:panascais_end:", "i:sgs_farm:"
V = "i:minecraft:"
def each(fmt, words): return [fmt.format(w) for w in (words.split() if isinstance(words, str) else words)]
def armour(prefix, label):
    return [(f"{label} {p.title()}", f"{prefix}_{p}") for p in ("helmet", "chestplate", "leggings", "boots")]
def lvl(skill, n): return [(f"{skill.title()} level {n}", f"m:lvl:{skill}:{n}")]
def crop(label, cid): return (label, [f"m:dex:farming:sgs_farm:{cid}", f"{CF}{cid}"])
def cast(sid): return f"e:cast:{sid}"
def kill(*ids): return [f"k:{i}" for i in ids]
CH = []
def chapter(title, color): CH.append({"title": title, "color": color, "quests": []})
def q(qid, name, text, needs=None, xp=N, icon=None, goal=None):  # goal: plain words when the name is themed
    needs = [] if needs is None else needs if isinstance(needs, list) and needs and isinstance(needs[0], tuple) else [needs] if isinstance(needs, tuple) else [(goal or name, needs)]
    CH[-1]["quests"].append({"id": qid, "name": name, "text": text, "needs": needs, "xp": xp, "icon": icon})

RINGS = "health greed gluttony experience mana magnetism pharaohs_curse excavation frostbite lava thirst".split()
RUNES = "beasts blades decay earth eternity flame frost growth knowledge light shadows shields souls storms tides venom void".split()
SPELLS = [("mm:"+n.lower().replace(" ",""), n) for n in "Burst,Cluster,Hellfire,Hurricane,Icicle,Meteor,Quake,Shadow,Snowball,Spark,Thunderbolt,Toxic,Bolt,Cauterise,Chilling,Cloud Surf,Dash,Entangle,Glaciate,Guardian,Imprison,Launch,Overclock,Overheat,Purify,Retrieval,Roots,Siphoning,Snowflake,Supersonic,Swap,Teleport,Terraform".split(",")] \
       + [("5fs_br:"+n.lower().replace(" ","_"), n) for n in "Bladeworks,Blazing Inferno,Chain Lightning,Exhaustion,Hailstorm,Mysteries,Raging Fury,Bunkering,Destruction,Ghastly Shackles,Repositioning,Sight,Transformation,Trickery,Voidwalking".split(",")]
DESIGNS = "alter ancient arcane chilling commander curse howl magistrate shifting spine twilight twisted walker ware".split()
ELEMENTS = "air earth electric fire ice mana".split()
TOMES = each("i:passiveskills:soul_vessel_{}", [str(i) for i in range(8)])

# ---------------------------------------------------------------- 1
chapter("The Kindling", "5")
q("start_welcome", "Light the Fire", "This book guides you through the whole realm. Each bookmark is a chapter. Finish a quest, then come back here to claim it.", None, E, "textures/items/misc/quest_book")
q("start_wood", "Gather the Kindling", "Chop down a tree. Everything starts here.", each("i:minecraft:{}_log", "oak spruce birch jungle acacia dark_oak mangrove cherry pale_oak") + each(BR + "{}_log", "maple redwood palm baobab petrified") + [V+"crimson_stem", V+"warped_stem"], E, "textures/ui/quest_block_renders/oak_log", goal="Get Wood")
q("start_stone", "Stone Pickaxe", "Stone lets you mine copper.", V+"stone_pickaxe", E)
q("start_charcoal", "Feed the Flames", "Smelt a log in a furnace. You need charcoal for the Tome.", V+"charcoal", E, "textures/items/charcoal", goal="Smelt Charcoal")
q("start_tome", "Craft the Tome", "The Tome holds your skills and your relics. Craft it with a stick, charcoal and leather.\n\nYou also get your Accessory Bag here.", TOMES + ["i:passiveskills:skill_journal"], E)
q("start_open_tome", "Open the Tome", "Use the Tome to see all 17 skills. Keep it in your offhand.", "m:tome", E, "i:passiveskills:soul_vessel_0")
q("start_level", "First Simmer", "Mine, chop, farm or fight. Everything you do trains a skill.", ("Level 10 in any skill", "m:lvl:any:10"), E, "textures/items/experience_bottle")
q("start_sleeping_bag", "Sleeping Bag", "Sleep anywhere without moving your spawn. Craft it with two carpets of one color and string.", each(BR+"{}_sleeping_bag", COLORS), E)
q("start_copper", "Copper Pickaxe", "You need copper or better to mine iron.", V+"copper_pickaxe", E, "textures/items/copper_pickaxe")
q("start_iron", "Smelt Iron", "Smelt raw iron in a furnace.", V+"iron_ingot", E)
q("start_iron_armour", "Iron Armor", "Every piece takes Worn Hide, which is smelted leather.", armour(V+"iron", "Iron"), N)
q("start_backpack", "Small Backpack", "More room to carry things. Craft it with eight Worn Hide around a chest.", each(BR+"{}_backpack", "small medium large"), E)
q("start_glider", "Glider", "Jump off something high and glide. Craft it with five wool, two string and a stick.", each(BR+"glider_{}", COLORS), E)
q("start_atlas", "Atlas", "A map that fills itself in as you explore. Craft it with a book, an empty map and a compass.", BR+"atlas", E)
q("start_forge", "Forge", "Mixes two metals into a stronger one. Craft it with a blast furnace, two Compact Iron Ingots, three Compact Coal and three smooth stone.", BR+"forge", N, "textures/ui/quest_block_renders/forge")
q("start_steel", "Steel Ingot", "Put Compact Copper and Compact Iron in the Forge.", BR+"steel_ingot", N)
q("start_steel_pickaxe", "Steel Pickaxe", "You need steel or better to mine diamonds and deepslate.", BR+"steel_pickaxe", N)
q("start_path", "Pick Your Poison", "The basics are done. Every other bookmark is open to you, in any order you like.", ("Own a Steel Pickaxe", BR+"steel_pickaxe"), E, "textures/items/compass_item")
q("perk_woodcutting_76", "No Table Needed", "Woodworking, a Woodcutting perk. Craft basic wooden parts straight from your inventory.\n\nThis one is far off. Come back to it later.", lvl("woodcutting", 76), B, "textures/ui/skills/woodcutting")

# ---------------------------------------------------------------- 2
chapter("The Iron Pot", "6")
def smelter(kind): return each(BR + kind + "_{}", "furnace blast_furnace smoker")
q("gear_copper_furnace", "Copper Furnace", "Faster than a stone furnace. The blast furnace and smoker versions count too.", smelter("copper"), E)
q("gear_slingshot", "Slingshot", "A cheap ranged weapon. Craft it with three sticks and string.", BR+"slingshot", E)
q("gear_halberd", "Halberd", "A long weapon from Myths and Magic. Four of any metal and three sticks.", each(MM+"{}_halberd", "wooden stone copper iron golden diamond azsilva netherite"), E, "i:mm:iron_halberd")
q("gear_jeweling", "Jeweling Station", "Where rings and talismans are made. Craft it with four gold ingots and two emeralds.", BR+"jeweling_station", N, "textures/ui/quest_block_renders/jeweling_station")
q("gear_ring", "A Ring for the Stirring Hand", "Craft a Ring Band, then a Rusted Ring at the Jeweling Station. Put it in your Accessory Bag.", [f"{BR}{t}_ring_of_{r}" for t in "rusted cracked worn chipped pristine".split() for r in RINGS], N, "i:5fs_br:rusted_ring_of_health", goal="First Ring")
q("gear_bag", "A Bigger Pouch", "Common Bag Upgrades are found in chests. Each better bag opens another slot.", each(BR+"{}_bag_upgrade", "common uncommon rare epic mythical"), N, goal="First Bag Upgrade")
q("gear_steel_armour", "Steel Armor", "Takes Tough Hide, which is smelted Moose Hide.", armour(BR+"steel", "Steel"), H)
q("gear_mob_net", "Mob Net", "Catches small creatures. Craft it with three Redwood Sticks and three string.", BR+"mob_net", N)
q("gear_azsilva_tool", "Azsilva Weapon or Tool", "Azsilva Ore is deep underground.", each(MM+"azsilva_{}", "axe halberd hoe pickaxe shovel spear sword"), N)
q("gear_azsilva_armour", "Azsilva Armor", "Early mage armor. Each piece speeds up your mana.", armour(MM+"azsilva", "Azsilva"), H)
q("gear_longshot", "Longshot", "A grappling hook that uses arrows. Twisted Cord drops from Mymiks in Sanctuaries and Dyzgises in Polar Dungeons.", MM+"longshot", H)
q("gear_diamond_pickaxe", "Diamond Pickaxe", "Needed for the Crystal Canyons and for obsidian. Craft it with three diamonds and two Steel Rods.", V+"diamond_pickaxe", N)
q("gear_diamond_armour", "Diamond Armor", "Takes Hardened Hide, which is smelted Shark Hide.", armour(V+"diamond", "Diamond"), H)
q("gear_cape", "Equip a Cape", "Put a cape in your Accessory Bag. The cape slot opens with a Rare bag.", "e:equip:cape", N, "i:5fs_br:cape_of_tree")
q("gear_builder_wand", "Builder Wand", "Places whole rows of blocks. Craft it with a Sky Star Fragment, a diamond and a Steel Rod.", BR+"builder_wand", N)
q("gear_crystal_pickaxe", "Crystalline Pickaxe", "Needed to mine meteorite.", BR+"crystalline_pickaxe", N)
q("gear_crystal_armour", "Crystalline Armor", "Made from the metal of the Crystal Canyons and Hardened Hide.", armour(BR+"crystalline", "Crystalline"), H)
q("gear_crystal_furnace", "Crystalline Furnace", "Takes four Crystalline Ingots and four Sulfur Ingots. The blast furnace and smoker versions count too.", smelter("crystalline"), N)
q("gear_shears", "Crystalline Shears", "Craft them with two Crystalline Ingots.", BR+"crystalline_shears", E)
q("gear_chisel", "Crystalline Chisel", "Craft it with a Crystalline Ingot and a Steel Rod.", BR+"crystalline_chisel", E)
q("gear_shrink", "Shrinkify Wand", "Makes things small. Craft it with an amethyst shard, a Crystalline Ingot and a Steel Rod.", BR+"shrinkify_wand", N)
q("gear_grinder", "Ore Grinder", "Grinds ore into dust, so you get more from every ore.", BR+"ore_grinder", N)
q("gear_worn_ring", "Worn Ring", "Upgrade a ring twice at the Jeweling Station. Any Worn, Chipped or Pristine ring counts.", [f"{BR}{t}_ring_of_{r}" for t in "worn chipped pristine".split() for r in RINGS], H, "i:5fs_br:worn_ring_of_health")
q("gear_smithing", "Careful Strikes", "Careful Strikes, your first Smithing perk. Half the time, an anvil you use takes no damage.", lvl("smithing", 46), H, "textures/ui/quest_block_renders/forge")
q("gear_obsidian_pickaxe", "Obsidian Pickaxe", "Needed to mine most Nether blocks. Diamond is not enough.", BR+"obsidian_pickaxe", N)
q("gear_torch_wand", "Torch Wand", "Uses mana to light things up. Craft it with a Bottle o' Mana, a stick and a torch.", BR+"torch_wand", N)
q("gear_netherite_pickaxe", "Netherite Pickaxe", "Needed to mine cobalt in the brimstone deep in the Nether.", V+"netherite_pickaxe", H)
q("gear_netherite_armour", "Netherite Armor", "Upgrade diamond armor at a smithing table.", armour(V+"netherite", "Netherite"), H)
q("gear_cobalt_pickaxe", "Cobalt Pickaxe", "Needed to mine End blocks. Get this before you leave for the End.", BR+"cobalt_pickaxe", H)
q("gear_adv_table", "The Potsmith's Bench", "The Advanced Smithing Table is where Meteorite gear is made. It takes four Cobalt Ingots, four Obsidian Ingots and a smithing table.", BR+"advanced_smithing_table", H, goal="Advanced Smithing Table")
q("gear_talisman", "Equip a Talisman", "Put a talisman in your Accessory Bag. The talisman slot opens with an Epic bag.", "e:equip:talisman_0", H, "i:5fs_br:talisman_of_healing")
q("gear_meteorite_armour", "Meteorite Armor", "Upgrade Crystalline armor at the Advanced Smithing Table with a Meteorite Upgrade and a Compact Meteorite Ingot.", armour(BR+"meteorite", "Meteorite"), H)
q("gear_wrench", "Spawner Wrench", "Picks up a monster spawner so you can move it. Costs eight Meteorite Ingots.", BR+"spawner_wrench", H)
q("gear_shulker_armour", "Shulker Armor", "Made from shulker shells.", armour(EE+"shulker", "Shulker"), H, "textures/items/shulker_shell")
q("gear_ametrine_armour", "Ametrine Armor", "Made from the crystals of the Gilded Ridge.", armour(EE+"ametrine", "Ametrine"), H, "textures/items/amethyst_shard")
q("gear_enderite_armour", "Enderite Armor", "Made from Eternal Debris.", armour(EE+"enderite", "Enderite"), H, "textures/items/netherite_chestplate")
q("gear_dragonite_furnace", "Dragonite Furnace", "The fastest furnace there is. The blast furnace and smoker versions count too.", smelter("dragonite"), H)
q("gear_magic_anvil", "Magical Anvil", "Repairs gear with Ancient Bark and the Hymn of Renewal. Takes Dragonite Nuggets, Dragon Scales, a Meteorite Ingot and a Bottle o' Mana.", BR+"magical_anvil", H)
q("gear_dragonite_armour", "Dragonite Armor", "Takes Ironclad Hide and a drop from each of the three Tyrants.", armour(BR+"dragonite", "Dragonite"), B)
q("gear_aetherium_armour", "Aetherium Armor", "The best mage armor. Each piece needs an Arcane Heart, which takes Malzareth's Withered Heart.", armour(MM+"awakened_azsilva", "Aetherium"), B)
q("gear_requiem_armour", "The Unbreakable Pot", "The best armor in the realm. Every piece takes a Triarch Sigil, an Abyssal Crest and a Nether Star.", [(f"Requiem {p.title()}", [f"{MM}demon_{p}", f"{MM}bound_demon_{p}"]) for p in ("helmet","chestplate","leggings","boots")], B)
q("perk_smithing_74", "An Edge to Boast About", "Sharpened Edge, a Smithing perk. Crouch and use a grindstone with a sword in hand to sharpen its next 40 hits.", lvl("smithing", 74), B, "textures/ui/skills/smithing")
q("perk_mining_83", "Find the Rhythm", "Miner's Rhythm, a Mining perk. Break ten blocks in a row quickly and you mine faster for a while.", lvl("mining", 83), B, "textures/ui/skills/mining")

# ---------------------------------------------------------------- 3
chapter("The Ingredients", "g")
POT = "m:station:pot"; 
q("farm_wild", "A Pinch of Wild Seed", "Break grass, tall grass or ferns until wild seeds drop. Each biome has its own.", "e:wild_seed", E, "textures/items/seeds_wheat", goal="Wild Seeds")
q("farm_processor", "Seed Processor", "Turns wild seeds into real crop seeds. Craft or place one.", "e:seed_processor", E, "textures/blocks/composter_side")
q("farm_plains", "Plains Harvest", "Wild seeds from the plains grow these.", [crop("Strawberry","strawberries"),crop("Corn","maize"),crop("Green Cabbage","cabbage_green"),crop("Beef Tomato","tomato_beef"),crop("Cherry","fruit_cherry")], N, "textures/items/wheat")
q("farm_forest", "Forest Harvest", "Wild seeds from the forest grow these.", [crop("Blueberry","blueberries"),crop("Raspberry","raspberries"),crop("Leek","leeks"),crop("Garden Pea","peas_garden"),crop("Green Apple","fruit_apple_green")], N, "textures/items/apple")
q("farm_wetland", "Wetland Harvest", "Wild seeds from swamps and wetlands grow these.", [crop("Rice","rice"),crop("Cucumber","cucumber"),crop("White Onion","onions_white"),crop("Red Grape","grape_red"),crop("Chestnut","fruit_chestnut")], N, "textures/items/sweet_berries")
q("farm_savanna", "Savanna Harvest", "Wild seeds from the savanna grow these.", [crop("Bell Pepper","peppers_bell"),crop("Chili Pepper","peppers_chili"),crop("Peanut","peanuts"),crop("Pineapple","pineapple"),crop("Orange","fruit_orange")], N, "textures/items/carrot")
q("farm_jungle", "Jungle Harvest", "Wild seeds from the jungle grow these.", [crop("Ginger","ginger"),crop("Eggplant","eggplant"),crop("Spinach","spinach"),crop("Passion Fruit","passionfruit"),crop("Avocado","fruit_avocado")], N, "textures/items/melon")
q("farm_taiga", "Taiga Harvest", "Wild seeds from the taiga grow these.", [crop("Broccoli","broccoli"),crop("Garlic","garlic"),crop("Lettuce","lettuce"),crop("Red Onion","onions_red"),crop("Pear","fruit_pear")], N, "textures/items/beetroot")
q("farm_water", "Damp and Mushroomy", "These grow in water or in the dark.", [crop("Lotus","lotus"),crop("Taro","taro"),crop("Water Chestnut","water_chestnut"),crop("Shiitake","shiitake")], N, "textures/blocks/mushroom_brown")
q("farm_level_42", "Gentle Tread", "Gentle Tread, a Farming perk. You no longer trample farmland.", lvl("farming", 42), H, "textures/items/iron_hoe")
q("farm_hen_house", "Hen House", "Collects eggs from chickens nearby. Craft it with planks, wooden slabs and an egg.", "i:jagsby:hen_house", E)
q("farm_apiary", "Apiary Cap", "Goes on top of a beehive and lets you harvest it with ease.", "i:apiary:cap", E, "textures/items/honeycomb")
q("farm_tap", "Maple Tree Tap", "Put it on a maple tree to collect sap. Takes a hopper, Maple Planks and Maple Slabs.", BR+"maple_tree_tap", N)
q("farm_syrup", "Maple Syrup", "Maple syrup is made from the sap your tap collects.", BR+"maple_syrup", E)
q("farm_bonemeal", "Infused Bone Meal", "Grows crops and saplings at once. Craft it with bone meal and sap.", BR+"infused_bonemeal", E)
q("farm_pumpkin", "Giant Pumpkin", "Giant Pumpkins are found and grown in the Redwood Forest.", BR+"giant_pumpkin", N)
q("cook_mill", "Millstone", "Grinds grain into flour. Place one or grind something in it.", ["p:sgs_farm:fun_millstone", CF+"fun_millstone", "m:station:mill"], E, "textures/blocks/grindstone_round")
q("cook_flour", "Bread Flour", "Grind grain in the Millstone.", CF+"flour_bread", E, "textures/items/sugar")
q("cook_board", "Chopping Board", "Goes on a prep table. Most recipes start here.", ["p:sgs_farm:fun_chop_board", CF+"fun_chop_board", "m:station:chop"], E, "textures/items/iron_axe")
q("cook_pot", "Stove with a Pot", "Cook anything in a pot on the stove.", ["p:sgs_farm:fun_stove_pot", CF+"fun_stove_pot", "m:station:pot"], E, "textures/items/cauldron")
q("cook_pan", "Stove with a Pan", "Cook anything in a pan on the stove.", ["p:sgs_farm:fun_stove_pan", CF+"fun_stove_pan", "m:station:pan"], E, "textures/items/beef_cooked")
q("cook_oven", "Stove with an Oven", "Bake anything in an oven on the stove.", ["p:sgs_farm:fun_stove_oven", CF+"fun_stove_oven", "m:station:oven"], E, "textures/blocks/furnace_front_off")
q("cook_press", "Fruit Press", "Presses fruit into juice.", ["p:sgs_farm:fruit_press", CF+"fruit_press", "p:sgs_farm:fruit_press_mb", "m:station:press"], E, "textures/items/bucket_empty")
def dish(qid, name, text, sid, xp, icon): q(qid, name, text, [f"{CF}{sid}", f"m:dex:cooking:cook:sgs_farm:{sid}"], xp, icon)
dish("cook_loaf", "Bread Loaf", "Bake bread dough in the oven.", "bread_loaf", E, "textures/items/bread")
dish("cook_orange_juice", "Orange Juice", "Press oranges in the Fruit Press.", "juice_orange", E, "textures/items/potion_bottle_healthBoost")
dish("cook_jam", "Strawberry Jam", "Boil strawberries in a pot.", "jam_strawberry", E, "textures/items/sweet_berries")
dish("cook_stew", "Beef Stew", "A beef stew, made in a pot.", "stew_beef", N, "textures/items/rabbit_stew")
dish("cook_cheese", "Cheese Wheel", "Made from milk in a pot.", "cheese_wheel", E, "textures/items/bucket_milk")
q("cook_level_40", "Scavenger's Stomach", "Scavenger's Stomach, a Cooking perk. Rotten flesh no longer makes you hungry.", lvl("cooking", 40), H, "textures/items/rotten_flesh")
dish("cook_fish_chips", "Fish and Chips", "Goes well with a day by the water.", "fish_chips", N, "textures/items/fish_cooked")
q("cook_crab", "Dressed Crab", "Baked in the oven.", [f"{CF}crab_dressed", "m:dex:cooking:cook:sgs_farm:crab_dressed"], N, "i:5fs_br:cooked_crab_claw")
q("cook_shark_soup", "Shark Fin Soup", "Cooked Shark Fin, cooked cod, cooked salmon and a bowl.", BR+"shark_fin_soup", N)
dish("cook_carbonara", "Spaghetti Carbonara", "Made in a pan.", "pasta_carbonara", N, "textures/items/beetroot_soup")
dish("cook_pizza", "Pepperoni Pizza", "Baked in the oven.", "pizza_pepperoni", N, "textures/items/pumpkin_pie")
dish("cook_burger", "Beef Burger", "A bun, a cooked patty and the rest.", "burger_beef", N, "textures/items/beef_cooked")
dish("cook_lasagne", "Beef Lasagne", "Baked in the oven.", "lasagne_beef", N, "textures/items/pumpkin_pie")
q("cook_giant_pie", "Giant Pumpkin Pie", "A Giant Pumpkin, four sugar and four eggs.", BR+"giant_pumpkin_pie", N)
q("cook_giant_stew", "Giant Mushroom Stew", "Both giant mushrooms from the Redwood Forest in a Giant Redwood Bowl.", BR+"giant_mushroom_stew", N)
dish("cook_uramaki", "Uramaki", "Sushi, rolled on the Chopping Board.", "uramaki", N, "textures/items/fish_salmon_raw")
dish("cook_sushi_menu", "Sushi Menu", "The Sushi Menu is the biggest dish there is. It pays the most Cooking XP of them all.", "sushi_menu", B, "textures/items/fish_salmon_raw")
CROPS = dict(
 Plains="cauliflower:Cauliflower fruit_cherry:Cherry cabbage_green:Green_Cabbage grape_green:Green_Grape maize:Corn fruit_peach:Peach strawberries:Strawberry swede:Swede tomato_cherry:Cherry_Tomato tomato_beef:Beef_Tomato wasabi:Wasabi zucchini:Zucchini",
 Forest="fruit_apple_green:Green_Apple fruit_apple_pink:Pink_Apple artichoke:Artichoke blackberries:Blackberry blackcurrants:Blackcurrant blueberries:Blueberry melon_cantaloupe:Cantaloupe leeks:Leek peas_garden:Garden_Pea raspberries:Raspberry redcurrants:Redcurrant onions_spring:Spring_Onion",
 Wetland="basil:Basil beans_green:Green_Bean fruit_chestnut:Chestnut cucumber:Cucumber gooseberry:Gooseberry fruit_hazelnut:Hazelnut onions_white:White_Onion grape_red:Red_Grape rhubarb:Rhubarb rice:Rice sweetcorn:Sweetcorn watercress:Watercress",
 Jungle="fruit_avocado:Avocado melon_canary:Canary_Melon cilantro:Cilantro eggplant:Eggplant ginger:Ginger mint:Mint fruit_olive:Olive passionfruit:Passion_Fruit cabbage_red:Red_Cabbage spinach:Spinach yam:Yam",
 Savanna="peppers_bell:Bell_Pepper peppers_chili:Chili_Pepper fennel:Fennel fruit_lemon:Lemon fruit_lime:Lime fruit_orange:Orange parsnip:Parsnip peanuts:Peanut pineapple:Pineapple rosemary:Rosemary summer_squash:Summer_Squash thyme:Thyme",
 Taiga="asparagus:Asparagus broccoli:Broccoli butternut_squash:Butternut_Squash garlic:Garlic lavender:Lavender lettuce:Lettuce pak_choi:Pak_Choi fruit_pear:Pear radish:Radish onions_red:Red_Onion rye:Rye turnip:Turnip")
ALL_CROPS = [(c.split(":")[1].replace("_", " "), c.split(":")[0]) for r in CROPS.values() for c in r.split()]
q("farm_all", "A Taste of Every Season", "Harvest every crop from all six kinds of wild seed.", [crop(n, c) for n, c in ALL_CROPS], B, "textures/items/gold_hoe")
q("farm_level_60", "Green Thumb", "A Farming perk. Crops you harvest plant themselves again.", lvl("farming", 60), B, "textures/items/diamond_hoe")
q("cook_level_61", "Lick the Spoon", "This unlocks Chef's Sample, a Cooking perk: everything you cook also feeds you.", lvl("cooking", 61), B, "textures/items/cake")

# ---------------------------------------------------------------- 4
chapter("Fin and Feather", "2")
def fish(label, fid): return (label, f"m:dex:fishing:minecraft:{fid}")
def breed(label, key): return (label, f"m:breed:{key}")
def tame(key): return f"m:dex:husbandry:husbandry:{key}:tame"
q("fish_rod", "Fishing Rod", "Three sticks and two string.", V+"fishing_rod", E)
q("fish_four", "Four for the Pot", "Fish up one of each.", [fish("Cod","cod"),fish("Salmon","salmon"),fish("Tropical Fish","tropical_fish"),fish("Pufferfish","pufferfish")], N, "textures/items/fish_clownfish_raw")
q("fish_treasure", "Sunken Treasure", "Fish up a bow, enchanted book, rod, name tag, saddle or nautilus shell. Luck of the Sea helps.", each("m:dex:fishing:minecraft:{}", "bow enchanted_book fishing_rod name_tag nautilus_shell saddle"), N, "textures/items/nautilus")
q("fish_shark", "Fin of Shark", "Sharks hunt the Dead Sea and deep oceans. A rod can bring one up as well.", BR+"raw_shark_fin", N, goal="Raw Shark Fin")
q("fish_level_49", "Fisherman's Fortune", "Fisherman's Fortune, a Fishing perk. Some catches pay extra experience.", lvl("fishing", 49), H, "textures/items/fish_salmon_raw")
q("fish_level_73", "Angler's Blessing", "Angler's Blessing, a Fishing perk. Some catches give you Fishing Luck.", lvl("fishing", 73), B, "textures/items/nautilus")
q("farm_breed_four", "Friends, Not Ingredients", "Feed two of each and wait for a baby.", [breed("Cow","cow"),breed("Sheep","sheep"),breed("Pig","pig"),breed("Chicken","chicken")], N, "textures/ui/quest_icons/cow")
q("farm_breed_more", "Too Many for the Pot", "Feed two of each and wait for a baby.", [breed("Goat","goat"),breed("Rabbit","rabbit"),breed("Duck",["duck"][0]),breed("Turkey","turkey")], N, "textures/ui/quest_icons/chicken")
q("farm_feeder", "Animal Feeder", "Fill a Crops & Farms feeder while the right animals are close to it.", "m:feeder", N, "textures/items/wheat")
q("wild_moose", "Moose", "Breed two moose with wheat. They live in the Maple and Redwood Forests.", breed("Breed Moose","5fs_br:moose"), N, "h:moose")
q("wild_deer", "Deer", "Breed two deer with acorns.", breed("Breed Deer","5fs_br:deer"), N, "h:deer")
q("wild_penguin", "Penguins", "Breed two penguins of any kind with cod or salmon.", breed("Breed Penguins","5fs_br:penguin"), N, "h:emperor_penguin")
q("wild_elephant", "Elephants", "Elephants live in the savanna. Breed two with wheat.", breed("Breed Elephants","5fs_br:elephant"), N, "h:elephant")
q("tame_dog", "Dog", "Tame a wolf with bones.", tame("wolf"), E, "textures/ui/quest_icons/wolf_pet")
q("tame_cat", "Cat", "Tame a cat with raw cod or salmon.", tame("cat"), E, "textures/ui/quest_icons/cat")
q("tame_horse", "Horse", "Keep getting on a horse until it accepts you.", tame("horse"), E, "textures/ui/quest_icons/horse")
q("tame_parrot", "Parrot", "Tame a parrot with seeds.", tame("parrot"), N, "textures/ui/quest_icons/parrot")
q("tame_scrubel", "Scrubel", "Give a Scrubel a Water Bottle. It always works.", tame("mm:scrubel"), N, "textures/items/potion_bottle_drinkable")
q("tame_monkey", "Monkey", "Tame a monkey. They live in the jungle and like bananas.", tame("5fs_br:monkey"), N, "h:monkey")
q("tame_ostrich", "Ostrich", "Ostriches live in the savanna. Tame one with seeds or melon slices, then ride it.", tame("5fs_br:ostrich"), N, "h:ostrich")
q("tame_leaflet", "Maple Leaflet", "Give one Golden Sap in the Maple Forest.", tame("5fs_br:maple_leaflet"), N, "textures/ui/quest_icons/maple_leaflet")
q("tame_slime", "Crystalline Slime", "Give a small Crystalline Slime a Crystalline Shard.", tame("5fs_br:crystalline_slime"), N, "i:5fs_br:crystalline_slime_ball")
q("tame_surfer", "Surfer", "Give a Surfer Raw Shark Fin until it trusts you. It is the fastest ride on water.", tame("5fs_br:surfer"), H, "h:surfer")
q("tame_wisp", "Magma Wisp", "Give a Magma Wisp a Magma Shard. They live in the Volcano.", tame("5fs_br:magma_wisp"), N, "textures/ui/quest_icons/magma_wisp")
q("animal_level_63", "Bountiful Breeding", "Bountiful Breeding, a Husbandry perk. Some animals have twins.", lvl("husbandry", 63), B, "textures/items/egg")
q("animal_golem", "Meteorite Golem", "Build one like an Iron Golem from four Meteorite Blocks and a carved pumpkin, then tame it with a rose bush.", [("Build a Meteorite Golem","e:golem_built"),("Tame it","e:golem_tamed")], B, "textures/ui/quest_icons/meteorite_golem")
q("perk_husbandry_67", "Second Helpings", "Frugal Feeder, a Husbandry perk. Half the time, breeding and taming use no food.", lvl("husbandry", 67), B, "textures/ui/skills/husbandry")

# ---------------------------------------------------------------- 5
chapter("The Bubbling Brew", "d")
q("magic_star", "A Dash of Starlight", "A star can fall for you each night in the Overworld. Follow the pillar of light and catch it.", BR+"sky_star_fragment", N, goal="Falling Star")
q("magic_sky_star", "Sky Star", "Craft one from five fragments and use it. Your maximum mana goes up by five, for good.", "e:sky_star", N, "i:5fs_br:sky_star")
q("magic_rune", "First Rune", "Break a runestone with a steel tool or better. Some mobs and chests have runes too.", each(BR+"rune_of_{}", RUNES), N, "i:5fs_br:rune_of_light")
q("magic_rune_table", "Rune Table", "Where scrolls and spells are made. Takes four obsidian and three amethyst shards.", BR+"rune_table", N)
q("magic_basic_scroll", "Basic Scroll", "Three paper, a feather and an ink sac at the Rune Table.", BR+"basic_scroll", E)
q("magic_hailstorm", "Spellbook of Hailstorm", "A Basic Scroll, a Rune of Frost and a Rune of Storms.", BR+"spell_of_hailstorm", N)
q("magic_cast", "First Bubbles", "Spells cost mana, and books also use runes. Any spell counts.", "e:cast", E, "i:5fs_br:rune_of_storms", goal="Cast a Spell")
q("magic_staff", "Staff", "Sticks and a Sparkling Shard. It holds one spell and wears out with use.", ["i:mm:staff"] + each("i:mm:staff_{}", DESIGNS), N, "i:mm:staff")
q("magic_book", "Spell Book", "A book and three Sparkling Shards. It holds one spell and never wears out.", MM+"spell_book", N)
q("magic_spellcrafter", "Spellcrafter", "Adds, upgrades and repairs spells. Takes three diamonds, three Arcane Deepslate and a Sparkling Crystal.", MM+"orb_ponderer", N)
q("magic_add_spell", "Fill a Staff or Book", "Use the Spellcrafter to put a scroll's spell into a staff or spell book.", [f"i:mm:staff_{e}{d}" for e in ELEMENTS for d in [""] + ["_" + x for x in DESIGNS]] + each("i:mm:{}_spell_book", [i[3:] for i, _ in SPELLS if i.startswith("mm:")]), N, "i:mm:spark_spell_book")
q("magic_upgrade", "Upgrade a Spell", "At the Spellcrafter, with the next scroll and more runes.", "e:spell_upgrade", H, "i:5fs_br:greater_scroll")
q("ench_table", "Enchanting Table", "Needs steel or better to pick up again.", V+"enchanting_table", E, "textures/blocks/enchanting_table_side")
q("ench_item", "Enchant an Item", "Any enchantment from the table.", "m:enchant", E, "textures/items/book_enchanted")
q("ench_level_56", "Enchanter's Boon", "An Enchanting perk. Enchanting sometimes gives you a five minute boost.", lvl("enchanting", 56), H, "textures/items/book_enchanted")
q("potion_mana", "Bottle o' Mana", "Brew Compact Lapis into an Awkward Potion.", BR+"mana_bottle", N)
q("potion_table", "Alchemy Table", "Brews many potions at once. Takes a brewing stand, a copper ingot, a gold ingot and a glass bottle.", "i:jagsby:alchemy_table", N)
q("potion_brew", "Stir Counterclockwise", "Finish any brew at the Alchemy Table.", "e:alchemy", N, "textures/items/potion_bottle_moveSpeed", goal="Brew at the Table")
q("potion_splash", "Splash Potion", "Add gunpowder to any potion.", ["i:minecraft:splash_potion"] + each(BR + "splash_potion_of_{}", "blindness conduit_power decay gigantify shrinkify") + [f"{MM}booze_potion_{x}_splash" for x in "blindness fireresistance fragile haste invisibility jumpboost metallurgy nightvision reduction regeneration slowfalling speed waterbreathing".split()], E, "textures/items/potion_bottle_splash_heal")
q("potion_pouch", "Potion Pouch", "Holds your potions. Takes a bundle, a glass bottle and seven leather.", each("i:jagsby:{}", "potion_pouch potion_pouch_black potion_pouch_white"), N)
q("potion_size", "One Sip Bigger, One Sip Smaller", "Brewed from the giant mushrooms of the Redwood Forest.", [("Potion of Shrinkify", BR+"potion_of_shrinkify"),("Potion of Gigantify", BR+"potion_of_gigantify")], N, "i:5fs_br:potion_of_gigantify")
q("potion_amethyst", "Amethyst Bottle", "A glass bottle and three amethyst shards. You need it for the Booze.", MM+"amethyst_bottle", E)
q("potion_booze", "Booze Potion", "Feed the Booze in a Coven Ruin four ingredients, then use an Amethyst Bottle on it.", "e:booze", H, "i:mm:booze_potion_haste")
q("potion_level_48", "Quick Quaff", "Quick Quaff, an Alchemy perk. You drink potions at once.", lvl("alchemy", 48), H, "textures/items/potion_bottle_moveSpeed")
q("spell_repositioning", "Repositioning", "An Enchanted Scroll, a Rune of Void and a Rune of Eternity.", BR+"spell_of_repositioning", N)
q("spell_lightning", "Chain Lightning", "A Greater Scroll, a Rune of Storms and a Rune of Shields.", BR+"spell_of_chain_lightning", H)
q("spell_inferno", "Blazing Inferno", "An Ancient Scroll, a Rune of Flame and a Rune of Decay. The scroll takes meteorite.", BR+"spell_of_blazing_inferno", H)
q("spell_mysteries", "Mysteries", "A Mythic Scroll and four runes. The scroll takes dragonite and cobalt.", BR+"spell_of_mysteries", B)
q("magic_amulet", "Amulet", "Hold it in your offhand. Amulet Cores are found in Sanctuaries, Sparkling Towers and Polar Dungeons.", each(MM+"{}_amulet", "sparkling blazing shivering altered resonance"), H, "i:mm:sparkling_amulet")
q("magic_mask", "Elemental Mask", "Makes one element stronger. Each takes a Sparkling Crystal and string.", each(MM+"{}_mask", "ember frost breeze boulder thunder"), H, "i:mm:ember_mask")
q("magic_rift", "Arcane Rift", "Opens a rift that sends you into the sky unharmed.", BR+"arcane_rift", N)
q("magic_mana_50", "50 Mana", "Use Sky Stars until your maximum mana is 50.", ("50 maximum mana", "e:mana:50"), H, "i:5fs_br:sky_star")
q("magic_mana_100", "Boiling Over", "The most Sky Stars can give you.", ("100 maximum mana", "e:mana:100"), B, "i:5fs_br:sky_star")
q("magic_level_47", "Runic Thrift", "Runic Thrift, a Magic perk. One book cast in four keeps its runes.", lvl("magic", 47), B, "i:5fs_br:rune_of_light")
q("ench_level_85", "Arcane Surge", "Arcane Surge, an Enchanting perk. Some enchantments go past their normal limit.", lvl("enchanting", 85), B, "textures/items/book_enchanted")
q("potion_level_84", "Dual Infusion", "Dual Infusion, an Alchemy perk. Add a second effect to a finished potion.", lvl("alchemy", 84), B, "textures/items/potion_bottle_healthBoost")
q("magic_archmage", "Archmage", "Cast every spell there is.", [(n, [cast(i), f"m:dex:magic:{i}"]) for i, n in SPELLS], B, "i:5fs_br:rune_of_knowledge")

# ---------------------------------------------------------------- 6
chapter("The Dark Dregs", "c")
HUNT = "Marked Blooded Accursed Dreadbound Infernal".split()
def hunt(i, text, xp): q(f"slay_hunt_{i}", f"{HUNT[i]} Hunt" if i else "Something Stirs Below", text, (f"Finish a {HUNT[i]} Hunt" if HUNT[i][0] not in "AI" else f"Finish an {HUNT[i]} Hunt", f"m:hunt:{i}"), xp, f"textures/ui/hunts/{HUNT[i].lower()}")
q("slay_reliquary", "Slayer's Reliquary", "Gives you Hunts and spends your Slayer Marks. Takes an enchanting table, a wither skull, a book, crying obsidian and chains.", "i:pskills:slayers_reliquary", N, "textures/items/nether_star")
hunt(0, "The easiest kind. Pick one at your Reliquary.", N)
hunt(1, "Opens once your Reliquary is Stirring.", N)
q("slay_vault", "Open the Vault", "Every Hunt you finish feeds your Reliquary. At Blooded it opens the Vault.", ("Raise a Reliquary to Blooded", "m:reliquary:2"), H, "textures/ui/reliquary/vault")
q("slay_buy", "Spend Your Marks", "What the Vault sells depends on how far from the center your Reliquary stands.", ("Buy something from the Vault", "m:vault"), N, "textures/ui/reliquary/vault")
hunt(2, "Opens at Blooded. You break spawners for these.", H)
hunt(3, "Opens at Hallowed.", H)
hunt(4, "Opens at Exalted. Ravagers and bosses.", B)
q("slay_exalted", "Exalted Reliquary", "The highest a Reliquary goes.", ("Raise a Reliquary to Exalted", "m:reliquary:4"), B, "textures/ui/hunts/infernal")
q("slay_level_54", "Slayer's Ward", "Slayer's Ward, your first Slayer perk.", lvl("slayer", 54), H, "textures/items/iron_sword")
ZONES = [("Borderlands","2,400"),("Wildlands","6,000"),("Dreadlands","11,200"),("Blightlands","18,400"),("Blackreach","28,000")]
for i, (z, far) in enumerate(ZONES, 1):
    q(f"slay_zone_{i}", z, f"Starts {far} blocks from the center. Place a Reliquary there and finish a Hunt from it. Mobs are stronger this far out.", (f"Finish a Hunt in the {z}", f"m:zone:{i}"), [N,H,H,B,B][i-1], "textures/items/compass_item")
q("relic_first", "Found at the Bottom", "Relics are strong items for your Tome. Breaking spawners and finishing Hunts can bring one out.", ("Discover a relic", "m:relics:1"), N, "i:passiveskills:relic_saints_splinter")
q("relic_level", "It Hungers", "Hold a relic and give it the material it asks for.", ("Level up a relic", "m:relic_level:2"), N, "i:passiveskills:relic_stormglass_vial")
q("relic_max", "Level Six", "Keep feeding one relic. Level six is as far as that takes it.", ("Get a relic to level 6", "m:relic_level:6"), H, "i:passiveskills:relic_wardens_eye")
q("relic_whispered", "Whispered Cache", "Sold by a Vault in the Dreadlands for 5,000 Marks.", ("Buy a Whispered Cache", "m:cache:whispered"), H, "i:passiveskills:relic_tallow_whisper")
q("relic_bloodmarked", "Bloodmarked Cache", "Sold by a Vault in the Blightlands for 8,000 Marks.", ("Buy a Bloodmarked Cache", "m:cache:bloodmarked"), B, "i:passiveskills:relic_bloodroot_sigil")
q("relic_offering", "The Offering", "Sold by a Vault in Blackreach for 15,000 Marks.", ("Buy The Offering", "m:cache:offering"), B, "i:passiveskills:relic_harbor_tithe")
q("relic_ember", "Last Ember", "Sold by a Vault in the Borderlands of the Nether.", ("Discover the Last Ember", "m:relic:last_ember"), H, "i:passiveskills:relic_last_ember")
q("relic_horizon", "Idol of the Last Horizon", "Sold by a Vault in the Borderlands of the End.", ("Discover the Idol of the Last Horizon", "m:relic:idol_of_the_last_horizon"), H, "i:passiveskills:relic_idol_of_the_last_horizon")
q("relic_core", "Resonant Core", "Sold by a Vault in the Wildlands. It takes a level six relic further.", "i:pskills:resonant_core", H)
q("relic_mythic", "Mythic Relic", "Use a Resonant Core on a level six relic in your inventory.", ("Make a relic Mythic", "m:mythic"), B, "i:pskills:resonant_core")
q("relic_thirty", "Scrape the Pot Clean", "There are more than sixty relics to find.", ("Discover 30 different relics", "m:relics:30"), B, "i:passiveskills:relic_runescarred_carapace")
q("fame_title", "Equip a Title", "Pick one under Titles in your Tome.", ("Equip any title", "m:title"), E, "textures/items/name_tag")
for t, n, xp in (("Hero",400,N),("Nephalem",950,H),("Godslayer",1450,B)):
    q(f"fame_{t.lower()}", t, "The level of all your skills added together.", (f"Total level {n:,}", f"m:total:{n}"), xp, "textures/items/experience_bottle")
q("fame_scapedex", "Complete a Scapedex", "Every skill has a list of things to find. Finish one and earn its title.", ("Complete any skill's Scapedex", "m:scapedex"), B, "textures/items/book_writable")
q("fame_lectern", "Chronicle Lectern", "Shows the current season. Takes a lectern and cobblestone.", "i:pskills:chronicle_lectern", E, "textures/blocks/lectern_front")
q("alter_key", "Altered Key", "Opens the Alterrealm. Craft it, or find one in a cult lair in the forest.", MM+"altered_key", H)
q("alter_unobtanium", "Unobtanium Ingot", "Only found in the Alterrealm and with its cult.", MM+"unobtanium_ingot", N)
q("alter_beast", "Alterbeast", "The Alterrealm is full of Alterbeasts.", ("Defeat an Alterbeast", kill("mm:alterbeast")), N, "i:mm:terragna_residue")
q("alter_residue", "Terragna Residue", "Used in the Arcane Heart and the Unobtanium Clock.", MM+"terragna_residue", N)
q("alter_clock", "Unobtanium Clock", "Three Unobtanium Ingots, redstone and Terragna Residue.", MM+"unobtanium_clock", H)
q("alter_transporter", "Unobtanium Transporter", "Six Unobtanium Ingots, two redstone and an Ender Pearl.", MM+"unobtanium_transporter", H)
q("alter_revoid", "The Revoid", "The Revoid is the master of the Alterrealm.", ("Defeat the Revoid", kill("mm:revoid")), B, "i:mm:altered_reality")
q("perk_slayer_68", "They Can't Hide", "Hunter's Instinct, a Slayer perk. A kill makes other hostile mobs nearby glow.", lvl("slayer", 68), B, "textures/ui/skills/slayer")

# ---------------------------------------------------------------- 7
chapter("The Ladle", "9")
q("town_soon", "Coming Later", "This chapter is still being written. It will cover towns, villagers and trading.", ("Not available yet", "never"), 0, "textures/items/emerald")

# ---------------------------------------------------------------- 8
chapter("The Overworld", "a")
q("over_balloon", "Hot Air Balloon", "Fly without landing. Coal keeps it in the air.", each(BR+"{}_air_balloon", COLORS), N, "i:5fs_br:red_air_balloon")
q("over_waypoint", "Copper Waypoint", "Teleports you between waypoints. Takes seven copper ingots, a Bottle o' Mana and an Ender Pearl.", BR+"copper_waypoint", N)
q("over_maple", "Maple Forest", "Red trees, deer, moose and Maple Spirits.", ("Find the Maple Forest","b:maple_forest"), E, "i:5fs_br:maple_sapling")
q("over_maple_event", "Maple Event", "Feed squirrels acorns until one drops a Lucky Acorn, then eat it in the Maple Forest.", "e:maple_event", N, "i:5fs_br:lucky_acorn")
q("over_redwood", "Redwood Forest", "Giant trees and giant food.", ("Find the Redwood Forest",["b:redwood_taiga_mutated","b:redwood_taiga_hills_mutated"]), E, "i:5fs_br:redwood_sapling")
q("over_savanna", "Savanna Wetlands", "Warm, wet and full of wildlife.", ("Find the Savanna Wetlands","b:savanna_wetlands"), E, "i:5fs_br:baobab_sapling")
q("over_twisted", "Twisted Woods", "Not everything here is a tree.", ("Find the Twisted Woods","b:twisted_woods"), E, "i:mm:twisted_cord")
q("over_dead_sea", "Dead Sea", "The Dead Sea has sharks, mines and pirates. Swim carefully.", ("Find the Dead Sea","b:cold_ocean"), E, "i:5fs_br:shark_tooth")
q("over_volcano", "Volcano", "Malgoreth's Key waits in the Volcano's main cave.", ("Find the Volcano","b:volcano"), E, "i:5fs_br:magma_shard")
q("over_canyons", "Crystal Canyons", "Bring a Diamond Pickaxe. Nothing weaker works here.", ("Find the Crystal Canyons","b:crystal_canyons"), E, "i:5fs_br:raw_crystalline")
q("over_azsilva", "Azsilva Ingot", "Azsilva Ore is deep underground anywhere in the Overworld.", MM+"azsilva_ingot", E)
q("over_sparkling", "Sparkling Crystal", "Nine Sparkling Shards. The ore is found at the very bottom of the world.", MM+"sparkling_crystal", N)
q("over_crystal", "Crystalline Ingot", "Mine Crystalline Ore in the Crystal Canyons and smelt it.", BR+"crystalline_ingot", N)
def place(qid, name, text, key, icon, xp=N): q(qid, name, text, ("Find it", "s:"+key), xp, icon)
place("place_crab", "Crab Shack", "A small hut on the beach.", "crab_shack", "i:5fs_br:crab_claw", E)
place("place_wizard", "Wizard Tower", "Look for runes and scrolls inside.", "wizard_tower", "i:5fs_br:wizard_hat")
place("place_castle", "Ancient Castle", "A ruin with plenty still in it.", "ancient_castle", "textures/blocks/stonebrick_mossy")
place("place_mine", "Rail Mine", "Old mines with vaults and loot.", "rail_mine", "textures/items/minecart_normal")
place("place_maze", "Plains Maze", "A maze out on the plains.", "plains_maze", "textures/items/map_empty")
place("place_treehouse", "Maple Treehouse", "A house in the trees of the Maple Forest.", "maple_treehouse", "i:5fs_br:maple_sapling")
place("place_snow_castle", "Snow Castle", "Frostfangs guard it.", "snow_castle", "i:5fs_br:frostfang_fang")
place("place_spider", "Spider Dungeon", "Bring a sword and milk.", "spider_dungeon", "textures/items/spider_eye")
place("place_warped", "Warped Dungeon", "A small dungeon with a warped theme.", "warped_dungeon", "textures/items/ender_pearl")
q("over_goblin", "Goblins", "Goblins live in jungle camps and collect emeralds.", ("Defeat a Goblin", kill("5fs_br:goblin","5fs_br:dart_goblin")), N, "h:goblin")
q("over_pirate", "Pirates", "Pirates sail the Dead Sea and the oceans.", ("Defeat a Pirate Raider", kill("5fs_br:pirate_raider")), N, "h:pirate_raider")
q("over_cloud", "Above the Clouds", "Cloud islands float over forests. Fly up and take a piece.", ("Get a Cloud Block", each(BR+"{}", "cloud_block angel_cloud_block")), N, "i:5fs_br:cloud_block")
q("over_frostfang", "Frostfang", "It sits still until you come close.", ("Defeat a Frostfang", kill("5fs_br:frostfang")), N, "i:5fs_br:frostfang_fang")
q("over_mymik", "Mymik", "They hide in Sanctuaries. Look for those in the desert.", ("Defeat a Mymik", kill("mm:mymik")), N, "textures/blocks/chest_front")
q("over_statue", "Sacred Statue", "Some of the statues in a Sanctuary are alive.", ("Defeat a Sacred Statue", kill("mm:sacred_statue")), H, "i:mm:sanctuary_key")
q("over_dyzgise", "Dyzgise", "Found in Polar Dungeons. Look for those in cold oceans.", ("Defeat a Dyzgise", kill("mm:dyzgise")), N, "i:mm:polar_trial_key")
q("over_thunderbird", "Thunderbird Feather", "Thunderbirds only fly during thunderstorms. You need this feather to summon Iris.", BR+"thunderbird_feather", H)
q("over_phoenix", "Phoenix Feather", "Phoenixes are rare and live in the desert. You need this feather to summon Iris.", BR+"phoenix_feather", H)
q("boss_captain", "Pirate Captain", "Found on the bigger pirate ships. Bring steel or diamond armor. He drops the Captain's Oath.", ("Defeat the Pirate Captain", kill("5fs_br:pirate_captain")), B, "textures/ui/quest_icons/pirate_captain")
q("boss_sentinel", "Redwood Sentinel", "Waits at a statue in the Redwood Forest. Bring steel or diamond armor. It drops Elder Sap.", ("Defeat the Redwood Sentinel", kill("5fs_br:redwood_sentinel")), B, "textures/ui/quest_icons/redwood_sentinel")
q("over_bark", "Ancient Bark", "Dropped by the Redwood Sentinel. It fully repairs a piece of gear, up to three times.", BR+"ancient_bark", N)
q("over_meteor", "Meteorite Scrap", "Meteors fall at night once the Captain or the Sentinel is beaten. Mine one with a Crystalline Pickaxe and smelt it.", BR+"meteorite_scrap", N)
q("over_meteorite", "Meteorite Ingot", "Two Meteorite Scrap, a netherite scrap and a Crystalline Ingot.", BR+"meteorite_ingot", H)
q("boss_sekhmar", "Sekhmar, Tyrant of Dust", "Deep inside the Desert Pyramid. Bring enchanted netherite.", ("Defeat Sekhmar", kill("5fs_br:mummified_pharaoh")), B, "textures/ui/quest_icons/mummified_pharaoh")
q("boss_ombari", "Ombari", "Waits in the Jungle Mineshaft. Bring Ametrine, Enderite or Aetherium.", ("Defeat Ombari", kill("5fs_br:ombari")), B, "textures/ui/quest_icons/ombari")
q("boss_vharzul", "Vharzul, Tyrant of Madness", "Waits in the Crystal Mineshaft. Bring Ametrine, Enderite or Aetherium with the best enchantments.", ("Defeat Vharzul", kill("5fs_br:crystalline_berserker")), B, "textures/ui/quest_icons/crystalline_berserker")
q("over_sigil", "Triarch Sigil", "One drop from each Tyrant, joined into one.", BR+"triarch_sigil", B)
q("perk_excavation_78", "What the Dirt Was Hiding", "Archaeologist, an Excavation perk. Clay and gravel can hide Ancient Debris and Eternal Debris.", lvl("excavation", 78), B, "textures/ui/skills/excavation")
q("perk_martial_81", "Blood Up", "Adrenaline, a Martial perk. Land three hits in a row and you move faster.", lvl("martial", 81), B, "textures/ui/skills/martial")

# ---------------------------------------------------------------- 9
chapter("The Nether", "4")
q("nether_obsidian", "Obsidian Ingot", "Put a Compact Diamond and obsidian in the Forge. You need an Obsidian Pickaxe to mine Nether blocks.", BR+"obsidian_ingot", N)
q("nether_enter", "Into the Nether", "Build a portal and step through.", ("Enter the Nether", "d:nether"), E, "textures/items/flint_and_steel")
q("nether_soul", "Soul Sand Valley", "Blue fire and old bones.", ("Find a Soul Sand Valley", ["b:soulsand_valley","b:soul_sand_valley"]), E, "textures/ui/quest_block_renders/soul_sand")
q("nether_blaze", "Blaze Rod", "Blazes live in Nether Fortresses.", V+"blaze_rod", E)
q("nether_trade", "Nether Trade", "Villagers have settled down here. Trade with one.", ("Trade with a villager in the Nether", "m:trade_in:nether"), N, "textures/items/emerald")
q("nether_debris", "Ancient Debris", "Needs an Obsidian Pickaxe or better.", V+"ancient_debris", N, "textures/ui/quest_block_renders/ancient_debris")
q("nether_netherite", "Netherite Ingot", "Four netherite scrap and four gold ingots.", V+"netherite_ingot", N)
q("nether_cobalt", "Cobalt Ingot", "Mine Brimstone Cobalt Ore with a Netherite Pickaxe, then mix it with Cobalt Alloy in the Forge.", BR+"cobalt_ingot", H)
def ncrop(qid, name, text, block, item, xp=N): q(qid, name, text, ("Harvest it", [f"m:dex:farming:jagsby_nether:{block}", NE+item]), xp, f"i:jagsby_nether:{item}")
ncrop("nether_sorgum", "Sorgum", "Grows on Soul Soil Farmland.", "rye_crop", "rye", E)
ncrop("nether_scarberry", "Scarberries", "Pick them from the bush when they are ripe.", "scarberry_bush", "scarberries", E)
ncrop("nether_polyp", "Polyps", "Bake them for an easy meal.", "polyps", "polyp", E)
q("nether_grollet", "Grollet", "A gourd that grows from a stem.", ("Harvest it", ["m:dex:farming:jagsby_nether:murky_gourd", NE+"murky_gourd"]), N, "i:jagsby_nether:murky_pie")
ncrop("nether_blistered", "Blistered Sorgum", "A rare form of Sorgum that pays ten times the Farming XP.", "blistered_rye_crop", "blistered_rye", H)
def meal(qid, name, text, sid): q(qid, name, f"Doubles your level bonuses for {text} for 20 minutes.", NE+sid, N)
meal("nether_wickspit", "Wickspit", "Martial, Agility and Slayer", "wickspit")
meal("nether_gloamquill", "Gloamquill", "Ranged, Agility and Slayer", "gloamquill")
meal("nether_cragbake", "Cragbake", "Mining, Woodcutting, Excavation and Smithing", "cragbake")
meal("nether_murkbrew", "Murkbrew", "Farming, Husbandry, Fishing and Cooking", "murkbrew")
meal("nether_scarbisque", "Scarbisque", "Enchanting, Alchemy and Trading", "scarbisque")
LAVA = [("Calderwyrm","arowana_fish"),("Jetrapier","obsidian_sword_fish"),("Prismfin","quartz_fish"),("Wickerel","agni_fish"),("Gloamwing","steam_flying_fish"),("Ashrime","yeti_crab"),("Lava Lamprey","lava_lamprey")]
q("nether_rod", "Obsidian Fishing Rod", "The only rod that survives lava.", NE+"obsidian_fishing_rod", N)
q("nether_lava_fish", "Lava Fishing", "Cast into lava and wait.", ("Catch any lava fish", [NE+i for _, i in LAVA]), N, "i:jagsby_nether:arowana_fish")
q("nether_lava_all", "All Seven", "Catch every kind of lava fish.", [(n, NE+i) for n, i in LAVA], H, "i:jagsby_nether:lava_lamprey")
q("nether_lava_treasure", "Lava Treasure", "Lava holds more than fish. Fish up something rare.", ("Fish a treasure out of lava", each("m:dex:fishing:underworld:lava_treasure:minecraft:{}", "blaze_powder enchanted_book golden_apple crying_obsidian golden_sword wither_skeleton_skull lodestone netherite_scrap")), N, "textures/items/blaze_powder")
q("nether_skitterchest", "Skitterchest", "A chest on legs that follows you. Tame a Crimson or Warped one with netherite scrap.", [tame("jagsby_nether:crimson_skitterchest"), tame("jagsby_nether:warped_skitterchest")], H, "textures/items/netherite_scrap")
q("nether_hongo", "Hongo", "Tame one with the fungus it matches. Next to a matching Skitterchest it brings you nuggets.", [tame("jagsby_nether:crimson_hongo"), tame("jagsby_nether:warped_hongo")], N, "textures/items/gold_nugget")
q("nether_glowsquito", "Glowsquitoes", "Breed two with glowstone dust.", ("Breed Glowsquitoes", "m:dex:husbandry:husbandry:jagsby_nether:glowsquito:breed"), N, "textures/items/glowstone_dust")
q("nether_wax", "Glow Wax", "Shear a full Glowhusk.", NE+"glow_wax", N)
place("place_manor", "Gargoyle Manor", "Home of Gargoyles and Nether Wizards.", "gargoyle_manor", "i:5fs_br:gargoyle_statue")
place("place_warship", "Soul Warship", "A wrecked ship in the Soul Sand Valley.", "soul_warship", "textures/items/boat_oak")
q("nether_gargoyle", "Gargoyle", "Found in the Gargoyle Manor.", ("Defeat a Gargoyle", kill("5fs_br:gargoyle")), N, "h:gargoyle")
q("nether_wizard", "Nether Wizard", "Found in the Gargoyle Manor.", ("Defeat a Nether Wizard", kill("5fs_br:nether_wizard")), N, "h:nether_wizard")
q("nether_guardian", "Guardian Myth", "Guards the Guardian Lookout.", ("Defeat the Guardian Myth", kill("mm:guardian_myth")), H, "i:mm:hellfire_key")
q("nether_necromancer", "Crimson Necromancer", "Found in the keeps of the Underlords.", ("Defeat a Crimson Necromancer", kill("dungeons:necromancer","dungeons:trial_necromancer","dungeons:enchanted_necromancer")), N, "textures/items/bone")
q("nether_enchanted", "Enchanted Foes", "Stronger versions of the mobs in the keeps.", ("Defeat any enchanted Underworld mob", [f"k:dungeons:enchanted_{x}" for x in "blaze frozen_zombie jungle_zombie necromancer tower_wraith vanguard wraith".split()]), N, "textures/items/book_enchanted")
q("nether_frost", "Frost Armor", "Dropped in the keeps.", [("Frost Helmet","i:dungeons:frost_helmet"),("Frost Chestplate","i:dungeons:frost_chestplate")], H)
q("nether_glaive", "Glaive", "Dropped in the keeps.", "i:dungeons:glaive", H)
q("boss_wither", "The Wither", "Build it from soul sand and three skulls, then run.", ("Defeat the Wither", kill("minecraft:wither")), B, "textures/items/nether_star")
q("boss_baelgor", "Baelgor, Lord of Ruin", "The Blaze Key opens the way. Bring enchanted netherite. He drops the Ruinous Ember.", ("Defeat Baelgor", kill("dungeons:boss_wildfire")), B, "i:jagsby_nether:ruinous_ember")
q("boss_nerezhal", "Nerezhal, Lord of Lamentation", "The Wretched Key opens the way. Bring enchanted netherite. She drops the Weeping Soul.", ("Defeat Nerezhal", kill("dungeons:wretched_wraith")), B, "i:jagsby_nether:weeping_soul")
q("boss_malzareth", "Malzareth, Lord of Decay", "The Nameless Key opens the way. Bring enchanted netherite. He drops the Withered Heart.", ("Defeat Malzareth", kill("dungeons:nameless_one")), B, "i:jagsby_nether:withered_heart")
q("nether_crest", "Abyssal Crest", "One drop from each Underlord, joined into one.", MM+"abyssal_crest", B)
q("nether_key", "Malgoreth's Key", "On a pedestal in the main cave of the Volcano, in the Overworld.", BR+"malgoreth_key", N)
q("boss_malgoreth", "Malgoreth", "Use his key on the pedestal at the top of his lair. Come back for him in Dragonite or Requiem.", ("Defeat Malgoreth", kill("5fs_br:malgoreth")), B, "textures/ui/quest_icons/malgoreth")
q("perk_ranged_58", "Arrows to Spare", "Steady Draw, a Ranged perk. A fully drawn bow sometimes keeps its arrow.", lvl("ranged", 58), B, "textures/ui/skills/ranged")
q("perk_constitution_79", "The Beat Goes On", "Steady Pulse, a Constitution perk. You heal slowly while hurt, even when you are hungry.", lvl("constitution", 79), B, "textures/ui/skills/constitution")

# ---------------------------------------------------------------- 10
chapter("The End", "5")
q("end_iris", "Iris of the End", "Place twelve offerings at the top of an Iris Tower. Nobody reaches the End without beating her.", ("Defeat Iris", kill("5fs_br:iris_of_the_end")), B, "textures/ui/quest_icons/iris_of_the_end")
q("end_enter", "Into the End", "Bring a Cobalt Pickaxe. Nothing weaker mines End blocks.", ("Enter the End", "d:the_end"), N, "textures/items/ender_eye")
q("end_dragon", "Ender Dragon", "Stronger here than you remember.", ("Defeat the Ender Dragon", kill("minecraft:ender_dragon")), B, "textures/items/dragons_breath")
q("end_scales", "Dragon Scales", "One to three from every Ender Dragon. The Magical Anvil takes two.", BR+"dragon_scales", N)
q("end_chorus", "Chorus Fruit", "Eat it and see where you end up.", V+"chorus_fruit", E, "textures/items/chorus_fruit")
q("end_shell", "Shulker Shell", "Dropped by shulkers in End Cities.", V+"shulker_shell", N)
q("end_elytra", "Elytra", "In the ship of an End City.", V+"elytra", H, "textures/items/elytra")
def endkill(qid, name, text, ids, xp=N, icon="textures/items/ender_pearl"): q(qid, name, text, (f"Defeat {'an' if name[0] in 'AEIOU' else 'a'} {name}", [f"k:panascais_end:{i}" for i in ids.split()]), xp, icon)
HEART = " Its heart is one of the six that summon the Void Dragon."
endkill("end_gilded", "Gilded Enderman", "Lives on the Gilded Ridge." + HEART, "gilded_enderman")
endkill("end_mossy", "Mossy Enderman", "Lives in the Verdant Grove." + HEART, "mossy_enderman")
endkill("end_mycotic", "Mycotic Enderman", "Lives in the Sporelight Hollow." + HEART, "mycotic_enderman")
endkill("end_pale", "Pale Enderman", "Lives on the Prism Peak." + HEART, "pale_enderman")
endkill("end_winged", "Winged Enderman", "Lives in the Shadow Fold." + HEART, "winged_enderman")
endkill("end_endray", "Endray", "Glides through the skies of the End.", "endray", N, "textures/items/phantom_membrane")
endkill("end_golem", "Gilded Golem", "Guards the Gilded Ridge.", "gilded_golem", H, "textures/items/gold_ingot")
endkill("end_wolf", "Doomed Wolf", "Hunts in the Shadow Fold.", "doomed_wolf", N, "textures/items/bone")
endkill("end_eye", "Void Eye", "Void Eyes watch the Shadow Fold.", "void_eye", N, "textures/items/ender_eye")
endkill("end_spore_lizard", "Spore Lizard", "Lives in the Sporelight Hollow.", "spore_lizard", E, "textures/items/slimeball")
endkill("end_verdant_lizard", "Verdant Lizard", "Lives in the Verdant Grove.", "verdant_lizard", E, "textures/items/slimeball")
endkill("end_sveppum", "Sveppum", "Lives in the Sporelight Hollow.", "sveppum", E, "textures/blocks/mushroom_red")
q("end_deer", "Gilded Deer", "Found on the Gilded Ridge.", ("Breed Gilded Deer", "m:breed:panascais_end:gilded_deer"), N, "textures/items/gold_nugget")
q("end_venison", "Cooked Gilded Venison", "Cook what a Gilded Deer drops.", EE+"cooked_gilded_venison", E, "textures/items/beef_cooked")
q("end_eternal_trader", "Eternal Trader", "Wanders every part of the outer End.", ("Trade with the Eternal Trader", "m:trade:panascais_end:eternal_trader"), N, "textures/items/emerald")
q("end_villager", "End Villagers", "Small villages hide on the outer islands.", ("Trade with a villager in the End", each("m:trade:panascais_end:{}", "gilded_villager normal_villager prism_villager shadow_villager spore_villager")), N, "textures/items/emerald")
q("end_purpurite", "Purpurite Ore", "Found in the Sporelight Hollow.", ("Mine it", each("m:dex:mining:panascais_end:{}", "purpurite_ore dark_purpurite_ore")), N, "textures/items/amethyst_shard")
q("end_viridian", "Viridian Ore", "Found in the Verdant Grove.", ("Mine it", "m:dex:mining:panascais_end:viridian_ore"), N, "textures/items/emerald")
q("end_ametrine", "Ametrine Ingot", "From the geodes of the Gilded Ridge.", EE+"ametrine_ingot", N, "textures/items/amethyst_shard")
q("end_raw_dragonite", "Raw Dragonite", "Mine Dragonite Ore with a Cobalt Pickaxe.", BR+"raw_dragonite", N)
q("end_dragonite", "Dragonite Ingot", "Nine nuggets, or a Compact Dragonite Nugget and Dragon Scales in the Forge.", BR+"dragonite_ingot", H)
q("end_enderite", "Enderite Ingot", "Made from Eternal Debris and Ametrine.", EE+"enderite_ingot", H, "textures/items/netherite_ingot")
q("end_spawner", "Break a Spawner", "The dungeons of the outer End are full of them.", ("Destroy a Monster Spawner in the End", "m:spawner:the_end"), N, "textures/blocks/mob_spawner")
q("end_waypoint", "Dragonite Waypoint", "The strongest waypoint. Takes chorus fruit, a Dragonite Ingot, a Magma Crystal and an Eye of the Dragon.", BR+"dragonite_waypoint", H, "textures/ui/quest_block_renders/dragonite_waypoint")
q("end_void_dragon", "Void Dragon", "Find its arena on the highest islands and place one heart of each kind of Enderman, ordinary ones included. Bring a bow.", ("Defeat the Void Dragon", ["k:panascais_end:void_dragon"]), B, "textures/items/dragons_breath")
q("end_totem", "Void Totem", "Dropped by the Void Dragon.", each(EE+"{}", "void_totem totem_of_void void_totem_of_undying"), H, "textures/items/totem")
q("perk_agility_80", "Tuck and Roll", "Roll Recovery, an Agility perk. One fall in three does no damage.", lvl("agility", 80), B, "textures/ui/skills/agility")

# Themed names. The plain name above stays as the goal line, so the book always says what to do.
THEMED = {
    "start_tome": "The Recipe Book",  # Craft the Tome
    "start_open_tome": "Read the First Page",  # Open the Tome
    "start_sleeping_bag": "Rest by the Fire",  # Sleeping Bag
    "start_iron": "First Melt",  # Smelt Iron
    "start_iron_armour": "Dressed in Pots and Pans",  # Iron Armor
    "start_backpack": "A Pack for the Road",  # Small Backpack
    "start_glider": "Riding the Steam",  # Glider
    "start_atlas": "Where the Smoke Leads",  # Atlas
    "start_forge": "A Hotter Fire",  # Forge
    "start_steel": "Tempered",  # Steel Ingot
    "gear_copper_furnace": "A Second Flame",  # Copper Furnace
    "gear_slingshot": "Pebbles and String",  # Slingshot
    "gear_halberd": "A Very Long Spoon",  # Halberd
    "gear_jeweling": "The Jeweler's Bench",  # Jeweling Station
    "gear_steel_armour": "Steel-Bellied",  # Steel Armor
    "gear_mob_net": "Caught in the Strainer",  # Mob Net
    "gear_longshot": "Hook, Line and Arrow",  # Longshot
    "gear_diamond_armour": "Polished to a Shine",  # Diamond Armor
    "gear_cape": "Dressed for Dinner",  # Equip a Cape
    "gear_builder_wand": "Many Hands",  # Builder Wand
    "gear_crystal_armour": "Clear as Crystal",  # Crystalline Armor
    "gear_shrink": "Reduce to a Simmer",  # Shrinkify Wand
    "gear_grinder": "The Pepper Mill",  # Ore Grinder
    "gear_smithing": "A Steady Hand",  # Careful Strikes
    "gear_torch_wand": "Candle on a Stick",  # Torch Wand
    "gear_netherite_armour": "Blackened Iron",  # Netherite Armor
    "gear_talisman": "A Charm for the Cook",  # Equip a Talisman
    "gear_meteorite_armour": "Cast from the Sky",  # Meteorite Armor
    "gear_wrench": "Loosen the Lid",  # Spawner Wrench
    "gear_dragonite_furnace": "Dragon's Breath",  # Dragonite Furnace
    "gear_magic_anvil": "Mending the Cracks",  # Magical Anvil
    "gear_dragonite_armour": "Scaled and Seasoned",  # Dragonite Armor
    "farm_processor": "Sort the Good from the Bad",  # Seed Processor
    "farm_plains": "Sunlit Rows",  # Plains Harvest
    "farm_forest": "Under the Boughs",  # Forest Harvest
    "farm_wetland": "Mud to the Knees",  # Wetland Harvest
    "farm_savanna": "Sun and Spice",  # Savanna Harvest
    "farm_jungle": "Tangled and Sweet",  # Jungle Harvest
    "farm_taiga": "Frost on the Leaves",  # Taiga Harvest
    "farm_level_42": "Mind the Sprouts",  # Gentle Tread
    "farm_hen_house": "A Roof for the Hens",  # Hen House
    "farm_apiary": "Honey Under the Lid",  # Apiary Cap
    "farm_tap": "Tapping the Old Tree",  # Maple Tree Tap
    "farm_syrup": "Liquid Gold",  # Maple Syrup
    "farm_pumpkin": "Too Big for the Pot",  # Giant Pumpkin
    "cook_mill": "The Daily Grind",  # Millstone
    "cook_board": "Chop, Chop",  # Chopping Board
    "cook_press": "Squeeze",  # Fruit Press
    "cook_loaf": "Break Bread",  # Bread Loaf
    "cook_stew": "Something Warm",  # Beef Stew
    "cook_cheese": "Patience Makes Cheese",  # Cheese Wheel
    "cook_level_40": "Eat Anything",  # Scavenger's Stomach
    "cook_giant_stew": "The Forager's Feast",  # Giant Mushroom Stew
    "cook_sushi_menu": "The Grand Menu",  # Sushi Menu
    "fish_rod": "Cast a Line",  # Fishing Rod
    "fish_treasure": "Something Shiny Below",  # Sunken Treasure
    "fish_level_49": "Luck on the Line",  # Fisherman's Fortune
    "fish_level_73": "The River's Favor",  # Angler's Blessing
    "farm_feeder": "Dinner Bell",  # Animal Feeder
    "wild_moose": "Antlers in the Mist",  # Moose
    "wild_deer": "Acorns for Supper",  # Deer
    "wild_penguin": "Waddle This Way",  # Penguins
    "wild_elephant": "Never Forget",  # Elephants
    "tame_dog": "A Bone to Share",  # Dog
    "tame_cat": "A Whisker of Trust",  # Cat
    "tame_horse": "Hold On Tight",  # Horse
    "tame_parrot": "Talk of the Kitchen",  # Parrot
    "tame_scrubel": "A Drink for Scrubel",  # Scrubel
    "tame_monkey": "Light Fingers",  # Monkey
    "tame_ostrich": "Long Legs, Short Temper",  # Ostrich
    "tame_slime": "A Glittering Wobble",  # Crystalline Slime
    "tame_surfer": "Shark Snacks",  # Surfer
    "tame_wisp": "A Spark for Company",  # Magma Wisp
    "animal_level_63": "Two by Two",  # Bountiful Breeding
    "animal_golem": "Stone Heart, Kind Soul",  # Meteorite Golem
    "magic_sky_star": "Swallow a Star",  # Sky Star
    "magic_rune": "Scratches in Stone",  # First Rune
    "magic_rune_table": "The Rune Carver",  # Rune Table
    "magic_basic_scroll": "Ink and Intent",  # Basic Scroll
    "magic_hailstorm": "Winter in a Book",  # Spellbook of Hailstorm
    "magic_staff": "Something to Stir With",  # Staff
    "magic_spellcrafter": "The Spellwright",  # Spellcrafter
    "magic_upgrade": "Stronger Stuff",  # Upgrade a Spell
    "ench_table": "The Whispering Table",  # Enchanting Table
    "ench_item": "A Touch of Glitter",  # Enchant an Item
    "potion_mana": "Bottled Moonlight",  # Bottle o' Mana
    "potion_table": "The Alchemist's Corner",  # Alchemy Table
    "potion_splash": "Mind the Splash",  # Splash Potion
    "potion_pouch": "Corks and Stoppers",  # Potion Pouch
    "potion_amethyst": "A Finer Vintage",  # Amethyst Bottle
    "potion_booze": "One for the Road",  # Booze Potion
    "potion_level_48": "Down in One",  # Quick Quaff
    "spell_mysteries": "Best Not to Ask",  # Mysteries
    "magic_amulet": "Close to the Heart",  # Amulet
    "magic_mask": "Another Face",  # Elemental Mask
    "magic_mana_50": "Half Full",  # 50 Mana
    "magic_level_47": "Waste Not",  # Runic Thrift
    "ench_level_85": "Past the Brim",  # Arcane Surge
    "potion_level_84": "Two in One Pot",  # Dual Infusion
    "slay_reliquary": "The Hungry Altar",  # Slayer's Reliquary
    "slay_vault": "Lift the Lid",  # Open the Vault
    "slay_buy": "Blood Money",  # Spend Your Marks
    "slay_exalted": "The Altar Is Full",  # Exalted Reliquary
    "slay_level_54": "Thick Skin",  # Slayer's Ward
    "relic_max": "Fed to Bursting",  # Level Six
    "relic_core": "The Humming Core",  # Resonant Core
    "relic_mythic": "It Wakes",  # Mythic Relic
    "fame_title": "What They Call You",  # Equip a Title
    "fame_scapedex": "Every Last Drop",  # Complete a Scapedex
    "alter_key": "A Key That Shouldn't Be",  # Altered Key
    "alter_beast": "What Lives Inside",  # Alterbeast
    "alter_residue": "Strange Sediment",  # Terragna Residue
    "alter_clock": "Borrowed Time",  # Unobtanium Clock
    "alter_revoid": "The Thing at the Bottom",  # The Revoid
    "over_balloon": "Up, Up and Over",  # Hot Air Balloon
    "over_maple_event": "The Lucky Acorn",  # Maple Event
    "over_dead_sea": "Salted",  # Dead Sea
    "over_volcano": "The World's Own Cauldron",  # Volcano
    "over_goblin": "Small, Green and Rude",  # Goblins
    "over_pirate": "Uninvited Guests",  # Pirates
    "over_meteor": "Leftovers from the Sky",  # Meteorite Scrap
    "nether_enter": "Down Into the Fire",  # Into the Nether
    "nether_trade": "Haggling in the Heat",  # Nether Trade
    "nether_debris": "Burnt to the Bottom",  # Ancient Debris
    "nether_lava_fish": "Boiled Before Caught",  # Lava Fishing
    "nether_lava_all": "The Seven-Course Catch",  # All Seven
    "nether_lava_treasure": "Treasure, Well Done",  # Lava Treasure
    "nether_skitterchest": "The Chest That Followed",  # Skitterchest
    "end_enter": "Off the Edge",  # Into the End
    "end_chorus": "An Acquired Taste",  # Chorus Fruit
    "end_elytra": "Borrowed Wings",  # Elytra
    "end_eye": "Don't Look Back",  # Void Eye
    "end_venison": "Dinner at World's End",  # Cooked Gilded Venison
    "end_totem": "The Last Drop",  # Void Totem
    "start_stone": "A Better Edge",  # Stone Pickaxe
    "start_copper": "Green at the Edges",  # Copper Pickaxe
    "start_steel_pickaxe": "Harder Than Stone",  # Steel Pickaxe
    "gear_azsilva_tool": "A Silver Spoon",  # Azsilva Weapon or Tool
    "gear_azsilva_armour": "Mana in the Seams",  # Azsilva Armor
    "gear_diamond_pickaxe": "The Sharpest Knife",  # Diamond Pickaxe
    "gear_crystal_pickaxe": "Crack the Star",  # Crystalline Pickaxe
    "gear_crystal_furnace": "Glass and Brimstone",  # Crystalline Furnace
    "gear_shears": "Snip, Snip",  # Crystalline Shears
    "gear_chisel": "The Finer Points",  # Crystalline Chisel
    "gear_worn_ring": "Twice Around the Finger",  # Worn Ring
    "gear_obsidian_pickaxe": "Black Glass",  # Obsidian Pickaxe
    "gear_netherite_pickaxe": "Bite Through Brimstone",  # Netherite Pickaxe
    "gear_cobalt_pickaxe": "Blue Steel",  # Cobalt Pickaxe
    "gear_shulker_armour": "Shell On",  # Shulker Armor
    "gear_ametrine_armour": "Crystallized",  # Ametrine Armor
    "gear_enderite_armour": "Dressed in Debris",  # Enderite Armor
    "gear_aetherium_armour": "An Arcane Heart Beats",  # Aetherium Armor
    "farm_bonemeal": "A Little Pick-Me-Up",  # Infused Bone Meal
    "cook_flour": "Dust on the Apron",  # Bread Flour
    "cook_pot": "A Watched Pot",  # Stove with a Pot
    "cook_pan": "Out of the Frying Pan",  # Stove with a Pan
    "cook_oven": "Low and Slow",  # Stove with an Oven
    "cook_orange_juice": "Sunshine in a Glass",  # Orange Juice
    "cook_jam": "Sticky Fingers",  # Strawberry Jam
    "cook_fish_chips": "Seaside Supper",  # Fish and Chips
    "cook_crab": "A Pinch of Crab",  # Dressed Crab
    "cook_shark_soup": "Soup with Teeth",  # Shark Fin Soup
    "cook_carbonara": "Twirl the Fork",  # Spaghetti Carbonara
    "cook_pizza": "A Slice for Everyone",  # Pepperoni Pizza
    "cook_burger": "Two Buns, No Regrets",  # Beef Burger
    "cook_lasagne": "Layer Upon Layer",  # Beef Lasagne
    "cook_giant_pie": "A Pie for Giants",  # Giant Pumpkin Pie
    "cook_uramaki": "That's How It Rolls",  # Uramaki
    "farm_level_60": "The Field That Plants Itself",  # Green Thumb
    "tame_leaflet": "Sweet on You",  # Maple Leaflet
    "magic_book": "Bound and Blank",  # Spell Book
    "magic_add_spell": "Pour It In",  # Fill a Staff or Book
    "ench_level_56": "A Lucky Aftertaste",  # Enchanter's Boon
    "spell_repositioning": "Blink and You're There",  # Repositioning
    "spell_lightning": "Share the Shock",  # Chain Lightning
    "spell_inferno": "Turn Up the Heat",  # Blazing Inferno
    "magic_rift": "Straight Up",  # Arcane Rift
    "relic_whispered": "Lean In Close",  # Whispered Cache
    "relic_bloodmarked": "Signed in Red",  # Bloodmarked Cache
    "relic_offering": "What It Costs",  # The Offering
    "relic_ember": "Still Warm",  # Last Ember
    "relic_horizon": "Past the Edge of the Map",  # Idol of the Last Horizon
    "fame_lectern": "The Season's Story",  # Chronicle Lectern
    "alter_unobtanium": "Not Supposed to Exist",  # Unobtanium Ingot
    "alter_transporter": "Here, Then There",  # Unobtanium Transporter
    "over_waypoint": "Know the Way Home",  # Copper Waypoint
    "over_maple": "Red Leaves Falling",  # Maple Forest
    "over_redwood": "Look Up",  # Redwood Forest
    "over_savanna": "Wet Boots",  # Savanna Wetlands
    "over_twisted": "The Trees Are Watching",  # Twisted Woods
    "over_canyons": "Sharp Underfoot",  # Crystal Canyons
    "over_azsilva": "Silver from the Deep",  # Azsilva Ingot
    "over_sparkling": "The Bottom of the World",  # Sparkling Crystal
    "over_crystal": "Smelted Light",  # Crystalline Ingot
    "place_crab": "Nobody's Home but the Crabs",  # Crab Shack
    "place_wizard": "The Wizard Is Out",  # Wizard Tower
    "place_castle": "Dust and Banners",  # Ancient Castle
    "place_mine": "End of the Line",  # Rail Mine
    "place_maze": "Which Way Was Out?",  # Plains Maze
    "place_treehouse": "A House in the Leaves",  # Maple Treehouse
    "place_snow_castle": "Cold Hospitality",  # Snow Castle
    "place_spider": "Eight-Legged Welcome",  # Spider Dungeon
    "place_warped": "Something Leaked Through",  # Warped Dungeon
    "over_frostfang": "Don't Wake It",  # Frostfang
    "over_mymik": "Not a Chest",  # Mymik
    "over_statue": "Did That Move?",  # Sacred Statue
    "over_dyzgise": "The Ice Has Eyes",  # Dyzgise
    "over_thunderbird": "A Feather from the Storm",  # Thunderbird Feather
    "over_phoenix": "A Feather from the Fire",  # Phoenix Feather
    "over_bark": "As Good as New",  # Ancient Bark
    "over_meteorite": "Starstuff",  # Meteorite Ingot
    "over_sigil": "Three Crowns Melted",  # Triarch Sigil
    "nether_obsidian": "Forged from Glass",  # Obsidian Ingot
    "nether_soul": "Blue Fire, Old Bones",  # Soul Sand Valley
    "nether_blaze": "Stir with Fire",  # Blaze Rod
    "nether_netherite": "Scraps and Gold",  # Netherite Ingot
    "nether_cobalt": "The Deep Blue",  # Cobalt Ingot
    "nether_sorgum": "Rooted in Souls",  # Sorgum
    "nether_scarberry": "Berries That Bite",  # Scarberries
    "nether_polyp": "Easy Pickings",  # Polyps
    "nether_grollet": "Out of Its Gourd",  # Grollet
    "nether_blistered": "One in a Field",  # Blistered Sorgum
    "nether_wickspit": "Fuel for the Fight",  # Wickspit
    "nether_gloamquill": "Steady Hands, Sharp Eyes",  # Gloamquill
    "nether_cragbake": "The Miner's Lunch",  # Cragbake
    "nether_murkbrew": "A Bowl for the Farmhand",  # Murkbrew
    "nether_scarbisque": "Soup for the Clever",  # Scarbisque
    "nether_rod": "A Rod That Won't Burn",  # Obsidian Fishing Rod
    "nether_hongo": "A Fungus Among Us",  # Hongo
    "nether_glowsquito": "Buzz and Glow",  # Glowsquitoes
    "nether_wax": "Shear Brilliance",  # Glow Wax
    "place_manor": "Bad Neighbors",  # Gargoyle Manor
    "place_warship": "Lost with All Souls",  # Soul Warship
    "nether_gargoyle": "Stone Cold",  # Gargoyle
    "nether_wizard": "Out-Spelled",  # Nether Wizard
    "nether_guardian": "The Lookout's Keeper",  # Guardian Myth
    "nether_necromancer": "Stay Dead",  # Crimson Necromancer
    "nether_enchanted": "A Glint in Their Eyes",  # Enchanted Foes
    "nether_frost": "Keep Your Cool",  # Frost Armor
    "nether_glaive": "The Long Way to Cut",  # Glaive
    "nether_crest": "Three Sorrows Joined",  # Abyssal Crest
    "nether_key": "The Key in the Mountain",  # Malgoreth's Key
    "end_scales": "Souvenirs",  # Dragon Scales
    "end_shell": "Knock Twice",  # Shulker Shell
    "end_gilded": "Heart of Gold",  # Gilded Enderman
    "end_mossy": "Heart of Moss",  # Mossy Enderman
    "end_mycotic": "Heart of Spores",  # Mycotic Enderman
    "end_pale": "Heart of Glass",  # Pale Enderman
    "end_winged": "Heart of Shadow",  # Winged Enderman
    "end_endray": "Swimming in Stars",  # Endray
    "end_golem": "All That Glitters",  # Gilded Golem
    "end_wolf": "Howl at Nothing",  # Doomed Wolf
    "end_spore_lizard": "Scales and Spores",  # Spore Lizard
    "end_verdant_lizard": "Green and Mean",  # Verdant Lizard
    "end_sveppum": "It Came from the Hollow",  # Sveppum
    "end_deer": "Golden Fawn",  # Gilded Deer
    "end_eternal_trader": "He Has All the Time",  # Eternal Trader
    "end_villager": "The Farthest Village",  # End Villagers
    "end_purpurite": "Purple in the Dark",  # Purpurite Ore
    "end_viridian": "Green in the Grove",  # Viridian Ore
    "end_ametrine": "Crack the Geode",  # Ametrine Ingot
    "end_raw_dragonite": "Bones of the Old Ones",  # Raw Dragonite
    "end_dragonite": "Tempered in Scales",  # Dragonite Ingot
    "end_enderite": "Eternity, Refined",  # Enderite Ingot
    "end_spawner": "Shut the Door",  # Break a Spawner
    "end_waypoint": "Home from Anywhere",  # Dragonite Waypoint
}
for ch in CH:
    for x in ch["quests"]: x["name"] = THEMED.pop(x["id"], x["name"])
assert not THEMED, THEMED

# Masteries: lifetime totals that MineScape counts (mastery.js there). They sit at the top of their chapter.
TIERS, TIER_XP = ["Drop", "Cup", "Flagon", "Barrel", "Cauldron"], [75, 200, 500, 1000, 2000]
MASTERY = [  # chapter, key, name, counts, text, icon, one goal per tier
    ("The Kindling", "logs", "Feed the Fire", "logs chopped", "Every natural log counts. Ones that players placed do not.", "textures/items/diamond_axe", [100, 500, 2500, 10000, 25000]),
    ("The Iron Pot", "ores", "Veinbreaker", "ores mined", "Every natural ore counts. Ones that players placed do not.", "textures/items/diamond_pickaxe", [100, 500, 2000, 6000, 15000]),
    ("The Iron Pot", "smelted", "Keeper of the Coals", "ores and metals smelted", "Put them in a furnace or the Forge yourself. Hoppers do not count.", "textures/items/coal", [100, 500, 2500, 10000, 25000]),
    ("The Ingredients", "crops", "The Reaper's Basket", "crops harvested", "Only fully grown crops count.", "textures/items/wheat", [250, 1000, 5000, 15000, 40000]),
    ("The Ingredients", "cooked", "A Full Table", "meals cooked", "Furnaces, crafting and every kitchen station count.", "textures/items/mushroom_stew", [25, 100, 500, 1500, 4000]),
    ("Fin and Feather", "fish", "The Long Line", "catches", "Water or lava, anything you reel in counts.", "textures/items/fishing_rod_uncast", [25, 100, 400, 1000, 2500]),
    ("Fin and Feather", "bred", "The Growing Herd", "animals bred", "Every baby from animals you fed counts.", "textures/items/egg", [25, 100, 400, 1000, 2500]),
    ("The Bubbling Brew", "brewed", "The Endless Pour", "potions brewed", "Each bottle counts, at a Brewing Stand or the Alchemy Table.", "textures/items/potion_bottle_heal", [25, 100, 400, 1000, 2500]),
    ("The Bubbling Brew", "casts", "Loose Magic", "spells cast", "Scrolls, books and staffs all count.", "textures/items/book_enchanted", [100, 500, 2500, 10000, 25000]),
    ("The Dark Dregs", "bosses", "Crownbreaker", "bosses beaten", "Any boss, anywhere. Everyone in the fight gets the credit.", "textures/items/nether_star", [1, 5, 15, 40, 100]),
    ("The Dark Dregs", "marks", "The Butcher's Bill", "Slayer Marks earned", "What your Hunts pay. Spending Marks does not lower it.", "textures/ui/skills/slayer", [1000, 10000, 50000, 250000, 1000000]),
    ("The Overworld", "overworld_kills", "The Night Watch", "Overworld kills", "Every hostile mob you kill in the Overworld.", "textures/items/iron_sword", [100, 500, 2500, 10000, 25000]),
    ("The Nether", "nether_kills", "Hellraker", "Nether kills", "Every hostile mob you kill in the Nether.", "textures/items/blaze_rod", [100, 500, 2000, 6000, 15000]),
    ("The End", "end_kills", "Quiet the Void", "End kills", "Every hostile mob you kill in the End.", "textures/items/ender_pearl", [50, 250, 1000, 4000, 10000]),
]
