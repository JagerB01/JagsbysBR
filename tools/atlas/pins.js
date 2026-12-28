/* Jagsby's realm atlas: site icons. Frontier keeps the list of sites and sends it when an atlas is opened.
   Each icon is a hidden item in an unused atlas slot. Its name carries the position as formatting codes that
   the atlas screen reads (ui/dynamic_ui_common.json, atlas_pin); its name and lore are the tooltip. */
var AP_FIRST = 100, AP_COUNT = 100, AP_NEAR = 10, AP_ICONS = new Set(__ICONS__);
var AP_FLAG = Array.from({ length: 19 }, (_, i) => `\xA7${i % 10}\xA7${"ab"[Math.floor(i / 10)]}`), AP_LEFT = 17, AP_PIN = 18;
var AP_WINDS = ["north", "north-east", "east", "south-east", "south", "south-west", "west", "north-west"];
var apSites = [], apHash = "", apParts, apViews = new Map(), apAsked = -100;
function apSpot(view, x, z) {
  const { config, settings, sourceOriginX, sourceOriginZ } = view, zoom = hv(settings.zoom), width = config.columns * 16, height = config.lines * 16;
  const px = (x / L2 - sourceOriginX) * zoom, pz = (z / L2 - sourceOriginZ) * zoom;
  if (px < 0 || pz < 0 || px >= width || pz >= height) return;
  const pitch = config.columns > 50 ? 5 : 260 / config.columns, unit = pitch / 16;
  return { x: 150 - width * unit / 2 + px * unit, z: (config.columns > 50 ? 7 : 8) + pz * unit * 0.9 };
}
function apWay(from, site) {
  const dx = site.x - from.x, dz = site.z - from.z, far = Math.round(Math.hypot(dx, dz));
  return far < 32 ? "You are here" : `${far} blocks ${AP_WINDS[(Math.round(Math.atan2(dx, -dz) / (Math.PI / 4)) + 8) % 8]}`;
}
function apLayout(view, from) {
  const placed = [], order = apSites.filter((s) => s.dim === view.dimId).map((s) => ({ s, spot: apSpot(view, s.x, s.z), far: Math.hypot(s.x - from.x, s.z - from.z) })).filter((e) => e.spot);
  order.sort((a, b) => (b.s.icon === "settlement") - (a.s.icon === "settlement") || a.far - b.far);
  for (const { s, spot } of order) {
    const near = placed.find((p) => Math.abs(p.x - spot.x) < AP_NEAR && Math.abs(p.z - spot.z) < AP_NEAR);
    near ? near.also.push(s.name) : placed.length < AP_COUNT && placed.push({ site: s, x: spot.x, z: spot.z, also: [] });
  }
  return placed;
}
function apItem({ site, x, z, also }, from) {
  const gx = Math.min(299, Math.max(0, Math.round(x))), gz = Math.min(215, Math.max(0, Math.round(z)));
  let flags = AP_FLAG[AP_PIN] + (gx > 165 ? AP_FLAG[AP_LEFT] : "");
  for (let i = 0; i < 9; i++) gx & 1 << i && (flags += AP_FLAG[i]);
  for (let i = 0; i < 8; i++) gz & 1 << i && (flags += AP_FLAG[9 + i]);
  const item = new UG(`5fs_br:poi_${site.icon}`, 1), lore = [...site.lines.map((l) => `\xA7r\xA7e${l}`), `\xA7r\xA77${apWay(from, site)}`, `\xA7r\xA77X ${site.x}, Z ${site.z}`];
  also.length && lore.push(`\xA7r\xA78Also here: ${also.slice(0, 4).join(", ")}${also.length > 4 ? ` and ${also.length - 4} more` : ""}`);
  return item.nameTag = `${flags}\xA7r\xA7f${site.name}`, item.setLore(lore), item;
}
function apDraw(container, view, from) {
  const pins = apLayout(view, from);
  for (let i = 0; i < AP_COUNT; i++) try {
    container.setItem(AP_FIRST + i, pins[i] ? apItem(pins[i], from) : void 0);
  } catch {
    return;
  }
}
function apOpen(container, view, from, open, playerId) {
  playerId && apViews.set(playerId, { container, view, from: { x: from.x, z: from.z }, open }), apDraw(container, view, from);
  if (gd.currentTick - apAsked >= 20) {
    apAsked = gd.currentTick;
    try {
      gd.sendScriptEvent("jagsby_frontier:atlas_request", apHash);
    } catch (error) {
      console.warn("Atlas sites", error);
    }
  }
}
function apRead(message) {
  const { h, i, n, s } = JSON.parse(message);
  if (typeof h != "string" || !Array.isArray(s) || !(i >= 0 && i < n)) return;
  apParts?.h === h && apParts.n === n || (apParts = { h, n, pages: new Map() }), apParts.pages.set(i, s);
  if (apParts.pages.size < n) return;
  const rows = [];
  for (let p = 0; p < n; p++) rows.push(...apParts.pages.get(p));
  apParts = void 0, apHash = h, apSites = rows.filter((r) => AP_ICONS.has(r[0]) && Number.isFinite(r[1]) && Number.isFinite(r[2])).map(([icon, x, z, dim, name, ...lines]) => ({ icon, x, z, dim: ["ow", "ne", "end"][dim] ?? "ow", name: String(name), lines: lines.map(String) }));
  for (const [id, v] of apViews) v.open() ? apDraw(v.container, v.view, v.from) : apViews.delete(id);
}
gd.afterEvents.scriptEventReceive.subscribe(({ id, message }) => {
  if (id === "jagsby:atlas_sites") try {
    apRead(message);
  } catch (error) {
    console.warn("Atlas sites", error);
  }
}, { namespaces: ["jagsby"] });
pd.afterEvents.playerLeave.subscribe(({ playerId }) => apViews.delete(playerId));
