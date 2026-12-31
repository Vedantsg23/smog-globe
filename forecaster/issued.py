"""Score the model on weather forecasts that were really issued.

The big test in evaluate.py only has the weather that happened, with typical mistakes added to it.
Open-Meteo keeps what had been forecast one, two and three days before, so this repeats that test
with the real thing, for 20 cities. It uses roughly 2,000 of the 10,000 calls a day that Open-Meteo
gives away for free.

    python -m forecaster.issued
"""
import json
from dataclasses import replace

import numpy as np
import pandas as pd

from . import weather
from .config import HORIZONS, LAST_DAY, ROOT, TEST_FROM, WEB
from .evaluate import predict
from .features import Table, load, make_rows, swing, usual_level, weather_as_forecast
from .web import dump

CITIES = ["Delhi", "Mumbai", "Kolkata", "Patna", "Pune", "Jaipur", "Bengaluru", "Chennai", "Lucknow", "Ahmedabad", "Srinagar", "Nagpur",
          "Hyderabad", "Guwahati", "Amritsar", "Bhopal", "Visakhapatnam", "Raipur", "Varanasi", "Thiruvananthapuram"]


def score(t: Table, spoil: bool) -> dict:
    """The average miss and how often the range held, per horizon."""
    logs = np.log(t.aqi.clip(lower=8))
    usual, jumps = usual_level(logs), swing(logs)
    # a month in, so that the 30 days before every forecast come from the same source
    days, cities = slice(t.days.get_loc(TEST_FROM) + 31, None), [t.cities.index(c) for c in CITIES]
    out = {"miss": [], "same": [], "inside": [], "forecasts": 0}
    for h in HORIZONS:
        r = {k: v[days][:, cities] for k, v in make_rows(t, h, usual, jumps).items()}
        ok = ~np.isnan(r["level"]) & ~np.isnan(r["y"])
        x, level, real = r["x"][ok], r["level"][ok], np.exp((r["level"] + r["y"])[ok])
        if spoil:
            x = weather_as_forecast(x, 1)
        p = predict({"x": x, "level": level, "horizon": np.full(len(level), h)}, np.arange(len(level)))
        out["miss"].append(round(float(np.abs(p["mid"] - real).mean()), 2))
        out["same"].append(round(float(np.abs(np.exp(level) - real).mean()), 2))
        out["inside"].append(round(float(((real >= p["low"]) & (real <= p["high"])).mean()), 4))
        out["forecasts"] += len(real)
    return out


def main():
    places = json.loads((ROOT / "forecaster" / "places.json").read_text())
    t = load()
    leads = weather.ask({c: places[c] for c in CITIES}, TEST_FROM, pd.Timestamp(LAST_DAY) + pd.Timedelta(days=3), (0, *HORIZONS), at_once=1)

    def swapped(new: dict) -> dict:
        """The stations' weather, with Open-Meteo's in its place for these cities."""
        out = {}
        for name, old in t.wx.items():
            out[name] = old.copy()
            out[name].loc[TEST_FROM:, CITIES] = new[name].reindex(out[name].loc[TEST_FROM:].index)[CITIES].values
        return out

    result = {
        "cities": len(CITIES),
        "measured": score(t, spoil=True),  # what the stations measured, made as wrong as a forecast
        "issued": score(replace(t, wx=swapped(leads[0]), issued={h: swapped(leads[h]) for h in HORIZONS}), spoil=False),
    }
    dump(WEB / "issued.json", result)
    for name in ("measured", "issued"):
        print(name, result[name])


if __name__ == "__main__":
    main()
