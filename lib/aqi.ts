/** CPCB's six levels, with the colours it uses for them. */
export const LEVELS = [
  { end: 50, name: "Good", air: "Good air", color: "#00b050", feel: "Little or no effect on anyone." },
  { end: 100, name: "Satisfactory", air: "Satisfactory air", color: "#92d050", feel: "Sensitive people may feel slight discomfort." },
  { end: 200, name: "Moderate", air: "Moderately polluted air", color: "#ffee00", feel: "Uncomfortable for children, older people and anyone with asthma or heart disease." },
  { end: 300, name: "Poor", air: "Poor air", color: "#ff9900", feel: "Most people feel it after a long time outside." },
  { end: 400, name: "Very poor", air: "Very poor air", color: "#ff2a1a", feel: "Breathing it for long can make people ill." },
  { end: 500, name: "Severe", air: "Severely polluted air", color: "#b00000", feel: "It harms healthy people too, and is dangerous for anyone already ill." },
] as const;

export const levelIndex = (aqi: number) => {
  const i = LEVELS.findIndex((l) => aqi <= l.end);
  return i < 0 ? LEVELS.length - 1 : i;
};
export const level = (aqi: number) => LEVELS[levelIndex(aqi)];

const between = (table: [number, number][], x: number) => {
  if (x <= table[0][0]) return table[0][1];
  for (let i = 1; i < table.length; i++) {
    const [x1, y1] = table[i], [x0, y0] = table[i - 1];
    if (x <= x1) return y0 + ((y1 - y0) * (x - x0)) / (x1 - x0);
  }
  return table[table.length - 1][1];
};

/** Fine dust (PM2.5, µg/m³) that gives this AQI on CPCB's scale. */
export const dust = (aqi: number) => between([[0, 0], [50, 30], [100, 60], [200, 90], [300, 120], [400, 250], [500, 380]], aqi);

/** How thick the haze in the globe is. It grows with the fine dust, as haze does outdoors. */
export const haze = (aqi: number) => Math.min(3.3, Math.max(0.03, dust(aqi) * 0.0115 - 0.1));

export const flakes = (aqi: number) => Math.min(1, 0.03 + (aqi / 430) ** 1.35);

// the colour of the sky at each level, from clear to severe
const SKY: [number, string][] = [
  [0, "#93c6ea"], [50, "#a6cde6"], [100, "#bdd1d7"], [200, "#d5ceb3"], [300, "#ccad77"], [400, "#b68f60"], [500, "#a07b55"],
];
const parse = (hex: string) => [1, 3, 5].map((i) => parseInt(hex.slice(i, i + 2), 16));

export function airColor(aqi: number): string {
  const a = Math.max(0, Math.min(500, aqi));
  let i = 1;
  while (i < SKY.length - 1 && a > SKY[i][0]) i++;
  const [x0, c0] = SKY[i - 1], [x1, c1] = SKY[i], t = (a - x0) / (x1 - x0);
  const p = parse(c0), q = parse(c1);
  return "#" + p.map((v, k) => Math.round(v + (q[k] - v) * t).toString(16).padStart(2, "0")).join("");
}

/** The chance of passing a limit, read off the low, middle and high of a forecast. The same sum as
 *  chance_above in forecaster/evaluate.py, where it is checked against 17 months of real days. */
export function chanceAbove(limit: number, low: number, mid: number, high: number): number {
  const t = Math.log(limit), m = Math.log(mid);
  const spread = Math.max((t > m ? Math.log(high) - m : m - Math.log(low)) / 1.2816, 1e-3);
  const z = (t - m) / spread / Math.SQRT2, x = Math.abs(z);
  // erfc, by Abramowitz and Stegun 7.1.26
  const k = 1 / (1 + 0.3275911 * x);
  const tail = k * (0.254829592 + k * (-0.284496736 + k * (1.421413741 + k * (-1.453152027 + k * 1.061405429)))) * Math.exp(-x * x);
  return 0.5 * (z < 0 ? 2 - tail : tail);
}
