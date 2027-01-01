import type { DashaLord } from "./dashas.js";
import { norm360 } from "./zodiac.js";

/** Width of one nakshatra: a 27th of the circle, 13°20′. */
export const NAKSHATRA_SPAN = 360 / 27;
/** Width of one pada, a quarter of a nakshatra: 3°20′. */
export const PADA_SPAN = 360 / 108;

export const NAKSHATRAS = [
  "Ashwini",
  "Bharani",
  "Krittika",
  "Rohini",
  "Mrigashira",
  "Ardra",
  "Punarvasu",
  "Pushya",
  "Ashlesha",
  "Magha",
  "Purva Phalguni",
  "Uttara Phalguni",
  "Hasta",
  "Chitra",
  "Swati",
  "Vishakha",
  "Anuradha",
  "Jyeshtha",
  "Mula",
  "Purva Ashadha",
  "Uttara Ashadha",
  "Shravana",
  "Dhanishta",
  "Shatabhisha",
  "Purva Bhadrapada",
  "Uttara Bhadrapada",
  "Revati",
] as const;

export type NakshatraName = (typeof NAKSHATRAS)[number];

/** The nine lords in Vimshottari order; the nakshatras go through it three times. */
export const NAKSHATRA_LORDS: DashaLord[] = [
  "ketu",
  "venus",
  "sun",
  "moon",
  "mars",
  "rahu",
  "jupiter",
  "saturn",
  "mercury",
];

/** Presiding deity and picture. Sources differ on some pictures; one or two are given. */
const LORE: Record<NakshatraName, { deity: string; symbol: string }> = {
  Ashwini: { deity: "the Ashvins, twin physicians", symbol: "a horse's head" },
  Bharani: { deity: "Yama, god of death and right order", symbol: "the womb" },
  Krittika: { deity: "Agni, god of fire", symbol: "a knife or spear" },
  Rohini: { deity: "Brahma or Prajapati, the creator", symbol: "a cart" },
  Mrigashira: { deity: "Soma, the Moon god", symbol: "a deer's head" },
  Ardra: { deity: "Rudra, the storm god", symbol: "a teardrop" },
  Punarvasu: {
    deity: "Aditi, mother of the gods",
    symbol: "a bow and quiver",
  },
  Pushya: {
    deity: "Brihaspati, teacher of the gods",
    symbol: "a cow's udder or a lotus",
  },
  Ashlesha: { deity: "the Nagas, serpents", symbol: "a serpent" },
  Magha: { deity: "the Pitrs, the ancestors", symbol: "a throne" },
  "Purva Phalguni": {
    deity: "Bhaga, god of delight and good fortune",
    symbol: "the front legs of a bed, or a hammock",
  },
  "Uttara Phalguni": {
    deity: "Aryaman, god of patronage and favours",
    symbol: "the legs of a bed",
  },
  Hasta: { deity: "Savitr, the Sun as he rises", symbol: "a hand" },
  Chitra: {
    deity: "Tvashtar or Vishvakarman, the builder of the gods",
    symbol: "a bright jewel",
  },
  Swati: { deity: "Vayu, god of the wind", symbol: "a young shoot" },
  Vishakha: {
    deity: "Indra and Agni together",
    symbol: "a triumphal arch or a potter's wheel",
  },
  Anuradha: { deity: "Mitra, god of friendship", symbol: "a lotus" },
  Jyeshtha: {
    deity: "Indra, chief of the gods",
    symbol: "an earring or an umbrella",
  },
  Mula: {
    deity: "Nirriti, goddess of undoing",
    symbol: "a bunch of roots tied together",
  },
  "Purva Ashadha": {
    deity: "Apah, the waters",
    symbol: "a fan or an elephant's tusk",
  },
  "Uttara Ashadha": {
    deity: "the Vishvadevas, all the gods",
    symbol: "an elephant's tusk",
  },
  Shravana: { deity: "Vishnu, the preserver", symbol: "an ear" },
  Dhanishta: { deity: "the eight Vasus", symbol: "a drum" },
  Shatabhisha: {
    deity: "Varuna, god of the cosmic waters",
    symbol: "an empty circle",
  },
  "Purva Bhadrapada": {
    deity: "Aja Ekapada, the one-footed",
    symbol: "a sword, or a man with two faces",
  },
  "Uttara Bhadrapada": {
    deity: "Ahirbudhnya, the serpent of the deep",
    symbol: "a snake in the water",
  },
  Revati: { deity: "Pushan, the protector of travellers", symbol: "a fish" },
};

export interface NakshatraPosition {
  /** 1–27, counted from 0° sidereal Aries. */
  number: number;
  name: NakshatraName;
  /** The quarter, 1–4. */
  pada: number;
  /** The planet that looks after it, which also starts the dashas. */
  lord: DashaLord;
  deity: string;
  symbol: string;
  /** How far through it, 0–1. */
  traversed: number;
}

/**
 * The nakshatra, or lunar mansion, at a longitude. The longitude must be
 * SIDEREAL: the 27 are counted from the start of the sidereal zodiac.
 */
export function nakshatraOf(siderealLongitude: number): NakshatraPosition {
  const lon = norm360(siderealLongitude);
  const index = Math.min(26, Math.floor(lon / NAKSHATRA_SPAN));
  const into = lon - index * NAKSHATRA_SPAN;
  const name = NAKSHATRAS[index]!;
  return {
    number: index + 1,
    name,
    pada: Math.min(4, Math.floor(into / PADA_SPAN) + 1),
    lord: NAKSHATRA_LORDS[index % 9]!,
    ...LORE[name],
    traversed: into / NAKSHATRA_SPAN,
  };
}
