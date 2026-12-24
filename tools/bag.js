// Logical keys stay compatible with BR's ring, talisman and cape effect tables.
const bagKeys = ["ring_0", "gloves", "cape", "talisman_0", "charm", "ring_2"];
const blockerId = "5fs_br:backpacksystem.unusable_slot";
function acceptsAccessory(key, item) {
  const id = item?.typeId;
  if (!id || item.amount > 1) return false;
  switch (key) {
    case "ring_0":
    case "ring_2":
      return /^5fs_br:\w+_ring_of_\w+$/.test(id);
    case "cape":
      return capeIds.includes(id);
    case "talisman_0":
      return Object.prototype.hasOwnProperty.call(uc, id);
    case "gloves":
      return !!item.hasTag?.("5fs_br:wearable_gloves");
    case "charm":
      return !!item.hasTag?.("5fs_br:wearable_charm");
    default:
      return false;
  }
}
// Resolve permutations in the live BR container. No item is recreated from an ID.
// A displaced item can be swapped again, but a correctly placed one never moves.
function sortAccessories(bag, inventory, limit) {
  for (let i = 0; i < limit; i++)
    if (bag.getItem(i)?.typeId === blockerId) bag.setItem(i);
  for (let dest = 0; dest < limit; dest++) {
    const current = bag.getItem(dest);
    if (acceptsAccessory(bagKeys[dest], current)) continue;
    for (let src = 0; src < 6; src++) {
      const item = bag.getItem(src);
      if (src < limit && acceptsAccessory(bagKeys[src], item)) continue;
      if (!acceptsAccessory(bagKeys[dest], item)) continue;
      if (current) bag.swapItems(src, dest, bag);
      else bag.moveItem(src, dest, bag);
      break;
    }
  }
  let blocked = false;
  for (let src = 0; src < 6; src++) {
    const item = bag.getItem(src);
    if (
      !item ||
      item.typeId === blockerId ||
      (src < limit && acceptsAccessory(bagKeys[src], item))
    )
      continue;
    let slot = 0;
    while (slot < inventory.size && inventory.getItem(slot)) slot++;
    if (slot === inventory.size) {
      blocked = true;
      continue;
    }
    bag.moveItem(src, slot, inventory);
  }
  return blocked;
}
function reconcileBag(instance, player) {
  const bag = instance.inGameEntity?.getComponent(
    "minecraft:inventory",
  )?.container;
  const inventory = player?.getComponent("minecraft:inventory")?.container;
  if (!bag || !inventory || !instance.accessoryCount) return;
  const blocked = sortAccessories(bag, inventory, instance.accessoryCount);
  if (blocked && !instance.recoveryWarning)
    player.sendMessage(
      "§eFree inventory space and reopen the bag. Unplaced items remain stored and inactive.",
    );
  instance.recoveryWarning = blocked;
  for (let i = 0; i < 6; i++) {
    const item = bag.getItem(i),
      key = bagKeys[i];
    const valid = i < instance.accessoryCount && acceptsAccessory(key, item);
    wy(player, key, valid ? item : null, null);
    instance.p_slotItemCache.set(i, item);
  }
  Ys(player, instance.api.itemStack);
}
function retireBelt(player) {
  const state = vy(player);
  if (
    state.equippedUid ||
    state.activeType ||
    Object.keys(state.counts).length
  ) {
    state.equippedUid = null;
    state.activeType = null;
    state.counts = {};
    player.setDynamicProperty(bF, JSON.stringify(state));
  }
  if (player.getDynamicProperty("5fs_br:equippedPetBeltRef") !== undefined) {
    UF(player);
    player.setDynamicProperty("5fs_br:equippedPetBeltRef", undefined);
  }
}
