"use client";

import { useEffect, useRef, useState } from "react";
import type { City } from "@/lib/cities";
import { NO_TWEAK, say } from "@/lib/forecast";
import { getInputs, getModel, type Tweak } from "@/lib/trees";

type Props = {
  city: City; day: number; ahead: number; base: number | null; tweak: Tweak; active: boolean;
  onTweak: (t: Tweak) => void; onResult: (aqi: number | null) => void;
};
const PRESETS: { name: string; tweak: Tweak }[] = [
  { name: "A windy day", tweak: { wind: 1.3, rain: 0, heat: 0 } },
  { name: "A day of rain", tweak: { wind: 0.3, rain: 35, heat: -3 } },
  { name: "Still and warm", tweak: { wind: -1.2, rain: 0, heat: 4 } },
];
const windText = (w: number) => (Math.abs(w) < 0.05 ? "as forecast" : w > 0 ? `${(2 ** w).toFixed(1)} times as strong` : `${Math.round(2 ** w * 100)}% as strong`);
const heatText = (h: number) => (h === 0 ? "as forecast" : `${Math.abs(h)}° ${h > 0 ? "warmer" : "colder"}`);
const rainText = (r: number) => (r === 0 ? "as forecast" : `${r} mm more`);

/** Changes the weather forecast and runs the model again, here in the browser. */
export function WeatherLab({ city, day, ahead, base, tweak, active, onTweak, onResult }: Props) {
  const [result, setResult] = useState<number | null>(null);
  const [failed, setFailed] = useState(false);
  const wanted = useRef(false);
  if (active) wanted.current = true;

  useEffect(() => {
    if (!wanted.current) return;
    let old = false;
    Promise.all([getModel(), getInputs(city.id)])
      .then(([m, x]) => {
        if (old) return;
        const v = m.aqi(city.id, x, day, ahead, tweak);
        setFailed(false);
        setResult(v);
        onResult(tweak.wind || tweak.rain || tweak.heat ? v : null);
      })
      .catch(() => !old && setFailed(true));
    return () => { old = true; };
  }, [city, day, ahead, tweak, active, onResult]);

  // slide to a preset rather than jump
  const glide = useRef(0);
  const goTo = (to: Tweak) => {
    cancelAnimationFrame(glide.current);
    const from = tweak, t0 = performance.now(), calm = matchMedia("(prefers-reduced-motion: reduce)").matches;
    const step = (now: number) => {
      const k = calm ? 1 : Math.min(1, (now - t0) / 700), e = 1 - (1 - k) ** 3;
      const mix = (a: number, b: number) => a + (b - a) * e;
      if (k >= 1) return onTweak(to);
      onTweak({ wind: mix(from.wind, to.wind), rain: Math.round(mix(from.rain, to.rain)), heat: Math.round(mix(from.heat, to.heat)) });
      glide.current = requestAnimationFrame(step);
    };
    glide.current = requestAnimationFrame(step);
  };
  useEffect(() => () => cancelAnimationFrame(glide.current), []);

  const touched = tweak.wind !== 0 || tweak.rain !== 0 || tweak.heat !== 0;
  const a = base === null ? null : Math.round(base), b = result === null ? null : Math.round(result);
  const verdict = !touched || a === null || b === null
    ? `As things stand, ${say.long(day + ahead)} looks like ${a ?? "–"} in ${city.name}.`
    : Math.abs(b - a) < 3
      ? `That barely matters: ${city.name} stays near ${b} on ${say.long(day + ahead)}.`
      : `${city.name} would go from ${a} to ${b} on ${say.long(day + ahead)}.`;

  return (
    <>
      <h2>Change the weather</h2>
      <p>More wind and more rain usually clear the air. So does a sudden drop in temperature, which often means fresh air has moved in. Move a slider and the model runs again in your browser.</p>
      <div className="sliders">
        <Slider name="Wind" text={windText(tweak.wind)} min={-1.5} max={1.8} step={0.05} value={tweak.wind} onChange={(wind) => onTweak({ ...tweak, wind: Math.abs(wind) < 0.04 ? 0 : wind })} />
        <Slider name="Rain" text={rainText(tweak.rain)} min={0} max={60} step={1} value={tweak.rain} onChange={(rain) => onTweak({ ...tweak, rain })} />
        <Slider name="Temperature" text={heatText(tweak.heat)} min={-8} max={8} step={1} value={tweak.heat} onChange={(heat) => onTweak({ ...tweak, heat })} />
      </div>
      <p className="verdict" aria-live="polite">{failed ? "The model didn't load. Check your connection, then move a slider to try again." : verdict}</p>
      <div className="actions">
        {PRESETS.map((p) => <button key={p.name} className="plain" onClick={() => goTo(p.tweak)}>{p.name}</button>)}
        <button className="plain" disabled={!touched} onClick={() => goTo(NO_TWEAK)}>Put it back</button>
      </div>
    </>
  );
}

function Slider({ name, text, ...r }: { name: string; text: string; min: number; max: number; step: number; value: number; onChange: (v: number) => void }) {
  const zero = ((0 - r.min) / (r.max - r.min)) * 100, at = ((r.value - r.min) / (r.max - r.min)) * 100;
  return (
    <label className="slider">
      <span className="name">{name}</span>
      <span className="value">{text}</span>
      <input type="range" min={r.min} max={r.max} step={r.step} value={r.value} aria-valuetext={text} onChange={(e) => r.onChange(+e.target.value)}
        style={{ "--a": Math.min(zero, at) + "%", "--b": Math.max(zero, at) + "%" } as React.CSSProperties} />
    </label>
  );
}
