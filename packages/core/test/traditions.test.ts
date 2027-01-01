import { describe, expect, it } from "vitest";
import {
  ageOn,
  computeChart,
  NAKSHATRAS,
  nakshatraOf,
  profectionAt,
  readSect,
  vimshottariDashas,
} from "../src/index.js";
import { SwephProvider } from "../src/ephemeris/sweph-provider.js";

const provider = new SwephProvider();
const leeds = { latitude: 53.79648, longitude: -1.54785 };
// George, from the beginner's book: 19 October 1985, 16:45 in Leeds (BST).
const george = new Date(Date.UTC(1985, 9, 19, 15, 45));

describe("nakshatras", () => {
  it("covers the circle in 27 equal parts of four quarters", () => {
    for (let i = 0; i < 108; i++) {
      const n = nakshatraOf(((i + 0.5) * 360) / 108);
      expect(n.number).toBe(Math.floor(i / 4) + 1);
      expect(n.pada).toBe((i % 4) + 1);
      expect(n.name).toBe(NAKSHATRAS[n.number - 1]);
    }
  });

  it("handles the seam at 0° and longitudes outside 0–360", () => {
    expect(nakshatraOf(0).name).toBe("Ashwini");
    expect(nakshatraOf(360).name).toBe("Ashwini");
    expect(nakshatraOf(-0.001)).toMatchObject({ name: "Revati", pada: 4 });
    expect(nakshatraOf(359.9999999999999)).toMatchObject({
      name: "Revati",
      pada: 4,
    });
  });

  it("names a lord that starts the dashas", () => {
    for (let lon = 1; lon < 360; lon += 7) {
      expect(vimshottariDashas(lon, george)[0]!.lord).toBe(
        nakshatraOf(lon).lord,
      );
    }
  });

  it("gives George the one that the beginner's book gives him", () => {
    const moon = provider.bodyPosition(provider.julianDayUt(george), "moon", {
      type: "sidereal",
      ayanamsa: "lahiri",
    });
    expect(nakshatraOf(moon.longitude)).toMatchObject({
      number: 20,
      name: "Purva Ashadha",
      pada: 2,
      lord: "venus",
    });
  });
});

describe("the old Western way", () => {
  const cast = (utc: Date) =>
    computeChart({ utc, location: leeds, houseSystem: "wholeSign" }, provider);

  it("knows a day chart from a night chart, and whose side each is on", () => {
    const day = readSect(cast(george))!;
    expect(day).toMatchObject({
      sect: "day",
      light: "sun",
      helper: "jupiter",
      trouble: "mars",
      mercury: "night", // in Scorpio, behind a Sun in Libra
    });
    expect(day.inSect).toEqual(["sun", "jupiter", "saturn"]);
    expect(day.outOfSect).toContain("mercury");

    const night = readSect(cast(new Date(Date.UTC(1985, 9, 19, 23, 0))))!;
    expect(night).toMatchObject({
      sect: "night",
      light: "moon",
      helper: "venus",
      trouble: "saturn",
    });
    expect(night.inSect).toContain("mercury");
  });

  it("says nothing about sect without a birth time", () => {
    expect(readSect(computeChart({ utc: george }, provider))).toBeUndefined();
  });

  it("puts Mercury with the day when it rises before the Sun, across 0° Aries too", () => {
    const base = cast(george);
    const at = (sun: number, mercury: number) =>
      readSect({
        ...base,
        positions: base.positions.map((p) =>
          p.body === "sun"
            ? { ...p, longitude: sun }
            : p.body === "mercury"
              ? { ...p, longitude: mercury }
              : p,
        ),
      })!.mercury;
    expect(at(5, 350)).toBe("day");
    expect(at(350, 5)).toBe("night");
  });

  it("moves the year on by one whole sign and comes back every twelfth", () => {
    const asc = 341.03; // Pisces rising, as George has
    expect(profectionAt(asc, 0)).toMatchObject({
      house: 1,
      sign: "Pisces",
      lord: "jupiter",
    });
    expect(profectionAt(asc, 1)).toMatchObject({
      house: 2,
      sign: "Aries",
      lord: "mars",
    });
    // the old rulers, and not Pluto or Uranus
    expect(profectionAt(asc, 8)).toMatchObject({
      sign: "Scorpio",
      lord: "mars",
    });
    expect(profectionAt(asc, 11)).toMatchObject({
      sign: "Aquarius",
      lord: "saturn",
    });
    expect(profectionAt(asc, 36)).toMatchObject({ house: 1, sign: "Pisces" });
    expect(() => profectionAt(asc, -1)).toThrow();
    expect(() => profectionAt(asc, 1.5)).toThrow();
  });

  it("counts age by the birthday, with 29 February on the 28th", () => {
    const birth = { year: 1985, month: 10, day: 19 };
    expect(ageOn(birth, { year: 2027, month: 10, day: 18 })).toBe(41);
    expect(ageOn(birth, { year: 2027, month: 10, day: 19 })).toBe(42);
    expect(ageOn(birth, { year: 1985, month: 1, day: 1 })).toBe(-1);
    const leap = { year: 2000, month: 2, day: 29 };
    expect(ageOn(leap, { year: 2001, month: 2, day: 28 })).toBe(1);
    expect(ageOn(leap, { year: 2004, month: 2, day: 28 })).toBe(3);
    expect(ageOn(leap, { year: 2004, month: 2, day: 29 })).toBe(4);
  });
});
