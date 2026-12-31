import type { Tweak } from "./trees.ts";

/** What the site needs for one city. Index 0 is the first day of the unseen test period. */
export type CityData = {
  /** the official AQI at 4 pm, day by day */
  aqi: (number | null)[];
  /** for 1, 2 and 3 days ahead: low, middle and high, by the day the forecast was made */
  low: (number | null)[][];
  mid: (number | null)[][];
  high: (number | null)[][];
  /** the days the daily job added, by the same index: what CPCB's bulletin says about the number */
  live?: Record<number, Pick<LiveDay, "main" | "stations" | "of">>;
};
/** One day as the daily job saves it, on the repository's data branch. */
export type LiveDay = {
  aqi: number; main: string; stations: number; of: number;
  low: number[]; mid: number[]; high: number[];
  today: (number | null)[]; ahead: (number | null)[][];
};
export type Live = { from: string; days: (LiveDay | null)[] };
export type Horizon = 0 | 1 | 2 | 3;
export const FIRST = Date.UTC(2025, 6, 1);

export const dayDate = (i: number) => new Date(FIRST + i * 864e5);
export const dayIndex = (iso: string) => Math.round((Date.parse(iso + "T00:00:00Z") - FIRST) / 864e5);
export const isoDay = (i: number) => dayDate(i).toISOString().slice(0, 10);
/** Today in India, whatever the clock of the device says. */
export const todayIndex = () => Math.floor((Date.now() + 5.5 * 36e5 - FIRST) / 864e5);

const fmt = (o: Intl.DateTimeFormatOptions) => new Intl.DateTimeFormat("en-IN", { timeZone: "UTC", ...o });
const LONG = fmt({ day: "numeric", month: "long" });
const FULL = fmt({ day: "numeric", month: "long", year: "numeric" });
const SHORT = fmt({ day: "numeric", month: "short" });
const WEEK = fmt({ weekday: "short" });
const MONTH = fmt({ month: "short" });
// a date never breaks across two lines
const whole = (s: string) => s.replaceAll(" ", "\u00a0");
export const say = {
  long: (i: number) => whole(LONG.format(dayDate(i))),
  full: (i: number) => whole(FULL.format(dayDate(i))),
  short: (i: number) => SHORT.format(dayDate(i)),
  week: (i: number) => WEEK.format(dayDate(i)),
  month: (i: number) => MONTH.format(dayDate(i)),
  /** "today, 1 January", "tomorrow, 2 January" or "on 3 January" */
  when: (i: number, now: number) => ({ [now - 1]: "yesterday, ", [now]: "today, ", [now + 1]: "tomorrow, " }[i] ?? "on ") + whole(LONG.format(dayDate(i))),
};

const cache = new Map<string, { p: Promise<unknown>; until: number }>();
/** Fetches a file once and keeps it, for good or for some minutes. */
export function getJSON<T>(url: string, minutes = Infinity): Promise<T> {
  const old = cache.get(url);
  if (old && Date.now() < old.until) return old.p as Promise<T>;
  const p = fetch(url).then((r) => {
    if (!r.ok) throw new Error(`${url}: ${r.status}`);
    return r.json() as Promise<T>;
  });
  p.catch(() => cache.delete(url));
  cache.set(url, { p, until: Date.now() + minutes * 6e4 });
  return p;
}

/** The live days put after (or over) the archive's. */
export const extend = <T,>(old: (T | null)[], live: Live, pick: (d: LiveDay) => T): (T | null)[] => {
  const at = dayIndex(live.from);
  return [...Array.from({ length: at }, (_, i) => old[i] ?? null), ...live.days.map((d) => d && pick(d))];
};
export function join(old: CityData, live: Live | null): CityData {
  if (!live) return old;
  const at = dayIndex(live.from), each = (k: "low" | "mid" | "high") => old[k].map((a, h) => extend(a, live, (d) => d[k][h]));
  return {
    aqi: extend(old.aqi, live, (d) => d.aqi), low: each("low"), mid: each("mid"), high: each("high"),
    live: Object.fromEntries(live.days.flatMap((d, i) => (d ? [[at + i, { main: d.main, stations: d.stations, of: d.of }]] : []))),
  };
}
/** The last day with a reading. */
export const latest = (data: CityData) => data.aqi.findLastIndex((v) => v !== null);

/** One city's live days. Without them the site still works, up to where its archive ends. */
export const getLive = (id: string) => getJSON<Live>(`/live/${id}.json`, 5).catch(() => null);
export const getCity = (id: string) => Promise.all([getJSON<CityData>(`/data/city/${id}.json`), getLive(id)]).then(([old, live]) => join(old, live));
export const NO_TWEAK: Tweak = { wind: 0, rain: 0, heat: 0 };
