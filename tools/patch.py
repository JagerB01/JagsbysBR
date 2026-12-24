from pathlib import Path

tools = Path(__file__).parent
import re, json

L = [""] + open("j.js").read().split("\n")


def cut(a, b=None):
    for i in range(a, (b or a) + 1):
        L[i] = ""


def sub(i, p, r=""):
    L[i], n = re.subn(p, r, L[i])
    if not n:
        raise ValueError((i, p))


# atlas
cut(26805)
L[26809] = L[26809].replace("if (", "").split(", qa % i.wailaTicks")[0] + ";"
cut(26810, 26813)
cut(26829, 26838)
L[26829] = """if(qa%20===0)try {
  const dim=a.dimension, id=Yk(dim), settings=sr(), mode=xu(settings);
  const {sampleX,sampleZ}=Ch(a.location.x,a.location.z);
  const {chunkX,chunkZ}=qh(sampleX,sampleZ);
  for(let dx=-2;dx<=2;dx++)for(let dz=-2;dz<=2;dz++)
    Lk(dim,id,chunkX+dx,chunkZ+dz,mode,settings);
} catch(error){ console.warn("Atlas discovery", error); }"""
cut(13443, 13448)
cut(13639, 13717)
cut(13766, 13771)
cut(23392, 23405)
cut(23407, 23420)
cut(35416, 35437)
cut(35441, 35576)
cut(35587)
sub(41099, "uK.itemCompleteUse\\(e12\\), ")
cut(31347, 31437)
sub(48618, ', "5fs_br:\\w+_paxel": \\{[^}]+\\}')
cut(38175, 38186)
sub(41081, r"hq.scytheDeath\(e12\), ")
cut(50072, 50076)
sub(50093, r", tre\(t, a\)")
sub(50094, r", tre\(s, a\)")
sub(
    50066,
    'minecraft:beetroot", \\{ state: "growth", max: 3',
    'minecraft:beetroots", { state: "growth", max: 7',
)
# survival
cut(31450, 31479)
cut(20586, 20592)
cut(32739, 32749)
sub(20240, r", Zpe\(e12\)")
cut(20250, 20256)
sub(17546, r"a.setDynamicProperty.*?, Qr", "Qr")
cut(23797)
cut(23837)
sub(32484, r', t.setDynamicProperty\("5fs:thirst", 75\)')
cut(32498, 32505)
sub(32514, r"tm.has.*?, !am", "!am")
sub(32528, r"tm.delete\(e12\), ")
cut(32550, 32611)
sub(32612, "n.lastThirst = l, ")
sub(32659, '"thirst", ')  # Keep field positions stable for other controls
sub(32659, '"mana", ')
sub(32678, r"Math.ceil\(ne / l \* 20\) \* 5", "Math.round(ne / l * 100)")
sub(32684, r'S = i\("5fs:prev_mana".*?, E =', "z = u, E =")
for i in range(32665, 32687):
    if "5fs:thirst" in L[i]:
        sub(i, r'r = i\("5fs:thirst".*?, o =', "s = 0, o =")
    if "prev_thirst" in L[i]:
        sub(i, r'q = i\("5fs:prev_thirst".*?, v =', "x = 0, v =")
sub(32688, "st = !!.*", "je = 0, Z = 0;")
sub(32733, 's = Math.round\\(a\\("5fs:thirst".*?, o =', "s = 0, o =")
sub(32733, 'f = a\\("5fs:text_thirst_visible", true\\)', "f = false")
sub(32733, "q = !!t.*", "S=0,I=false,B=false,G=false,ie=false;")
cut(46333, 46340)
cut(46429, 46430)
sub(46431, "r !== void 0 .*?, t.dimension", "t.dimension")
cut(46465, 46470)
sub(
    20368,
    r'"(thirst_points|frostbite_cooling|lava_warming)",? ?|(?:thirst_points|frostbite_cooling|lava_warming): [\d.]+',
)
# menus
for key in ["minimap", "survival"]:
    sub(
        21011,
        r'a.button\(c\("ui.settings.btn.' + key + r'".*?i.push\(\(\) => \w+\(e12\)\), ',
    )
cut(21053, 21072)
cut(21313, 21334)
cut(21346, 21386)
cut(21487)
sub(
    20795,
    r"(?:applyPlayerMinimapToggle|applyWailaEnabled|applyThirstEnabled|getItemNameDistance|getWailaDisabledUntil|isWailaEnabled|itemAmountColor|itemName\w+): .*?, ",
)
sub(
    21125,
    r'a = Kl\(e12, \$g, false\), |m = e12.getDynamicProperty\("5fs:text_thirst_visible"\) !== false, ',
)
sub(21125, ", p = Xl.*", ";")
cut(21126, 21128)
sub(21129, r'\.toggle\(c\("ui.settings.(?:waila.toggle|player_hud_text.thirst)".*?}\)')
sub(21129, r'\.label\(c\("ui.settings.hud_display.section_item_name.*?\.show', ".show")
cut(21135)
sub(
    21137,
    r'e12.setDynamicProperty\("5fs:text_thirst_visible", F\[11\]\), |Xl.set.*?, e12.sendMessage',
    "",
)
L[21137] = L[21137].replace(
    ', (c("ui.settings.hud_display.saved"',
    ', e12.sendMessage(c("ui.settings.hud_display.saved"',
)
for i in [21136, 21137]:
    sub(i, r"F\[(\d+)\]", lambda m: "F[%d]" % (int(m[1]) - 1 - (int(m[1]) > 11)))
sub(21148, r'r = t\("5fs:waila.*?, o =', "o =")
sub(21149, r'\.label\(c\("ui.settings.hud_positions.section_waila.*?\.label', ".label")
cut(21167, 21174)
for i in range(21175, 21205):
    L[i] = re.sub(r"b\[(\d+)\]", lambda m: "b[%d]" % (int(m[1]) - 3), L[i])
sub(21249, ", n = pe.*?, u =", ", u =")
sub(
    21250,
    r'\.toggle\(c\("ui.admin.permissions.thirst.*?\.toggle\(c\("ui.admin.permissions.java',
    '.toggle(c("ui.admin.permissions.java',
)
sub(21255, "b, h, w, y, q, x, ")
sub(
    21256,
    'pe.setDynamicProperty\\("5fs_br:lock_thirst.*?pe.setDynamicProperty\\(Ll',
    "pe.setDynamicProperty(Ll",
)
sub(
    21400,
    r'\.dropdown\(c\("ui.settings.performance.rate_waila.*?\.dropdown',
    ".dropdown",
)
sub(21405, "N, B", "B")
sub(21410, r"e12.setDynamicProperty\(Ng, Number\(N\) \|\| 0\), ")
sub(
    21422,
    r"e12.getDynamicProperty\(\$g.*?e12.getDynamicProperty\(Jl",
    "e12.getDynamicProperty(Jl",
)
cut(32806, 32823)
for i in [32782, 32850]:
    sub(i, "currentMinimap: .*?currentTips", "currentTips")
sub(32850, "let r = OCe.*?, u =", "let u =")
sub(
    32786,
    r'g.toggle\(c\("ui.welcome.minimap.*?g.toggle\(c\("ui.welcome.tips',
    'i || (g.toggle(c("ui.welcome.tips',
)
sub(32796, "minimap: .*?tips:", "tips:")
sub(32854, r"tw\(e12, .*?typeof i.tips", "a || (typeof i.tips")
cut(32428, 32432)
sub(32644, r", l = tW\(e12\)|\$\{l\}")
sub(32647, r", zt\(e12, l, 1\)")
sub(32653, r", zt\(e12, tW\(e12\), 1\)")
L[26805] = "if(qa%40===0)oV();"  # inventory lore, not WAILA
cut(50121)
cut(23423, 23425)
cut(16936)
L[16937] = "if(!jt(e12))return;"
L[16940] = L[16940].split(", t <=")[0] + ";"
cut(16941)
cut(31646, 31649)
sub(21007, r"ya\(Xl, t\).*?Jr.has", "Jr.has")
sub(21483, "Xl = .*?Jr = ", "Jr = ")
sub(21483, "itemNameDisplayEnabled: .*?autoClaim", "autoClaim")
sub(21503, r"\$g = .*?Jl =", "Jl =")
sub(20709, r"(wailaTicks|minimapTicks): fC\(.*?\)\), ")
sub(20755, r"(wailaTicks|minimapTicks): .8\[0\], ")
sub(
    20754,
    r'(Ng|L8) = "[^"]+", |, \{ key: (Ng|L8), values: \{[^}]+\}(, presetOnly: true)? \}',
)
sub(21399, r"_ = Number\(e12.getDynamicProperty\(Ng\)\) \|\| 0, ")
sub(32696, r', l = t\("5fs:waila.*', ", d = 0, m = 50;")
sub(21103, r'c\("ui.settings.hud_preset.opt_vanilla_mt_temp"\), ')
sub(21104, r"Math.min\(Math.max\(t, 0\), 3\)", "t===3?2:t?1:0")
L[21109] = "let r=[0,2,3][Number(n.formValues[1])]??0;"
sub(32688, "je = 0", "je = le")
sub(15660, r'\.button\(c\("guide.how_to_play.btn.thirst".*?\.button', ".button")
sub(15661, r"i.selection === 2 && p_e\(e12, t\), ")
sub(15661, r"=== ([3-7])", lambda m: "=== " + str(int(m[1]) - 1))
sub(21017, r'\.toggle\(c\("ui.settings.accessory_bag.toggle".*?\.slider', ".slider")
sub(21022, "v, C, S", "v, S")
L[21036] = L[21036].split(", C &&")[0].replace("if (", "") + ";"
cut(21037, 21040)
sub(46332, "var pae = .*?ID =", "var ID =")
sub(46332, ", H4e = .*", ";")
sub(46459, "thirst", "beverage")
sub(50168, "5fs_br:thirst", "5fs_br:beverage")
sub(32774, r"\.\.\.i \? .*?\], ")
# Keep quest id and rewards. Replace impossible condition with collecting Epic bag.
sub(
    16479,
    "Dress for the Climate.*",
    'Matching Capes", icon: "textures/items/misc/upgrades/cape_upgrade", summary: "Collect both capes", description: `Collect Furnace and Ice Spikes.',
)
sub(
    16481,
    "Obtain both to be ready for any climate.",
    "Use a Rare or better Accessory Bag.",
)
sub(
    16481,
    "Edge of Endurance.*",
    'Cape Carrier", icon: "textures/items/misc/upgrades/cape_upgrade", summary: "Obtain an Epic Accessory Bag", description: `Capes unlock at Rare.',
)
sub(
    16483,
    "^.*?rewards:",
    'Obtain an Epic Accessory Bag.`, requirements: { obtained: [{id:"epic_accessory_bag",text:"Obtain an Epic Accessory Bag"}] }, rewards:',
)
# Use the same filtered slot and container lifecycle for all six accessories.
L[19269] = "return acceptsAccessory(this.logicalKey,t);"
L[19272] = "reconcileBag(t,a.player);"
cut(19273, 19285)
L[19736] = """
this.accessoryCount=l.length;
this._functionalSlotEntries=undefined;
for(const d of l)this.registerSlots(new ic(bagKeys[d]),String(d));
"""
L[19738] += "reconcileBag(this,a.event.player);"
# Never overwrite an occupied locked slot on a tier change.
L[19149] = (
    'if(t.identifier==="accessoryBag" && i.getComponent("minecraft:inventory")?.container?.getItem(a))return;'
    + L[19149]
)
L[19249] = (
    'if(t.identifier==="accessoryBag"&&a.item&&a.item.typeId!==blockerId){reconcileBag(t,a.player);return;}'
    + L[19249]
)
sub(
    19122,
    r"this.p_slotItemCache.set\(r, o\)",
    'this.p_slotItemCache.set(r, this.identifier==="accessoryBag"?n.getItem(r):o)',
)
L[20347] += 'if(t==="cape")syncCape(e12);'
# Publish logical keys synchronously so pending leave cannot discard slot updates
L[20298] = "e12.setDynamicProperty(y8,JSON.stringify(t)); Vy.set(e12.id,{...t});"
cut(20299, 20302)
L[20365] += """
    if(Wl(e12))dC(e12,true);
    if(iC(e12).ring_1)wy(e12,"ring_1",null,null);
    if(iC(e12).talisman_1)wy(e12,"talisman_1",null,null);
    if(iC(e12).ring_2&&!new De(e12).hasItems(Dn.slice(5)).length)wy(e12,"ring_2",null,null);
    retireBelt(e12);
    syncCape(e12);"""
L[
    20015
] += "if(i && Dn.includes(i)||n && Dn.includes(n))Vpe.run(()=>{if(e12.isValid)syncCape(e12)});"
L[20272] += """
  if(en(e12,"talisman_glacier"))e12.addEffect("minecraft:fire_resistance",60,{amplifier:0,showParticles:false});
  if(iC(e12).cape) syncCape(e12,false);"""
L[20349] = """const capeIds=CAPES;
const eligibleBags=new Set();
function syncCape(player,checkBag=true){
 const id=iC(player).cape;
 let index=capeIds.indexOf(id)+1;
 if(index){
   if(checkBag){
      if(new De(player).hasItems(Dn.slice(2)).length) eligibleBags.add(player.id);
      else eligibleBags.delete(player.id);
   }
   const chest=player.getComponent("minecraft:equippable")?.getEquipment("Chest")?.typeId;
   if(chest?.includes("_cape_of_")||chest?.startsWith("5fs_br:cape_of_")||!eligibleBags.has(player.id)) index=0;
 }
 if(player.getProperty("5fs_br:bag_cape")!==index) player.setProperty("5fs_br:bag_cape",index);
}
brWorld.afterEvents.playerLeave.subscribe(({playerId})=>eligibleBags.delete(playerId));
function capeArmor(player){return player.getProperty("5fs_br:bag_cape")>0?1:0;}
""".replace("CAPES", open("capes.json").read()) + L[20349]
L[32407] = "return Math.max(0,a)+capeArmor(e12);"
L[50209] = "if(capeArmor(n)){l.armor+=1;u=true;} if(!u)return;"
# suppress retired data channels
sub(20363, '_8 = "5fs:last_max_thirst", ')
sub(17603, r"thirst(?:DamageSeconds)?: [\d.]+,? ?")
sub(20235, r'"(?:thirst_points|frostbite_cooling|lava_warming)",? ?')
cut(17740, 17741)
cut(17833, 17843)
cut(20585)
cut(23385, 23425)
cut(22100)
sub(12670, r'e12.startsWith\("(?:inspecting|minimap\w*):"\) \? "\w+" : ')
L[13729] = "ga = 4, " + L[13729].split("ga = 4, ")[1].split(", Gce")[0] + ";"
cut(13730)
cut(13732, 13737)
sub(13731, r", U_ = .*?, W_ =", ", W_ =")
sub(13731, r", xl = .*?, Qce = true, lr = tO", ", Qce = true")
sub(13750, r"t.renderDistance !== void 0 && Uk\(t.renderDistance\), ")
# share pending writes with Atlas, including when the storage cap is reached
sub(31014, "pd.getDynamicProperty", "dO")
sub(21261, r'\.toggle\(c\("ui.admin.settings.hide_players_on_maps.*?\.show', ".show")
sub(21266, "f, b, h", "f, b")
sub(21267, r"H3\(h\), ")
cut(13826, 13828)
sub(13843, ', thirst: "[^"]+"')
sub(13849, r'("[^"]*DECAPITATOR[^"]*", )')
sub(
    13849,
    r"(\w+_(?:paxel|hammer): \{[^}]+?specialAbilities: )\[[^\]]*\]",
    r'\1["Melee weapon"]',
)
sub(
    14119,
    r"((?:frostbite_rings|lava_rings|thirst_rings|talisman_flames|talisman_glacier|accessory_bags): \{[^}]+?specialAbilities: )\[[^\]]*\]",
    lambda m: m[1]
    + json.dumps(
        ["Grants Fire Resistance"]
        if "glacier" in m[1]
        else (
            ["Ring, Gloves, Cape, Talisman, Charm, Second Ring"]
            if "accessory_bags" in m[1]
            else ["Collectible. No active bonus."]
        )
    ),
)
sub(
    14119,
    r"((?:frostbite|lava|thirst)_rings: \{[^}]+?tiers: )\[[^\]]*\]",
    r'\1["Rusted, Cracked, Worn, Chipped, Pristine"]',
)
L[14119] = L[14119].replace("Ring, Belt, Ring, Ring", "Ring, Belt, Ring, Cape")
for i in range(15980, 16012):
    L[i] = re.sub(
        r'(tipKey: "tip\.(?:item\.(?:hammer_any|coconut_half|ender_chalice|steel_canteen_empty)|discovered.hot_biome)", tip: )"[^"]+"',
        r'\1"See the guidebook."',
        L[i],
    )
# Strip unused HUD state
sub(32531, "var tm = .*?am =", "var am =")
sub(46332, r"N4e = \{.*?\}, F4e =", "F4e =")
cut(46427, 46428)
# avoid deleting saved chunks before a replacement sample is ready
L[13441] = "or.delete(f);"
# capacity gating: do not run more than one discovery pass per second
L[26829] = L[26829].replace("qa%20===0", "qa%20===rve(a.id,20)")
cut(397)
sub(354, 'playerHudTempPoll: 2, "itemTag:clusters": 2, "itemTag:playerCache": 2, ')
sub(
    50066,
    r'\["minecraft:beetroots",',
    '["minecraft:beetroot", { state: "growth", max: 7 }], ["minecraft:beetroots",',
)
sub(
    16331,
    "A Paxel is pickaxe, axe, and shovel in one tool.",
    "Paxels are melee weapons.",
)
sub(16333, " to carry less and dig more", " for melee combat")
sub(16375, "all-purpose tools", "melee weapons")
sub(50168, r'e12.registerCustomComponent\("5fs_br:solstice_sweet", vae\), ')
cut(46462, 46471)
L[20370] += "eligibleBags.delete(e12.playerId);"
# Capes use the same armor tables as other equipped items; vanilla totals are per player.
L[32405] = (
    'if(n)a+=n.getComponent("5fs_br:armorDefense")?.customComponentParameters?.params?.armor??pCe[n.typeId]??Ze.vanillaArmorStats[n.typeId]?.armor??0;'
)
# Second pass. Keep armor_v (protection points), drop the independent gear stream.
cut(32699, 32727)
sub(32644, r", r = sW\(e12\)|\$\{r\}\x01")
for i in (32647, 32650, 32653):
    sub(i, r", zt\(e12, (?:r|sW\(e12\)), 1\)")
L[32688] = "let Kt=0, je=le, Z=0;"
sub(20795, "isDiffIconHidden: \\(\\) => FC, ")
cut(21433, 21435)
sub(21503, 'MC = "5fs_br:hide_diff_icon", ')
sub(21125, r"n = Kl\(e12, MC.*?o = ya", "o = ya")
sub(21129, r'\.toggle\(c\("ui.settings.diff_icon.*?\.label', ".label")
sub(21137, r"e12.setDynamicProperty\(MC.*?Gg.set", "Gg.set")
L[21137] = re.sub(r"F\[(\d+)\]", lambda m: "F[%d]" % max(1, int(m[1]) - 2), L[21137])
sub(21148, ', u = t\\("5fs:armor.*', ";")
sub(21149, r'\.label\(c\("ui.settings.hud_positions.section_armor.*?\.show', ".show")
cut(21187, 21202)
# Dedicated modules, including startup and scheduler registrations
cut(26967, 27736)
cut(29011, 29492)
cut(41542, 41982)
sub(50165, r'e12.registerCustomComponent\("5fs_br:\w+", Ff\.\w+\), ')
sub(14425, "quarry_iron: .*?copper_furnaces:", "copper_furnaces:")
sub(14425, "chunk_loader: .*?rune_table:", "rune_table:")
cut(14934)
sub(14942, r'a.includes\("chunk_loader".*? : ')
sub(14944, r'a.includes\("node".*? : ')
for i in [14942, 15583]:
    sub(
        i,
        "textures/blocks/quarry/quarry_dragonite_front",
        "textures/blocks/furn/forge_top_on",
    )
sub(15514, r'\.button\(c\("guide.machines_tables.btn.(?:quarries|chunk_loader)".*?"\)')
sub(15514, "textures/ui/guidebook/Chunk_Loader", "textures/blocks/furn/forge_top_on")
sub(15515, r"a.selection === 2 \? K4\(e12\) : a.selection === 3", "a.selection === 2")
sub(15515, "=== 12", "=== 10")
sub(15517, "null, null,", "null,")
sub(15517, '"chunk_loader", ')
cut(15527, 15533)
sub(16109, r'\{ key: "(?:snowy_watch_tower|steampunk_tower)", .*?\}, ')
# Drop the two obsolete objectives. strings.cjs moves the following translation keys.
L[16343] = (
    L[16343].split('{ name: "The Hollow Engine"')[0]
    + '{ name: "Marking Territory"'
    + L[16347].split('{ name: "Marking Territory"')[1]
)
cut(16344, 16347)
cut(16823, 16832)
for i in range(14000, len(L)):
    L[i] = re.sub(
        r'"5fs_br:(?:quarry(?:_dummy|_crystalline|_netherite|_diamond|_dragonite)?|chunk_loader(?:_entity)?|item_node_entity)", ',
        "",
        L[i],
    )
sub(14524, ", nodes_and_pipes: .*", " };")
sub(15012, r'\.button\(c\("guide.storage.btn.nodes_and_pipes".*?"\)')
sub(15014, ', "nodes_and_pipes"')
sub(15015, "=== 5", "=== 4")
sub(16000, r'F_e = .*?A6 = \[.*?(?=\{ id: "flag_any")', "A6 = [")
sub(16000, "quarry_any: { stage: 3 }, ", "")
sub(16000, r', chunk_loader: .*?" \} \}, Gh', " }, Gh")
for i in (14425, 14524):
    L[i] = re.sub(" (?:or|and) item nodes?( networks)?", "", L[i], flags=re.I)
for i in (22998, 23010, 23391):
    L[i] = re.sub(
        r'"5fs_br:(?:quarry_dummy|\w*pipe(?:_joint)?|\w*item_node)"(?:, )?', "", L[i]
    )
sub(12670, r'e12.startsWith\("armor_hud"\) \? "armor" : ')

# Armor values are shared by the components, display fallbacks and intrinsic lookup.
sets = json.loads((tools / "equipment.json").read_text())
intrinsic = {}
for material, spec in sets.items():
    for index, (piece, slot) in enumerate(
        zip(
            ("helmet", "chestplate", "leggings", "boots"),
            ("Head", "Chest", "Legs", "Feet"),
        )
    ):
        id = "5fs_br:" + material + "_" + piece
        for line in (17608, 32397):
            L[line] = re.sub(
                '("' + id + '": )\\d+',
                lambda m: m[1] + str(spec["armor"][index]),
                L[line],
            )
        if "intrinsic" in spec:
            intrinsic[id] = dict(name=spec["intrinsic"], slot=slot)
            if piece == "chestplate":
                for cape in json.load(open("capes.json")):
                    intrinsic[id + "_" + cape[7:]] = intrinsic[id]
sub(32397, "Iv = 28", "Iv = 31")
sub(
    22114,
    r'e12.includes\("Ancient Bark"\)',
    r'/^(?:§.)*(?:Shatterpoint|Momentum) I$/.test(e12) || e12.includes("Ancient Bark")',
)
L[22164] = "intrinsicLore(a,r);" + L[22164]
L[22219] = "intrinsicLore(l,u);" + L[22219]
# Retained legacy IDs remain readable. Close the scripted cobalt upgrade and
# prevent new cape combinations with an obsolete chestplate.
cut(44606)
sub(44486, "cte = .*?pte = ", "pte = ")
# Cape upgrades are legacy items. Existing combinations still load.
cut(44586, 44590)
cut(44598, 44601)
cut(44607, 44610)
sub(44486, ", bte = .*", ";")
L[16321] = (
    L[16321].split('{ name: "Strap of Power"')[0]
    + '{ name: "Talisman Time"'
    + L[16323].split('{ name: "Talisman Time"')[1]
)
cut(16322, 16323)
sub(15427, r'\.button\(c\("guide.items_tools.armor.btn.(?:obsidian|cobalt)".*?"\)')
sub(15429, r'"(?:obsidian|cobalt)", ')
sub(15430, "=== 6", "=== 4")
# Remove retired sets from the searchable armor directory as well.
L[13849] = re.sub(
    r'obsidian: \{ name: "Obsidian Armor Set".*?crystalline: \{ name: "Crystalline Armor',
    'crystalline: { name: "Crystalline Armor',
    L[13849],
)
L[13849] = (
    L[13849].split('cobalt: { name: "Cobalt Armor Set"')[0]
    + 'dragonite: { name: "Dragonite Armor Set"'
    + L[13850].split('dragonite: { name: "Dragonite Armor Set"')[1]
)
cut(13850)
sub(
    14119,
    r'accessory_bags: \{ name: "Accessory Bags", description: \[.*?\], crafting:',
    'accessory_bags: { name: "Accessory Bags", description: ["Ring, Gloves, Cape, Talisman, Charm, Second Ring. Gloves and Charm are reserved."], crafting:',
)
# Exclude BR scripted secondary melee calls from the direct-hit pipeline.
for line, entity in [(47513, "Z.target"), (48417, "t"), (50094, "s")]:
    sub(line, re.escape(entity + ".applyDamage("), "secondaryDamage(" + entity + ",")
L.append((tools / "bag.js").read_text())
L.append(
    (tools / "combat.js").read_text().replace("INTRINSIC_GEAR", json.dumps(intrinsic))
)
open("patched.js", "w").write("\n".join(L))
