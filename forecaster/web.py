"""Everything the website reads: past forecasts, the inputs for the weather sliders, the trees
themselves and a year of readings for the map.

    python -m forecaster.web
"""
import json
import re

import lightgbm as lgb
import numpy as np

from .config import DIWALI, HORIZONS, MODELS, ROOT, TEST_FROM, WEB
from .features import AHEAD, FEATURES, FIXED, TODAY, dataset, load

# the site's cities are listed once, in lib/cities.ts
SITE_CITIES = dict(re.findall(r'id: "(\w+)", name: "([^"]+)"', (ROOT / "lib" / "cities.ts").read_text()))
SCALE = {n: 10 if n in ("humidity", "humidity_change", "temp", "temp_change", "low_change", "pressure_change") else 1000 for n in TODAY + AHEAD}


def dump(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, separators=(",", ":"), allow_nan=False) + "\n")


def whole(values, scale=1):
    return [None if np.isnan(v) else int(round(float(v) * scale)) for v in values]


def inputs(x) -> dict:
    """What the weather sliders start from, given one city and day's features for each horizon.
    Today's features don't depend on the horizon, so they are kept once."""
    names = TODAY + AHEAD
    rows = [[None if np.isnan(v) else int(round(float(v) * SCALE[n])) for n, v in zip(names, row)] for row in x]
    return {"today": rows[0][: len(TODAY)], "ahead": [r[len(TODAY) :] for r in rows]}


def letter(aqi) -> str:
    """An AQI as one character, in steps of five."""
    return '"' if np.isnan(aqi) else chr(35 + min(100, int(round(aqi / 5))))


def pack_trees(model: lgb.Booster) -> tuple[bytes, dict]:
    """The trees as bytes. For each: the number of splits, then five bytes per split (feature, cut,
    left, right, what to do with a missing value), then two bytes per leaf."""
    info = model.dump_model()["tree_info"]
    cuts = [set() for _ in FEATURES]
    largest = 0.0

    def walk(node, visit):
        visit(node)
        if "split_index" in node:
            walk(node["left_child"], visit)
            walk(node["right_child"], visit)

    def collect(node):
        nonlocal largest
        if "split_index" in node:
            cuts[node["split_feature"]].add(node["threshold"])
        else:
            largest = max(largest, abs(node["leaf_value"]))

    for tree in info:
        walk(tree["tree_structure"], collect)
    cuts = [sorted(c) for c in cuts]
    assert max(map(len, cuts)) <= 256
    place = [{v: i for i, v in enumerate(c)} for c in cuts]
    scale = largest / 32700
    out = bytearray()
    for tree in info:
        splits, leaves = {}, {}
        walk(tree["tree_structure"], lambda n: splits.__setitem__(n["split_index"], n) if "split_index" in n else leaves.__setitem__(n.get("leaf_index", 0), n["leaf_value"]))
        n = len(splits)
        child = lambda c: (c["split_index"] if "split_index" in c else ~c["leaf_index"]) & 0xFF
        order = [splits[i] for i in range(n)]
        out.append(n)
        out += bytes(s["split_feature"] for s in order)
        out += bytes(place[s["split_feature"]][s["threshold"]] for s in order)
        out += bytes(child(s["left_child"]) for s in order)
        out += bytes(child(s["right_child"]) for s in order)
        out += bytes(int(s["default_left"]) | (2 if s["missing_type"] == "NaN" else 0) for s in order)
        out += np.array([round(leaves[i] / scale) for i in range(n + 1)], "<i2").tobytes()
    return bytes(out), {"cuts": cuts, "trees": len(info), "leafScale": scale}


def main():
    from .evaluate import predict

    d, table = dataset(), load()
    days, names = d["days"], d["cities"]
    first = days.get_loc(TEST_FROM)
    count = len(days) - first
    rows = np.flatnonzero(d["day"] >= first)
    p = predict(d, rows)
    where = (d["horizon"][rows] - 1, d["day"][rows] - first, d["city"][rows])
    grid = {k: np.full((3, count, len(names)), np.nan) for k in p}
    for k, v in p.items():
        grid[k][where] = v
    x = np.full((3, count, len(names), len(FEATURES)), np.nan)
    x[where] = d["x"][rows]

    for i, name in SITE_CITIES.items():
        c = names.index(name)
        dump(WEB / "city" / f"{i}.json", {
            "aqi": whole(table.aqi[name].values[first:]),
            **{k: [whole(grid[k][h - 1, :, c]) for h in HORIZONS] for k in ("low", "mid", "high")},
        })
        by_day = [inputs(x[:, k, c]) for k in range(count)]
        dump(WEB / "weather" / f"{i}.json", {"today": [r["today"] for r in by_day], "ahead": [[r["ahead"][h - 1] for r in by_day] for h in HORIZONS]})

    blob, meta = pack_trees(lgb.Booster(model_file=str(MODELS / "mid.txt")))
    (WEB / "model.bin").write_bytes(blob)
    swing = {n: float(d["x"][np.flatnonzero(d["city"] == names.index(n))[0], FEATURES.index("swing")]) for n in SITE_CITIES.values()}
    dump(WEB / "model.json", {
        "today": TODAY, "ahead": AHEAD, "fixed": FIXED, "scale": SCALE, **meta, "diwali": DIWALI,
        "cities": {i: {"lat": float(table.lat[names.index(n)]), "lon": float(table.lon[names.index(n)]), "swing": swing[n]} for i, n in SITE_CITIES.items()},
    })

    # the map: one character per city and day
    year = table.aqi.iloc[-365:]
    dump(WEB / "year.json", {
        "first": str(year.index[0].date()), "days": len(year),
        "cities": [{"name": n, "lat": float(table.lat[k]), "lon": float(table.lon[k]), "aqi": "".join(letter(v) for v in year[n].values)} for k, n in enumerate(names)],
    })

    # a few rows with LightGBM's own answers, to check the browser's arithmetic against
    rng = np.random.default_rng(5)
    keep = [r for r in rng.permutation(rows)[:4000] if names[d["city"][r]] in SITE_CITIES.values()][:300]
    ids = {n: i for i, n in SITE_CITIES.items()}
    model = lgb.Booster(model_file=str(MODELS / "mid.txt"))
    dump(ROOT / "scripts" / "expected.json", [
        {"city": ids[names[d["city"][r]]], "day": int(d["day"][r] - first), "horizon": int(d["horizon"][r]),
         "aqi": round(float(np.exp(d["level"][r] + model.predict(d["x"][r : r + 1])[0])), 2)} for r in keep])
    print(f"{len(SITE_CITIES)} cities, {count} days, {len(blob) / 1024:.0f} KB of trees")


if __name__ == "__main__":
    main()
