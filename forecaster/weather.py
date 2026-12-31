"""Weather for the site's cities from Open-Meteo: the past month, and the forecast for the days ahead."""
import json
import urllib.parse

import numpy as np
import pandas as pd

from .bulletin import fetch
from .features import WEATHER

LATEST = "https://api.open-meteo.com/v1/forecast"
EARLIER = "https://previous-runs-api.open-meteo.com/v1/forecast"  # what was forecast some days before
HOURLY = {"temp": "temperature_2m", "humidity": "relative_humidity_2m", "rain": "precipitation", "pressure": "surface_pressure", "wind": "wind_speed_10m"}


def city_days(hours: dict, lead=0) -> pd.DataFrame:
    """Hours boiled down to days that run from 4 pm to 4 pm, just like the stations' readings in build.py."""
    tail = f"_previous_day{lead}" if lead else ""
    clock = pd.to_datetime(hours["time"])
    h = pd.DataFrame({name: hours[field + tail] for name, field in HOURLY.items()}, index=clock, dtype=float)
    day = (clock + pd.Timedelta(hours=8)).normalize()
    night = (clock.hour >= 19) | (clock.hour < 7)
    by = h.groupby(day)
    out = pd.DataFrame({
        "wind": by.wind.mean(), "night_wind": h.wind.where(night).groupby(day).mean(), "humidity": by.humidity.mean(),
        "temp": by.temp.mean(), "low": by.temp.min(), "rain": by.rain.sum(), "pressure": by.pressure.mean() * 0.750062,
    })[WEATHER]
    return out.where(by.temp.count() >= 20)


def ask(places: dict, start, end, leads=(0,), at_once=10) -> dict:
    """{lead: {quantity: a table of days by cities}} for places given as {name: (lat, lon)}."""
    fields = [f + (f"_previous_day{k}" if k else "") for k in leads for f in HOURLY.values()]
    found = {k: {} for k in leads}
    names = list(places)
    for at in range(0, len(names), at_once):
        some = names[at : at + at_once]
        query = {
            "latitude": ",".join(str(places[n][0]) for n in some), "longitude": ",".join(str(places[n][1]) for n in some),
            "hourly": ",".join(fields), "wind_speed_unit": "ms", "timezone": "Asia/Kolkata",
            "start_date": f"{pd.Timestamp(start):%Y-%m-%d}", "end_date": f"{pd.Timestamp(end):%Y-%m-%d}",
        }
        answer = json.loads(fetch((EARLIER if max(leads) else LATEST) + "?" + urllib.parse.urlencode(query, safe=",/")))
        for name, one in zip(some, answer if isinstance(answer, list) else [answer], strict=True):
            for k in leads:
                found[k][name] = city_days(one["hourly"], k)
    return {k: {q: pd.DataFrame({n: t[q] for n, t in tables.items()}) for q in WEATHER} for k, tables in found.items()}
