/**
 * The Atari 2600 cartridge's QR code and its page put one or two birthdays
 * after the # of a link: #19900115 or #1990011519851203. The part after a #
 * stays in the browser, so the dates are not sent to the site.
 */
export function parseAtariLink(hash: string): string[] | null {
  const m = /^#(\d{8})(\d{8})?$/.exec(hash);
  if (!m) return null;
  const dates = [m[1], m[2]]
    .filter((d): d is string => !!d)
    .map((d) => `${d.slice(0, 4)}-${d.slice(4, 6)}-${d.slice(6)}`);
  const real = (iso: string) => {
    const d = new Date(iso + "T00:00:00Z");
    return !isNaN(d.getTime()) && d.toISOString().slice(0, 10) === iso;
  };
  return dates.every(real) ? dates : null;
}
