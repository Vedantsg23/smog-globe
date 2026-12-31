"""Turns the city-by-day table into rows the model can learn from.

Every row is one city, one day and one horizon (1, 2 or 3 days ahead). The target is how much the
AQI changes by then, on a log scale, so that going from 50 to 100 counts as much as 200 to 400.
"""
import json
from dataclasses import dataclass

import numpy as np
import pandas as pd

from .config import DIWALI, FIRST_DAY, HORIZONS, LAST_DAY, ROOT, TEST_FROM, TUNE_FROM, WORK

WEATHER = ["wind", "night_wind", "humidity", "temp", "low", "rain", "pressure"]

# what is known on the day the forecast is made
TODAY = ["level", "change_1d", "change_2d", "vs_3d", "vs_7d", "vs_30d", "vs_usual",
         "near_level", "near_change", "near_vs_usual", "rain_today"]
# what the weather forecast says about the day being predicted
AHEAD = ["usual_shift", "wind_change", "night_wind_change", "wind_vs_month", "night_wind_vs_month",
         "humidity", "humidity_change", "temp", "temp_change", "low_change", "rain", "pressure_change",
         "wind_between", "rain_between"]
FIXED = ["horizon", "season_sin", "season_cos", "diwali", "lat", "lon", "swing"]
FEATURES = TODAY + AHEAD + FIXED


@dataclass
class Table:
    """One frame per quantity: days down the side, cities across the top."""
    aqi: pd.DataFrame
    wx: dict
    lat: np.ndarray
    lon: np.ndarray
    # the weather as it was forecast 1, 2 and 3 days earlier, where that is known
    issued: dict | None = None

    @property
    def days(self): return self.aqi.index

    @property
    def cities(self): return list(self.aqi.columns)


def load() -> Table:
    places = json.loads((ROOT / "forecaster" / "places.json").read_text())
    rows = pd.read_parquet(WORK / "city_days.parquet")
    rows["day"] = pd.to_datetime(rows["day"])
    rows = rows[rows.city.isin(places)]
    index = pd.date_range(FIRST_DAY, LAST_DAY)
    # keep the weather for the days after the last bulletin: they are needed to forecast from it
    after = pd.date_range(FIRST_DAY, pd.Timestamp(LAST_DAY) + pd.Timedelta(days=max(HORIZONS)))
    names = sorted(places)
    grid = lambda col, idx: rows.pivot(index="day", columns="city", values=col).reindex(index=idx, columns=names)
    lat = np.array([places[c][0] for c in names])
    lon = np.array([places[c][1] for c in names])
    wx = {name: grid(name, after) for name in WEATHER}
    return Table(grid("aqi", index), fill_from_neighbours(wx, lat, lon), lat, lon)


def closeness(lat, lon, reach, limit) -> np.ndarray:
    """How much each city counts as a neighbour of every other: 1 next door, 0 beyond the limit."""
    dy = (lat[:, None] - lat) * 111
    dx = (lon[:, None] - lon) * 111 * np.cos(np.radians((lat[:, None] + lat) / 2))
    km = np.hypot(dx, dy)
    w = np.exp(-((km / reach) ** 2))
    w[km > limit] = 0
    np.fill_diagonal(w, 0)
    return w


def around(frame: pd.DataFrame, w: np.ndarray, least=0.3) -> pd.DataFrame:
    """Average of the neighbours that have a reading."""
    ok = frame.notna().values
    total = ok @ w.T
    mean = (np.nan_to_num(frame.values) @ w.T) / np.maximum(total, 1e-9)
    return pd.DataFrame(np.where(total > least, mean, np.nan), index=frame.index, columns=frame.columns)


def fill_from_neighbours(wx: dict, lat, lon) -> dict:
    """Where a city's own weather sensors are down, borrow the neighbours' weather, shifted by the
    usual difference between the two."""
    w, out = closeness(lat, lon, 140, 320), {}
    for name, frame in wx.items():
        logged = np.log(frame.clip(lower=0.1)) if "wind" in name else frame
        usual = logged.loc[:TUNE_FROM].mean()
        near = around(logged - usual, w)
        guess = near + usual if name != "rain" else around(logged, w)
        filled = logged.fillna(guess)
        out[name] = np.exp(filled) if "wind" in name else filled
    return out


def usual_level(logs: pd.DataFrame, width=12, prior=6) -> np.ndarray:
    """What the (log) AQI usually is in each city on each day of the year, from the learning years only."""
    past = logs.loc[: pd.Timestamp(TUNE_FROM) - pd.Timedelta(days=1)]
    doy, values, ok = past.index.dayofyear.values, np.nan_to_num(past.values), past.notna().values
    mean = past.mean().fillna(np.nanmean(past.values)).values
    out = np.zeros((367, logs.shape[1]))
    for day in range(1, 367):
        gap = np.abs(doy - day)
        gap = np.minimum(gap, 366 - gap)
        w = np.exp(-0.5 * (gap / width) ** 2) * (gap < 3 * width)
        out[day] = (w @ values + prior * mean) / (w @ ok + prior)
    return out


def days_from_diwali(dates: pd.DatetimeIndex) -> np.ndarray:
    gaps = np.stack([(dates - pd.Timestamp(d)).days.values for d in DIWALI])
    nearest = gaps[np.abs(gaps).argmin(0), np.arange(len(dates))]
    return np.clip(nearest, -15, 15)


def swing(logs: pd.DataFrame) -> np.ndarray:
    """How much each city's (log) AQI jumps from day to day, from the learning years only."""
    return logs.diff().loc[:TUNE_FROM].std().fillna(0.2).values


def make_rows(t: Table, horizon: int, usual: np.ndarray | None = None, jumps: np.ndarray | None = None) -> dict:
    """All features for one horizon, as arrays of shape (days, cities).

    The daily job has no readings from the learning years at hand, so it brings `usual` and `jumps`
    along, worked out once and saved next to the models."""
    days, n = t.days, len(t.cities)
    logs = np.log(t.aqi.clip(lower=8))
    usual = usual_level(logs) if usual is None else usual
    jumps = swing(logs) if jumps is None else jumps
    here = pd.DataFrame(usual[days.dayofyear], index=days, columns=t.cities)
    target_days = days + pd.Timedelta(days=horizon)
    w = closeness(t.lat, t.lon, 180, 500)
    odd = logs - here

    now = lambda name: t.wx[name].reindex(days)
    then = lambda name, k=horizon: (t.issued[k] if t.issued else t.wx)[name].shift(-k).reindex(days)
    month = lambda frame: frame.rolling(30, min_periods=10).mean()
    wind, night = np.log(now("wind").clip(lower=0.1)), np.log(now("night_wind").clip(lower=0.1))
    wind_then = lambda k=horizon: np.log(then("wind", k).clip(lower=0.1))
    night_then = np.log(then("night_wind").clip(lower=0.1))
    wet = lambda frame: np.log1p(frame.clip(upper=150))
    column = lambda v: np.repeat(np.asarray(v, float)[:, None], n, 1)
    row = lambda v: np.tile(np.asarray(v, float), (len(days), 1))
    angle = 2 * np.pi * target_days.dayofyear.values / 365.25
    between = range(1, horizon)

    f = {
        "level": logs,
        "change_1d": logs - logs.shift(1),
        "change_2d": logs - logs.shift(2),
        "vs_3d": logs - logs.rolling(3, min_periods=2).mean(),
        "vs_7d": logs - logs.rolling(7, min_periods=4).mean(),
        "vs_30d": logs - logs.rolling(30, min_periods=12).mean(),
        "vs_usual": odd,
        "near_level": around(logs, w) - logs,
        "near_change": around(logs - logs.shift(1), w),
        "near_vs_usual": around(odd, w),
        "rain_today": wet(now("rain")),
        "usual_shift": usual[target_days.dayofyear] - here.values,
        "wind_change": wind_then() - wind,
        "night_wind_change": night_then - night,
        "wind_vs_month": wind_then() - month(wind),
        "night_wind_vs_month": night_then - month(night),
        "humidity": then("humidity"),
        "humidity_change": then("humidity") - now("humidity"),
        "temp": then("temp"),
        "temp_change": then("temp") - now("temp"),
        "low_change": then("low") - now("low"),
        "rain": wet(then("rain")),
        "pressure_change": then("pressure") - now("pressure"),
        "wind_between": sum(wind_then(k) for k in between) / len(between) - wind if between else column(np.full(len(days), np.nan)),
        "rain_between": sum(wet(then("rain", k)) for k in between) if between else column(np.full(len(days), np.nan)),
        "horizon": column(np.full(len(days), horizon)),
        "season_sin": column(np.sin(angle)),
        "season_cos": column(np.cos(angle)),
        "diwali": column(days_from_diwali(target_days)),
        "lat": row(t.lat),
        "lon": row(t.lon),
        "swing": row(jumps),
    }
    x = np.stack([np.asarray(f[name], np.float32) for name in FEATURES], -1)
    y = (logs.shift(-horizon) - logs).values.astype(np.float32)
    return {"x": x, "y": y, "level": logs.values.astype(np.float32)}


def weather_as_forecast(x: np.ndarray, seed: int) -> np.ndarray:
    """Real forecasts are wrong, so a model must not learn from perfect weather.

    The past readings tell us the weather that happened. This adds the kind of mistakes a forecast
    makes one, two and three days out: wind off by about a quarter, temperature by a degree or more,
    humidity by 7 to 10 points, and rain that sometimes never comes or was never announced.
    """
    rng, x = np.random.default_rng(seed), x.copy()
    n, at = len(x), {name: i for i, name in enumerate(FEATURES)}
    h = x[:, at["horizon"]].astype(int) - 1
    by = lambda *v: np.array(v)[h]
    noise = lambda: rng.normal(0, 1, n)
    wind = noise() * by(0.22, 0.27, 0.32)
    night = 0.75 * wind + 0.66 * noise() * by(0.22, 0.27, 0.32)
    temp = noise() * by(1.0, 1.25, 1.5)
    humidity = (0.8 * noise() - 0.48 * temp) * by(7, 8.5, 10)
    for names, err in ((("wind_change", "wind_vs_month"), wind),
                       (("night_wind_change", "night_wind_vs_month"), night),
                       (("wind_between",), noise() * 0.2),
                       (("temp", "temp_change"), temp),
                       (("low_change",), 0.7 * temp + 0.9 * noise()),
                       (("humidity", "humidity_change"), humidity),
                       (("pressure_change",), 0.6 * noise())):
        for name in names:
            x[:, at[name]] += err
    for name in ("rain", "rain_between"):
        v = x[:, at[name]]
        wet = v > 0.2
        missed, invented = rng.random(n) < by(0.14, 0.19, 0.24), rng.random(n) < by(0.05, 0.07, 0.09)
        rough = np.maximum(0, v + 0.55 * noise())
        x[:, at[name]] = np.where(wet & missed, 0, np.where(wet, rough, np.where(invented & ~np.isnan(v), rng.exponential(0.9, n), v)))
    return x


def dataset(seed=1) -> dict:
    """Every usable row of every horizon, with the day and city it belongs to."""
    t = load()
    parts = {k: [] for k in ("x", "y", "level", "day", "city", "horizon")}
    for h in HORIZONS:
        r = make_rows(t, h)
        ok = ~np.isnan(r["level"])
        day, city = np.nonzero(ok)
        for key, value in (("x", r["x"][ok]), ("y", r["y"][ok]), ("level", r["level"][ok]),
                           ("day", day), ("city", city), ("horizon", np.full(ok.sum(), h))):
            parts[key].append(value)
    d = {k: np.concatenate(v) for k, v in parts.items()}
    d["x"] = weather_as_forecast(d["x"], seed)
    d["days"], d["cities"] = t.days, t.cities
    when = t.days[d["day"]]
    known = ~np.isnan(d["y"])
    d["learn"] = known & (when < TUNE_FROM)
    d["tune"] = known & (when >= TUNE_FROM) & (when < TEST_FROM)
    d["test"] = known & (when >= TEST_FROM)
    return d
