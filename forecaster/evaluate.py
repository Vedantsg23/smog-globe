"""Score the model on the 17 months it has never seen, next to the simplest guess there is:
that the air will be the same as today.

    python -m forecaster.evaluate
"""
import json
from math import erfc

import lightgbm as lgb
import numpy as np

from .config import CATEGORIES, HORIZONS, MODELS, WEB
from .features import dataset
from .web import SITE_CITIES

ENDS = np.array([end for end, _ in CATEGORIES])
LEVEL = lambda aqi: np.searchsorted(ENDS, np.round(aqi)).clip(0, 5)


def predict(d: dict, rows: np.ndarray) -> dict:
    """Low, middle and high AQI for the given rows."""
    models = {k: lgb.Booster(model_file=str(MODELS / f"{k}.txt")) for k in ("low", "mid", "high")}
    widen = json.loads((MODELS / "range.json").read_text())
    x, base = d["x"][rows], d["level"][rows]
    w = np.array([widen[str(h)] for h in d["horizon"][rows]])
    mid = models["mid"].predict(x)
    low = mid - w * np.maximum(mid - models["low"].predict(x), 0.01)
    high = mid + w * np.maximum(models["high"].predict(x) - mid, 0.01)
    return {k: np.clip(np.exp(base + v), 5, 500) for k, v in (("low", low), ("mid", mid), ("high", high))}


def score(real, today, p) -> dict:
    return {
        "error": round(float(np.abs(p["mid"] - real).mean()), 2),
        "same": round(float(np.abs(today - real).mean()), 2),
        "level": round(float((LEVEL(p["mid"]) == LEVEL(real)).mean()), 4),
        "same_level": round(float((LEVEL(today) == LEVEL(real)).mean()), 4),
        "inside": round(float(((real >= p["low"]) & (real <= p["high"])).mean()), 4),
        "days": int(len(real)),
    }


def chance_above(p, limit=200) -> np.ndarray:
    """The chance that the AQI passes a limit, read off the low, middle and high numbers."""
    low, mid, high = (np.log(p[k]) for k in ("low", "mid", "high"))
    t = np.log(limit)
    spread = np.maximum(np.where(t > mid, high - mid, mid - low) / 1.2816, 1e-3)  # 80% range to one sigma
    return 0.5 * np.array([erfc(z) for z in (t - mid) / spread / 2**0.5])


WARN_FROM = 0.35  # chosen on the tuning year, so that false alarms are as rare as with the simple guess


def warnings(real, today, p) -> dict:
    """Days when the air turned poor or worse (above 200). Were people warned?"""
    chance, bad = chance_above(p), real > 200
    warned, guessed = chance >= WARN_FROM, today > 200
    share = lambda v: round(float(v.mean()), 4)
    return {
        "caught": share(warned[bad]), "false": share(~bad[warned]),
        "same_caught": share(guessed[bad]), "same_false": share(~bad[guessed]), "days": int(bad.sum()),
        # when it said 0-10%, 10-20% and so on: how often did it happen?
        "kept": [share(bad[(chance >= q / 10) & (chance < q / 10 + 0.1 + (q == 9))]) for q in range(10)],
    }


if __name__ == "__main__":
    d = dataset()
    rows = np.flatnonzero(d["test"])
    p = predict(d, rows)
    today = np.exp(d["level"][rows])
    real = np.exp(d["level"][rows] + d["y"][rows])
    h, city = d["horizon"][rows], np.array(d["cities"])[d["city"][rows]]
    cut = lambda keep: (real[keep], today[keep], {k: v[keep] for k, v in p.items()})
    report = {
        "rows": int(len(rows)),
        "all": {str(k): score(*cut(h == k)) for k in HORIZONS},
        "cities": {i: {str(k): score(*cut((h == k) & (city == name))) for k in HORIZONS} for i, name in SITE_CITIES.items()},
        "warnings": {str(k): warnings(*cut(h == k)) for k in HORIZONS},
    }
    WEB.mkdir(parents=True, exist_ok=True)
    (WEB / "accuracy.json").write_text(json.dumps(report, separators=(",", ":")) + "\n")
    for k in HORIZONS:
        print(k, "day(s):", report["all"][str(k)], report["warnings"][str(k)])
    for i in ("delhi", "mumbai", "pune", "bengaluru", "srinagar"):
        print(i, {k: (v["error"], v["same"], v["level"], v["inside"]) for k, v in report["cities"][i].items()})
    beaten = {k: [i for i, r in report["cities"].items() if r[k]["error"] >= r[k]["same"]] for k in ("1", "2", "3")}
    print("no better than the simple guess:", beaten)
