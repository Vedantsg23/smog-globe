import { level } from "@/lib/aqi";
import { say, type CityData, type Horizon } from "@/lib/forecast";

/** The measured day and the three days after it. */
export function DayRail({ data, day, ahead, onPick }: { data: CityData; day: number; ahead: Horizon; onPick: (h: Horizon) => void }) {
  return (
    <div className="rail" role="group" aria-label="Day">
      {([0, 1, 2, 3] as Horizon[]).map((h) => {
        const v = h === 0 ? data.aqi[day] : data.mid[h - 1][day];
        const l = v === null ? null : level(v);
        return (
          <button key={h} aria-pressed={h === ahead} onClick={() => onPick(h)}>
            <span className="when">{say.week(day + h)} {say.short(day + h)}</span>
            <span className="num">{v === null ? "–" : Math.round(v)}</span>
            <span className="swatch" style={{ background: l?.color ?? "transparent" }} />
            <span className="lvl">{l?.name ?? "No reading"}</span>
            <span className="src">{h === 0 ? "measured" : "forecast"}</span>
          </button>
        );
      })}
    </div>
  );
}
