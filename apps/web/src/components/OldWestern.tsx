import {
  ageOn,
  formatLongitude,
  partOfSpirit,
  profectionAt,
  readSect,
  type Body,
  type Chart,
  type CivilDate,
} from "@astron/core";
import { PlanetTable } from "./ChartView";
import { BODY_NAMES, GLYPHS, panel } from "./glyphs";

/** What each house is about, in the short old way. */
const HOUSE_TOPICS = [
  "you, and your body",
  "money and what you own",
  "brothers, sisters and short journeys",
  "home, parents and land",
  "children and good luck",
  "work and illness",
  "marriage, partners and open enemies",
  "death, debts and other people's money",
  "long journeys, study and belief",
  "career and name",
  "friends and hopes",
  "troubles, and what is hidden",
];

const h2 = "text-crt-dim text-xs mb-3 tracking-widest";

function civil(iso: string): CivilDate | undefined {
  const m = /^(\d{4,})-(\d\d)-(\d\d)$/.exec(iso);
  return m ? { year: +m[1]!, month: +m[2]!, day: +m[3]! } : undefined;
}

const named = (b: Body) => `${GLYPHS[b]} ${BODY_NAMES[b]}`;

/** Sect, the chart by whole signs, and annual profections. */
export function OldWestern({
  chart,
  birthDate,
  on,
}: {
  /** Tropical, whole signs, the seven traditional planets. */
  chart: Chart;
  birthDate: string;
  on: string;
}) {
  const sect = readSect(chart);
  const birth = civil(birthDate);
  const when = civil(on);
  if (!sect || !chart.houses || !birth) return null;
  const asc = chart.houses.ascendant;
  const spirit = partOfSpirit(chart);
  const age = when ? ageOn(birth, when) : -1;
  const now = age >= 0 ? profectionAt(asc, age) : undefined;
  const lord = now && chart.positions.find((p) => p.body === now.lord);

  return (
    <>
      <div className={panel + " p-4 space-y-3 text-sm leading-relaxed"}>
        <h2 className={h2}>BORN BY {sect.sect.toUpperCase()}</h2>
        <p>
          The Sun was {sect.sect === "day" ? "above" : "below"} the horizon, so{" "}
          <span className="text-crt-bright">{named(sect.light)}</span> leads.
          The old books say that a planet does better in a chart of its own
          side.
        </p>
        <dl className="grid grid-cols-[auto_1fr] gap-x-4 gap-y-1">
          <dt className="text-crt-dim">On your side</dt>
          <dd>{sect.inSect.map(named).join(", ")}</dd>
          <dt className="text-crt-dim">On the other</dt>
          <dd>{sect.outOfSect.map(named).join(", ")}</dd>
          <dt className="text-crt-dim">Said to help most</dt>
          <dd>{named(sect.helper)}</dd>
          <dt className="text-crt-dim">Said to be hardest</dt>
          <dd>{named(sect.trouble)}</dd>
        </dl>
        <p className="text-xs text-crt-dim">
          Mercury can be on either side. Here it goes with the {sect.mercury},
          because it rose {sect.mercury === "day" ? "before" : "after"} the Sun.
        </p>
      </div>

      <div className={panel + " p-4 space-y-3 text-sm leading-relaxed"}>
        <h2 className={h2}>WHOSE YEAR IT IS</h2>
        {now ? (
          <>
            <p>
              At {age}, the year belongs to house {now.house},{" "}
              <span className="text-crt-bright">
                {HOUSE_TOPICS[now.house - 1]}
              </span>
              . The sign there is {now.sign}, so the lord of the year is{" "}
              <span className="text-crt-bright">{named(now.lord)}</span>
              {lord &&
                `, which is in ${lord.sign} in house ${lord.house}, ${HOUSE_TOPICS[(lord.house ?? 1) - 1]}`}
              .
            </p>
            <table className="w-full">
              <tbody>
                {Array.from({ length: 12 }, (_, i) => {
                  const p = profectionAt(asc, age + i);
                  return (
                    <tr
                      key={p.age}
                      className={
                        "border-t border-crt-line/40" +
                        (i === 0 ? " text-crt-bright" : "")
                      }
                    >
                      <td className="py-1 pr-2">{i === 0 ? "▶" : ""}</td>
                      <td className="py-1 pr-4 whitespace-nowrap">
                        age {p.age}
                      </td>
                      <td className="py-1 pr-4 text-crt-dim whitespace-nowrap">
                        from {birth.year + p.age}
                      </td>
                      <td className="py-1 pr-4 whitespace-nowrap">
                        {named(p.lord)}
                      </td>
                      <td className="py-1 text-crt-dim">
                        {p.house}. {HOUSE_TOPICS[p.house - 1]}
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </>
        ) : (
          <p className="text-crt-dim">
            Choose a date after the birth to see whose year it is.
          </p>
        )}
        <p className="text-xs text-crt-dim">
          These are annual profections, a method from the ancient Greek
          astrologers. Your first year belongs to the rising sign. Each birthday
          hands on to the next sign round, and every twelfth year starts again.
          It says what a year is supposed to be about. It cannot know what will
          happen in it.
        </p>
      </div>

      <PlanetTable chart={chart} scheme="traditional" />
      {spirit !== undefined && (
        <p className="text-xs text-crt-dim px-4">
          Part of Spirit: {formatLongitude(spirit)}. It is the Part of
          Fortune&rsquo;s twin, counted the other way round.
        </p>
      )}
    </>
  );
}
