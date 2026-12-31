"""Download CPCB's readings and boil 31 million station-hours down to one row per city and day.

    python -m forecaster.build
"""
import subprocess

import duckdb

from .config import FILES, RAW, SOURCE, WORK

STATIONS = f"'{RAW}/cpcb-hourly-air-quality.parquet'"
BULLETIN = f"'{RAW}/cpcb-daily-city-aqi.parquet'"

# One value per city and hour: the middle station, after dropping readings no sensor should give.
CITY_HOURS = """
select City as city, Timestamp::timestamp as ts,
  median(case when "WS (m/s)" between 0.05 and 20 then "WS (m/s)" end)                        as wind,
  median(case when "RH (%)" between 2 and 100 then "RH (%)" end)                              as humidity,
  median(case when "AT (°C)" between -25 and 52 and "AT (°C)" <> 0 then "AT (°C)" end)        as temp,
  median(case when "RF (mm)" between 0 and 100 then "RF (mm)" end)                            as rain,
  median(case when "BP (mmHg)" between 480 and 800 then "BP (mmHg)"
              when "BP (mmHg)" between 850 and 1060 then "BP (mmHg)" * 0.750062 end)          as pressure,
  avg(case when "PM2.5 (µg/m³)" between 1 and 999 then "PM2.5 (µg/m³)" end)                   as pm25,
  avg(case when "PM10 (µg/m³)" between 1 and 1500 then "PM10 (µg/m³)" end)                    as pm10
from {source}
where Timestamp >= '{start}' and Timestamp < '{end}' and City in (select city from cities)
group by 1, 2
"""

# CPCB's bulletin comes out at 4 pm and describes the 24 hours before it, so a "day" here runs from
# 4 pm to 4 pm. Half a day of readings is the least that counts.
CITY_DAYS = """
create or replace table days as
select city, cast(ts + interval 8 hour as date) as day,
  case when count(wind) >= 12 then avg(wind) end                                              as wind,
  case when count(wind) >= 12 then avg(case when hour(ts) >= 19 or hour(ts) < 7 then wind end) end as night_wind,
  case when count(humidity) >= 12 then avg(humidity) end                                      as humidity,
  case when count(temp) >= 12 then avg(temp) end                                              as temp,
  case when count(temp) >= 12 then min(temp) end                                              as low,
  case when count(rain) >= 12 then sum(rain) end                                              as rain,
  avg(pressure)                                                                               as pressure,
  case when count(pm25) >= 12 then avg(pm25) end                                              as pm25,
  case when count(pm10) >= 12 then avg(pm10) end                                              as pm10
from hours group by 1, 2
"""


def download():
    RAW.mkdir(exist_ok=True)
    for name in FILES:
        if not (RAW / name).exists():
            print("downloading", name)
            subprocess.run(["curl", "-fL", "--retry", "3", "-o", str(RAW / name), SOURCE + name], check=True)


def build():
    WORK.mkdir(exist_ok=True)
    db = duckdb.connect(str(WORK / "air.duckdb"))
    # The files label their hours as UTC, but the clock in them is India's: sunlight peaks at 12:00
    # as printed. Reading them as UTC keeps the printed hour.
    db.execute(f"set timezone='UTC'; set memory_limit='5GB'; set temp_directory='{WORK}/tmp'")
    db.execute(f"""create or replace table official as
        select City as city, State as state, cast(Date as date) as day, "16:00:00" as aqi
        from {BULLETIN} where "16:00:00" is not null""")
    # cities with at least 1,200 bulletins since 2019 that are still reporting
    db.execute("""create or replace table cities as
        select city, any_value(state) as state from official where day >= '2019-01-01'
        group by 1 having count(*) >= 1200 and max(day) >= '2026-11-01'""")
    print(db.execute("select count(*) from cities").fetchone()[0], "cities")

    first = True
    for year in range(2018, 2027):
        for start, end in ((f"{year}-01-01", f"{year}-07-01"), (f"{year}-07-01", f"{year + 1}-01-01")):
            query = CITY_HOURS.format(source=STATIONS, start=start, end=end)
            db.execute(("create or replace table hours as " if first else "insert into hours ") + query)
            first = False
            print("  hours up to", end)
    db.execute(CITY_DAYS)
    db.execute(f"""copy (
        select coalesce(o.city, d.city) as city, coalesce(o.day, d.day) as day, o.aqi, d.* exclude (city, day)
        from (select * from official where city in (select city from cities)) o
        full join days d on o.city = d.city and o.day = d.day order by 1, 2
    ) to '{WORK}/city_days.parquet' (format parquet, compression zstd)""")
    print("wrote", WORK / "city_days.parquet")


if __name__ == "__main__":
    download()
    build()
