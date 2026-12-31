# What the daily job saved

Every afternoon a [job](../../blob/main/.github/workflows/daily.yml) reads the new bulletin of India's Central Pollution Control Board, forecasts the air of 40 cities for the next three days and saves it here. [Smog Globe](https://smog-globe.vercel.app) shows it.

| File | What is in it |
|---|---|
| [`readings.csv`](readings.csv) | The official 4 pm AQI of every city in the bulletin since November 2026, the pollutant behind it, and how many of the city's stations took part |
| [`forecasts.csv`](forecasts.csv) | Every forecast: when it was made, the reading it starts from, the day it is for, and its low, middle and high number |
| [`live/`](live) | The same, in the shape the website reads |

A forecast is never changed once it is here, so anyone can check it against what happened. The ones for 1 to 30 December 2026 were made on 31 December, from the weather as it had been forecast on each of those days. If the job misses a day, it catches up in the same way.

**Sources.** Readings: [Central Pollution Control Board](https://cpcb.gov.in) and the state boards and committees that run the stations. Weather: [Open-Meteo](https://open-meteo.com), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
