"use client";

import { useState } from "react";
import { CITIES } from "@/lib/cities";

export type Score = { error: number; same: number; level: number; inside: number; days: number };
export type Accuracy = {
  all: Record<"1" | "2" | "3", Score>;
  cities: Record<string, Record<"1" | "2" | "3", Score>>;
  warnings: Record<"1" | "2" | "3", { caught: number; false: number; same_caught: number; same_false: number; days: number; kept: number[] }>;
  rows: number;
};
const H = ["1", "2", "3"] as const;
const ahead = (h: string) => (h === "1" ? "1 day ahead" : `${h} days ahead`);
const pct = (v: number) => Math.round(v * 100) + "%";

/** How far off the forecasts were on days the model had never seen. */
export function Scores({ data }: { data: Accuracy }) {
  const [id, setId] = useState("all");
  const s = id === "all" ? data.all : data.cities[id];
  const top = Math.max(...H.map((h) => Math.max(s[h].same, s[h].error)));
  const name = id === "all" ? "all 206 cities" : CITIES.find((c) => c.id === id)!.name;
  return (
    <div className="scores">
      <div>
        <label className="pick">
          <span>Show</span>
          <select value={id} onChange={(e) => setId(e.target.value)}>
            <option value="all">All 206 cities</option>
            {CITIES.map((c) => <option key={c.id} value={c.id}>{c.name}</option>)}
          </select>
        </label>
        <figure className="bars" aria-label={`Average miss in AQI points for ${name}`}>
          <figcaption>
            <span className="title">Average miss, in AQI points</span>
            <span className="key"><i className="k-model" /> Smog Globe</span>
            <span className="key"><i className="k-same" /> Guessing “same as today”</span>
          </figcaption>
          {H.map((h) => (
            <div className="group" key={h}>
              <span className="g">{ahead(h)}</span>
              <span className="bar model" style={{ width: `calc(${(s[h].error / top) * 100}% - 3.2rem)` }}><b>{s[h].error.toFixed(1)}</b></span>
              <span className="bar same" style={{ width: `calc(${(s[h].same / top) * 100}% - 3.2rem)` }}><b>{s[h].same.toFixed(1)}</b></span>
            </div>
          ))}
        </figure>
      </div>
      <dl className="facts">
        <div>
          <dt>{pct(1 - s["1"].error / s["1"].same)} closer</dt>
          <dd>than guessing “same as today” for tomorrow, and {pct(1 - s["3"].error / s["3"].same)} closer three days out.</dd>
        </div>
        <div>
          <dt>{pct(s["1"].level)} right level</dt>
          <dd>That is how often tomorrow lands in the CPCB level it named, from Good to Severe.</dd>
        </div>
        <div>
          <dt>{pct(s["1"].inside)} inside the range</dt>
          <dd>The “most likely” range is meant to hold 8 days out of 10.</dd>
        </div>
        {id === "all" && (
          <>
            <div>
              <dt>{pct(data.warnings["1"].caught)} of bad days called</dt>
              <dd>When a city was about to pass 200, it had warned of it the day before. Going by today’s air alone catches {pct(data.warnings["1"].same_caught)}, with as many false alarms (about 1 in 3).</dd>
            </div>
            <div>
              <dt>Chances you can trust</dt>
              <dd>When it gives a 70 to 80% chance of poor air, poor air comes {pct(data.warnings["1"].kept[7])} of the time.</dd>
            </div>
          </>
        )}
      </dl>
      <details>
        <summary>Every city as a table</summary>
        <div className="scroll">
          <table>
            <thead>
              <tr><th scope="col">City</th><th scope="col">1 day</th><th scope="col">2 days</th><th scope="col">3 days</th><th scope="col">Same as today, 1 day</th><th scope="col">Right level, 1 day</th></tr>
            </thead>
            <tbody>
              {CITIES.map((c) => {
                const r = data.cities[c.id];
                return (
                  <tr key={c.id}>
                    <th scope="row">{c.name}</th>
                    {H.map((h) => <td key={h}>{r[h].error.toFixed(1)}</td>)}
                    <td>{r["1"].same.toFixed(1)}</td>
                    <td>{pct(r["1"].level)}</td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      </details>
    </div>
  );
}
