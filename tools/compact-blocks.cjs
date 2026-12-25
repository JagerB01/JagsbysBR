// Reduce registered combinations while retaining the HUD v5 block identifiers.
const fs = require("node:fs");
const path = require("node:path");
const jsonc = require("jsonc-parser");
const root = process.argv[2];
const blockDir = path.join(root, "BR_BP", "blocks");
const wallIds = [];
const headIds = [];
const wallMount = "5fs_br:head_wall";
const rotation = "minecraft:sixteen_way_rotation";
const faces = { north: 0, west: 4, south: 8, east: 12 };
const faceState = "q.block_state('minecraft:block_face')";
const mounted = `q.block_state('${wallMount}')`;
const slim = "q.block_state('wall:slim')";
const axis = "q.block_state('wall:slim_bit')";
const connection = (side) => `q.block_state('wall:connect_${side}')`;
const straight = (connected, disconnected) =>
  "(" +
  [
    ...connected.map(connection),
    ...disconnected.map((side) => "!" + connection(side)),
  ].join(" && ") +
  ")";
function replaceStrings(value, replace) {
  if (typeof value === "string") return replace(value);
  if (Array.isArray(value))
    return value.map((entry) => replaceStrings(entry, replace));
  if (value && typeof value === "object")
    return Object.fromEntries(
      Object.entries(value).map(([k, v]) => [k, replaceStrings(v, replace)]),
    );
  return value;
}
for (const file of fs.readdirSync(blockDir, { recursive: true })) {
  if (!file.endsWith(".json")) continue;
  const target = path.join(blockDir, file);
  const source = fs.readFileSync(target, "utf8");
  const errors = [];
  const obj = jsonc.parse(source, errors, { allowTrailingComma: true });
  if (errors.length) throw Error(target + JSON.stringify(errors));
  const block = obj["minecraft:block"];
  const d = block.description;
  if (d.states?.["wall:slim"]) {
    delete d.states["wall:slim"];
    delete d.states["wall:slim_bit"];
    const ns = straight(["north", "south"], ["east", "west"]);
    const ew = straight(["east", "west"], ["north", "south"]);
    obj["minecraft:block"] = replaceStrings(block, (text) =>
      text
        .replaceAll(`${slim} && ${axis} == 'north_south'`, ns)
        .replaceAll(`${slim} && ${axis} == 'east_west'`, ew)
        .replaceAll(slim, `(${ns} || ${ew})`),
    );
    if (JSON.stringify(obj["minecraft:block"]).includes("wall:slim"))
      throw Error("Unconverted wall " + file);
    wallIds.push(d.identifier);
  } else if (
    d.traits?.["minecraft:placement_direction"]?.enabled_states.includes(
      rotation,
    )
  ) {
    delete d.traits["minecraft:placement_position"];
    d.states ??= {};
    d.states[wallMount] = [false, true];
    obj["minecraft:block"] = replaceStrings(block, (text) =>
      text
        .replaceAll(`${faceState} == 'up'`, `!${mounted}`)
        .replaceAll(`${faceState} != 'up'`, mounted)
        .replaceAll(`${faceState} == 'down'`, "false")
        .replace(
          /q\.block_state\('minecraft:block_face'\) == '(north|west|south|east)'/g,
          (_, side) =>
            `(${mounted} && q.block_state('${rotation}') == ${faces[side]})`,
        ),
    );
    if (JSON.stringify(obj["minecraft:block"]).includes("minecraft:block_face"))
      throw Error("Unconverted head face " + file);
    headIds.push(d.identifier);
  } else continue;
  fs.writeFileSync(target, JSON.stringify(obj, null, 2) + "\n");
}
if (wallIds.length !== 58 || headIds.length !== 182)
  throw Error("Unexpected block families");
fs.writeFileSync(
  path.join(root, "compacted.json"),
  JSON.stringify({ wallIds, headIds, faces }),
);
