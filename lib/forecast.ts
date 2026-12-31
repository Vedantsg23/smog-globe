import type { Tweak } from "./trees.ts";

/** What the site needs for one city. Index 0 is the first day of the unseen test period. */
export type CityData = {
  /** the official AQI at 4 pm, day by day */
  aqi: (number | null)[];
  /** for 1, 2 and 3 days ahead: low, middle and high, by the day the forecast was made */
  low: (number | null)[][];
  mid: (number | null)[][];
  high: (number | null)[][];
};
export type Horizon = 0 | 1 | 2 | 3;
export const FIRST = Date.UTC(2025, 6, 1);

export const dayDate = (i: number) => new Date(FIRST + i * 864e5);
export const dayIndex = (iso: string) => Math.round((Date.parse(iso + "T00:00:00Z") - FIRST) / 864e5);
export const isoDay = (i: number) => dayDate(i).toISOString().slice(0, 10);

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
};

const cache = new Map<string, Promise<unknown>>();
export function getJSON<T>(url: string): Promise<T> {
  let p = cache.get(url) as Promise<T> | undefined;
  if (!p) {
    p = fetch(url).then((r) => {
      if (!r.ok) throw new Error(`${url}: ${r.status}`);
      return r.json() as Promise<T>;
    });
    p.catch(() => cache.delete(url));
    cache.set(url, p);
  }
  return p;
}

export const getCity = (id: string) => getJSON<CityData>(`/data/city/${id}.json`);
export const NO_TWEAK: Tweak = { wind: 0, rain: 0, heat: 0 };
