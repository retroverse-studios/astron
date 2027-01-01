#!/usr/bin/env node
import {
  formatCity,
  formatOffset,
  lmtOffsetMinutes,
  localToUtc,
  type Atlas,
} from "@astron/atlas";
import { loadAtlas } from "@astron/atlas/node";
import {
  antardashas,
  BODY_GLYPHS,
  BODY_NAMES,
  candidateTimes,
  rectify,
  scanElectional,
  compositeChart,
  computeChart,
  dashaAt,
  davisonChart,
  dignities,
  harmonicChart,
  partOfSpirit,
  SIGNS,
  synastry,
  synastryBouquet,
  vimshottariDashas,
  findCrossAspects,
  formatLongitude,
  houseOf,
  isDayChart,
  lunarReturn,
  MAJOR_ASPECTS,
  nakshatraOf,
  profectionAt,
  readSect,
  ageOn,
  TRADITIONAL_BODIES,
  MINOR_ASPECTS,
  partOfFortune,
  scanIngresses,
  scanLunations,
  scanStations,
  scanTransits,
  scanVoidOfCourse,
  secondaryProgression,
  solarArcDirections,
  solarReturn,
  vargaSign,
  type Aspect,
  type Ayanamsa,
  type Body,
  type CalendarSystem,
  type Chart,
  type ChartInput,
  type GeoLocation,
  type HouseSystem,
  type RulershipScheme,
  type TransitHit,
  type Varga,
} from "@astron/core";
import { SwephProvider } from "@astron/core/sweph";
import { fixedStarContacts } from "@astron/core";
import {
  aiReading,
  DEFAULT_AI_MODEL,
  FLUENT_PROVENANCE,
  fluentPlacement,
  INTERPRETATION_DISCLAIMER,
  NAKSHATRA_NOTES,
  mergeContent,
  overridesNote,
  parseOverrides,
  readChart,
  type ContentSet,
} from "@astron/interpret";
import { LIGHT_THEME, renderBouquet, renderWheel } from "@astron/charts";
import { renderReport } from "./report.js";
import {
  parseChoice,
  parseDateAt,
  parseIntInRange,
  parseLatitude,
  parseList,
  parseLongitude,
} from "./validate.js";
import { Command } from "commander";
import { DateTime } from "luxon";
import { readFileSync, writeFileSync } from "node:fs";

const ALL_BODIES = Object.keys(BODY_NAMES) as Body[];
const HOUSE_SYSTEMS = [
  "placidus",
  "wholeSign",
  "equal",
  "koch",
  "campanus",
  "regiomontanus",
  "porphyry",
] as const satisfies readonly HouseSystem[];
const AYANAMSAS = [
  "lahiri",
  "raman",
  "krishnamurti",
  "faganBradley",
] as const satisfies readonly Ayanamsa[];
const VARGAS = [
  "d1",
  "d2",
  "d3",
  "d7",
  "d9",
  "d10",
  "d12",
  "d30",
  "d60",
] as const satisfies readonly Varga[];

function parseVarga(value: string): Varga {
  return parseChoice(value.toLowerCase(), "--varga", VARGAS);
}

interface CommonOpts {
  time?: string;
  zone?: string;
  lat?: string;
  lon?: string;
  place?: string;
  houses: string;
  sidereal?: string | boolean;
  varga?: string;
  harmonic?: string;
  minorAspects?: boolean;
  json?: boolean;
  timeStandard?: "auto" | "iana" | "lmt";
  julian?: boolean;
  svg?: string;
  light?: boolean;
  read?: boolean | string;
  aiModel?: string;
  aiVoice?: string;
  content?: string;
  stars?: boolean;
  report?: string;
}

function loadContent(opts: CommonOpts): {
  content?: ContentSet;
  note?: string;
} {
  if (!opts.content) return {};
  const overrides = parseOverrides(readFileSync(opts.content, "utf8"));
  return { content: mergeContent(overrides), note: overridesNote(overrides) };
}

type ReadMode = "parts" | "fluent" | "ai";

function readMode(opts: CommonOpts): ReadMode | undefined {
  if (!opts.read) return undefined;
  const mode = opts.read === true ? "parts" : opts.read;
  if (mode !== "parts" && mode !== "fluent" && mode !== "ai") {
    fail(`--read mode must be parts, fluent or ai (got "${mode}")`);
  }
  return mode;
}

function printFluentReading(chart: Chart, content?: ContentSet): void {
  console.log("\n  THE READING (built-in fluent set)");
  for (const p of chart.positions) {
    console.log(
      `\n  ${BODY_GLYPHS[p.body]} ${BODY_NAMES[p.body]} in ${p.sign}${p.house ? `, house ${p.house}` : ""}`,
    );
    console.log(`  ${fluentPlacement(p.body, p.sign, p.house, content)}`);
  }
  console.log(`\n  ${FLUENT_PROVENANCE}`);
  console.log(`\n  ${INTERPRETATION_DISCLAIMER}`);
}

async function printAiReading(
  chart: Chart,
  scheme: RulershipScheme,
  opts: CommonOpts,
): Promise<void> {
  const apiKey = process.env["ANTHROPIC_API_KEY"];
  if (!apiKey)
    fail(
      "--read ai needs ANTHROPIC_API_KEY in the environment (your own key; ASTRON has no server)",
    );
  console.log(
    "\n  (calling Anthropic with your key — this is the one mode where chart data leaves your machine)",
  );
  const result = await aiReading(chart, scheme, {
    apiKey,
    model: opts.aiModel,
    voice: opts.aiVoice,
  });
  console.log(`\n  THE READING (AI, live)\n`);
  console.log(
    result.text
      .split("\n")
      .map((l) => `  ${l}`)
      .join("\n"),
  );
  console.log(`\n  ${result.provenance}`);
}

function printReading(
  chart: Chart,
  scheme: RulershipScheme,
  content?: ContentSet,
): void {
  const reading = readChart(chart, scheme, { content });
  console.log("\n  THE READING, IN PARTS");
  for (const r of reading.placements) {
    const where = `${r.position.sign}${r.position.house ? `, house ${r.position.house}` : ""}`;
    console.log(
      `\n  ${BODY_GLYPHS[r.position.body]} ${BODY_NAMES[r.position.body]} in ${where}`,
    );
    console.log(`     the planet  ${r.archetype}`);
    console.log(`     light       ${r.sign.light}`);
    console.log(`     truth       ${r.sign.truth}`);
    console.log(`     shadow      ${r.sign.shadow}`);
    if (r.house) console.log(`     the house   ${r.house}`);
    for (const d of r.dignityNotes) console.log(`     dignity     ${d}`);
  }
  console.log("\n  ASPECT READINGS (orb ≤ 4°)");
  for (const r of reading.aspects) {
    console.log(
      `\n  ${BODY_GLYPHS[r.aspect.a]}–${BODY_GLYPHS[r.aspect.b]} ${BODY_NAMES[r.aspect.a]} ${r.aspect.name} ${BODY_NAMES[r.aspect.b]}`,
    );
    console.log(`     pairing     ${r.pairing}`);
    console.log(`     light       ${r.lenses.light}`);
    console.log(`     truth       ${r.lenses.truth}`);
    console.log(`     shadow      ${r.lenses.shadow}`);
  }
  console.log(`\n  ${reading.disclaimer}`);
}

function printStars(chart: Chart, provider: SwephProvider): void {
  const contacts = fixedStarContacts(provider, chart);
  console.log("\n  FIXED STAR CONTACTS (conjunctions, orb ≤ 1°)");
  if (!contacts.length) {
    console.log("  (none — the bright stars pass this chart quietly)");
    return;
  }
  for (const c of contacts) {
    const point =
      c.point === "asc"
        ? "Ascendant"
        : c.point === "mc"
          ? "Midheaven"
          : BODY_NAMES[c.point];
    console.log(
      `  ${c.star.padEnd(12)} ${formatLongitude(c.starLongitude).padEnd(19)} conjunct ${point}  orb ${c.orb.toFixed(2)}°`,
    );
  }
}

function maybeWriteSvg(opts: CommonOpts, render: () => string): void {
  if (!opts.svg) return;
  writeFileSync(opts.svg, render());
  if (!opts.json) console.log(`(wheel written to ${opts.svg})\n`);
}

function wheelTheme(opts: CommonOpts) {
  return opts.light ? { theme: LIGHT_THEME } : {};
}

let sharedAtlas: Atlas | undefined;
function getAtlas(): Atlas {
  return (sharedAtlas ??= loadAtlas());
}

interface ResolvedMoment {
  utc: Date;
  calendar: CalendarSystem;
  location?: GeoLocation;
  zone: string;
  /** Wall-clock time as entered, for display. */
  wall: DateTime;
  timeNote?: string;
  noTime: boolean;
}

function fail(message: string): never {
  console.error(message);
  process.exit(1);
}

/**
 * Turn CLI date/time/place options into a UTC instant and location.
 * Place comes from --lat/--lon, or an atlas lookup of --place.
 * Pre-standard-time dates use the place's own Local Mean Time; --julian
 * dates are always LMT (time zones postdate the Gregorian reform).
 */
function resolveMoment(dateStr: string, opts: CommonOpts): ResolvedMoment {
  let location: GeoLocation | undefined;
  let zone = opts.zone;
  if (opts.lat !== undefined && opts.lon !== undefined) {
    location = {
      latitude: parseLatitude(opts.lat),
      longitude: parseLongitude(opts.lon),
      name: opts.place,
    };
  } else if (opts.place) {
    const city = getAtlas().bestMatch(opts.place);
    if (!city) {
      const near = getAtlas().search(opts.place.split(",")[0]!, 3);
      fail(
        `No atlas match for "${opts.place}".` +
          (near.length
            ? ` Closest: ${near.map(formatCity).join(" · ")}`
            : " Try 'astron atlas <name>' or give --lat/--lon."),
      );
    }
    location = {
      latitude: city.latitude,
      longitude: city.longitude,
      name: formatCity(city),
    };
    zone ??= city.timezone;
  }
  zone ??= "UTC";

  const noTime = !opts.time;
  const time = opts.time ?? "12:00";
  const calendar: CalendarSystem = opts.julian ? "julian" : "gregorian";
  const wall = DateTime.fromISO(`${dateStr}T${time}`, { zone: "UTC" });
  if (!wall.isValid) fail(`Invalid date/time: ${wall.invalidExplanation}`);

  if (opts.julian) {
    const offset = location ? lmtOffsetMinutes(location.longitude) : 0;
    return {
      utc: wall.minus({ minutes: offset }).toJSDate(),
      calendar,
      location,
      zone,
      wall,
      noTime,
      timeNote: location
        ? `Julian calendar; Local Mean Time ${formatOffset(offset)} from longitude`
        : "Julian calendar",
    };
  }

  const resolved = localToUtc(
    dateStr,
    time,
    { longitude: location?.longitude ?? 0, zone },
    { timeStandard: location ? (opts.timeStandard ?? "auto") : "iana" },
  );
  return {
    utc: resolved.utc,
    calendar,
    location,
    zone,
    wall,
    noTime,
    timeNote:
      resolved.method === "lmt"
        ? `pre-standard time: Local Mean Time ${formatOffset(resolved.offsetMinutes)} from longitude, not ${zone}`
        : undefined,
  };
}

function buildInput(moment: ResolvedMoment, opts: CommonOpts): ChartInput {
  if (!opts.json) {
    if (!moment.location) {
      console.log(
        "(no place given: computing a planets-only chart, no houses)\n",
      );
    } else if (moment.noTime) {
      console.log(
        "(no --time given: using noon, houses omitted — treat Moon degree as ±6°)\n",
      );
    }
    if (moment.timeNote) console.log(`(${moment.timeNote})\n`);
  }
  const sidereal = opts.sidereal;
  return {
    utc: moment.utc,
    calendar: moment.calendar,
    location: moment.noTime ? undefined : moment.location,
    zodiac: sidereal
      ? {
          type: "sidereal",
          ayanamsa:
            typeof sidereal === "string"
              ? parseChoice(sidereal, "--sidereal", AYANAMSAS)
              : "lahiri",
        }
      : { type: "tropical" },
    houseSystem: parseChoice(opts.houses, "--houses", HOUSE_SYSTEMS),
    aspectDefs: opts.minorAspects
      ? [...MAJOR_ASPECTS, ...MINOR_ASPECTS]
      : undefined,
  };
}

/** Vedic charts read dignities with traditional rulers; Western with modern. */
function schemeFor(chart: Chart): RulershipScheme {
  return chart.zodiac.type === "sidereal" ? "traditional" : "modern";
}

function chartToJson(
  chart: Chart,
  opts: CommonOpts,
  moment?: ResolvedMoment,
): object {
  const scheme = schemeFor(chart);
  return {
    ...chart,
    positions: chart.positions.map((p) => ({
      ...p,
      formatted: formatLongitude(p.longitude),
      dignities: dignities(p.body, p.sign, scheme),
      ...(opts.varga
        ? {
            [opts.varga.toLowerCase()]: vargaSign(
              p.longitude,
              parseVarga(opts.varga),
            ),
          }
        : {}),
    })),
    partOfFortune: partOfFortune(chart),
    sect: chart.houses
      ? isDayChart(
          chart.positions.find((p) => p.body === "sun")!.longitude,
          chart.houses.ascendant,
        )
        ? "day"
        : "night"
      : undefined,
    rulershipScheme: scheme,
    ...(moment?.timeNote ? { timeNote: moment.timeNote } : {}),
  };
}

function printHeader(chart: Chart, moment: ResolvedMoment): void {
  const zodiacLabel =
    chart.zodiac.type === "tropical"
      ? "Tropical"
      : `Sidereal (${chart.zodiac.ayanamsa}, ayanamsa ${chart.ayanamsaValue?.toFixed(2)}°)`;
  console.log("═".repeat(64));
  const calNote = moment.calendar === "julian" ? " (Julian cal.)" : "";
  console.log(
    `  ${moment.wall.toFormat("d LLLL yyyy, HH:mm")} ${moment.zone}${calNote}  (${chart.utc.toISOString().slice(0, 16)}Z)`,
  );
  if (moment.location) {
    const { latitude, longitude, name } = moment.location;
    console.log(
      `  ${name ?? "location"}: ${latitude.toFixed(2)}°, ${longitude.toFixed(2)}°`,
    );
  }
  console.log(
    `  Zodiac: ${zodiacLabel}${chart.houses ? `   Houses: ${chart.houses.system}` : ""}`,
  );
  console.log("═".repeat(64));
}

function printPositions(chart: Chart): void {
  const scheme = schemeFor(chart);
  console.log("\n  PLANETS");
  for (const p of chart.positions) {
    const name = BODY_NAMES[p.body].padEnd(18);
    const pos = formatLongitude(p.longitude).padEnd(19);
    const house = (
      p.house ? `house ${String(p.house).padStart(2)}` : ""
    ).padEnd(10);
    const rx = p.retrograde ? "℞ " : "  ";
    const dig = dignities(p.body, p.sign, scheme).join(", ");
    console.log(`  ${BODY_GLYPHS[p.body]}  ${name}${pos}${house}${rx}${dig}`);
  }
}

function printAnglesAndLots(chart: Chart): void {
  if (!chart.houses) return;
  console.log("\n  ANGLES & HOUSES");
  console.log(
    `  ASC ${formatLongitude(chart.houses.ascendant).padEnd(20)}MC ${formatLongitude(chart.houses.midheaven)}`,
  );
  const pof = partOfFortune(chart);
  const pos = partOfSpirit(chart);
  if (pof !== undefined) {
    const sun = chart.positions.find((p) => p.body === "sun")!;
    const sect = isDayChart(sun.longitude, chart.houses.ascendant)
      ? "day"
      : "night";
    console.log(
      `  ⊗   Part of Fortune ${formatLongitude(pof)}  (${sect} chart)`,
    );
  }
  if (pos !== undefined) {
    console.log(`  ⊙̸   Part of Spirit  ${formatLongitude(pos)}`);
  }
  const cuspCols = chart.houses.cusps
    .map((c, i) => `${String(i + 1).padStart(2)}: ${formatLongitude(c)}`)
    .map((s) => s.padEnd(24));
  for (let i = 0; i < 12; i += 2) {
    console.log(`  ${cuspCols[i]}${cuspCols[i + 1] ?? ""}`);
  }
}

function printAspects(
  aspects: Aspect[],
  title = "ASPECTS",
  showApplying = true,
): void {
  if (!aspects.length) return;
  console.log(`\n  ${title}`);
  for (const a of aspects) {
    const label = `${BODY_NAMES[a.a]} ${a.name} ${BODY_NAMES[a.b]}`.padEnd(36);
    const motion = showApplying
      ? `  ${a.applying ? "applying" : "separating"}`
      : "";
    console.log(
      `  ${BODY_GLYPHS[a.a]}–${BODY_GLYPHS[a.b]}  ${label}orb ${a.orb.toFixed(1)}°${motion}`,
    );
  }
}

function printVarga(chart: Chart, vargaOpt: string): void {
  const varga = parseVarga(vargaOpt);
  console.log(`\n  VARGA ${varga.toUpperCase()}`);
  for (const p of chart.positions) {
    console.log(
      `  ${BODY_GLYPHS[p.body]}  ${BODY_NAMES[p.body].padEnd(18)}${vargaSign(p.longitude, varga)}`,
    );
  }
}

function printChart(
  chart: Chart,
  moment: ResolvedMoment,
  opts: CommonOpts,
  showApplying = true,
): void {
  for (const w of chart.warnings ?? []) console.log(`(${w})`);
  printHeader(chart, moment);
  printPositions(chart);
  printAnglesAndLots(chart);
  printAspects(chart.aspects, "ASPECTS", showApplying);
  if (opts.varga) printVarga(chart, opts.varga);
  if (opts.harmonic) {
    const n = parseIntInRange(opts.harmonic, "--harmonic", 1, 360);
    const h = harmonicChart(chart, n);
    console.log(`\n  HARMONIC ${n}`);
    for (const p of h.positions) {
      console.log(
        `  ${BODY_GLYPHS[p.body]}  ${BODY_NAMES[p.body].padEnd(18)}${formatLongitude(p.longitude)}`,
      );
    }
  }
  console.log();
}

function addCommonOptions(cmd: Command): Command {
  return cmd
    .option("-t, --time <HH:MM>", "local clock time of birth/event")
    .option("-z, --zone <iana>", "IANA time zone (default: the place's zone)")
    .option("-p, --place <query>", 'place lookup, e.g. "Perth" or "Perth, UK"')
    .option(
      "--lat <deg>",
      "latitude, degrees north-positive (overrides --place coords)",
    )
    .option("--lon <deg>", "longitude, degrees east-positive")
    .option(
      "--houses <system>",
      "placidus|wholeSign|equal|koch|campanus|regiomontanus|porphyry",
      "placidus",
    )
    .option(
      "--sidereal [ayanamsa]",
      "sidereal zodiac: lahiri (default), raman, krishnamurti, faganBradley",
    )
    .option("--varga <dN>", "divisional chart: d1 d2 d3 d7 d9 d10 d12 d30 d60")
    .option("--harmonic <n>", "also show the nth harmonic positions")
    .option("--minor-aspects", "include minor aspects")
    .option(
      "--time-standard <mode>",
      "auto|iana|lmt — how to interpret clock time",
      "auto",
    )
    .option(
      "--julian",
      "date is in the Julian calendar (implies Local Mean Time)",
    )
    .option("--svg <path>", "write a chart wheel SVG to this file")
    .option("--light", "use the ink-on-paper wheel theme (with --svg)")
    .option(
      "--read [mode]",
      "interpretation: parts (labelled, no AI) | fluent (built-in AI-written set) | ai (live via your ANTHROPIC_API_KEY)",
    )
    .option(
      "--ai-model <model>",
      `model for --read ai (default ${DEFAULT_AI_MODEL})`,
    )
    .option(
      "--ai-voice <voice>",
      "voice for --read ai: pirate|bard|bubble|professor|politician|noir|grandma|sportscaster|robot|dj, or free text",
    )
    .option(
      "--content <path>",
      "personalised text overrides (JSON exported from the app's Library tab)",
    )
    .option(
      "--stars",
      "list fixed-star conjunctions (royal + bright stars, 1° orb)",
    )
    .option(
      "--report <path>",
      "write a printable HTML report (print to PDF from a browser)",
    )
    .option("--json", "machine-readable JSON output");
}

const program = new Command()
  .name("astron")
  .description("ASTRON — astrology charts from the command line")
  .version("0.1.0");

addCommonOptions(
  program
    .command("natal")
    .description("cast a natal (or any event) chart")
    .requiredOption("-d, --date <YYYY-MM-DD>", "local date of birth/event"),
).action(async (opts: CommonOpts & { date: string }) => {
  const provider = new SwephProvider();
  const moment = resolveMoment(opts.date, opts);
  const chart = computeChart(buildInput(moment, opts), provider);
  const scheme = schemeFor(chart);
  const mode = readMode(opts);
  const loaded = mode || opts.report ? loadContent(opts) : {};
  maybeWriteSvg(opts, () => renderWheel(chart, wheelTheme(opts)));
  if (opts.report) {
    writeFileSync(
      opts.report,
      renderReport(
        chart,
        {
          title: `Natal chart — ${moment.wall.toFormat("d LLLL yyyy, HH:mm")} ${moment.zone}`,
          subtitle: moment.location?.name ?? "location withheld",
        },
        scheme,
        fixedStarContacts(provider, chart),
        loaded.content,
      ),
    );
    if (!opts.json)
      console.log(
        `(report written to ${opts.report} — print to PDF from a browser)\n`,
      );
  }
  if (opts.json) {
    const reading =
      mode === "parts"
        ? readChart(chart, scheme, { content: loaded.content })
        : mode === "fluent"
          ? {
              paragraphs: chart.positions.map((p) => ({
                body: p.body,
                text: fluentPlacement(p.body, p.sign, p.house, loaded.content),
              })),
              provenance: FLUENT_PROVENANCE,
            }
          : mode === "ai"
            ? await aiReading(chart, scheme, {
                apiKey:
                  process.env["ANTHROPIC_API_KEY"] ??
                  fail("ANTHROPIC_API_KEY required for --read ai"),
                model: opts.aiModel,
                voice: opts.aiVoice,
              })
            : undefined;
    console.log(
      JSON.stringify(
        {
          ...chartToJson(chart, opts, moment),
          ...(reading ? { reading, readingMode: mode } : {}),
          ...(opts.stars
            ? { starContacts: fixedStarContacts(provider, chart) }
            : {}),
        },
        null,
        2,
      ),
    );
  } else {
    printChart(chart, moment, opts);
    if (opts.stars) printStars(chart, provider);
    const loaded = mode ? loadContent(opts) : {};
    if (loaded.note) console.log(`\n  (${loaded.note})`);
    if (mode === "parts") printReading(chart, scheme, loaded.content);
    if (mode === "fluent") printFluentReading(chart, loaded.content);
    if (mode === "ai") await printAiReading(chart, scheme, opts);
  }
});

addCommonOptions(
  program
    .command("now")
    .description("chart of this exact moment (transits / horary)"),
).action((opts: CommonOpts) => {
  const probe = resolveMoment("2000-01-01", { ...opts, time: "12:00" });
  const nowLocal = DateTime.now().setZone(probe.zone);
  const moment = resolveMoment(nowLocal.toISODate()!, {
    ...opts,
    zone: probe.zone,
    time: nowLocal.toFormat("HH:mm"),
  });
  const chart = computeChart(buildInput(moment, opts), new SwephProvider());
  maybeWriteSvg(opts, () => renderWheel(chart, wheelTheme(opts)));
  if (opts.json) {
    console.log(JSON.stringify(chartToJson(chart, opts, moment), null, 2));
  } else {
    printChart(chart, moment, opts);
  }
});

addCommonOptions(
  program
    .command("transits")
    .description("current (or chosen) sky against a natal chart")
    .requiredOption("-d, --date <YYYY-MM-DD>", "natal date")
    .option("--on <YYYY-MM-DD>", "transit date (default: today)")
    .option("--at <HH:MM>", "transit time (default: now / noon with --on)")
    .option("--scan <days>", "list exact transit hits in the coming N days")
    .option("--moon", "include the transiting Moon in --scan"),
).action(
  (
    opts: CommonOpts & {
      date: string;
      on?: string;
      at?: string;
      scan?: string;
      moon?: boolean;
    },
  ) => {
    const provider = new SwephProvider();
    const natalMoment = resolveMoment(opts.date, opts);
    const natal = computeChart(buildInput(natalMoment, opts), provider);

    const zone = natalMoment.zone;
    const transitDate = opts.on ?? DateTime.now().setZone(zone).toISODate()!;
    const transitTime =
      opts.at ??
      (opts.on ? "12:00" : DateTime.now().setZone(zone).toFormat("HH:mm"));
    const sky = computeChart(
      {
        utc: localToUtc(transitDate, transitTime, {
          longitude: natalMoment.location?.longitude ?? 0,
          zone,
        }).utc,
        zodiac: natal.zodiac,
      },
      provider,
    );
    // Transiting planets are read through the natal houses.
    if (natal.houses) {
      for (const p of sky.positions)
        p.house = houseOf(p.longitude, natal.houses);
    }
    const hits = findCrossAspects(sky.positions, natal.positions);
    maybeWriteSvg(opts, () =>
      renderWheel(natal, {
        ...wheelTheme(opts),
        outer: { positions: sky.positions, aspects: hits },
      }),
    );

    const scanDays = opts.scan
      ? parseIntInRange(opts.scan, "--scan", 1, 3660)
      : 0;
    const scanHits: TransitHit[] = scanDays
      ? scanTransits(
          provider,
          natal.positions,
          { from: sky.utc, days: scanDays, zodiac: natal.zodiac },
          opts.moon
            ? {
                bodies: [
                  "sun",
                  "moon",
                  "mercury",
                  "venus",
                  "mars",
                  "jupiter",
                  "saturn",
                  "uranus",
                  "neptune",
                  "pluto",
                  "chiron",
                ],
              }
            : {},
        )
      : [];

    if (opts.json) {
      console.log(
        JSON.stringify(
          {
            natal: chartToJson(natal, opts, natalMoment),
            transiting: sky.positions.map((p) => ({
              ...p,
              formatted: formatLongitude(p.longitude),
            })),
            transitUtc: sky.utc,
            aspects: hits,
            ...(scanDays ? { upcoming: scanHits } : {}),
          },
          null,
          2,
        ),
      );
      return;
    }

    printHeader(natal, natalMoment);
    console.log(`\n  TRANSITS for ${transitDate} ${transitTime} ${zone}`);
    for (const p of sky.positions) {
      const name = BODY_NAMES[p.body].padEnd(18);
      const pos = formatLongitude(p.longitude).padEnd(19);
      const house = p.house ? `natal house ${String(p.house).padStart(2)}` : "";
      const rx = p.retrograde ? "  ℞" : "";
      console.log(`  ${BODY_GLYPHS[p.body]}  ${name}${pos}${house}${rx}`);
    }
    printAspects(hits, "TRANSITING → NATAL (orb ≤ 3°)");
    if (scanDays) {
      console.log(
        `\n  EXACT HITS, NEXT ${scanDays} DAYS${opts.moon ? "" : " (Moon excluded; add --moon)"}`,
      );
      for (const h of scanHits) {
        const when = DateTime.fromJSDate(h.utc)
          .setZone(zone)
          .toFormat("yyyy-LL-dd HH:mm");
        const label =
          `${BODY_NAMES[h.transiting]} ${h.aspect} natal ${BODY_NAMES[h.natal]}`.padEnd(
            42,
          );
        console.log(
          `  ${when}  ${BODY_GLYPHS[h.transiting]}${h.retrograde ? "℞" : " "}–${BODY_GLYPHS[h.natal]}  ${label}`,
        );
      }
      if (!scanHits.length) console.log("  (none)");
    }
    console.log();
  },
);

addCommonOptions(
  program
    .command("return")
    .description("solar or lunar return chart")
    .argument("<kind>", "solar | lunar")
    .requiredOption("-d, --date <YYYY-MM-DD>", "natal date")
    .option("--year <YYYY>", "solar return year (default: current)")
    .option(
      "--after <YYYY-MM-DD>",
      "lunar return after this date (default: today)",
    ),
).action(function (
  this: Command,
  kind: string,
  opts: CommonOpts & { date: string; year?: string; after?: string },
) {
  if (kind !== "solar" && kind !== "lunar") fail("kind must be solar or lunar");
  const provider = new SwephProvider();
  const natalMoment = resolveMoment(opts.date, opts);
  const natal = computeChart(buildInput(natalMoment, opts), provider);
  const chart =
    kind === "solar"
      ? solarReturn(
          provider,
          natal,
          opts.year
            ? parseIntInRange(opts.year, "--year", 0, 9999)
            : new Date().getUTCFullYear(),
        )
      : lunarReturn(
          provider,
          natal,
          opts.after
            ? parseDateAt(opts.after, "--after", "00:00:00")
            : new Date(),
        );
  const local = DateTime.fromJSDate(chart.utc).setZone(natalMoment.zone);
  const moment: ResolvedMoment = {
    utc: chart.utc,
    calendar: "gregorian",
    location: chart.location,
    zone: natalMoment.zone,
    wall: DateTime.fromISO(local.toISO()!.slice(0, 16), { zone: "UTC" }),
    noTime: false,
    timeNote: `${kind} return for the natal chart of ${opts.date}`,
  };
  maybeWriteSvg(opts, () => renderWheel(chart, wheelTheme(opts)));
  if (opts.json) {
    console.log(JSON.stringify(chartToJson(chart, opts, moment), null, 2));
  } else {
    console.log(`(${moment.timeNote})\n`);
    printChart(chart, moment, opts);
  }
});

addCommonOptions(
  program
    .command("progressed")
    .description(
      "secondary progressed chart (and optional solar arc directions)",
    )
    .requiredOption("-d, --date <YYYY-MM-DD>", "natal date")
    .option(
      "--to <YYYY-MM-DD>",
      "date the progression is read for (default: today)",
    )
    .option("--solar-arc", "also list solar arc directed positions"),
).action(function (
  this: Command,
  opts: CommonOpts & { date: string; to?: string; solarArc?: boolean },
) {
  const provider = new SwephProvider();
  const natalMoment = resolveMoment(opts.date, opts);
  const natal = computeChart(buildInput(natalMoment, opts), provider);
  const target = opts.to ? parseDateAt(opts.to, "--to") : new Date();
  const prog = secondaryProgression(provider, natal, target);
  const arc = opts.solarArc
    ? solarArcDirections(provider, natal, target)
    : undefined;
  const moment: ResolvedMoment = {
    utc: prog.utc,
    calendar: "gregorian",
    location: prog.location,
    zone: "UTC",
    wall: DateTime.fromJSDate(prog.utc, { zone: "UTC" }),
    noTime: false,
    timeNote: `secondary progression of ${opts.date} read for ${opts.to ?? "today"}`,
  };
  if (opts.json) {
    console.log(
      JSON.stringify(
        {
          progressed: chartToJson(prog, opts, moment),
          ...(arc ? { solarArc: arc } : {}),
        },
        null,
        2,
      ),
    );
    return;
  }
  console.log(
    `(${moment.timeNote}; progressed houses are one convention of several)\n`,
  );
  printChart(prog, moment, opts);
  if (arc) {
    console.log(`  SOLAR ARC DIRECTIONS (arc ${arc.arc.toFixed(2)}°)`);
    for (const p of arc.positions) {
      console.log(
        `  ${BODY_GLYPHS[p.body]}  ${BODY_NAMES[p.body].padEnd(18)}${formatLongitude(p.longitude)}`,
      );
    }
    console.log();
  }
});

program
  .command("ephemeris")
  .description(
    "upcoming sky events: lunations, stations, ingresses, void-of-course Moon",
  )
  .option("--from <YYYY-MM-DD>", "start date (default: today)")
  .option("--days <n>", "window length in days", "14")
  .option("-z, --zone <iana>", "IANA time zone for display", "UTC")
  .option("--json", "machine-readable JSON output")
  .action(
    (opts: { from?: string; days: string; zone: string; json?: boolean }) => {
      const provider = new SwephProvider();
      const from = opts.from
        ? parseDateAt(opts.from, "--from", "00:00:00")
        : new Date();
      const days = parseIntInRange(opts.days, "--days", 1, 3660);
      const window = { from, days };
      const lunations = scanLunations(provider, window);
      const stations = scanStations(provider, window);
      const ingresses = scanIngresses(provider, window);
      const voc = scanVoidOfCourse(provider, window);
      if (opts.json) {
        console.log(
          JSON.stringify(
            { from, days, lunations, stations, ingresses, voidOfCourse: voc },
            null,
            2,
          ),
        );
        return;
      }
      const fmt = (d: Date) =>
        DateTime.fromJSDate(d).setZone(opts.zone).toFormat("yyyy-LL-dd HH:mm");
      const LUNATION_LABEL = {
        new: "● new moon",
        firstQuarter: "◐ first quarter",
        full: "○ full moon",
        lastQuarter: "◑ last quarter",
      };
      console.log(
        `\n  SKY EVENTS — ${days} days from ${fmt(from)} (${opts.zone})\n`,
      );
      const lines: { jd: number; text: string }[] = [
        ...lunations.map((e) => ({
          jd: e.jd,
          text: `${fmt(e.utc)}  ${LUNATION_LABEL[e.type]} at ${formatLongitude(e.longitude)}`,
        })),
        ...stations.map((e) => ({
          jd: e.jd,
          text: `${fmt(e.utc)}  ${BODY_GLYPHS[e.body]} ${BODY_NAMES[e.body]} stations ${e.type} at ${formatLongitude(e.longitude)}`,
        })),
        ...ingresses
          .filter((e) => e.body !== "moon")
          .map((e) => ({
            jd: e.jd,
            text: `${fmt(e.utc)}  ${BODY_GLYPHS[e.body]} ${BODY_NAMES[e.body]} ${e.retrograde ? "backs into" : "enters"} ${e.sign}`,
          })),
        ...voc.map((p) => ({
          jd: p.jdStart,
          text: `${fmt(p.start)}  ☽ void-of-course until ${fmt(p.end)} (enters ${p.entering})`,
        })),
      ].sort((a, b) => a.jd - b.jd);
      for (const l of lines) console.log(`  ${l.text}`);
      if (!lines.length) console.log("  (nothing found — quiet sky)");
      console.log();
    },
  );

interface PartnerOpts {
  date2: string;
  time2?: string;
  zone2?: string;
  place2?: string;
  lat2?: string;
  lon2?: string;
}

function addPartnerOptions(cmd: Command): Command {
  return cmd
    .requiredOption("--date2 <YYYY-MM-DD>", "second person's date of birth")
    .option("--time2 <HH:MM>", "second person's time of birth")
    .option(
      "--zone2 <iana>",
      "second person's time zone (default: their place's)",
    )
    .option("--place2 <query>", "second person's birthplace")
    .option("--lat2 <deg>", "second person's latitude")
    .option("--lon2 <deg>", "second person's longitude");
}

/** Resolve the partner's moment by mapping the *2 options onto CommonOpts. */
function resolvePartnerMoment(opts: CommonOpts & PartnerOpts): ResolvedMoment {
  return resolveMoment(opts.date2, {
    ...opts,
    time: opts.time2,
    zone: opts.zone2,
    place: opts.place2,
    lat: opts.lat2,
    lon: opts.lon2,
  });
}

function chartPair(
  opts: CommonOpts & PartnerOpts & { date: string },
  provider: SwephProvider,
): { a: Chart; b: Chart; momentA: ResolvedMoment; momentB: ResolvedMoment } {
  const momentA = resolveMoment(opts.date, opts);
  const momentB = resolvePartnerMoment(opts);
  return {
    a: computeChart(buildInput(momentA, opts), provider),
    b: computeChart(buildInput(momentB, opts), provider),
    momentA,
    momentB,
  };
}

function syntheticMoment(chart: Chart, note: string): ResolvedMoment {
  return {
    utc: chart.utc,
    calendar: "gregorian",
    location: chart.location,
    zone: "UTC",
    wall: DateTime.fromJSDate(chart.utc, { zone: "UTC" }),
    noTime: false,
    timeNote: note,
  };
}

addPartnerOptions(
  addCommonOptions(
    program
      .command("synastry")
      .description(
        "two natal charts compared: inter-aspects and house overlays",
      )
      .requiredOption("-d, --date <YYYY-MM-DD>", "first person's date of birth")
      .option(
        "--bouquet <path>",
        "write the compatibility bouquet SVG to this file",
      ),
  ),
).action(
  (opts: CommonOpts & PartnerOpts & { date: string; bouquet?: string }) => {
    const provider = new SwephProvider();
    const { a, b, momentA, momentB } = chartPair(opts, provider);
    const result = synastry(a, b);
    const bouquet = synastryBouquet(result.aspects);
    if (opts.bouquet) {
      writeFileSync(opts.bouquet, renderBouquet(bouquet, wheelTheme(opts)));
      if (!opts.json) console.log(`(bouquet written to ${opts.bouquet})\n`);
    }
    maybeWriteSvg(opts, () =>
      renderWheel(a, {
        ...wheelTheme(opts),
        // renderWheel's outer aspects take a = outer body, b = inner body;
        // synastry aspects are a = chart A (inner), b = chart B (outer).
        outer: {
          positions: b.positions,
          aspects: result.aspects.map((x) => ({ ...x, a: x.b, b: x.a })),
        },
      }),
    );
    if (opts.json) {
      console.log(
        JSON.stringify(
          {
            a: chartToJson(a, opts, momentA),
            b: chartToJson(b, opts, momentB),
            synastry: result,
            bouquet,
          },
          null,
          2,
        ),
      );
      return;
    }
    console.log(`\n  SYNASTRY — A: ${opts.date} × B: ${opts.date2}`);
    printHeader(a, momentA);
    printHeader(b, momentB);
    printAspects(
      result.aspects,
      "INTER-ASPECTS (A's planet → B's planet)",
      false,
    );
    const overlayLine = (o: { body: Body; house: number }) =>
      `${BODY_GLYPHS[o.body]} ${BODY_NAMES[o.body]} → house ${o.house}`;
    if (result.aInBHouses) {
      console.log("\n  A'S PLANETS IN B'S HOUSES");
      console.log("  " + result.aInBHouses.map(overlayLine).join("   "));
    }
    if (result.bInAHouses) {
      console.log("\n  B'S PLANETS IN A'S HOUSES");
      console.log("  " + result.bInAHouses.map(overlayLine).join("   "));
    }
    console.log("\n  THE BOUQUET");
    console.log(
      `  ✿ ${bouquet.blooms} bloom${bouquet.blooms === 1 ? "" : "s"}   ` +
        `⌇ ${bouquet.thorns} thorn${bouquet.thorns === 1 ? "" : "s"}   ` +
        `● ${bouquet.buds} bud${bouquet.buds === 1 ? "" : "s"}`,
    );
    console.log(`  ${bouquet.disclaimer}`);
    console.log();
  },
);

addPartnerOptions(
  addCommonOptions(
    program
      .command("composite")
      .description(
        "midpoint composite chart — the relationship as its own entity",
      )
      .requiredOption(
        "-d, --date <YYYY-MM-DD>",
        "first person's date of birth",
      ),
  ),
).action((opts: CommonOpts & PartnerOpts & { date: string }) => {
  const provider = new SwephProvider();
  const { a, b } = chartPair(opts, provider);
  const comp = compositeChart(a, b);
  const moment = syntheticMoment(
    comp,
    "midpoint composite; houses are whole-sign from the midpoint ascendant (one convention of several)",
  );
  maybeWriteSvg(opts, () => renderWheel(comp, wheelTheme(opts)));
  if (opts.json) {
    console.log(JSON.stringify(chartToJson(comp, opts, moment), null, 2));
  } else {
    console.log(`(${moment.timeNote})\n`);
    printChart(comp, moment, opts, false);
  }
});

addPartnerOptions(
  addCommonOptions(
    program
      .command("davison")
      .description("Davison chart — cast at the midpoint in time and space")
      .requiredOption(
        "-d, --date <YYYY-MM-DD>",
        "first person's date of birth",
      ),
  ),
).action((opts: CommonOpts & PartnerOpts & { date: string }) => {
  const provider = new SwephProvider();
  const { a, b } = chartPair(opts, provider);
  const dav = davisonChart(provider, a, b);
  const moment = syntheticMoment(
    dav,
    `Davison: midpoint in time and space of ${opts.date} and ${opts.date2}`,
  );
  maybeWriteSvg(opts, () => renderWheel(dav, wheelTheme(opts)));
  if (opts.json) {
    console.log(JSON.stringify(chartToJson(dav, opts, moment), null, 2));
  } else {
    console.log(`(${moment.timeNote})\n`);
    printChart(dav, moment, opts);
  }
});

addCommonOptions(
  program
    .command("dashas")
    .description(
      "the Moon's nakshatra and the Vimshottari mahadashas (Vedic; sidereal Moon)",
    )
    .requiredOption("-d, --date <YYYY-MM-DD>", "date of birth"),
).action((opts: CommonOpts & { date: string }) => {
  const provider = new SwephProvider();
  const moment = resolveMoment(opts.date, opts);
  // Vimshottari is defined on the sidereal Moon regardless of the display zodiac.
  const ayanamsa =
    typeof opts.sidereal === "string"
      ? parseChoice(opts.sidereal, "--sidereal", AYANAMSAS)
      : "lahiri";
  const moon = provider.bodyPosition(
    provider.julianDayUt(moment.utc, moment.calendar),
    "moon",
    { type: "sidereal", ayanamsa },
  );
  const nakshatra = nakshatraOf(moon.longitude);
  const periods = vimshottariDashas(moon.longitude, moment.utc);
  const now = new Date();
  const current = dashaAt(periods, now);

  if (opts.json) {
    console.log(
      JSON.stringify(
        {
          siderealMoon: moon.longitude,
          ayanamsa,
          nakshatra,
          mahadashas: periods,
          current: current
            ? { ...current, antardashas: antardashas(current) }
            : undefined,
        },
        null,
        2,
      ),
    );
    return;
  }

  const cap = (s: string) => s[0]!.toUpperCase() + s.slice(1);
  const fmtD = (d: Date) => DateTime.fromJSDate(d).toFormat("yyyy-LL-dd");
  console.log(
    `\n  THE MOON'S NAKSHATRA  ${nakshatra.name}, ${nakshatra.number} of 27, quarter ${nakshatra.pada}`,
  );
  console.log(
    `  ${nakshatra.symbol}; ${nakshatra.deity}; looked after by ${cap(nakshatra.lord)}`,
  );
  console.log(`  ${NAKSHATRA_NOTES[nakshatra.name]}`);
  console.log(
    `\n  VIMSHOTTARI MAHADASHAS  (sidereal ☽ ${formatLongitude(moon.longitude)}, ${ayanamsa})\n`,
  );
  for (const p of periods) {
    const marker = p === current ? "▶" : " ";
    console.log(
      `  ${marker} ${cap(p.lord).padEnd(9)}${fmtD(p.start)} → ${fmtD(p.end)}`,
    );
  }
  if (current) {
    console.log(`\n  ANTARDASHAS OF ${cap(current.lord).toUpperCase()}`);
    const subNow = dashaAt(antardashas(current), now);
    for (const s of antardashas(current)) {
      const marker =
        subNow && s.start.getTime() === subNow.start.getTime() ? "▶" : " ";
      console.log(
        `  ${marker} ${cap(current.lord)}–${cap(s.lord).padEnd(9)}${fmtD(s.start)} → ${fmtD(s.end)}`,
      );
    }
  }
  console.log();
});

addCommonOptions(
  program
    .command("profections")
    .description(
      "old Western: born by day or night, and the lord of each year (whole signs)",
    )
    .requiredOption("-d, --date <YYYY-MM-DD>", "date of birth")
    .option("--on <YYYY-MM-DD>", "the date to read (default today)"),
).action((opts: CommonOpts & { date: string; on?: string }) => {
  const provider = new SwephProvider();
  const moment = resolveMoment(opts.date, opts);
  // The old way is one fixed set of choices, whatever the display options say.
  const chart = computeChart(
    {
      utc: moment.utc,
      calendar: moment.calendar,
      location: moment.location,
      houseSystem: "wholeSign",
      bodies: TRADITIONAL_BODIES,
    },
    provider,
  );
  const sect = readSect(chart);
  if (moment.noTime || !sect || !chart.houses) {
    fail(
      "profections are counted from the rising sign: give --time and a place",
    );
  }
  const civil = (iso: string) => {
    const [year, month, day] = iso.split("-").map(Number);
    return { year: year!, month: month!, day: day! };
  };
  const on = opts.on
    ? parseDateAt(opts.on, "--on").toISOString().slice(0, 10)
    : DateTime.now().toISODate();
  const age = ageOn(civil(opts.date), civil(on));
  if (age < 0) fail("--on is before the birth");
  const ascendant = chart.houses.ascendant;
  const years = Array.from({ length: 12 }, (_, i) =>
    profectionAt(ascendant, age + i),
  );

  if (opts.json) {
    console.log(JSON.stringify({ on, ascendant, sect, years }, null, 2));
    return;
  }
  const names = (bodies: Body[]) =>
    bodies.map((b) => `${BODY_GLYPHS[b]} ${BODY_NAMES[b]}`).join(", ");
  console.log(`\n  BORN BY ${sect.sect.toUpperCase()}`);
  console.log(`  on your side   ${names(sect.inSect)}`);
  console.log(`  on the other   ${names(sect.outOfSect)}`);
  console.log(`  said to help   ${names([sect.helper])}`);
  console.log(`  said to be hard ${names([sect.trouble])}`);
  console.log(`\n  WHOSE YEAR IT IS  (${on})`);
  years.forEach((y, i) =>
    console.log(
      `  ${i === 0 ? "▶" : " "} age ${String(y.age).padEnd(4)}house ${String(y.house).padEnd(3)}${y.sign.padEnd(12)}${names([y.lord])}`,
    ),
  );
  console.log();
});

program
  .command("electional")
  .description("find windows worth choosing — the reverse of horary")
  .option("--from <YYYY-MM-DD>", "start date (default: today)")
  .option("--days <n>", "window length", "14")
  .option("-z, --zone <iana>", "display time zone", "UTC")
  .option("--allow-voc", "do not exclude void-of-course Moon periods")
  .option("--avoid-retro <bodies>", "comma list, e.g. mercury,venus")
  .option("--moon-signs <signs>", "comma list, e.g. Taurus,Cancer")
  .option("--waxing", "waxing Moon only (new → full)")
  .option("--json", "machine-readable JSON output")
  .action(
    (opts: {
      from?: string;
      days: string;
      zone: string;
      allowVoc?: boolean;
      avoidRetro?: string;
      moonSigns?: string;
      waxing?: boolean;
      json?: boolean;
    }) => {
      const provider = new SwephProvider();
      const from = opts.from
        ? parseDateAt(opts.from, "--from", "00:00:00")
        : new Date();
      const windows = scanElectional(
        provider,
        { from, days: parseIntInRange(opts.days, "--days", 1, 3660) },
        {
          avoidVoidOfCourse: !opts.allowVoc,
          avoidRetrograde: parseList(
            opts.avoidRetro,
            "--avoid-retro",
            ALL_BODIES,
          ),
          moonSigns: parseList(opts.moonSigns, "--moon-signs", SIGNS),
          waxingMoon: opts.waxing,
        },
      );
      if (opts.json) {
        console.log(JSON.stringify(windows, null, 2));
        return;
      }
      const fmtT = (d: Date) =>
        DateTime.fromJSDate(d).setZone(opts.zone).toFormat("yyyy-LL-dd HH:mm");
      console.log(`\n  ELECTIONAL WINDOWS (${opts.zone})\n`);
      for (const w of windows) {
        console.log(`  ${fmtT(w.start)} → ${fmtT(w.end)}   ☽ in ${w.moonSign}`);
      }
      if (!windows.length)
        console.log("  (no windows pass — loosen the criteria)");
      console.log(
        "\n  The windows dodge the classic cautions; whether a moment is right",
      );
      console.log(
        "  for your purpose is a judgement the tradition reserves for you.\n",
      );
    },
  );

addCommonOptions(
  program
    .command("rectify")
    .description(
      "estimate an unknown birth time from dated life events (approximate!)",
    )
    .requiredOption("-d, --date <YYYY-MM-DD>", "date of birth")
    .requiredOption(
      "--events <dates>",
      "comma list of major life events, YYYY-MM-DD",
    )
    .option(
      "--between <HH:MM-HH:MM>",
      "birth-time bracket to search",
      "00:00-23:59",
    )
    .option("--step <minutes>", "candidate spacing", "8")
    .option("--top <n>", "how many candidates to show", "5"),
).action(
  (
    opts: CommonOpts & {
      date: string;
      events: string;
      between: string;
      step: string;
      top: string;
    },
  ) => {
    const provider = new SwephProvider();
    const [fromT, toT] = opts.between.split("-");
    if (!fromT || !toT) fail("--between must look like 06:00-12:00");
    const startMoment = resolveMoment(opts.date, { ...opts, time: fromT });
    const endMoment = resolveMoment(opts.date, { ...opts, time: toT });
    if (!startMoment.location)
      fail("rectification needs a birthplace (-p or --lat/--lon)");
    const events = opts.events
      .split(",")
      .map((s) => ({ utc: parseDateAt(s.trim(), "--events") }));
    const { candidates, disclaimer } = rectify(provider, {
      location: startMoment.location,
      candidates: candidateTimes(
        startMoment.utc,
        endMoment.utc,
        parseIntInRange(opts.step, "--step", 1, 1440),
      ),
      events,
    });
    const top = candidates.slice(0, parseIntInRange(opts.top, "--top", 1, 100));
    if (opts.json) {
      console.log(JSON.stringify({ top, disclaimer }, null, 2));
      return;
    }
    console.log(
      `\n  RECTIFICATION CANDIDATES (${events.length} events, ${candidates.length} times tested)\n`,
    );
    for (const c of top) {
      const local = DateTime.fromJSDate(c.utc).setZone(startMoment.zone);
      console.log(
        `  ${local.toFormat("HH:mm")} ${startMoment.zone}  score ${c.score.toFixed(2).padStart(6)}  ` +
          `ASC ${formatLongitude(c.ascendant)}  (${c.hits.length} angle hits)`,
      );
    }
    console.log(`\n  ${disclaimer}\n`);
  },
);

program
  .command("atlas")
  .description("search the built-in city atlas")
  .argument("<query...>", "e.g. astron atlas Perth, Australia")
  .option("--json", "machine-readable JSON output")
  .action((queryParts: string[], opts: { json?: boolean }) => {
    const query = queryParts.join(" ");
    const results = getAtlas().search(query);
    if (opts.json) {
      console.log(JSON.stringify(results, null, 2));
      return;
    }
    if (!results.length) {
      console.log(`No matches for "${query}".`);
      return;
    }
    for (const city of results) {
      console.log(
        `  ${formatCity(city).padEnd(52)}${city.latitude.toFixed(2).padStart(8)}°, ${city.longitude.toFixed(2).padStart(9)}°  ${city.timezone}`,
      );
    }
  });

try {
  await program.parseAsync();
} catch (err) {
  console.error(err instanceof Error ? err.message : String(err));
  process.exit(1);
}
