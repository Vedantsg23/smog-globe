"use client";

import { useEffect, useRef, useState } from "react";
import { getJSON } from "@/lib/forecast";

type Place = { name: string; lat: number; lon: number; aqi: string };
type Year = { first: string; days: number; cities: Place[] };
// the cities named on the map, and the side their name goes on
const NAMED: Record<string, "left" | "right"> = {
  Delhi: "right", Mumbai: "left", Kolkata: "right", Chennai: "right", Bengaluru: "left", Hyderabad: "right", Guwahati: "right",
  Srinagar: "right", Ahmedabad: "left", Patna: "right", Jaipur: "left", Nagpur: "right", Thiruvananthapuram: "left",
};
const NORTH = 36.4, SOUTH = 6.6, WEST = 67.0, EAST = 97.6, SQUEEZE = Math.cos((22 * Math.PI) / 180);
export const RATIO = ((EAST - WEST) * SQUEEZE) / (NORTH - SOUTH);

const GRID_W = 112, GRID_H = Math.round(GRID_W / RATIO);
const spot = (c: { lat: number; lon: number }) => [(c.lon - WEST) / (EAST - WEST), (NORTH - c.lat) / (NORTH - SOUTH)] as const;

/** Paper to tan to dark brown, by AQI: red, green, blue and how solid. */
const HAZE: [number, number[]][] = [
  [0, [205, 176, 136, 0]], [60, [205, 176, 136, 0.10]], [100, [198, 164, 118, 0.38]], [200, [166, 122, 72, 0.74]], [300, [122, 80, 40, 0.88]], [420, [70, 40, 18, 0.95]],
];
function hazeColor(v: number): number[] {
  let i = 1;
  while (i < HAZE.length - 1 && v > HAZE[i][0]) i++;
  const [a, p] = HAZE[i - 1], [b, q] = HAZE[i], t = Math.min(1, Math.max(0, (v - a) / (b - a)));
  return p.map((x, k) => x + (q[k] - x) * t);
}

/** Which cities each cell of the map listens to, and how much. Worked out once. */
function makeReach(cities: Place[]) {
  const start = new Uint32Array(GRID_W * GRID_H + 1), who: number[] = [], how: number[] = [];
  for (let y = 0; y < GRID_H; y++)
    for (let x = 0; x < GRID_W; x++) {
      const cell = y * GRID_W + x;
      start[cell] = who.length;
      cities.forEach((c, i) => {
        const [u, v] = spot(c), dx = (u - (x + 0.5) / GRID_W) * RATIO, dy = v - (y + 0.5) / GRID_H, w = Math.exp(-(dx * dx + dy * dy) / 0.0012);
        if (w > 0.012) { who.push(i); how.push(w); }
      });
      start[cell + 1] = who.length;
    }
  return { start, who: Uint16Array.from(who), how: Float32Array.from(how) };
}

/** One character per city and day keeps the file small. */
const read = (c: { aqi: string }, d: number) => {
  const v = c.aqi.charCodeAt(d) - 35;
  return v < 0 ? null : v * 5;
};

/** A year of readings as haze drifting over 206 dots. */
export function IndiaYear() {
  const canvas = useRef<HTMLCanvasElement>(null);
  const [year, setYear] = useState<Year | null>(null);
  const [day, setDay] = useState(0);
  const [playing, setPlaying] = useState(false);
  const [hover, setHover] = useState<{ x: number; y: number; name: string; aqi: number | null } | null>(null);
  const started = useRef(false);
  const t = useRef(0);
  const reach = useRef<ReturnType<typeof makeReach> | null>(null);

  // load when it comes near, play once when it is in view
  useEffect(() => {
    const calm = matchMedia("(prefers-reduced-motion: reduce)").matches;
    const near = new IntersectionObserver(([x]) => {
      if (!x.isIntersecting) return;
      near.disconnect();
      getJSON<Year>("/live/india.json", 5).catch(() => getJSON<Year>("/data/year.json")).then(setYear, () => {});
    }, { rootMargin: "800px" });
    const inView = new IntersectionObserver(([x]) => {
      if (x.isIntersecting && !started.current && !calm) { started.current = true; setPlaying(true); }
      if (!x.isIntersecting) setPlaying(false);
    }, { threshold: 0.45 });
    near.observe(canvas.current!);
    inView.observe(canvas.current!);
    return () => { near.disconnect(); inView.disconnect(); };
  }, []);

  useEffect(() => {
    if (!playing || !year) return;
    let raf = 0, prev = performance.now();
    if (t.current >= year.days - 1) t.current = 0;
    const step = (now: number) => {
      t.current += ((now - prev) / 1000) * 14; // a fortnight a second
      prev = now;
      if (t.current >= year.days - 1) { t.current = year.days - 1; setPlaying(false); }
      setDay(t.current);
      raf = requestAnimationFrame(step);
    };
    raf = requestAnimationFrame(step);
    return () => cancelAnimationFrame(raf);
  }, [playing, year]);

  useEffect(() => {
    const cv = canvas.current;
    if (!cv || !year) return;
    const draw = () => {
      const w = cv.clientWidth, h = cv.clientHeight, dpr = Math.min(2, devicePixelRatio || 1);
      if (cv.width !== Math.round(w * dpr)) { cv.width = Math.round(w * dpr); cv.height = Math.round(h * dpr); }
      const c = cv.getContext("2d")!;
      c.setTransform(dpr, 0, 0, dpr, 0, 0);
      c.clearRect(0, 0, w, h);
      const d0 = Math.floor(day), d1 = Math.min(year.days - 1, d0 + 1), k = day - d0;
      const value = year.cities.map((q) => {
        const a = read(q, d0), b = read(q, d1);
        return a === null ? b : b === null ? a : a + (b - a) * k;
      });

      // haze: each cell is the average of the cities near it, so a crowd of cities doesn't look dirtier
      const { start, who, how } = (reach.current ??= makeReach(year.cities));
      const small = document.createElement("canvas");
      small.width = GRID_W;
      small.height = GRID_H;
      const sc = small.getContext("2d")!, px = sc.createImageData(GRID_W, GRID_H);
      for (let cell = 0; cell < GRID_W * GRID_H; cell++) {
        let sum = 0, weight = 0;
        for (let j = start[cell]; j < start[cell + 1]; j++) {
          const v = value[who[j]];
          if (v !== null) { sum += v * how[j]; weight += how[j]; }
        }
        if (!weight) continue;
        const [r, g, b, solid] = hazeColor(sum / weight);
        px.data.set([r, g, b, 255 * solid * (1 - Math.exp(-weight * 2.1))], cell * 4);
      }
      sc.putImageData(px, 0, 0);
      c.imageSmoothingEnabled = true;
      c.imageSmoothingQuality = "high";
      c.drawImage(small, 0, 0, w, h);

      c.fillStyle = "#15130f";
      year.cities.forEach((q, i) => {
        const [u, v] = spot(q);
        c.globalAlpha = value[i] === null ? 0.25 : 0.85;
        c.beginPath();
        c.arc(u * w, v * h, NAMED[q.name] ? 3 : 1.6, 0, 7);
        c.fill();
      });
      c.globalAlpha = 1;
      c.font = `650 ${w < 480 ? 12 : 14}px 'Anek Latin Variable', sans-serif`;
      c.lineWidth = 3.5;
      c.lineJoin = "round";
      c.strokeStyle = "rgba(238, 241, 240, 0.72)";
      for (const q of year.cities) {
        let side = NAMED[q.name];
        if (!side) continue;
        const [u, v] = spot(q);
        if (side === "left" && u * w - 8 < c.measureText(q.name).width) side = "right"; // no room on a phone
        const x = u * w + (side === "left" ? -8 : 8), y = v * h + 5;
        c.textAlign = side === "left" ? "right" : "left";
        c.strokeText(q.name, x, y);
        c.fillText(q.name, x, y);
      }
    };
    draw();
    const o = new ResizeObserver(draw);
    o.observe(cv);
    return () => o.disconnect();
  }, [year, day]);

  const d = Math.round(day);
  const name = (i: number) => (year ? new Intl.DateTimeFormat("en-IN", { day: "numeric", month: "long", year: "numeric", timeZone: "UTC" }).format(new Date(Date.parse(year.first) + i * 864e5)).replaceAll(" ", "\u00a0") : "");
  const date = name(d);
  const read_ = year?.cities.map((c) => read(c, d)).filter((v): v is number => v !== null) ?? [];
  const bad = read_.filter((v) => v > 200).length;

  return (
    <div className="india">
      <div className="map" style={{ aspectRatio: RATIO }}>
        <canvas ref={canvas} role="img" aria-label={`Map of India as ${year?.cities.length ?? 206} dots, one per city, with brown haze where the air is bad. ${date}.`}
          onPointerMove={(e) => {
            if (!year) return;
            const r = e.currentTarget.getBoundingClientRect(), mx = e.clientX - r.left, my = e.clientY - r.top;
            let best: typeof hover = null, near = 24;
            for (const c of year.cities) {
              const [u, v] = spot(c), x = u * r.width, y = v * r.height, m = Math.hypot(x - mx, y - my);
              if (m < near) { near = m; best = { x, y, name: c.name, aqi: read(c, d) }; }
            }
            setHover(best);
          }}
          onPointerLeave={() => setHover(null)} />
        {hover && <div className="tip" style={{ left: Math.max(60, hover.x), top: hover.y - 12 }}><b>{hover.aqi ?? "no reading"}</b> {hover.name}</div>}
      </div>
      <div className="india-side">
        <h2>One year of air over India</h2>
        <p>Every reading from {year?.cities.length ?? 206} cities{year && `, ${name(0)} to ${name(year.days - 1)}`}.</p>
        <p className="big-date">{date || "Loading the year"}</p>
        <p>{year ? <><b>{bad}</b> of {read_.length} cities had poor air or worse, an AQI above 200.</> : " "}</p>
        <input type="range" min={0} max={(year?.days ?? 365) - 1} value={d} aria-label="Day of the year" aria-valuetext={date} disabled={!year}
          onChange={(e) => { setPlaying(false); started.current = true; t.current = +e.target.value; setDay(+e.target.value); }} />
        <button className="plain" disabled={!year} onClick={() => { started.current = true; setPlaying(!playing); }}>{playing ? "Pause" : "Play the year"}</button>
        <div className="legend">
          <span>AQI</span>
          {[50, 100, 200, 300, 400].map((v) => {
            const [r, g, b, a] = hazeColor(v);
            return <span key={v}><i style={{ background: `rgba(${r},${g},${b},${a})` }} />{v}</span>;
          })}
        </div>
      </div>
    </div>
  );
}
