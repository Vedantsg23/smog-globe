/** The browser runs its own copy of the trees. This checks its answers against LightGBM's.
 *
 *    npm run check-model
 */
import { readFileSync } from "node:fs";
import { Model, type Inputs, type Meta } from "../lib/trees.ts";

const at = (p: string) => new URL("../" + p, import.meta.url);
const json = <T,>(p: string): T => JSON.parse(readFileSync(at(p), "utf8"));
const bytes = readFileSync(at("public/data/model.bin"));
const model = new Model(json<Meta>("public/data/model.json"), bytes.buffer.slice(bytes.byteOffset, bytes.byteOffset + bytes.byteLength));
const rows = json<{ city: string; day: number; horizon: number; aqi: number }[]>("scripts/expected.json");

const gaps = rows
  .map((r) => ({ ...r, got: model.aqi(r.city, json<Inputs>(`public/data/weather/${r.city}.json`), r.day, r.horizon, { wind: 0, rain: 0, heat: 0 }) }))
  .map((r) => Math.abs(r.got - r.aqi))
  .sort((a, b) => a - b);
const mean = gaps.reduce((a, b) => a + b) / gaps.length;
console.log(`${rows.length} forecasts: ${mean.toFixed(3)} AQI points apart on average, ${gaps.at(-1)!.toFixed(2)} at most`);
if (mean > 0.5) process.exit(1);
