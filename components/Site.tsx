"use client";

import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import { airColor, chanceAbove, level } from "@/lib/aqi";
import { byId, CITIES, type City } from "@/lib/cities";
import { dayIndex, getCity, isoDay, latest, NO_TWEAK, say, todayIndex, type CityData, type Horizon } from "@/lib/forecast";
import type { Tweak } from "@/lib/trees";
import { CityPicker } from "./CityPicker";
import { DayRail } from "./DayRail";
import { LookBack } from "./LookBack";
import { savePicture } from "./picture";
import { Stage, type StageHandle } from "./Stage";
import { WeatherLab } from "./WeatherLab";

type Chapter = "now" | "weather" | "past";
/** What to open with: of the three days after a reading, the first that isn't over yet. If they all
 *  are, the reading itself. */
const next = (day: number, now: number) => (now - day > 3 ? 0 : Math.max(1, now - day)) as Horizon;

/** `now` is today's date when the page was made. The device's own clock corrects it. */
export function Site({ start, now: made, children }: { start: CityData; now: number; children: React.ReactNode }) {
  const [city, setCity] = useState<City>(CITIES[0]);
  const [data, setData] = useState<CityData>(start);
  // null follows the newest reading, whichever day that is for the city
  const [picked, setDay] = useState<number | null>(null);
  const [now, setNow] = useState(made);
  const [chosen, setAhead] = useState<Horizon | null>(null);
  const [tweak, setTweak] = useState<Tweak>(NO_TWEAK);
  const [changed, setChanged] = useState<number | null>(null);
  const [truth, setTruth] = useState(false);
  const [chapter, setChapter] = useState<Chapter>("now");
  const [booted, setBooted] = useState(false);
  const [picking, setPicking] = useState(false);
  const [problem, setProblem] = useState("");
  const [flat, setFlat] = useState(false);
  const noShake = useCallback(() => setFlat(true), []);
  const stage = useRef<StageHandle>(null);
  const last = data.aqi.length - 1, newest = latest(data);
  const day = picked === null ? newest : Math.min(picked, last);
  const ahead = chosen ?? (picked === null ? next(day, now) : 1);

  // the city asked for last. On a slow line, one asked for before it may still arrive later.
  const wanted = useRef(CITIES[0]);
  const choose = useCallback((c: City) => {
    wanted.current = c;
    setPicking(false);
    getCity(c.id).then(
      (d) => { if (wanted.current === c) { setProblem(""); setCity(c); setData(d); setChanged(null); setNow(todayIndex()); } },
      () => { if (wanted.current === c) setProblem(`${c.name} didn't load. Check your connection and pick it again.`); },
    ).finally(() => setBooted(true));
  }, []);
  const peek = (c: City) => { stage.current?.preload(c.model); void getCity(c.id); };
  const beside = (c: City, by: number) => CITIES[(CITIES.indexOf(c) + by + CITIES.length) % CITIES.length];
  /** To the next globe, or back, and fetch the one after it already. */
  const step = (by: 1 | -1) => { choose(beside(wanted.current, by)); peek(beside(wanted.current, by)); };

  // a link can name the city and the day
  useEffect(() => {
    const q = new URLSearchParams(location.search);
    const c = byId(q.get("city") ?? ""), d = dayIndex(q.get("day") ?? "");
    if (c && c.id !== "delhi") choose(c);
    else setBooted(true);
    if (d >= 0) setDay(d);
  }, [choose]);
  // the page may be older than the newest reading, and so may a tab that was left open
  useEffect(() => {
    let old = false;
    const look = () => {
      if (document.hidden) return;
      setNow(todayIndex());
      getCity(city.id).then((d) => { if (!old && d.live) setData(d); }, () => {});
    };
    look();
    document.addEventListener("visibilitychange", look);
    return () => { old = true; document.removeEventListener("visibilitychange", look); };
  }, [city]);
  useEffect(() => {
    if (!booted) return;
    const q = new URLSearchParams();
    if (city.id !== "delhi") q.set("city", city.id);
    if (picked !== null) q.set("day", isoDay(picked));
    const s = q.toString();
    history.replaceState(null, "", s ? "?" + s : location.pathname);
  }, [booted, city, picked]);

  // which chapter is being read decides what the globe shows
  useEffect(() => {
    const seen = new IntersectionObserver(
      (xs) => xs.forEach((x) => x.isIntersecting && setChapter((x.target as HTMLElement).dataset.chapter as Chapter)),
      { rootMargin: "-55% 0px -40% 0px" },
    );
    document.querySelectorAll("[data-chapter]").forEach((el) => seen.observe(el));
    return () => seen.disconnect();
  }, []);

  const h = ahead === 0 ? 1 : ahead;
  const mid = data.mid[h - 1][day], low = data.low[h - 1][day], high = data.high[h - 1][day];
  const odds = mid === null ? 0 : Math.round(10 * chanceAbove(200, low!, mid, high!));
  const real = day + ahead <= last ? data.aqi[day + ahead] : null;
  const today = data.aqi[day];
  const headline = ahead === 0 ? today : mid;

  const shown = useMemo(() => {
    if (chapter === "weather") return changed ?? mid;
    if (chapter === "past") return truth ? real ?? mid : mid;
    return headline;
  }, [chapter, changed, mid, truth, real, headline]);

  const air = airColor(shown ?? 120);
  useEffect(() => {
    document.documentElement.style.setProperty("--air", air);
    document.querySelector('meta[name="theme-color"]')?.setAttribute("content", air);
  }, [air]);

  const when = say.when(day + ahead, now), facts = data.live?.[day];
  const title =
    headline === null
      ? `No reading for ${city.name} ${when}.`
      : ahead === 0
        ? `${city.name} ${day === now ? "has" : "had"} ${level(headline).air.toLowerCase()} ${when}.`
        : `${level(headline).air} expected in ${city.name} ${when}.`;

  return (
    <>
      <div className="show">
        <Stage ref={stage} onFlat={noShake} city={booted ? city : null} aqi={booted ? shown : null} label={`A snow globe of ${city.name} with ${city.place} inside, hazy to AQI ${shown ?? "unknown"}`} />
        <div className="chapters">
          <section className="chapter" data-chapter="now">
            <div className="travel" role="group" aria-label="City">
              <button aria-label={`Previous city, ${beside(city, -1).name}`} onClick={() => step(-1)}><Arrow d="M15 4.5 7.5 12l7.5 7.5" /></button>
              <button onClick={() => setPicking(true)}>Change city</button>
              <button aria-label={`Next city, ${beside(city, 1).name}`} onClick={() => step(1)}><Arrow d="M9 4.5 16.5 12 9 19.5" /></button>
            </div>
            <div className="says" aria-live="polite">
              <h1>{title}</h1>
              {headline !== null && (
                <p className="lead">
                  {ahead === 0 ? (
                    <>The official AQI {day === now ? "is" : "was"} <b>{Math.round(headline)}</b>{facts && `, driven by ${facts.main.replace(/, ([^,]+)$/, " and $1")}. ${facts.stations} of ${facts.of} stations took part`}.</>
                  ) : (
                    <>AQI <b>{Math.round(headline)}</b>, most likely between {Math.round(low!)} and {Math.round(high!)}.{real !== null && <> It turned out to be {Math.round(real)}.</>}</>
                  )}{" "}
                  {level(headline).feel}
                  {ahead > 0 && real === null && odds >= 2 && odds <= 8 && <> There is about a {odds} in 10 chance it passes 200, where air counts as poor.</>}
                </p>
              )}
            </div>
            <DayRail data={data} day={day} ahead={ahead} onPick={setAhead} />
            <div className="actions">
              {!flat && <button className="plain" onClick={() => stage.current?.shake()}>Shake the globe</button>}
              <button className="plain" onClick={() => savePicture(stage.current, city, shown, ahead === 0 ? "measured" : "forecast", say.long(day + ahead))}>Save a picture</button>
            </div>
            {problem && <p className="problem" role="alert">{problem}</p>}
            <p className="note">
              {!data.live ? (
                <>The live readings didn’t load, so this stops at {say.full(last)}. <button className="link" onClick={() => choose(city)}>Try again</button></>
              ) : day !== newest ? (
                <>You are looking back at {say.full(day)}. <button className="link" onClick={() => setDay(null)}>Go to the latest day</button></>
              ) : newest < last ? (
                `The newest reading for ${city.name} is from ${say.long(newest)}. CPCB has had too little data from its stations since.`
              ) : (
                `The newest reading is from ${say.long(newest)}, 4 pm. ${now - newest > 1 ? "No new one has come in since." : "A new one comes every evening."}`
              )}
            </p>
          </section>

          <section className="chapter" data-chapter="weather" id="weather">
            <WeatherLab city={city} day={day} ahead={h} base={mid} tweak={tweak} onTweak={setTweak} onResult={setChanged} active={chapter === "weather"} />
          </section>

          <section className="chapter" data-chapter="past" id="past">
            <LookBack city={city} data={data} day={day} ahead={h} onDay={(d) => setDay(d === newest ? null : d)} onAhead={setAhead} truth={truth} onTruth={setTruth} />
          </section>
        </div>
      </div>
      {children}
      <CityPicker open={picking} current={city} onPick={choose} onClose={() => setPicking(false)} onPeek={peek} />
    </>
  );
}

function Arrow({ d }: { d: string }) {
  return <svg viewBox="0 0 24 24" width="24" height="24" fill="none" stroke="currentColor" strokeWidth="2.6" strokeLinecap="round" strokeLinejoin="round" aria-hidden><path d={d} /></svg>;
}
