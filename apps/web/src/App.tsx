import {
  renderBouquet,
  renderWheel,
  LIGHT_THEME,
  type WheelTheme,
} from "@astron/charts";
import {
  antardashas,
  compositeChart,
  dashaAt,
  davisonChart,
  findCrossAspects,
  formatLongitude,
  harmonicChart,
  houseOf,
  lunarReturn,
  nakshatraOf,
  norm360,
  scanTransits,
  TRANSIT_SCAN_BODIES,
  secondaryProgression,
  solarArcDirections,
  solarReturn,
  synastry,
  synastryBouquet,
  TRADITIONAL_BODIES,
  vargaSign,
  vimshottariDashas,
  type Ayanamsa,
  type Body,
  type Chart,
  type DashaPeriod,
  type EphemerisProvider,
  type HouseSystem,
  type TransitHit,
  type Varga,
} from "@astron/core";
import { mergeContent } from "@astron/interpret";
import { LibraryTab } from "./components/LibraryTab";
import { NakshatraPanel } from "./components/NakshatraPanel";
import { OldWestern } from "./components/OldWestern";
import { Reading } from "./components/Reading";
import {
  loadNarrator,
  NARRATOR_LABELS,
  PLAIN_NARRATOR,
  type LoadedNarrator,
  type NarratorId,
} from "./lib/narrators";
import { useContentOverrides, type OverridesApi } from "./lib/overrides-store";
import { DateTime } from "luxon";
import { useEffect, useRef, useState } from "react";
import {
  AspectTable,
  Notices,
  PlanetTable,
  WheelBox,
} from "./components/ChartView";
import { PersonForm } from "./components/PersonForm";
import {
  BODY_NAMES,
  GLYPHS,
  button,
  buttonGhost,
  input,
  label,
  panel,
} from "./components/glyphs";
import { getProvider } from "./lib/astro";
import { parseAtariLink, takeAtariLink } from "./lib/atari-link";
import {
  castNatal,
  castMoment,
  type ChartSettings,
  type PersonDraft,
} from "./lib/compute";
import { useSavedPeople } from "./lib/people";

const TABS = [
  "NATAL",
  "TRANSITS",
  "RETURNS",
  "PROGRESSED",
  "DASHAS",
  "OLD WESTERN",
  "RELATIONSHIP",
  "LIBRARY",
] as const;
type Tab = (typeof TABS)[number];

type WheelThemeOpt = { theme: Partial<WheelTheme> };

// Transparent so the chart sits on the page background; the CRT default is
// filled in by renderWheel, the light theme reuses the ink-on-paper palette.
const DARK_WHEEL: WheelThemeOpt = { theme: { background: "none" } };
const LIGHT_WHEEL: WheelThemeOpt = {
  theme: { ...LIGHT_THEME, background: "none" },
};

type Theme = "dark" | "light";

function useTheme(): [Theme, () => void] {
  const [theme, setTheme] = useState<Theme>(() =>
    localStorage.getItem("astron.theme") === "light" ? "light" : "dark",
  );
  useEffect(() => {
    document.documentElement.setAttribute("data-theme", theme);
    localStorage.setItem("astron.theme", theme);
  }, [theme]);
  return [theme, () => setTheme((t) => (t === "dark" ? "light" : "dark"))];
}

function useCast<T>() {
  const [result, setResult] = useState<T>();
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string>();
  const generation = useRef(0);
  const run = async (fn: (provider: EphemerisProvider) => T | Promise<T>) => {
    const gen = ++generation.current;
    setBusy(true);
    setError(undefined);
    try {
      const value = await fn(await getProvider());
      if (generation.current === gen) setResult(value);
    } catch (e) {
      if (generation.current === gen) {
        setError(e instanceof Error ? e.message : String(e));
      }
    } finally {
      if (generation.current === gen) setBusy(false);
    }
  };
  return { result, busy, error, run };
}

function chartNotes(
  chart: Chart,
  resolvedMethod?: string,
  noTime?: boolean,
): (string | false)[] {
  return [
    resolvedMethod === "lmt" &&
      "pre-standard time: Local Mean Time from the birthplace's longitude was used",
    !!noTime && "unknown time: noon chart, houses omitted — Moon degree is ±6°",
    ...(chart.warnings ?? []),
  ];
}

interface TabProps {
  person: PersonDraft;
  setPerson: (p: PersonDraft) => void;
  settings: ChartSettings;
  scheme: "modern" | "traditional";
  peopleApi: ReturnType<typeof useSavedPeople>;
  overridesApi: OverridesApi;
  narrator: LoadedNarrator;
  wheelTheme: WheelThemeOpt;
  /** A second birthday sent on from the Atari 2600 version. */
  dateB?: string;
}

function PersonPanel({
  title,
  person,
  setPerson,
  peopleApi,
  children,
}: {
  title: string;
  person: PersonDraft;
  setPerson: (p: PersonDraft) => void;
  peopleApi: ReturnType<typeof useSavedPeople>;
  children?: React.ReactNode;
}) {
  return (
    <div className={panel + " p-4 space-y-4 h-fit"}>
      <PersonForm
        title={title}
        value={person}
        onChange={setPerson}
        people={peopleApi.people}
        onSave={(name) =>
          person.city &&
          peopleApi.save({
            label: name,
            date: person.date,
            time: person.time,
            city: person.city,
          })
        }
        onRemove={(id) => peopleApi.remove(id)}
      />
      {children}
    </div>
  );
}

const VARGAS: { value: Varga | ""; label: string }[] = [
  { value: "", label: "none" },
  { value: "d2", label: "D2 hora" },
  { value: "d3", label: "D3 drekkana" },
  { value: "d7", label: "D7 saptamsa" },
  { value: "d9", label: "D9 navamsa" },
  { value: "d10", label: "D10 dashamsa" },
  { value: "d12", label: "D12 dvadasamsa" },
  { value: "d30", label: "D30 trimsamsa" },
  { value: "d60", label: "D60 shashtiamsa" },
];

// The Reading component lives in ./components/Reading.tsx.

function NatalTab({
  person,
  setPerson,
  settings,
  scheme,
  peopleApi,
  overridesApi,
  narrator,
  wheelTheme,
}: TabProps) {
  const cast = useCast<ReturnType<typeof castNatal>>();
  const [varga, setVarga] = useState<Varga | "">("");
  const [harmonic, setHarmonic] = useState("");
  const [showReading, setShowReading] = useState(
    () => localStorage.getItem("astron.showReading") !== "false",
  );
  const harmonicN = parseInt(harmonic, 10);
  return (
    <div className="grid grid-cols-1 lg:grid-cols-[340px_1fr] gap-6">
      <PersonPanel
        title="BIRTH DATA"
        person={person}
        setPerson={setPerson}
        peopleApi={peopleApi}
      >
        <div className="flex gap-2">
          <div className="flex-1">
            <label className={label}>VARGA</label>
            <select
              value={varga}
              onChange={(e) => setVarga(e.target.value as Varga | "")}
              className={input}
            >
              {VARGAS.map((v) => (
                <option key={v.value} value={v.value}>
                  {v.label}
                </option>
              ))}
            </select>
          </div>
          <div className="flex-1">
            <label className={label}>HARMONIC</label>
            <input
              type="number"
              min={2}
              placeholder="none"
              value={harmonic}
              onChange={(e) => setHarmonic(e.target.value)}
              className={input}
            />
          </div>
        </div>
        <div className="flex gap-2">
          <button
            className={button + " flex-1"}
            disabled={cast.busy}
            onClick={() => void cast.run((p) => castNatal(p, person, settings))}
          >
            {cast.busy ? "computing…" : "CAST CHART"}
          </button>
          <button
            className={buttonGhost}
            disabled={cast.busy || !person.city}
            onClick={() => {
              const now = DateTime.now().setZone(person.city!.timezone);
              const draft = {
                ...person,
                date: now.toISODate()!,
                time: now.toFormat("HH:mm"),
              };
              setPerson(draft);
              void cast.run((p) => castNatal(p, draft, settings));
            }}
          >
            NOW
          </button>
        </div>
        <label className="flex items-center gap-2 text-xs text-crt-dim">
          <input
            type="checkbox"
            checked={showReading}
            onChange={(e) => {
              setShowReading(e.target.checked);
              localStorage.setItem(
                "astron.showReading",
                String(e.target.checked),
              );
            }}
          />
          show the reading (assembled from parts, disclaimer included)
        </label>
        {cast.error && <p className="text-red-400 text-sm">{cast.error}</p>}
        {cast.result && (
          <Notices
            notes={chartNotes(
              cast.result.chart,
              cast.result.resolved.method,
              cast.result.noTime,
            )}
          />
        )}
      </PersonPanel>
      <div className="space-y-6">
        {cast.result ? (
          <>
            <WheelBox svg={renderWheel(cast.result.chart, wheelTheme)} />
            <PlanetTable chart={cast.result.chart} scheme={scheme} />
            {varga && (
              <div className={panel + " p-4"}>
                <h2 className="text-crt-dim text-xs mb-3 tracking-widest">
                  VARGA {varga.toUpperCase()}
                  {settings.zodiac.type === "tropical" &&
                    " (note: vargas are conventionally read sidereal)"}
                </h2>
                <p className="text-sm leading-7">
                  {cast.result.chart.positions.map((p) => (
                    <span key={p.body} className="mr-4 whitespace-nowrap">
                      {GLYPHS[p.body]} {vargaSign(p.longitude, varga)}
                    </span>
                  ))}
                </p>
              </div>
            )}
            {harmonicN >= 2 && (
              <div className={panel + " p-4"}>
                <h2 className="text-crt-dim text-xs mb-3 tracking-widest">
                  HARMONIC {harmonicN}
                </h2>
                <p className="text-sm leading-7">
                  {harmonicChart(cast.result.chart, harmonicN).positions.map(
                    (p) => (
                      <span key={p.body} className="mr-4 whitespace-nowrap">
                        {GLYPHS[p.body]} {formatLongitude(p.longitude)}
                      </span>
                    ),
                  )}
                </p>
              </div>
            )}
            <AspectTable aspects={cast.result.chart.aspects} />
            {showReading && (
              <Reading
                chart={cast.result.chart}
                scheme={scheme}
                overridesApi={overridesApi}
                narrator={narrator}
              />
            )}
          </>
        ) : (
          <div className={panel + " p-16 text-center text-crt-dim"}>
            enter birth data and cast a chart
          </div>
        )}
      </div>
    </div>
  );
}

/** The seven that can be seen, and Rahu. Ketu is worked out from Rahu. */
const VEDIC_BODIES: Body[] = [...TRADITIONAL_BODIES, "trueNode"];

function DashasTab({ person, setPerson, peopleApi, overridesApi }: TabProps) {
  const cast = useCast<{
    chart: Chart;
    noTime: boolean;
    moonLon: number;
    periods: DashaPeriod[];
  }>();
  const now = new Date();
  const current = cast.result ? dashaAt(cast.result.periods, now) : undefined;
  const cap = (s: string) => s[0]!.toUpperCase() + s.slice(1);
  const fmtD = (d: Date) => DateTime.fromJSDate(d).toFormat("yyyy-LL-dd");

  return (
    <div className="grid grid-cols-1 lg:grid-cols-[340px_1fr] gap-6">
      <PersonPanel
        title="BIRTH DATA"
        person={person}
        setPerson={setPerson}
        peopleApi={peopleApi}
      >
        <button
          className={button + " w-full"}
          disabled={cast.busy}
          onClick={() =>
            void cast.run((p) => {
              if (!person.city) throw new Error("Pick a birthplace first.");
              const { chart, noTime } = castNatal(p, person, {
                zodiac: { type: "sidereal", ayanamsa: "lahiri" },
                houseSystem: "wholeSign",
              });
              const moon = chart.positions.find((x) => x.body === "moon")!;
              return {
                chart,
                noTime,
                moonLon: moon.longitude,
                periods: vimshottariDashas(moon.longitude, chart.utc),
              };
            })
          }
        >
          {cast.busy ? "computing…" : "NAKSHATRAS & DASHAS"}
        </button>
        {cast.error && <p className="text-red-400 text-sm">{cast.error}</p>}
        {cast.result && (
          <p className="text-xs text-crt-dim">
            sidereal ☽ {formatLongitude(cast.result.moonLon)} (Lahiri) —
            nakshatras and Vimshottari are Vedic and always use the sidereal
            Moon
          </p>
        )}
        {cast.result?.noTime && (
          <Notices
            notes={[
              "unknown time: worked out for noon. The Moon's nakshatra may be the one before or after, and the dasha dates can be years out",
            ]}
          />
        )}
      </PersonPanel>
      <div className="space-y-6">
        {cast.result ? (
          <>
            <NakshatraPanel
              points={[
                ...cast.result.chart.positions
                  .filter((p) => VEDIC_BODIES.includes(p.body))
                  .map((p) => ({
                    label: `${GLYPHS[p.body]} ${p.body === "trueNode" ? "Rahu" : BODY_NAMES[p.body]}`,
                    longitude: p.longitude,
                  })),
                ...cast.result.chart.positions
                  .filter((p) => p.body === "trueNode")
                  .map((p) => ({
                    label: "☋ Ketu",
                    longitude: norm360(p.longitude + 180),
                  })),
                ...(cast.result.chart.houses
                  ? [
                      {
                        label: "AC Rising",
                        longitude: cast.result.chart.houses.ascendant,
                      },
                    ]
                  : []),
              ]}
              moon={nakshatraOf(cast.result.moonLon)}
              notes={mergeContent(overridesApi.overrides).nakshatraNotes}
              personalised={overridesApi.overrides.nakshatraNotes}
            />
            <div className={panel + " p-4"}>
              <h2 className="text-crt-dim text-xs mb-3 tracking-widest">
                VIMSHOTTARI MAHADASHAS
              </h2>
              <table className="w-full text-sm">
                <tbody>
                  {cast.result.periods.map((p, i) => (
                    <tr
                      key={i}
                      className={
                        "border-t border-crt-line/40" +
                        (p === current ? " text-crt-bright" : "")
                      }
                    >
                      <td className="py-1 pr-2">{p === current ? "▶" : ""}</td>
                      <td className="py-1 pr-4">{cap(p.lord)}</td>
                      <td className="py-1 text-crt-dim">
                        {fmtD(p.start)} → {fmtD(p.end)}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
            {current && (
              <div className={panel + " p-4"}>
                <h2 className="text-crt-dim text-xs mb-3 tracking-widest">
                  ANTARDASHAS OF {cap(current.lord).toUpperCase()}
                </h2>
                <table className="w-full text-sm">
                  <tbody>
                    {antardashas(current).map((s, i) => {
                      const running = s.start <= now && now < s.end;
                      return (
                        <tr
                          key={i}
                          className={
                            "border-t border-crt-line/40" +
                            (running ? " text-crt-bright" : "")
                          }
                        >
                          <td className="py-1 pr-2">{running ? "▶" : ""}</td>
                          <td className="py-1 pr-4">
                            {cap(current.lord)}–{cap(s.lord)}
                          </td>
                          <td className="py-1 text-crt-dim">
                            {fmtD(s.start)} → {fmtD(s.end)}
                          </td>
                        </tr>
                      );
                    })}
                  </tbody>
                </table>
              </div>
            )}
          </>
        ) : (
          <div className={panel + " p-16 text-center text-crt-dim"}>
            the Moon&rsquo;s nakshatra, and the planetary periods that start
            from it: 120 years, nine lords
          </div>
        )}
      </div>
    </div>
  );
}

function OldWesternTab({ person, setPerson, peopleApi }: TabProps) {
  const cast = useCast<{
    chart: Chart;
    birth: string;
    notes: (string | false)[];
  }>();
  const [on, setOn] = useState(() => DateTime.now().toISODate());
  return (
    <div className="grid grid-cols-1 lg:grid-cols-[340px_1fr] gap-6">
      <PersonPanel
        title="BIRTH DATA"
        person={person}
        setPerson={setPerson}
        peopleApi={peopleApi}
      >
        <button
          className={button + " w-full"}
          disabled={cast.busy}
          onClick={() =>
            void cast.run((p) => {
              if (!person.city) throw new Error("Pick a birthplace first.");
              if (!person.time)
                throw new Error(
                  "The old way needs a birth time: all of it is counted from the rising sign.",
                );
              const { chart, resolved } = castNatal(p, person, {
                zodiac: { type: "tropical" },
                houseSystem: "wholeSign",
              });
              const seven = chart.positions.filter((x) =>
                TRADITIONAL_BODIES.includes(x.body),
              );
              return {
                chart: { ...chart, positions: seven, aspects: [] },
                birth: person.date,
                notes: chartNotes(chart, resolved.method),
              };
            })
          }
        >
          {cast.busy ? "computing…" : "READ THE OLD WAY"}
        </button>
        <div>
          <label className={label} htmlFor="profection-date">
            YEAR OF LIFE ON
          </label>
          <input
            id="profection-date"
            type="date"
            value={on}
            onChange={(e) => setOn(e.target.value)}
            className={input}
          />
        </div>
        {cast.error && <p className="text-red-400 text-sm">{cast.error}</p>}
        {cast.result && <Notices notes={cast.result.notes} />}
        <p className="text-xs text-crt-dim">
          Seven planets, whole signs, the old rulers and the seasons&rsquo;
          zodiac, whatever is chosen at the top of the page.
        </p>
      </PersonPanel>
      <div className="space-y-6">
        {cast.result ? (
          <OldWestern
            chart={cast.result.chart}
            birthDate={cast.result.birth}
            on={on}
          />
        ) : (
          <div className={panel + " p-16 text-center text-crt-dim"}>
            Western astrology as it was for most of its life: born by day or by
            night, and whose year it is
          </div>
        )}
      </div>
    </div>
  );
}

function TransitsTab({
  person,
  setPerson,
  settings,
  peopleApi,
  wheelTheme,
}: TabProps) {
  const [onDate, setOnDate] = useState("");
  const [atTime, setAtTime] = useState("");
  const [withScan, setWithScan] = useState(false);
  const cast = useCast<{
    natal: Chart;
    sky: Chart;
    hits: ReturnType<typeof findCrossAspects>;
    upcoming?: TransitHit[];
    when: string;
  }>();

  return (
    <div className="grid grid-cols-1 lg:grid-cols-[340px_1fr] gap-6">
      <PersonPanel
        title="NATAL DATA"
        person={person}
        setPerson={setPerson}
        peopleApi={peopleApi}
      >
        <div className="flex gap-2">
          <div className="flex-1">
            <label className={label}>TRANSIT DATE (blank = now)</label>
            <input
              type="date"
              value={onDate}
              onChange={(e) => setOnDate(e.target.value)}
              className={input}
            />
          </div>
          <div className="flex-1">
            <label className={label}>TIME</label>
            <input
              type="time"
              value={atTime}
              onChange={(e) => setAtTime(e.target.value)}
              className={input}
            />
          </div>
        </div>
        <label className="flex items-center gap-2 text-xs text-crt-dim">
          <input
            type="checkbox"
            checked={withScan}
            onChange={(e) => setWithScan(e.target.checked)}
          />
          list exact hits over the next 30 days (slower)
        </label>
        <button
          className={button + " w-full"}
          disabled={cast.busy}
          onClick={() =>
            void cast.run(async (p) => {
              const natal = castNatal(p, person, settings).chart;
              const zone = person.city!.timezone;
              const now = DateTime.now().setZone(zone);
              const date = onDate || now.toISODate()!;
              const time = atTime || (onDate ? "12:00" : now.toFormat("HH:mm"));
              const sky = castMoment(
                p,
                date,
                time,
                person.city!,
                settings,
              ).chart;
              if (natal.houses) {
                for (const pos of sky.positions)
                  pos.house = houseOf(pos.longitude, natal.houses);
              }
              const hits = findCrossAspects(sky.positions, natal.positions);
              // Scan per transiting body, yielding between bodies so the UI
              // stays responsive (a single scanTransits call blocks the
              // main thread for its whole 30-day sweep).
              let upcoming: TransitHit[] | undefined;
              if (withScan) {
                upcoming = [];
                for (const body of TRANSIT_SCAN_BODIES) {
                  upcoming.push(
                    ...scanTransits(
                      p,
                      natal.positions,
                      { from: sky.utc, days: 30, zodiac: natal.zodiac },
                      { bodies: [body] },
                    ),
                  );
                  await new Promise((r) => setTimeout(r, 0));
                }
                upcoming.sort((a, b) => a.jd - b.jd);
              }
              return {
                natal,
                sky,
                hits,
                upcoming,
                when: `${date} ${time} ${zone}`,
              };
            })
          }
        >
          {cast.busy ? "computing…" : "CAST TRANSITS"}
        </button>
        {cast.error && <p className="text-red-400 text-sm">{cast.error}</p>}
      </PersonPanel>
      <div className="space-y-6">
        {cast.result ? (
          <>
            <WheelBox
              svg={renderWheel(cast.result.natal, {
                ...wheelTheme,
                outer: {
                  positions: cast.result.sky.positions,
                  aspects: cast.result.hits,
                },
              })}
            />
            <AspectTable
              aspects={cast.result.hits}
              title={`TRANSITING → NATAL, ${cast.result.when} (orb ≤ 3°)`}
            />
            {cast.result.upcoming && (
              <div className={panel + " p-4"}>
                <h2 className="text-crt-dim text-xs mb-3 tracking-widest">
                  EXACT HITS, NEXT 30 DAYS (Moon excluded)
                </h2>
                <ul className="text-sm space-y-1">
                  {cast.result.upcoming.map((h, i) => (
                    <li key={i}>
                      <span className="text-crt-dim">
                        {DateTime.fromJSDate(h.utc)
                          .setZone(person.city!.timezone)
                          .toFormat("yyyy-LL-dd HH:mm")}
                      </span>{" "}
                      {GLYPHS[h.transiting]}
                      {h.retrograde ? "℞" : ""} {BODY_NAMES[h.transiting]}{" "}
                      <span className="text-crt-bright">{h.aspect}</span> natal{" "}
                      {GLYPHS[h.natal]} {BODY_NAMES[h.natal]}
                    </li>
                  ))}
                </ul>
              </div>
            )}
          </>
        ) : (
          <div className={panel + " p-16 text-center text-crt-dim"}>
            the sky of any moment, read against a natal chart
          </div>
        )}
      </div>
    </div>
  );
}

function ReturnsTab({
  person,
  setPerson,
  settings,
  scheme,
  peopleApi,
  wheelTheme,
}: TabProps) {
  const [kind, setKind] = useState<"solar" | "lunar">("solar");
  const [year, setYear] = useState(String(new Date().getUTCFullYear()));
  const [after, setAfter] = useState("");
  const cast = useCast<{ chart: Chart; note: string }>();

  return (
    <div className="grid grid-cols-1 lg:grid-cols-[340px_1fr] gap-6">
      <PersonPanel
        title="NATAL DATA"
        person={person}
        setPerson={setPerson}
        peopleApi={peopleApi}
      >
        <div className="flex gap-2">
          <div className="flex-1">
            <label className={label}>RETURN</label>
            <select
              value={kind}
              onChange={(e) => setKind(e.target.value as "solar" | "lunar")}
              className={input}
            >
              <option value="solar">Solar (birthday year)</option>
              <option value="lunar">Lunar (monthly)</option>
            </select>
          </div>
          <div className="flex-1">
            {kind === "solar" ? (
              <>
                <label className={label}>YEAR</label>
                <input
                  type="number"
                  value={year}
                  onChange={(e) => setYear(e.target.value)}
                  className={input}
                />
              </>
            ) : (
              <>
                <label className={label}>AFTER (blank = today)</label>
                <input
                  type="date"
                  value={after}
                  onChange={(e) => setAfter(e.target.value)}
                  className={input}
                />
              </>
            )}
          </div>
        </div>
        <button
          className={button + " w-full"}
          disabled={cast.busy}
          onClick={() =>
            void cast.run((p) => {
              const natal = castNatal(p, person, settings).chart;
              const chart =
                kind === "solar"
                  ? solarReturn(p, natal, parseInt(year, 10))
                  : lunarReturn(
                      p,
                      natal,
                      after ? new Date(`${after}T00:00:00Z`) : new Date(),
                    );
              const local = DateTime.fromJSDate(chart.utc).setZone(
                person.city!.timezone,
              );
              return {
                chart,
                note: `${kind} return exact at ${local.toFormat("d LLLL yyyy, HH:mm")} ${person.city!.timezone}`,
              };
            })
          }
        >
          {cast.busy ? "computing…" : "CAST RETURN"}
        </button>
        {cast.error && <p className="text-red-400 text-sm">{cast.error}</p>}
        {cast.result && <Notices notes={[cast.result.note]} />}
      </PersonPanel>
      <div className="space-y-6">
        {cast.result ? (
          <>
            <WheelBox svg={renderWheel(cast.result.chart, wheelTheme)} />
            <PlanetTable chart={cast.result.chart} scheme={scheme} />
            <AspectTable aspects={cast.result.chart.aspects} />
          </>
        ) : (
          <div className={panel + " p-16 text-center text-crt-dim"}>
            the chart of the Sun or Moon coming home
          </div>
        )}
      </div>
    </div>
  );
}

function ProgressedTab({
  person,
  setPerson,
  settings,
  scheme,
  peopleApi,
  wheelTheme,
}: TabProps) {
  const [to, setTo] = useState("");
  const cast = useCast<{ chart: Chart; arc: number; note: string }>();

  return (
    <div className="grid grid-cols-1 lg:grid-cols-[340px_1fr] gap-6">
      <PersonPanel
        title="NATAL DATA"
        person={person}
        setPerson={setPerson}
        peopleApi={peopleApi}
      >
        <div>
          <label className={label}>READ FOR (blank = today)</label>
          <input
            type="date"
            value={to}
            onChange={(e) => setTo(e.target.value)}
            className={input}
          />
        </div>
        <button
          className={button + " w-full"}
          disabled={cast.busy}
          onClick={() =>
            void cast.run((p) => {
              const natal = castNatal(p, person, settings).chart;
              const target = to ? new Date(`${to}T12:00:00Z`) : new Date();
              const chart = secondaryProgression(p, natal, target);
              const { arc } = solarArcDirections(p, natal, target);
              return {
                chart,
                arc,
                note: "secondary progression (a day per year); progressed houses are one convention of several",
              };
            })
          }
        >
          {cast.busy ? "computing…" : "CAST PROGRESSION"}
        </button>
        {cast.error && <p className="text-red-400 text-sm">{cast.error}</p>}
        {cast.result && (
          <Notices
            notes={[
              cast.result.note,
              `solar arc: ${cast.result.arc.toFixed(2)}°`,
            ]}
          />
        )}
      </PersonPanel>
      <div className="space-y-6">
        {cast.result ? (
          <>
            <WheelBox svg={renderWheel(cast.result.chart, wheelTheme)} />
            <PlanetTable chart={cast.result.chart} scheme={scheme} />
            <AspectTable aspects={cast.result.chart.aspects} />
          </>
        ) : (
          <div className={panel + " p-16 text-center text-crt-dim"}>
            how the natal chart unfolds, a day for a year
          </div>
        )}
      </div>
    </div>
  );
}

function RelationshipTab({
  person,
  setPerson,
  settings,
  scheme,
  peopleApi,
  wheelTheme,
  dateB,
}: TabProps) {
  const [kind, setKind] = useState<"synastry" | "composite" | "davison">(
    "synastry",
  );
  const [personB, setPersonB] = useState<PersonDraft>({
    date: dateB ?? "",
    time: "",
    city: undefined,
  });
  const cast = useCast<
    | {
        kind: "synastry";
        a: Chart;
        b: Chart;
        result: ReturnType<typeof synastry>;
        bouquet: ReturnType<typeof synastryBouquet>;
      }
    | { kind: "composite" | "davison"; chart: Chart; note: string }
  >();

  return (
    <div className="grid grid-cols-1 lg:grid-cols-[340px_1fr] gap-6">
      <div className="space-y-6">
        <PersonPanel
          title="PERSON A"
          person={person}
          setPerson={setPerson}
          peopleApi={peopleApi}
        />
        <PersonPanel
          title="PERSON B"
          person={personB}
          setPerson={setPersonB}
          peopleApi={peopleApi}
        >
          <div>
            <label className={label}>TECHNIQUE</label>
            <select
              value={kind}
              onChange={(e) => setKind(e.target.value as typeof kind)}
              className={input}
            >
              <option value="synastry">Synastry — charts compared</option>
              <option value="composite">Composite — midpoint chart</option>
              <option value="davison">Davison — time/space midpoint</option>
            </select>
          </div>
          <button
            className={button + " w-full"}
            disabled={cast.busy}
            onClick={() =>
              void cast.run((p) => {
                const a = castNatal(p, person, settings).chart;
                const b = castNatal(p, personB, settings).chart;
                if (kind === "synastry") {
                  const result = synastry(a, b);
                  return {
                    kind,
                    a,
                    b,
                    result,
                    bouquet: synastryBouquet(result.aspects),
                  };
                }
                if (kind === "composite") {
                  return {
                    kind,
                    chart: compositeChart(a, b),
                    note: "midpoint composite; houses are whole-sign from the midpoint ascendant (one convention of several)",
                  };
                }
                const chart = davisonChart(p, a, b);
                return {
                  kind,
                  chart,
                  note: `Davison: a real sky at the midpoint in time and space${chart.location ? ` (${chart.location.latitude.toFixed(1)}°, ${chart.location.longitude.toFixed(1)}°)` : ""}`,
                };
              })
            }
          >
            {cast.busy ? "computing…" : "CAST"}
          </button>
          {cast.error && <p className="text-red-400 text-sm">{cast.error}</p>}
        </PersonPanel>
      </div>
      <div className="space-y-6">
        {!cast.result && (
          <div className={panel + " p-16 text-center text-crt-dim"}>
            two charts, three ways to read them together
          </div>
        )}
        {cast.result?.kind === "synastry" && (
          <>
            <div className="grid md:grid-cols-[1fr_320px] gap-6 items-start">
              <WheelBox
                svg={renderWheel(cast.result.a, {
                  ...wheelTheme,
                  // renderWheel outer aspects take a = outer, b = inner; synastry's are a = A (inner), b = B (outer)
                  outer: {
                    positions: cast.result.b.positions,
                    aspects: cast.result.result.aspects.map((x) => ({
                      ...x,
                      a: x.b,
                      b: x.a,
                    })),
                  },
                })}
              />
              <div className={panel + " p-4 space-y-3"}>
                <h2 className="text-crt-dim text-xs tracking-widest">
                  THE BOUQUET
                </h2>
                <div
                  className="[&_svg]:w-full [&_svg]:h-auto"
                  dangerouslySetInnerHTML={{
                    __html: renderBouquet(cast.result.bouquet, wheelTheme),
                  }}
                />
                <p className="text-xs text-crt-dim leading-relaxed">
                  {cast.result.bouquet.disclaimer}
                </p>
              </div>
            </div>
            <AspectTable
              aspects={cast.result.result.aspects}
              title="INTER-ASPECTS"
              showApplying={false}
              pairLabels={["A's", "B's"]}
            />
            <div className={panel + " p-4 text-sm space-y-2"}>
              {cast.result.result.aInBHouses && (
                <p>
                  <span className="text-crt-dim text-xs tracking-widest">
                    A IN B'S HOUSES{" "}
                  </span>
                  {cast.result.result.aInBHouses
                    .map((o) => `${GLYPHS[o.body]}${o.house}`)
                    .join(" ")}
                </p>
              )}
              {cast.result.result.bInAHouses && (
                <p>
                  <span className="text-crt-dim text-xs tracking-widest">
                    B IN A'S HOUSES{" "}
                  </span>
                  {cast.result.result.bInAHouses
                    .map((o) => `${GLYPHS[o.body]}${o.house}`)
                    .join(" ")}
                </p>
              )}
            </div>
          </>
        )}
        {cast.result && cast.result.kind !== "synastry" && (
          <>
            <Notices notes={[cast.result.note]} />
            <WheelBox svg={renderWheel(cast.result.chart, wheelTheme)} />
            <PlanetTable chart={cast.result.chart} scheme={scheme} />
            <AspectTable
              aspects={cast.result.chart.aspects}
              showApplying={cast.result.kind === "davison"}
            />
          </>
        )}
      </div>
    </div>
  );
}

export default function App() {
  // One or two birthdays from the Atari 2600 version, scrambled, in the link after the #
  const [sent, setSent] = useState(takeAtariLink);
  const [tab, setTab] = useState<Tab>(
    sent?.length === 2 ? "RELATIONSHIP" : "NATAL",
  );
  const [person, setPerson] = useState<PersonDraft>(
    sent ? { date: sent[0]!, time: "" } : { date: "1990-06-15", time: "10:00" },
  );
  useEffect(() => {
    const open = () => {
      if (!parseAtariLink(location.hash)) return;
      const got = takeAtariLink();
      if (!got) return;
      setSent(got);
      setPerson({ date: got[0]!, time: "" });
      setTab(got.length === 2 ? "RELATIONSHIP" : "NATAL");
    };
    addEventListener("hashchange", open);
    return () => removeEventListener("hashchange", open);
  }, []);
  const [zodiacChoice, setZodiacChoice] = useState<"tropical" | Ayanamsa>(
    "tropical",
  );
  const [houses, setHouses] = useState<HouseSystem>("placidus");
  const [narratorId, setNarratorId] = useState<NarratorId>(() => {
    const stored = localStorage.getItem("astron.narrator") as NarratorId | null;
    return stored && stored in NARRATOR_LABELS ? stored : "plain";
  });
  const [narrator, setNarrator] = useState<LoadedNarrator>(PLAIN_NARRATOR);
  useEffect(() => {
    let live = true;
    void loadNarrator(narratorId).then((loaded) => {
      if (live) setNarrator(loaded);
    });
    return () => {
      live = false;
    };
  }, [narratorId]);
  const peopleApi = useSavedPeople();
  const overridesApi = useContentOverrides();
  const [theme, toggleTheme] = useTheme();

  const settings: ChartSettings = {
    zodiac:
      zodiacChoice === "tropical"
        ? { type: "tropical" }
        : { type: "sidereal", ayanamsa: zodiacChoice },
    houseSystem: houses,
  };
  const scheme =
    zodiacChoice !== "tropical"
      ? ("traditional" as const)
      : ("modern" as const);
  const wheelTheme = theme === "light" ? LIGHT_WHEEL : DARK_WHEEL;
  const tabProps: TabProps = {
    person,
    setPerson,
    settings,
    scheme,
    peopleApi,
    overridesApi,
    narrator,
    wheelTheme,
    dateB: sent?.[1],
  };

  return (
    <div className="max-w-6xl mx-auto px-4 py-8">
      <header className="mb-6 flex flex-wrap items-end justify-between gap-4">
        <div>
          <h1 className="text-3xl tracking-[0.3em] text-crt-bright">
            ✷ ASTRON
          </h1>
          <p className="text-crt-dim mt-1 text-sm">
            The Clockwork of the Heavens, Charted.
          </p>
          <p className="text-crt-text mt-1 text-sm">
            It is for fun. There is no scientific evidence that astrology works,
            and nothing here predicts anything.
          </p>
        </div>
        <div className="flex flex-wrap gap-3">
          <div>
            <label className={label}>THEME</label>
            <button
              type="button"
              onClick={toggleTheme}
              title={
                theme === "dark"
                  ? "Switch to light theme"
                  : "Switch to dark theme"
              }
              aria-label={
                theme === "dark"
                  ? "Switch to light theme"
                  : "Switch to dark theme"
              }
              className="bg-crt-bg border border-crt-line rounded px-3 py-2 text-crt-bright outline-none hover:border-crt-dim"
            >
              {theme === "dark" ? "☾ dark" : "☀ light"}
            </button>
          </div>
          <div>
            <label className={label}>ZODIAC</label>
            <select
              value={zodiacChoice}
              onChange={(e) =>
                setZodiacChoice(e.target.value as "tropical" | Ayanamsa)
              }
              className="bg-crt-bg border border-crt-line rounded px-2 py-2 text-crt-bright outline-none"
            >
              <option value="tropical">Tropical</option>
              <option value="lahiri">Sidereal (Lahiri)</option>
              <option value="raman">Sidereal (Raman)</option>
              <option value="krishnamurti">Sidereal (Krishnamurti)</option>
              <option value="faganBradley">Sidereal (Fagan-Bradley)</option>
            </select>
          </div>
          <div>
            <label className={label}>HOUSES</label>
            <select
              value={houses}
              onChange={(e) => setHouses(e.target.value as HouseSystem)}
              className="bg-crt-bg border border-crt-line rounded px-2 py-2 text-crt-bright outline-none"
            >
              <option value="placidus">Placidus</option>
              <option value="wholeSign">Whole Sign</option>
              <option value="equal">Equal</option>
              <option value="koch">Koch</option>
              <option value="campanus">Campanus</option>
              <option value="regiomontanus">Regiomontanus</option>
              <option value="porphyry">Porphyry</option>
            </select>
          </div>
          <div>
            <label className={label}>NARRATOR</label>
            <select
              value={narratorId}
              onChange={(e) => {
                const id = e.target.value as NarratorId;
                setNarratorId(id);
                localStorage.setItem("astron.narrator", id);
              }}
              title="Narrator voice for the reading — same claims, different diction"
              className="bg-crt-bg border border-crt-line rounded px-2 py-2 text-crt-bright outline-none"
            >
              {Object.entries(NARRATOR_LABELS).map(([id, label]) => (
                <option key={id} value={id}>
                  {label}
                </option>
              ))}
            </select>
          </div>
        </div>
      </header>

      <nav
        role="tablist"
        aria-label="Chart types"
        className="flex flex-wrap gap-1 mb-6 border-b border-crt-line"
      >
        {TABS.map((t) => (
          <button
            key={t}
            role="tab"
            aria-selected={tab === t}
            onClick={() => setTab(t)}
            className={
              "px-4 py-2 text-sm tracking-widest rounded-t " +
              (tab === t
                ? "bg-crt-panel text-crt-bright border border-crt-line border-b-0"
                : "text-crt-dim hover:text-crt-text")
            }
          >
            {t}
          </button>
        ))}
      </nav>

      {sent && (tab === "NATAL" || tab === "RELATIONSHIP") && (
        <p role="status" className="mb-6 text-crt-text">
          {sent.length === 2
            ? "Both birthdays came with you from the Atari. Add where each of you was born, and the time if you know it."
            : "Your birthday came with you from the Atari. Add where you were born, and the time if you know it."}
        </p>
      )}

      {tab === "NATAL" && <NatalTab {...tabProps} />}
      {tab === "TRANSITS" && <TransitsTab {...tabProps} />}
      {tab === "RETURNS" && <ReturnsTab {...tabProps} />}
      {tab === "PROGRESSED" && <ProgressedTab {...tabProps} />}
      {tab === "DASHAS" && <DashasTab {...tabProps} />}
      {tab === "OLD WESTERN" && <OldWesternTab {...tabProps} />}
      {tab === "RELATIONSHIP" && (
        <RelationshipTab key={sent?.join()} {...tabProps} />
      )}
      {tab === "LIBRARY" && <LibraryTab api={overridesApi} />}

      <footer className="mt-10 text-xs text-crt-dim leading-relaxed max-w-3xl">
        <p>
          The astronomy is real (Swiss Ephemeris, arcsecond precision, running
          in your browser — nothing leaves this page unless you turn on the AI
          reading with your own key). The meanings belong to an old tradition,
          and are for fun. There is no scientific evidence that astrology works.
          Nothing here predicts anything, and none of it is medical, financial
          or legal advice.
        </p>
        <p className="mt-2">
          Electional search, rectification, fixed stars and HTML reports live in
          the `astron` command-line tool (same engine, terminal interface).
        </p>
        <p className="mt-2">
          city data © GeoNames (CC-BY) · AGPL-3.0 ·{" "}
          <a
            className="underline"
            href="https://github.com/retroverse-studios/astron"
          >
            source
          </a>
        </p>
      </footer>
    </div>
  );
}
