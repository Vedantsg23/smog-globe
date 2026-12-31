from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "raw"          # downloaded files, not in git
WORK = ROOT / "work"        # the table and the feature rows, not in git
MODELS = ROOT / "models"    # the trained models
WEB = ROOT / "public" / "data"

SOURCE = "https://github.com/Vonter/india-cpcb-aqi/releases/latest/download/"
FILES = ["cpcb-daily-city-aqi.parquet", "cpcb-hourly-air-quality.parquet"]

# The model learns from the first period, is tuned on the second and is scored on the third,
# which it never sees while learning.
FIRST_DAY = "2018-01-01"
TUNE_FROM = "2024-07-01"
TEST_FROM = "2025-07-01"
LAST_DAY = "2026-11-30"
HORIZONS = (1, 2, 3)

# CPCB's six categories and where each one ends.
CATEGORIES = [(50, "Good"), (100, "Satisfactory"), (200, "Moderate"), (300, "Poor"), (400, "Very poor"), (500, "Severe")]

DIWALI = ["2017-10-19", "2018-11-07", "2019-10-27", "2020-11-14", "2021-11-04",
          "2022-10-24", "2023-11-12", "2024-10-31", "2025-10-20", "2026-11-08", "2027-10-29", "2028-10-17"]
