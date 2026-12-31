import { dayDate, dayIndex, extend, getJSON, getLive } from "./forecast.ts";

/** A change to the weather forecast: wind in doublings, rain in mm, heat in °C. */
export type Tweak = { wind: number; rain: number; heat: number };

export type Meta = {
  today: string[];
  ahead: string[];
  fixed: string[];
  scale: Record<string, number>;
  cuts: number[][];
  trees: number;
  leafScale: number;
  diwali: string[];
  cities: Record<string, { lat: number; lon: number; swing: number }>;
};
/** One city's inputs: a row per day for today's features, and one per horizon for the weather ahead. */
export type Inputs = { today: ((number | null)[] | null)[]; ahead: ((number | null)[] | null)[][] };
type Tree = { feature: Uint8Array; cut: Uint8Array; left: Int8Array; right: Int8Array; nan: Uint8Array; leaf: Float32Array };

/** The trained trees, run in the browser exactly as LightGBM runs them. */
export class Model {
  readonly names: string[];
  readonly meta: Meta;
  private at: Record<string, number>;
  private trees: Tree[] = [];

  constructor(meta: Meta, bytes: ArrayBuffer) {
    this.meta = meta;
    this.names = [...meta.today, ...meta.ahead, ...meta.fixed];
    this.at = Object.fromEntries(this.names.map((n, i) => [n, i]));
    const v = new DataView(bytes);
    let p = 0;
    for (let t = 0; t < meta.trees; t++) {
      const n = v.getUint8(p++);
      const take = <T extends Uint8Array | Int8Array>(make: (b: ArrayBuffer, o: number, l: number) => T) => {
        const a = make(bytes, p, n);
        p += n;
        return a;
      };
      const u8 = (b: ArrayBuffer, o: number, l: number) => new Uint8Array(b, o, l);
      const i8 = (b: ArrayBuffer, o: number, l: number) => new Int8Array(b, o, l);
      const tree = { feature: take(u8), cut: take(u8), left: take(i8), right: take(i8), nan: take(u8), leaf: new Float32Array(n + 1) };
      for (let i = 0; i <= n; i++, p += 2) tree.leaf[i] = v.getInt16(p, true) * meta.leafScale;
      this.trees.push(tree);
    }
  }

  static async load(): Promise<Model> {
    const [meta, bytes] = await Promise.all([
      getJSON<Meta>("/data/model.json"),
      fetch("/data/model.bin").then((r) => {
        if (!r.ok) throw new Error("model.bin: " + r.status);
        return r.arrayBuffer();
      }),
    ]);
    return new Model(meta, bytes);
  }

  /** The change in log AQI for one row of features. */
  run(x: Float64Array): number {
    let sum = 0;
    for (const t of this.trees) {
      let i = 0;
      while (i >= 0) {
        const f = t.feature[i];
        let v = x[f], left: boolean;
        const rule = t.nan[i]; // bit 0: a missing value goes left, bit 1: the split knows about missing values
        if (Number.isNaN(v) && rule & 2) left = (rule & 1) === 1;
        else {
          if (Number.isNaN(v)) v = 0;
          left = v <= this.meta.cuts[f][t.cut[i]];
        }
        i = left ? t.left[i] : t.right[i];
      }
      sum += t.leaf[~i];
    }
    return sum;
  }

  /** The features of one city, day and horizon, with the weather changed as asked. */
  row(city: string, inputs: Inputs, day: number, horizon: number, tweak: Tweak): Float64Array {
    const { meta, at } = this, x = new Float64Array(this.names.length).fill(NaN);
    const fill = (names: string[], values: (number | null)[] | null, from: number) =>
      names.forEach((n, i) => { const v = values?.[i] ?? null; if (v !== null) x[from + i] = v / meta.scale[n]; });
    fill(meta.today, inputs.today[day], 0);
    fill(meta.ahead, inputs.ahead[horizon - 1][day], meta.today.length);
    const target = dayDate(day + horizon);
    const doy = Math.round((target.getTime() - Date.UTC(target.getUTCFullYear(), 0, 0)) / 864e5);
    const gaps = meta.diwali.map((d) => day + horizon - dayIndex(d));
    const c = meta.cities[city];
    x[at.horizon] = horizon;
    x[at.season_sin] = Math.sin((2 * Math.PI * doy) / 365.25);
    x[at.season_cos] = Math.cos((2 * Math.PI * doy) / 365.25);
    x[at.diwali] = Math.max(-15, Math.min(15, gaps.reduce((a, b) => (Math.abs(b) < Math.abs(a) ? b : a))));
    x[at.lat] = c.lat;
    x[at.lon] = c.lon;
    x[at.swing] = c.swing;

    if (tweak.wind) for (const n of ["wind_change", "night_wind_change", "wind_vs_month", "night_wind_vs_month", "wind_between"]) x[at[n]] += tweak.wind * Math.LN2;
    if (tweak.heat) for (const n of ["temp", "temp_change", "low_change"]) x[at[n]] += tweak.heat;
    if (tweak.rain) {
      const add = (v: number, days: number) => days * Math.log1p(Math.expm1((Number.isNaN(v) ? 0 : v) / days) + tweak.rain);
      x[at.rain] = add(x[at.rain], 1);
      if (horizon > 1) x[at.rain_between] = add(x[at.rain_between], horizon - 1);
      // a wet day is a humid day
      const damp = Math.max(0, 95 - x[at.humidity]) * 0.6 * (1 - Math.exp(-tweak.rain / 12));
      if (damp) { x[at.humidity] += damp; x[at.humidity_change] += damp; }
    }
    return x;
  }

  aqi(city: string, inputs: Inputs, day: number, horizon: number, tweak: Tweak): number {
    const x = this.row(city, inputs, day, horizon, tweak);
    return Math.min(500, Math.exp(x[this.at.level] + this.run(x)));
  }
}

let model: Promise<Model> | null = null;
export const getModel = () => {
  model ??= Model.load();
  model.catch(() => (model = null));
  return model;
};
export const getInputs = (city: string): Promise<Inputs> =>
  Promise.all([getJSON<Inputs>(`/data/weather/${city}.json`), getLive(city)]).then(([old, live]) =>
    live ? { today: extend(old.today, live, (d) => d.today), ahead: old.ahead.map((a, h) => extend(a, live, (d) => d.ahead[h])) } : old);
