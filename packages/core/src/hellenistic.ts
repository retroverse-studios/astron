import { rulerOf } from "./dignities.js";
import { isDayChart } from "./lots.js";
import { SIGNS, type Body, type Chart, type Sign } from "./types.js";
import { norm180, signIndex } from "./zodiac.js";

/** The seven that can be seen without a telescope: all the old astrologers used. */
export const TRADITIONAL_BODIES: Body[] = [
  "sun",
  "moon",
  "mercury",
  "venus",
  "mars",
  "jupiter",
  "saturn",
];

export type Sect = "day" | "night";

export interface SectReading {
  sect: Sect;
  /** The Sun by day, the Moon by night. */
  light: Body;
  /** Mercury joins the day when it rises before the Sun, the night when after. */
  mercury: Sect;
  /** The planets on this chart's own side. */
  inSect: Body[];
  outOfSect: Body[];
  /** Said to be the most helpful: Jupiter by day, Venus by night. */
  helper: Body;
  /** Said to be the hardest: Mars by day, Saturn by night. */
  trouble: Body;
}

/** Day or night, and whose side each of the seven is on. Needs an ascendant. */
export function readSect(chart: Chart): SectReading | undefined {
  if (!chart.houses) return undefined;
  const lon = (b: Body) => chart.positions.find((p) => p.body === b)?.longitude;
  const sun = lon("sun");
  const mercury = lon("mercury");
  if (sun === undefined || mercury === undefined) return undefined;

  const sect: Sect = isDayChart(sun, chart.houses.ascendant) ? "day" : "night";
  // Behind the Sun in the zodiac means it comes over the horizon first.
  const mercurySect: Sect = norm180(mercury - sun) < 0 ? "day" : "night";
  const side: Record<Sect, Body[]> = {
    day: ["sun", "jupiter", "saturn"],
    night: ["moon", "venus", "mars"],
  };
  side[mercurySect].push("mercury");
  const day = sect === "day";
  return {
    sect,
    light: day ? "sun" : "moon",
    mercury: mercurySect,
    inSect: side[sect],
    outOfSect: side[day ? "night" : "day"],
    helper: day ? "jupiter" : "venus",
    trouble: day ? "mars" : "saturn",
  };
}

/** A calendar date with no time or zone, as on a birth certificate. */
export interface CivilDate {
  year: number;
  /** 1–12. */
  month: number;
  day: number;
}

/**
 * Whole years completed on a date. Somebody born on 29 February has their
 * birthday on the 28th in ordinary years. Negative before the birth.
 */
export function ageOn(birth: CivilDate, on: CivilDate): number {
  const leap = (y: number) => (y % 4 === 0 && y % 100 !== 0) || y % 400 === 0;
  const day =
    birth.month === 2 && birth.day === 29 && !leap(on.year) ? 28 : birth.day;
  const before =
    on.month < birth.month || (on.month === birth.month && on.day < day);
  return on.year - birth.year - (before ? 1 : 0);
}

export interface Profection {
  age: number;
  /** The house the year belongs to, 1–12. */
  house: number;
  sign: Sign;
  /** The old ruler of that sign: the lord of the year. */
  lord: Body;
}

/**
 * Annual profection: the first year of life belongs to the rising sign, and
 * each birthday hands on to the next sign round, so every twelfth year comes
 * back to the start. The ruler of the sign is the lord of the year.
 * Rulers are the traditional ones and houses are whole signs.
 */
export function profectionAt(ascendant: number, age: number): Profection {
  if (!Number.isInteger(age) || age < 0) {
    throw new Error(`age must be a whole number from 0, got ${age}`);
  }
  const step = age % 12;
  const sign = SIGNS[(signIndex(ascendant) + step) % 12]!;
  return { age, house: step + 1, sign, lord: rulerOf(sign, "traditional") };
}
