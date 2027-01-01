import {
  nakshatraOf,
  type NakshatraName,
  type NakshatraPosition,
} from "@astron/core";
import { panel } from "./glyphs";

const cap = (s: string) => s[0]!.toUpperCase() + s.slice(1);

/** The Moon's nakshatra with its reading, and a table of everybody else's. */
export function NakshatraPanel({
  moon,
  points,
  notes,
  personalised,
}: {
  moon: NakshatraPosition;
  /** Sidereal longitudes, already labelled. */
  points: { label: string; longitude: number }[];
  notes: Record<NakshatraName, string>;
  personalised?: Partial<Record<NakshatraName, string>>;
}) {
  return (
    <>
      <div className={panel + " p-4 space-y-3"}>
        <h2 className="text-crt-dim text-xs tracking-widest">
          THE MOON&rsquo;S NAKSHATRA
        </h2>
        <p className="text-xl text-crt-bright">
          {moon.name}
          <span className="text-sm text-crt-dim ml-3">
            {moon.number} of 27, quarter {moon.pada}
          </span>
        </p>
        <p className="text-sm leading-relaxed">
          {notes[moon.name]}
          {personalised?.[moon.name] !== undefined && (
            <span className="text-crt-amber text-xs ml-2">● personalised</span>
          )}
        </p>
        <dl className="text-sm grid grid-cols-[auto_1fr] gap-x-4 gap-y-1">
          <dt className="text-crt-dim">Picture</dt>
          <dd>{moon.symbol}</dd>
          <dt className="text-crt-dim">Belongs to</dt>
          <dd>{moon.deity}</dd>
          <dt className="text-crt-dim">Looked after by</dt>
          <dd>{cap(moon.lord)}, so the first dasha below is this one</dd>
        </dl>
        <p className="text-xs text-crt-dim leading-relaxed">
          The 27 nakshatras come from Jyotisha, a living tradition. The names,
          gods and pictures are its own, and books differ on some of the
          pictures. The paragraph is ASTRON&rsquo;s, written with AI, and it is
          the same in every narrator&rsquo;s voice. You can change it in the
          Library.
        </p>
      </div>
      <div className={panel + " p-4 overflow-x-auto"}>
        <h2 className="text-crt-dim text-xs mb-3 tracking-widest">
          NAKSHATRA, QUARTER AND PLANET
        </h2>
        <table className="w-full text-sm">
          <tbody>
            {points.map(({ label, longitude }) => {
              const n = nakshatraOf(longitude);
              return (
                <tr key={label} className="border-t border-crt-line/40">
                  <td className="py-1 pr-4 whitespace-nowrap">{label}</td>
                  <td className="py-1 pr-4 text-crt-bright whitespace-nowrap">
                    {n.name} <span className="text-crt-dim">{n.pada}</span>
                  </td>
                  <td className="py-1 text-crt-dim">{cap(n.lord)}</td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>
    </>
  );
}
