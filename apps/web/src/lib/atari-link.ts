/**
 * The Atari 2600 cartridge's QR code and its page put one or two birthdays
 * after the # of a link, scrambled: three digits picked by chance, and then each
 * digit with the scrambled one before it and the one three before added, less
 * the tens. The part after a # stays in the browser, so the dates are not sent
 * to the site. The scrambling only keeps a link from being read at a glance:
 * whoever has it can open it.
 */
export function parseAtariLink(hash: string): string[] | null {
  if (!/^#\d{11}(\d{8})?$/.test(hash)) return null;
  const s = [...hash.slice(1)].map(Number);
  const plain = s.slice(3).map((d, i) => (d - s[i + 2]! - s[i]! + 20) % 10);
  const dates = plain
    .join("")
    .match(/.{8}/g)!
    .map((d) => `${d.slice(0, 4)}-${d.slice(4, 6)}-${d.slice(6)}`);
  return dates.every(real) ? dates : null;
}

function real(iso: unknown): iso is string {
  if (typeof iso !== "string") return false;
  const d = new Date(iso + "T00:00:00Z");
  return !isNaN(d.getTime()) && d.toISOString().slice(0, 10) === iso;
}

/**
 * The birthdays in the link, taken out of the address bar. The browser keeps
 * them for this page, so that loading it again does not lose them.
 */
export function takeAtariLink(): string[] | null {
  const got = parseAtariLink(location.hash);
  if (got)
    history.replaceState(
      { atari: got },
      "",
      location.pathname + location.search,
    );
  const kept: unknown = history.state?.atari;
  return Array.isArray(kept) && kept.length > 0 && kept.every(real)
    ? kept
    : null;
}
