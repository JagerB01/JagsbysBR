// Injected at the end of the BR bundle, after its existing armor mitigation.
import { system as brClock, world as brWorld } from "@minecraft/server";
const intrinsicGear = INTRINSIC_GEAR;
const brSlots = ["Head", "Chest", "Legs", "Feet"];
function intrinsicLore(item, lines) {
  const name = intrinsicGear[item.typeId]?.name;
  if (name) lines.push("§r§7" + name + " I");
}
function intrinsicLevels(player) {
  const gear = player.getComponent("minecraft:equippable"),
    levels = { Shatterpoint: 0, Momentum: 0 };
  for (const slot of brSlots) {
    const id = gear?.getEquipment(slot)?.typeId,
      entry = intrinsicGear[id];
    if (entry?.slot === slot) levels[entry.name]++;
  }
  return levels;
}
let secondaryDepth = 0;
function secondaryDamage(victim, amount, options) {
  secondaryDepth++;
  try {
    return victim.applyDamage(amount, options);
  } finally {
    secondaryDepth--;
  }
}
function createCombat(clock, levels, burst, mark) {
  const players = new Map(),
    tracked = new Map(),
    launches = new Map(),
    pending = new Map();
  const ttl = 200;
  function untrack(id, state) {
    if (!state.shards) return;
    const target = state.shards.target,
      owners = tracked.get(target);
    owners?.delete(id);
    if (!owners?.size) tracked.delete(target);
    delete state.shards;
  }
  function remove(id) {
    launches.delete(id);
    const state = players.get(id);
    if (state) {
      untrack(id, state);
      if (state.timer !== undefined) clock.clearRun(state.timer);
      players.delete(id);
    }
    for (const owner of tracked.get(id) ?? []) {
      const s = players.get(owner);
      if (s) delete s.shards;
    }
    tracked.delete(id);
  }
  function expire(id, state) {
    if (players.get(id) !== state) return;
    const now = clock.currentTick;
    if (state.shards?.until <= now) untrack(id, state);
    if (state.combo?.until <= now) delete state.combo;
    for (const [key, end] of state.volleys)
      if (now >= end) state.volleys.delete(key);
    const next = Math.min(
      state.shards?.until ?? Infinity,
      state.combo?.until ?? Infinity,
      ...state.volleys.values(),
    );
    if (next === Infinity) {
      players.delete(id);
      return;
    }
    state.timer = clock.runTimeout(
      () => expire(id, state),
      Math.max(1, next - now),
    );
  }
  function spawn(entity) {
    if (entity.isValid && entity.hasComponent("minecraft:projectile"))
      launches.set(entity.id, { tick: clock.currentTick });
  }
  function before(event) {
    const source = event.damageSource,
      victim = event.hurtEntity;
    if (
      secondaryDepth ||
      event.cancel ||
      !(event.damage > 0) ||
      !victim?.isValid
    )
      return;
    const ranged = source.cause === "projectile";
    if (
      !ranged &&
      (!["entityAttack", "maceSmash"].includes(source.cause) ||
        source.damagingProjectile)
    )
      return;
    const shot = source.damagingProjectile;
    const actor =
      source.damagingEntity?.typeId === "minecraft:player"
        ? source.damagingEntity
        : ranged && shot?.isValid
          ? shot.getComponent("minecraft:projectile")?.owner
          : undefined;
    if (
      !actor?.isValid ||
      actor.typeId !== "minecraft:player" ||
      actor.id === victim.id ||
      victim.typeId === "minecraft:armor_stand"
    )
      return;
    const id = actor.id,
      now = clock.currentTick,
      gear = levels(actor);
    const state = players.get(id);
    if (!gear.Momentum && !gear.Shatterpoint && !state) return;
    const launch = shot && launches.get(shot.id);
    const volley = ranged ? (launch?.tick ?? now) : null;
    const style = ranged ? "ranged" : "melee";
    const eligible =
      gear.Momentum > 0 &&
      (!ranged || (!launch?.spent && !state?.volleys.has(volley)));
    const key = victim.id + "|" + style + "|" + id;
    const token = {
      actor,
      id,
      gear,
      style,
      launch,
      volley,
      eligible,
      shot: shot?.id,
      now,
    };
    // No player state is awarded by a canceled or absorbed before-event.
    pending.set(key, token);
    clock.run(() => {
      if (pending.get(key) === token) pending.delete(key);
    });
    if (eligible && state?.combo?.until > now && state.combo.style !== style)
      event.damage *= 1 + 0.05 * gear.Momentum;
  }
  function after(event) {
    const source = event.damageSource,
      victim = event.hurtEntity;
    if (
      secondaryDepth ||
      !["projectile", "entityAttack", "maceSmash"].includes(source.cause)
    )
      return;
    const shot = source.damagingProjectile;
    const actor =
      source.damagingEntity?.typeId === "minecraft:player"
        ? source.damagingEntity
        : shot?.isValid
          ? shot.getComponent("minecraft:projectile")?.owner
          : undefined;
    if (!actor) return;
    const id = actor.id,
      style = source.cause === "projectile" ? "ranged" : "melee";
    const key = victim.id + "|" + style + "|" + id,
      hit = pending.get(key);
    if (
      !hit ||
      hit.now !== clock.currentTick ||
      (hit.shot && shot && hit.shot !== shot.id)
    )
      return;
    pending.delete(key);
    if (!(event.damage > 0) || !Number.isFinite(event.damage) || !actor.isValid)
      return;
    const { gear, launch, volley, now } = hit;
    const state = players.get(id) ?? { volleys: new Map() };
    players.set(id, state);
    if (!gear.Momentum) delete state.combo;
    else if (
      hit.eligible &&
      (style === "melee" || (!launch?.spent && !state.volleys.has(volley)))
    ) {
      state.combo = { style, until: now + ttl };
      if (style === "ranged") {
        state.volleys.set(volley, now + ttl);
        if (launch) launch.spent = true;
      }
    }
    if (!gear.Shatterpoint) untrack(id, state);
    else if (style === "ranged") {
      if (state.shards?.target !== victim.id || state.shards.until <= now) {
        untrack(id, state);
        state.shards = { target: victim.id, total: 0, count: 0 };
        if (!tracked.has(victim.id)) tracked.set(victim.id, new Set());
        tracked.get(victim.id).add(id);
      }
      const shards = state.shards;
      shards.until = now + ttl;
      shards.total += event.damage;
      if (++shards.count === 4) {
        untrack(id, state);
        burst(actor, victim, (shards.total / 4) * gear.Shatterpoint * 0.5);
      } else mark(victim, shards.count);
    }
    if (state.timer === undefined) expire(id, state);
  }
  return { before, after, spawn, remove };
}
function shardVisual(victim, count) {
  if (!victim.isValid) return;
  const p = victim.getHeadLocation();
  for (let i = 0; i < count; i++)
    victim.dimension.spawnParticle("5fs_br:shard_mark", {
      x: p.x + (i - (count - 1) / 2) * 0.22,
      y: p.y + 0.25,
      z: p.z,
    });
}
function shardBurst(actor, victim, damage) {
  if (!victim.isValid) return;
  const center = victim.location,
    dimension = victim.dimension;
  const nearby = dimension.getEntities({
    location: center,
    maxDistance: 3,
    families: ["monster"],
  });
  for (const target of [victim, ...nearby.filter((e) => e.id !== victim.id)]) {
    if (
      !target.isValid ||
      target.id === actor.id ||
      target.getComponent("minecraft:tameable")?.isTamed
    )
      continue;
    try {
      secondaryDamage(target, damage, {
        cause: "override",
        damagingEntity: actor,
      });
    } catch {}
  }
  dimension.spawnParticle("5fs_br:shard_burst", {
    ...center,
    y: center.y + 0.8,
  });
}
const brCombat = createCombat(
  brClock,
  intrinsicLevels,
  shardBurst,
  shardVisual,
);
brWorld.afterEvents.entitySpawn.subscribe(({ entity }) =>
  brCombat.spawn(entity),
);
brWorld.beforeEvents.entityHurt.subscribe(brCombat.before);
brWorld.afterEvents.entityHurt.subscribe(brCombat.after);
brWorld.afterEvents.entityDie.subscribe(({ deadEntity }) =>
  brCombat.remove(deadEntity.id),
);
brWorld.afterEvents.entityRemove.subscribe(({ removedEntityId }) =>
  brCombat.remove(removedEntityId),
);
brWorld.afterEvents.playerLeave.subscribe(({ playerId }) =>
  brCombat.remove(playerId),
);
