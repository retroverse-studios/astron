// Asks ASTRON's own engine for every place, date and count that the book mentions, and writes book/sky.json.
//   pnpm build && node book/sky.mjs            writes it
//   pnpm build && node book/sky.mjs --check    stops if the file and the engine no longer agree
import { existsSync, readFileSync, writeFileSync } from "node:fs";
import * as core from "../packages/core/dist/index.js";
import { SwephProvider } from "../packages/core/dist/ephemeris/sweph-provider.js";
import { renderBouquet, renderWheel, LIGHT_THEME } from "../packages/charts/dist/index.js";
import { loadAtlas } from "../packages/atlas/dist/node.js";
import { localToUtc } from "../packages/atlas/dist/time.js";

const sky = new SwephProvider();
const atlas = loadAtlas();
const TROPICAL = { type: "tropical" };
const LAHIRI = { type: "sidereal", ayanamsa: "lahiri" };
const TEN = ["sun", "moon", "mercury", "venus", "mars", "jupiter", "saturn", "uranus", "neptune", "pluto"];
const SIGNS = core.SIGNS;
const { norm180 } = core;
const jd = (y, m, d, h = 0) => sky.julianDayUt(new Date(Date.UTC(y, m - 1, d) + h * 3600000));
const lon = (t, body, zodiac = TROPICAL) => sky.bodyPosition(t, body, zodiac).longitude;
const day = (t) => core.utcFromJulianDay(t).toISOString().slice(0, 10);
const round = (v, n = 2) => Number(v.toFixed(n));

const place = (name) => atlas.search(name, 1)[0];
function chart(date, time, town, zodiac = TROPICAL, houseSystem = "placidus") {
  const p = place(town);
  const at = localToUtc(date, time, p);
  return core.computeChart({ utc: at.utc, location: { latitude: p.latitude, longitude: p.longitude, name: p.name }, zodiac, houseSystem, bodies: TEN }, sky);
}
const small = (c) => ({
  utc: c.utc.toISOString(),
  at: Object.fromEntries(c.positions.map((p) => [p.body, { sign: p.sign, deg: round(p.signDegree), lon: round(p.longitude), house: p.house, back: p.retrograde }])),
  asc: round(c.houses.ascendant),
  mc: round(c.houses.midheaven),
  rising: core.signOf(c.houses.ascendant),
  cusps: c.houses.cusps.map((v) => round(v)),
  aspects: c.aspects.map((a) => [a.a, a.name, a.b, round(a.orb, 1)]),
});

const GEORGE = ["1985-10-19", "16:45", "Leeds"];
const NELL = ["1988-04-26", "07:10", "Bristol"];
const out = {};
const g = chart(...GEORGE), n = chart(...NELL);
out.george = small(g);
out.nell = small(n);
out.georgeStars = small(chart(...GEORGE, LAHIRI, "wholeSign"));
out.nellStars = small(chart(...NELL, LAHIRI, "wholeSign"));
out.systems = Object.fromEntries(["placidus", "wholeSign", "equal", "koch", "campanus", "regiomontanus", "porphyry"].map((s) => [s, small(chart(...GEORGE, TROPICAL, s))]).map(([s, c]) => [s, { cusps: c.cusps, houses: Object.fromEntries(TEN.map((b) => [b, c.at[b].house])) }]));
out.risingLater = Object.fromEntries(["16:30", "17:00", "17:15", "17:30", "18:00"].map((t) => [t, small(chart(GEORGE[0], t, GEORGE[2])).rising]));
const ink = { ...LIGHT_THEME, background: "none" };
out.wheel = renderWheel(g, { theme: ink });
out.wheelNell = renderWheel(n, { theme: ink });
const two = core.synastry(n, g);
out.two = two.aspects.map((a) => [a.a, a.name, a.b, round(a.orb, 1)]);
const flowers = core.synastryBouquet(two.aspects);
out.flowers = { blooms: flowers.blooms, thorns: flowers.thorns, buds: flowers.buds };
out.bouquet = renderBouquet(flowers, { theme: ink });

// the Indian side of George
const gm = lon(g.julianDayUt, "moon", LAHIRI);
out.mansion = { number: Math.floor(gm / (360 / 27)) + 1, quarter: Math.floor((gm % (360 / 27)) / (360 / 108)) + 1 };
out.dashas = core.vimshottariDashas(gm, g.utc).map((d) => [d.lord, d.start.toISOString().slice(0, 10), d.end.toISOString().slice(0, 10)]);
out.ninth = Object.fromEntries(TEN.map((b) => [b, core.vargaSign(lon(g.julianDayUt, b, LAHIRI), "d9")]));

// George later on: his returns, and the sky of one day against his chart
const crossings = (body, target, from, to, step) => core.findCrossings((t) => norm180(lon(t, body) - target), from, to, step).map(day);
out.returns = {
  saturn: crossings("saturn", out.george.at.saturn.lon, g.julianDayUt + 3000, g.julianDayUt + 365.25 * 62, 5),
  jupiter: crossings("jupiter", out.george.at.jupiter.lon, g.julianDayUt + 1000, g.julianDayUt + 365.25 * 50, 3),
  sun2027: core.solarReturn(sky, g, 2027).utc.toISOString(),
};
const visit = new Date("2027-03-06T11:00:00Z");
out.visit = { transits: core.findCrossAspects(core.computeChart({ utc: visit, bodies: TEN }, sky).positions, g.positions, core.TRANSIT_ASPECTS).map((a) => [a.a, a.name, a.b, round(a.orb, 1)]), at: Object.fromEntries(TEN.map((b) => [b, core.formatLongitude(lon(jd(2027, 3, 6, 11), b))])) };
const grown = core.secondaryProgression(sky, g, visit);
out.grown = Object.fromEntries(grown.positions.map((p) => [p.body, core.formatLongitude(p.longitude)]));

// the day the Sun arrives in each sign, by the clock at Greenwich
const arrives = SIGNS.map(() => ({}));
let spare = 0, days = 0;
for (let y = 1930; y <= 2025; y++)
  for (const [i, m] of [2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 0, 1].map((v, k) => [k, v]))
    for (let d = 17; d < 26; d++) {
      const a = Math.floor(lon(jd(y, m + 1, d), "sun") / 30), b = Math.floor(lon(jd(y, m + 1, d) + 1, "sun") / 30);
      if (a !== b) { arrives[i][d] = (arrives[i][d] ?? 0) + 1; spare++; }
    }
for (let y = 1930; y <= 2025; y++) days += (y % 4 ? 365 : 366);
out.arrives = arrives;
out.join = round(days / spare, 1);

// which sign the slow ones were in: every stay, 1930 to 2035
out.stays = {};
for (const body of ["jupiter", "saturn", "uranus", "neptune", "pluto"]) {
  const list = [];
  let was = -1;
  for (let t = jd(1930, 1, 1); t < jd(2036, 1, 1); t++) {
    const s = Math.floor(lon(t, body) / 30);
    if (s !== was) { list.push([SIGNS[s], day(t)]); was = s; }
  }
  out.stays[body] = list;
}

// how much of the time each one goes backwards, and how far Mercury and Venus get from the Sun, 1930 to 2025
out.back = {}; out.away = {};
for (const body of ["mercury", "venus", "mars", "jupiter", "saturn", "uranus", "neptune", "pluto"]) {
  let back = 0, all = 0, far = 0, same = 0;
  for (let t = jd(1930, 1, 1, 12); t < jd(2026, 1, 1); t++) {
    const p = sky.bodyPosition(t, body, TROPICAL), s = lon(t, "sun");
    all++; back += p.speed < 0;
    far = Math.max(far, Math.abs(norm180(p.longitude - s)));
    same += Math.floor(p.longitude / 30) === Math.floor(s / 30);
  }
  out.back[body] = round((100 * back) / all, 1);
  if (body === "mercury" || body === "venus") out.away[body] = { far: round(far, 1), same: round((100 * same) / all, 1) };
}
// how often the Sun and the Moon keep their signs when you count from the stars
let keep = 0, tried = 0;
for (let t = jd(1930, 1, 1, 12); t < jd(2026, 1, 1); t++) { tried++; keep += Math.floor(lon(t, "sun") / 30) === Math.floor(lon(t, "sun", LAHIRI) / 30); }
out.keepsSign = round((100 * keep) / tried, 1);
out.ayanamsa = { 1985: round(sky.ayanamsa(g.julianDayUt, "lahiri")), 2026: round(sky.ayanamsa(jd(2026, 1, 1), "lahiri")) };

// how long each sign takes to come up, in minutes, at Leeds and at Perth in Western Australia
const rise = (town) => {
  const p = place(town), tally = Object.fromEntries(SIGNS.map((s) => [s, 0]));
  for (let k = 0; k < 1436; k++) tally[core.signOf(sky.houses(jd(2026, 3, 1) + k / 1440, { latitude: p.latitude, longitude: p.longitude }, "wholeSign", TROPICAL).ascendant)]++;
  return tally;
};
out.rise = { leeds: rise("Leeds"), perth: rise("Perth, Australia") };

// what was coming up, for each sign of the Sun and each hour of the clock: one table for the north, one for the middle, one for the south
const RISING = { north: [52, ["London", 0], ["Leeds", 0], ["Berlin", 1]], middle: [38, ["New York", -5], ["Chicago", -6], ["Madrid", 0], ["Tokyo", 9]], south: [-34, ["Sydney", 10], ["Perth, Australia", 8], ["Cape Town", 2], ["Buenos Aires", -3]] };
const up = (t, latitude, longitude) => Math.floor(sky.houses(t, { latitude, longitude }, "wholeSign", TROPICAL).ascendant / 30);
out.rising = {};
for (const [name, [latitude, ...towns]] of Object.entries(RISING)) {
  const count = Array.from({ length: 12 }, () => Array.from({ length: 24 }, () => Array(12).fill(0)));
  for (let k = 0; k < 365; k++) for (let h = 0; h < 24; h++) for (const q of [0.125, 0.375, 0.625, 0.875]) {
    const t = jd(2001, 1, 1) + k + (h + q) / 24;
    count[Math.floor(lon(t, "sun") / 30)][h][up(t, latitude, 0)]++;
  }
  const table = count.map((r) => r.map((c) => c.indexOf(Math.max(...c))));
  const right = {};
  for (const [town, zone] of towns) {
    const p = place(town), hit = [0, 0, 0];
    for (let k = 0; k < 1096; k += 3) for (let h = 0; h < 24; h++) for (const q of [0.25, 0.75]) {
      const t = jd(2001, 1, 1) + k + (h + q - zone) / 24;
      const off = (up(t, p.latitude, p.longitude) - table[Math.floor(lon(t, "sun") / 30)][h] + 12) % 12;
      hit[off === 0 ? 0 : off === 1 || off === 11 ? 1 : 2]++;
    }
    right[p.name] = hit.map((v) => round((100 * v) / (366 * 48), 1));
  }
  out.rising[name] = { latitude, table, right };
}

// the Moon with a pencil: a number for the year, one for the month and the day itself, added, less 82, 55 or 27
const moons = [];
for (let y = 1930; y <= 2035; y++) for (let m = 1; m <= 12; m++) for (let d = 1; d <= new Date(Date.UTC(y, m, 0)).getUTCDate(); d++) moons.push([y, m - 1, d, Math.floor(lon(jd(y, m, d, 12), "moon") / 30)]);
const less = (v) => (v > 82 ? v - 82 : v > 55 ? v - 55 : v > 27 ? v - 27 : v);
let M = [0, 4, 4, 8, 10, 13, 16, 19, 23, 25, 1, 3], Y = {}, strip = [];
const speed = 360 / 27.321582, moonStart = (y) => lon(jd(y, 1, 1, 12), "moon") / speed;
for (let y = 1930; y <= 2035; y++) Y[y] = Math.round(moonStart(y)) % 27;
const score = () => {
  const seen = Array.from({ length: 29 }, () => Array(12).fill(0));
  for (const [y, m, d, s] of moons) seen[less(Y[y] + M[m] + d)][s]++;
  strip = seen.map((r) => r.indexOf(Math.max(...r)));
  return seen.reduce((a, r) => a + Math.max(...r), 0);
};
let best = score();
for (let again = true; again; ) {
  again = false;
  for (let m = 1; m < 12; m++) for (let v = 0; v < 27; v++) { const old = M[m]; M[m] = v; const s = score(); if (s > best) { best = s; again = true; } else M[m] = old; }
  score();
  for (let y = 1930; y <= 2035; y++) {
    const mine = moons.filter((r) => r[0] === y);
    let top = -1, pick = 0;
    for (let v = 0; v < 27; v++) { let h = 0; for (const [, m, d, s] of mine) h += strip[less(v + M[m] + d)] === s; if (h > top) { top = h; pick = v; } }
    if (Y[y] !== pick) { const old = Y[y]; Y[y] = pick; const s = score(); if (s > best) { best = s; again = true; } else Y[y] = old; }
  }
}
score();
let near = 0;
for (const [y, m, d, s] of moons) { const off = (strip[less(Y[y] + M[m] + d)] - s + 12) % 12; near += off === 0 || off === 1 || off === 11; }
out.moon = { year: Y, month: M, strip: strip.slice(1), right: round((100 * best) / moons.length, 1), near: round((100 * near) / moons.length, 1) };

// paths to draw: Mercury and Mars turning back, and eight years of Venus, seen from here
const path = (body, from, to, step) => { const r = []; for (let t = from; t <= to; t += step) { const p = sky.bodyPosition(t, body, TROPICAL); r.push([round(p.longitude, 3), round(p.latitude, 3), round(p.distance, 4)]); } return r; };
out.marsLoop = path("mars", jd(2026, 10, 15), jd(2027, 7, 1), 5);
out.venusFlower = path("venus", jd(2020, 1, 1), jd(2020, 1, 1) + 2920, 5);
out.stations = core.scanStations(sky, { from: new Date("2026-01-01T00:00:00Z"), days: 730 }).filter((s) => ["mercury", "venus", "mars"].includes(s.body)).map((s) => [s.body, s.type, s.utc.toISOString().slice(0, 10), core.formatLongitude(s.longitude)]);
// found when: where the three late planets were on the day somebody noticed them
out.found = { uranus: core.formatLongitude(lon(jd(1781, 3, 13, 22), "uranus")), neptune: core.formatLongitude(lon(jd(1846, 9, 23, 23), "neptune")), pluto: core.formatLongitude(lon(jd(1930, 2, 18, 23), "pluto")) };
// how far the March point has slipped against the stars, in degrees from its place in 2000
out.slip = Object.fromEntries([-127, 150, 1000, 1500, 2000, 2026, 2600].map((y) => [y, round(sky.ayanamsa(2451545 + (y - 2000) * 365.2422, "lahiri") - sky.ayanamsa(2451545, "lahiri"))]));
// the Sun's place on the first of each month, to say when it passes in front of which stars
out.sunByDay = path("sun", jd(2026, 1, 1, 12), jd(2026, 12, 31, 12), 1).map((p) => p[0]);

const file = new URL("sky.json", import.meta.url);
const text = JSON.stringify(out, null, 1).replace(/\[\s+([^[\]{}]*?)\s+\]/g, (m, inner) => "[" + inner.replace(/\s*\n\s*/g, " ") + "]") + "\n";
if (process.argv.includes("--check")) {
  if (!existsSync(file) || readFileSync(file, "utf8") !== text) { console.error("book/sky.json is not what the engine says now"); process.exit(1); }
  console.log("book/sky.json agrees with the engine");
} else { writeFileSync(file, text); console.log(`book/sky.json: ${(text.length / 1000).toFixed(0)} kB`); }
