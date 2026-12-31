"""Train three sets of trees: the middle of the forecast, and the low and high ends of its range.

    python -m forecaster.train
"""
import json

import lightgbm as lgb
import numpy as np

from .config import HORIZONS, MODELS
from .features import FEATURES, dataset, load, swing, usual_level

SHARED = dict(num_leaves=47, learning_rate=0.09, min_data_in_leaf=200, feature_fraction=0.7, bagging_fraction=0.7,
              bagging_freq=1, lambda_l2=5, max_bin=254, num_threads=2, seed=7, verbose=-1)
AIMS = {"low": dict(objective="quantile", alpha=0.1), "mid": dict(objective="l1"), "high": dict(objective="quantile", alpha=0.9)}
MOST_TREES = 320
HISTORY = ["change_1d", "change_2d", "vs_3d", "vs_7d", "vs_30d", "near_change"]


def forget_some_history(x: np.ndarray, share=0.12, seed=3) -> np.ndarray:
    """Blank out the recent past in some rows, so the model copes on days when it isn't there."""
    x, rng = x.copy(), np.random.default_rng(seed)
    rows = np.flatnonzero(rng.random(len(x)) < share)
    x[np.ix_(rows, [FEATURES.index(n) for n in HISTORY])] = np.nan
    return x


def fit(d: dict) -> dict:
    x = forget_some_history(d["x"])
    weight = np.exp(d["level"]) / 100  # a miss of 10% matters more at 400 than at 40
    learn = lgb.Dataset(x[d["learn"]], d["y"][d["learn"]], weight=weight[d["learn"]], feature_name=FEATURES)
    models = {}
    for name, aim in AIMS.items():
        tune = lgb.Dataset(d["x"][d["tune"]], d["y"][d["tune"]], weight=weight[d["tune"]], reference=learn)
        models[name] = lgb.train({**SHARED, **aim}, learn, MOST_TREES, valid_sets=[tune],
                                 callbacks=[lgb.early_stopping(40, verbose=False)])
        print(f"{name}: {models[name].best_iteration} trees")
    return models


def stretch(d: dict, models: dict, aim=0.80) -> dict:
    """How much to widen or narrow the range, per horizon, so that it holds 80% of the time on the
    tuning year. The test months are not touched."""
    out, use = {}, d["tune"]
    low, mid, high = (models[k].predict(d["x"][use]) for k in ("low", "mid", "high"))
    y, h = d["y"][use], d["horizon"][use]
    for k in HORIZONS:
        i = h == k
        # how many half-ranges away from the middle each real value fell
        away = np.where(y[i] < mid[i], (mid[i] - y[i]) / np.maximum(mid[i] - low[i], 1e-3), (y[i] - mid[i]) / np.maximum(high[i] - mid[i], 1e-3))
        out[str(k)] = round(float(np.quantile(away, aim)), 4)
    return out


def save_usual():
    """What is normal for each city, for the daily job, which doesn't have the learning years."""
    t = load()
    logs = np.log(t.aqi.clip(lower=8))
    whole = lambda v: np.round(v * 5000).astype(np.int16)
    np.savez_compressed(MODELS / "usual.npz", cities=t.cities, usual=whole(usual_level(logs)), jumps=whole(swing(logs)))


if __name__ == "__main__":
    data = dataset()
    print({k: int(data[k].sum()) for k in ("learn", "tune", "test")}, "rows")
    trained = fit(data)
    MODELS.mkdir(exist_ok=True)
    for name, model in trained.items():
        model.save_model(str(MODELS / f"{name}.txt"))
    save_usual()
    widen = stretch(data, trained)
    (MODELS / "range.json").write_text(json.dumps(widen) + "\n")
    print("range stretched by", widen)
