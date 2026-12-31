"use client";

import { useMemo, useRef, useState } from "react";
import type { City } from "@/lib/cities";
import { dayDate, dayIndex, say, type CityData, type Horizon } from "@/lib/forecast";

type Props = {
  city: City; data: CityData; day: number; ahead: number; truth: boolean;
  onDay: (d: number) => void; onAhead: (h: Horizon) => void; onTruth: (t: boolean) => void;
};
const W = 640, H = 220, TOP = 14, LOW = 24;

/** The unseen months: what was forecast, and what the air really did. */
export function LookBack({ city, data, day, ahead, truth, onDay, onAhead, onTruth }: Props) {
  const n = data.aqi.length;
  const box = useRef<SVGSVGElement>(null);
  const [hover, setHover] = useState<number | null>(null);
  const said = data.mid[ahead - 1];
  const top = useMemo(() => Math.max(200, Math.ceil(Math.max(...data.aqi.map((v) => v ?? 0), ...said.map((v) => v ?? 0)) / 100) * 100), [data, said]);
  const x = (i: number) => (i / (n - 1)) * W;
  const y = (v: number) => TOP + (1 - v / top) * (H - TOP - LOW);

  const { area, line } = useMemo(() => {
    let area = "", line = "", pen = false, start = 0;
    data.aqi.forEach((v, i) => {
      if (v === null) { if (pen) area += `L${x(i - 1)},${y(0)}L${x(start)},${y(0)}Z`; pen = false; return; }
      if (!pen) start = i;
      area += `${pen ? "L" : "M"}${x(i).toFixed(1)},${y(v).toFixed(1)}`;
      pen = true;
    });
    if (pen) area += `L${x(n - 1)},${y(0)}L${x(start)},${y(0)}Z`;
    let on = false;
    for (let t = ahead; t < n; t++) {
      const v = said[t - ahead];
      if (v === null) { on = false; continue; }
      line += `${on ? "L" : "M"}${x(t).toFixed(1)},${y(v).toFixed(1)}`;
      on = true;
    }
    return { area, line };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [data, said, ahead, top]);

  const months = useMemo(() => {
    const out: { i: number; label: string }[] = [];
    for (let i = 0; i < n; i++) if (dayDate(i).getUTCDate() === 1 && dayDate(i).getUTCMonth() % 2 === 0) out.push({ i, label: say.month(i) + (dayDate(i).getUTCMonth() === 0 ? " " + dayDate(i).getUTCFullYear() : "") });
    return out;
  }, [n]);

  // jump to the days worth seeing
  const picks = useMemo(() => {
    let worst = 0, miss = 0, worstAt = 0, missAt = 0;
    for (let t = ahead; t < n; t++) {
      const real = data.aqi[t], f = said[t - ahead];
      if (real === null || f === null) continue;
      if (real > worst) { worst = real; worstAt = t - ahead; }
      if (Math.abs(real - f) > miss) { miss = Math.abs(real - f); missAt = t - ahead; }
    }
    return [
      { name: "Worst day", day: worstAt },
      { name: "Biggest miss", day: missAt },
      { name: "After Diwali", day: dayIndex("2025-10-21") - ahead },
    ];
  }, [data, said, ahead, n]);

  const target = day + ahead, real = target < n ? data.aqi[target] : null, f = said[day];
  const at = hover ?? target;
  const pick = (e: { clientX: number }) => {
    const r = box.current!.getBoundingClientRect();
    return Math.max(ahead, Math.min(n - 1, Math.round(((e.clientX - r.left) / r.width) * (n - 1))));
  };
  const gap = real !== null && f !== null ? Math.round(Math.abs(real - f)) : null;

  return (
    <>
      <h2>Check its past forecasts</h2>
      <p>The model never saw a day after June 2025 while it learned. Pick any since then in {city.name} and see how it did.</p>
      <div className="seg" role="group" aria-label="How far ahead">
        {([1, 2, 3] as Horizon[]).map((h) => (
          <button key={h} aria-pressed={h === ahead} onClick={() => { onAhead(h); onDay(Math.max(0, target - h)); }}>{h === 1 ? "1 day ahead" : `${h} days ahead`}</button>
        ))}
      </div>
      <figure className="history">
        <figcaption>
          <span className="key"><i className="k-real" /> Measured AQI</span>
          <span className="key"><i className="k-said" /> Forecast</span>
        </figcaption>
        <div className="plot">
          {[100, 200, 300, 400].filter((v) => v < top).map((v) => <span key={v} className="tick" style={{ top: (y(v) / H) * 100 + "%" }}>{v}</span>)}
          <div className="area">
            <svg ref={box} viewBox={`0 0 ${W} ${H}`} preserveAspectRatio="none" aria-hidden
              onPointerMove={(e) => setHover(pick(e))} onPointerLeave={() => setHover(null)} onClick={(e) => onDay(pick(e) - ahead)}>
              {[100, 200, 300, 400].filter((v) => v < top).map((v) => <line key={v} x1={0} x2={W} y1={y(v)} y2={y(v)} className="grid" />)}
              <path d={area} className="real" />
              <path d={line} className="said" />
              <line x1={x(at)} x2={x(at)} y1={TOP} y2={y(0)} className="cross" />
            </svg>
            {months.map((m) => <span key={m.i} className="month" style={{ left: (m.i / (n - 1)) * 100 + "%" }}>{m.label}</span>)}
            {data.aqi[at] != null && <span className="dot real" style={{ left: (at / (n - 1)) * 100 + "%", top: (y(data.aqi[at]!) / H) * 100 + "%" }} />}
            {at >= ahead && said[at - ahead] != null && <span className="dot" style={{ left: (at / (n - 1)) * 100 + "%", top: (y(said[at - ahead]!) / H) * 100 + "%" }} />}
            {hover !== null && (
              <div className="tip" style={{ left: Math.max(14, Math.min(86, (hover / (n - 1)) * 100)) + "%" }}>
                <b>{data.aqi[hover] === null ? "no reading" : Math.round(data.aqi[hover]!)}</b> measured
                <br /><b>{said[hover - ahead] == null ? "–" : Math.round(said[hover - ahead]!)}</b> forecast
                <br />{say.full(hover)}
              </div>
            )}
          </div>
        </div>
        <input type="range" min={0} max={n - 1 - ahead} value={Math.min(day, n - 1 - ahead)} aria-label="Day of the forecast" aria-valuetext={say.full(target)}
          onChange={(e) => onDay(+e.target.value)} />
      </figure>
      <p className="verdict">
        {f === null ? `There was no reading to start from on ${say.full(day)}.` : real === null
          ? `For ${say.full(target)} it says ${Math.round(f)}. That day isn't in the readings yet.`
          : <>For {say.full(target)} it said <b>{Math.round(f)}</b>. The real number was <b>{Math.round(real)}</b>{gap === 0 ? ", spot on." : `, ${gap} away.`}</>}
      </p>
      <div className="actions">
        {picks.map((p) => <button key={p.name} className="plain" onClick={() => onDay(Math.max(0, p.day))}>{p.name}</button>)}
      </div>
      <div className="fill">
        <span id="fill">Fill the globe with</span>
        <div className="seg" role="group" aria-labelledby="fill">
          <button aria-pressed={!truth || real === null} onClick={() => onTruth(false)}>the forecast</button>
          <button aria-pressed={truth && real !== null} disabled={real === null} onClick={() => onTruth(true)}>what happened</button>
        </div>
      </div>
    </>
  );
}
