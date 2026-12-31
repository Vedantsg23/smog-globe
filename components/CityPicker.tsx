"use client";

import { useEffect, useRef, useState } from "react";
import { level } from "@/lib/aqi";
import { CITIES, type City } from "@/lib/cities";
import { getJSON, dayIndex, say } from "@/lib/forecast";
import { boardFont } from "@/lib/sign";

type Props = { open: boolean; current: City; onPick: (c: City) => void; onPeek: (c: City) => void; onClose: () => void };

/** A wall of station boards. */
export function CityPicker({ open, current, onPick, onPeek, onClose }: Props) {
  const box = useRef<HTMLDialogElement>(null);
  const heading = useRef<HTMLHeadingElement>(null);
  const [text, setText] = useState("");
  const [now, setNow] = useState<{ day: string; aqi: Record<string, number | null> } | null>(null);
  useEffect(() => {
    if (open) getJSON<NonNullable<typeof now>>("/live/today.json", 5).then(setNow, () => {}); // the boards work without it
  }, [open]);
  useEffect(() => {
    const d = box.current!;
    if (open && !d.open) {
      setText("");
      d.showModal();
      // on a phone, don't let the keyboard jump up over the boards
      if (matchMedia("(pointer: coarse)").matches) heading.current?.focus();
    }
    if (!open && d.open) d.close();
  }, [open]);
  const q = text.trim().toLowerCase();
  const found = CITIES.filter((c) => !q || [c.name, c.hi, c.local ?? "", c.state].some((s) => s.toLowerCase().includes(q)));
  return (
    <dialog ref={box} className="picker" aria-label="Choose a city" onClose={onClose} onClick={(e) => e.target === box.current && onClose()}>
      <div className="picker-in">
        <header>
          <div>
            <h2 ref={heading} tabIndex={-1}>Where to?</h2>
            <p>{now ? `The boards show the AQI of ${say.long(dayIndex(now.day))}.` : "\u00a0"}</p>
          </div>
          <input type="search" placeholder="City or state" aria-label="Find a city or state" value={text} onChange={(e) => setText(e.target.value)}
            onKeyDown={(e) => { if (e.key === "Enter" && found[0]) { e.preventDefault(); onPick(found[0]); } }} />
          <button className="plain" onClick={onClose}>Close</button>
        </header>
        {found.length ? (
          <ul>
            {found.map((c) => (
              <li key={c.id}>
                <button className="board" aria-current={c.id === current.id || undefined} onClick={() => onPick(c)} onPointerEnter={() => onPeek(c)}>
                  <span className="two" data-wide={(c.local?.length ?? 0) + c.hi.length > 14 || undefined}>
                    {c.local && <span lang="mul" style={{ fontFamily: boardFont(c.script!) }} data-script={c.script}>{c.local}</span>}
                    <span lang="hi" style={{ fontFamily: boardFont("devanagari") }}>{c.hi}</span>
                  </span>
                  <span className={c.name.length > 15 ? "en long longer" : c.name.length > 11 ? "en long" : "en"}>{c.name.toUpperCase()}</span>
                  {now && <Air aqi={now.aqi[c.id]} />}
                </button>
              </li>
            ))}
          </ul>
        ) : (
          <p className="none">No city here matches “{text}”. The forecast covers {CITIES.length} cities so far.</p>
        )}
      </div>
    </dialog>
  );
}

/** The city's newest AQI, with the colour of its level. */
function Air({ aqi }: { aqi: number | null | undefined }) {
  if (aqi == null) return <span className="air">No reading</span>;
  return <span className="air"><i style={{ background: level(aqi).color }} /><b>{aqi}</b> {level(aqi).name}</span>;
}
