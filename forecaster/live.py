"""The daily job: read CPCB's new bulletin and forecast the next three days for every city on the site.

    python -m forecaster.live data

GitHub runs this every afternoon and keeps the result on the repository's `data` branch:

    readings.csv     the official AQI of every city in the bulletin, day by day
    forecasts.csv    every forecast, with the moment it was made
    live/            what the website reads

If a day is missed, the next run catches up, and with an empty folder it starts from the end of the
site's archive. For days gone by it uses the weather as it had been forecast back then, never what
is known by now, so a late forecast has no unfair advantage.
"""
import datetime as dt
import json
import sys
from pathlib import Path
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd

from . import bulletin, weather
from .config import HORIZONS, LAST_DAY, MODELS, ROOT, WEB
from .evaluate import predict
from .features import FEATURES, Table, make_rows
from .web import SITE_CITIES, dump, inputs, letter, whole

INDIA = ZoneInfo("Asia/Kolkata")
FIRST = pd.Timestamp(LAST_DAY) + pd.Timedelta(days=1)  # the day after the site's archive ends
MONTH = pd.Timedelta(days=30)  # how far back the model's inputs look
PLACES = json.loads((ROOT / "forecaster" / "places.json").read_text())
NAMES = sorted(PLACES)


def add_bulletins(book: Path, today: pd.Timestamp) -> pd.DataFrame:
    """The readings so far, with every bulletin that came out since. Holes are tried again for a week."""
    tables = [pd.read_csv(book)] if book.exists() else []
    have = set(tables[0].day) if tables else set()
    since = pd.Timestamp(max(have)) + pd.Timedelta(days=1) if have else FIRST - MONTH
    missing = [d for d in pd.date_range(min(since, today - pd.Timedelta(days=6)), today) if f"{d:%Y-%m-%d}" not in have]
    try:
        check = bulletin.checked() if missing else None
        for day in missing:
            file = bulletin.download(day.date(), check)
            if file:
                tables.append(bulletin.read(file, day.date(), NAMES))
            print(f"{day:%d %b}:", f"{len(tables[-1])} cities" if file else "no bulletin")
    except ConnectionError as e:
        print(e)  # carry on with what is there, the next run asks again
        if not tables:
            raise
    readings = pd.concat(tables).sort_values(["day", "city"], kind="stable").reset_index(drop=True)
    readings.to_csv(book, index=False)
    return readings


def by_day(readings: pd.DataFrame) -> pd.DataFrame:
    """Days down the side, cities across the top."""
    return readings.assign(day=pd.to_datetime(readings.day)).pivot(index="day", columns="city", values="aqi").astype(float)


def forecast(readings: pd.DataFrame, days: list[pd.Timestamp], back_then: bool) -> dict:
    """For each horizon, day and site city: low, middle, high, and the inputs they came from."""
    index = pd.date_range(days[0] - MONTH, days[-1])
    aqi = by_day(readings).reindex(index=index, columns=NAMES)
    site = {name: PLACES[name][:2] for name in SITE_CITIES.values()}
    span = index[0] - pd.Timedelta(days=1), days[-1] + pd.Timedelta(days=max(HORIZONS))  # a day starts at 4 pm the day before
    found = weather.ask(site, *span, (0, *HORIZONS) if back_then else (0,))
    wide = {lead: {q: t.reindex(columns=NAMES) for q, t in tables.items()} for lead, tables in found.items()}
    lat, lon = np.array([PLACES[n][:2] for n in NAMES]).T
    table = Table(aqi, wide[0], lat, lon, issued=wide if back_then else None)

    normal = np.load(MODELS / "usual.npz")
    assert list(normal["cities"]) == NAMES
    pick = np.ix_(index.get_indexer(days), [NAMES.index(n) for n in site])
    rows = [make_rows(table, h, normal["usual"] / 5000, normal["jumps"] / 5000) for h in HORIZONS]
    x, level = (np.stack([r[k][pick] for r in rows]) for k in ("x", "level"))
    flat = {"x": x.reshape(-1, len(FEATURES)), "level": level.ravel(), "horizon": np.repeat(HORIZONS, level[0].size)}
    p = predict(flat, np.arange(level.size))
    return {"x": x, **{k: v.reshape(level.shape) for k, v in p.items()}}


def main(folder: Path):
    now = dt.datetime.now(INDIA)
    today = pd.Timestamp(now.date())
    (folder / "live").mkdir(parents=True, exist_ok=True)
    readings = add_bulletins(folder / "readings.csv", today)
    official = readings.set_index(["day", "city"])
    last = pd.Timestamp(readings.day.max())
    span = pd.date_range(FIRST, last)

    files = {i: folder / "live" / f"{i}.json" for i in SITE_CITIES}
    saved = {i: json.loads(f.read_text())["days"] if f.exists() else [] for i, f in files.items()}
    # a day needs forecasting if a city has a reading for it but no forecast yet
    waiting = lambda i, n, day: (f"{day:%Y-%m-%d}", SITE_CITIES[i]) in official.index and (n >= len(saved[i]) or not saved[i][n])
    todo = [day for n, day in enumerate(span) if any(waiting(i, n, day) for i in saved)]
    book = [pd.read_csv(folder / "forecasts.csv")] if (folder / "forecasts.csv").exists() else []

    for days, back_then in (([d for d in todo if d < today], True), ([d for d in todo if d == today], False)):
        if not days:
            continue
        f = forecast(readings, days, back_then)
        for c, (i, name) in enumerate(SITE_CITIES.items()):
            saved[i] += [None] * (len(span) - len(saved[i]))
            for d, day in enumerate(days):
                key, n = (f"{day:%Y-%m-%d}", name), (day - FIRST).days
                if key not in official.index or saved[i][n]:  # a forecast is never changed once it is made
                    continue
                r = official.loc[key]
                ends = {k: whole(f[k][:, d, c]) for k in ("low", "mid", "high")}
                saved[i][n] = {"aqi": int(r.aqi), "main": r.main, "stations": int(r.stations), "of": int(r.of), **ends, **inputs(f["x"][:, d, c])}
                for_day = [f"{day + pd.Timedelta(days=h):%Y-%m-%d}" for h in HORIZONS]
                book.append(pd.DataFrame({"made": f"{now:%Y-%m-%d %H:%M}", "from_day": key[0], "city": name, "for_day": for_day, **ends}))
        print("forecast from", ", ".join(f"{d:%d %b}" for d in days))
    for i, days in saved.items():
        dump(files[i], {"from": f"{FIRST:%Y-%m-%d}", "days": days})
    pd.concat(book).to_csv(folder / "forecasts.csv", index=False)

    # the map: the last 365 days of every city the model knows
    old = json.loads((WEB / "year.json").read_text())["cities"]
    new = by_day(readings).reindex(index=span, columns=[c["name"] for c in old])
    year = [{**c, "aqi": (c["aqi"] + "".join(map(letter, new[c["name"]])))[-365:]} for c in old]
    dump(folder / "live" / "india.json", {"first": f"{last - pd.Timedelta(days=364):%Y-%m-%d}", "days": 365, "cities": year})
    # the boards: each site city's newest number
    dump(folder / "live" / "today.json", {"day": f"{last:%Y-%m-%d}", "aqi": {i: days[-1] and days[-1]["aqi"] for i, days in saved.items()}})

    if (today - last).days > 3:
        raise ConnectionError(f"The last bulletin that could be read is from {last:%d %B}. Has CPCB's site changed?")


if __name__ == "__main__":
    try:
        main(Path(sys.argv[1]))
    except ConnectionError as e:
        # A later run tries again. GitHub sends an email when a run fails, so only the day's last one does.
        print(e)
        sys.exit(dt.datetime.now(INDIA).hour >= 21)
