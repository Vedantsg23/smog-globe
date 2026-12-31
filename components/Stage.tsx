"use client";

import { forwardRef, useEffect, useImperativeHandle, useRef, useState } from "react";
import type { Frame, GlobeEngine } from "@/lib/globe/engine";
import { airColor, flakes, haze } from "@/lib/aqi";
import type { City } from "@/lib/cities";
import { drawSign } from "@/lib/sign";

export type StageHandle = { shake: () => void; preload: (model: string) => void; picture: (size: number, at: Frame) => HTMLCanvasElement | null };

/** The canvas behind the page. It measures the empty `.frame` box and puts the globe there. */
export const Stage = forwardRef<StageHandle, { city: City | null; aqi: number | null; label: string }>(function Stage({ city, aqi, label }, ref) {
  const canvas = useRef<HTMLCanvasElement>(null);
  const frame = useRef<HTMLDivElement>(null);
  const wrap = useRef<HTMLDivElement>(null);
  const engine = useRef<GlobeEngine | null>(null);
  const [state, setState] = useState<"loading" | "empty" | "ready" | "flat">("loading");
  const wake = useRef(() => {});

  useEffect(() => {
    let gone = false, tidy = () => {};
    const calm = matchMedia("(prefers-reduced-motion: reduce)").matches;
    import("@/lib/globe/engine")
      .then(({ GlobeEngine }) => {
        if (gone || !canvas.current || !wrap.current || !frame.current) return;
        const phone = matchMedia("(pointer: coarse)").matches;
        const e = new GlobeEngine(canvas.current, { still: calm, maxDpr: 2, steps: phone ? 16 : 24 });
        engine.current = e;
        const el = wrap.current, box = frame.current;
        const place = () => {
          const a = el.getBoundingClientRect(), b = box.getBoundingClientRect();
          e.setFrame(a.width, a.height, { x: b.left - a.left, y: b.top - a.top, w: b.width, h: b.height });
        };
        place();
        const sizes = new ResizeObserver(place);
        sizes.observe(el);
        sizes.observe(box);
        let seen = true;
        const go = () => (seen && !document.hidden && !calm ? e.start() : e.stop());
        const views = new IntersectionObserver(([x]) => { seen = x.isIntersecting; go(); });
        views.observe(el);
        document.addEventListener("visibilitychange", go);
        const motion = (m: DeviceMotionEvent) => {
          const g = m.acceleration;
          if (g && Math.hypot(g.x ?? 0, g.y ?? 0, g.z ?? 0) > 9) e.push(-(g.x ?? 0), g.y ?? 0);
        };
        window.addEventListener("devicemotion", motion);
        tidy = () => {
          sizes.disconnect();
          views.disconnect();
          document.removeEventListener("visibilitychange", go);
          window.removeEventListener("devicemotion", motion);
          e.dispose();
          engine.current = null;
        };
        wake.current = go;
        setState("empty");
        (window as unknown as { globe?: GlobeEngine }).globe = e; // for the console: globe.shake()
      })
      .catch(() => !gone && setState("flat"));
    return () => { gone = true; tidy(); };
  }, []);

  // the air first, so the first globe appears in the right haze
  useEffect(() => {
    if (aqi !== null) engine.current?.setLook({ smog: haze(aqi), flakes: flakes(aqi), air: airColor(aqi) }, state === "empty");
  }, [aqi, state]);

  const up = state === "empty" || state === "ready";
  useEffect(() => {
    if (!up || !city) return;
    let old = false;
    drawSign(city)
      .then((s) => (old ? undefined : engine.current?.setCity(city.model, s)))
      .then(() => { if (!old) { wake.current(); setState("ready"); } })
      .catch(() => !old && setState("flat"));
    return () => { old = true; };
  }, [city, up]);

  useImperativeHandle(ref, () => ({
    shake: () => {
      engine.current?.shake(1);
      const M = window.DeviceMotionEvent as unknown as { requestPermission?: () => Promise<string> } | undefined;
      M?.requestPermission?.().catch(() => {});
    },
    preload: (model) => engine.current?.preload(model),
    picture: (size, at) => engine.current?.snapshot(size, at) ?? null,
  }), []);

  return (
    <div className="stage" ref={wrap}>
      <canvas ref={canvas} role="img" aria-label={label} data-state={state} />
      {state === "flat" && <img className="flat" src="/globe.webp" alt={label} />}
      <div className="frame" ref={frame} aria-hidden />
    </div>
  );
});
