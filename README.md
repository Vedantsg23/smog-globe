# Smog Globe

**[smog-globe.vercel.app](https://smog-globe.vercel.app)**: tomorrow's air in 40 Indian cities, inside a snow globe.

<a href="https://smog-globe.vercel.app"><img src="docs/globe.webp" alt="The site switching between Delhi, Varanasi, Bengaluru and Kolkata. Each city stands in a snow globe filled with the haze it is forecast to have." width="100%"></a>

Pick a city and the globe fills with the air it is forecast to have over the next three days. The haze thickens with the fine dust in the forecast, and the page behind takes the colour of that sky. You can spin the globe, shake it, change the weather and see what the model makes of it, or go back through 17 months of past forecasts and check them against what really happened.

The 3D is real-time WebGL and the model runs in your browser. There is no server.

## How good is the forecast?

It predicts the official city AQI that the Central Pollution Control Board (CPCB) publishes at 4 pm, one, two and three days ahead. I tested it on July 2025 to November 2026, which it never saw while learning: 268,386 forecasts across 206 cities. The number to beat is the simplest guess there is, that the air will be the same as today.

| Average miss, in AQI points | 1 day ahead | 2 days ahead | 3 days ahead |
|---|---|---|---|
| Same as today, all cities | 19.0 | 24.2 | 26.8 |
| **Smog Globe, all cities** | **17.3** | **21.1** | **22.7** |
| Same as today, Delhi | 27.8 | 38.0 | 41.3 |
| **Smog Globe, Delhi** | **23.9** | **28.6** | **30.5** |

- **Right level:** tomorrow lands in the CPCB level it named (Good, Satisfactory, Moderate, Poor, Very poor, Severe) 75% of the time.
- **Honest ranges:** the "most likely" range is meant to hold 8 days out of 10. It held 82% of the time.
- **Bad days:** it warned of 74% of the days that passed 200, a day ahead. Going by today's air alone catches 67% with about as many false alarms (1 in 3 for both).
- **Chances you can trust:** when it gives a 70 to 80% chance of poor air, poor air comes 73% of the time.

Three things to know before trusting it:

- **The weather in these tests is measured weather, made as wrong as a forecast usually is.** The readings say what the weather was, not what was predicted for it. Training on perfect weather would make the results look better than they are, so [`features.py`](forecaster/features.py) adds typical forecast errors to wind, temperature, humidity and rain, in training and in testing.
- **It doesn't win everywhere.** For tomorrow it is no better than the simple guess in 3 of the site's 40 cities: Srinagar, Guwahati and Siliguri. The site has a table of all 40.
- **It can't see a fire, a festival night or a dust storm coming** unless the weather or the season hints at it.

## How it works

```mermaid
flowchart LR
    A[512 CPCB stations<br>31 million hourly readings] --> B[One row per<br>city and day]
    B --> C[33 inputs<br>past air, weather ahead,<br>neighbours, season]
    C --> D[LightGBM<br>low, middle, high]
    D --> E[Trees packed into 101 KB]
    E --> F[Browser: forecast,<br>weather sliders, globe]
```

1. **Data.** [`build.py`](forecaster/build.py) boils the hourly station readings down with DuckDB. A day runs from 4 pm to 4 pm, like CPCB's bulletin. The files label their hours as UTC, but sunlight in them peaks at 12:00, so the clock is really India's.
2. **Inputs.** Today's AQI and its recent past, how far that is from normal for the date, what cities within 500 km are breathing, and the wind, rain, heat, humidity and pressure of the days ahead. When a city's weather sensors are down, its neighbours fill in.
3. **Model.** Three sets of gradient-boosted trees learn the change in AQI on a log scale: one for the middle, two for the ends of the range. Everything is learned from January 2018 to June 2024, tuned on the year after that, and scored on the 17 months after the tuning year.
4. **Browser.** The trees are packed into five bytes per split. [`trees.ts`](lib/trees.ts) runs them exactly as LightGBM does, and `npm run check-model` compares the two on 300 forecasts.
5. **Globe.** Three.js with hand-written shaders. The city is drawn first, then a second shader looks through the ball, bends the view like liquid does, marches through drifting smog with shafts of light in it, and adds the reflections of the glass. The dust is a small simulation of water that swirls and settles.

The 20 landmarks are built by code too, in Blender's Python: [`places.py`](scripts/cities/places.py). The name plates copy Indian railway station boards, in ten scripts.

<img src="docs/cities.webp" alt="Twenty snow globes: India Gate, the Gateway of India, Vidhana Soudha, Charminar, Kapaleeshwarar Temple, Howrah Bridge, Shaniwar Wada, Teen Darwaza, Hawa Mahal, Rumi Darwaza, Golghar, the Taj Mahal, Varanasi's ghats, the Golden Temple, the Palace of Assembly, Deekshabhoomi, Dal Lake, the Kursura submarine, Kamakhya Temple and Padmanabhaswamy Temple" width="100%">

## Run it

The site:

```bash
npm install
npm run dev
```

The model, from the raw readings (a 1.2 GB download, then about five minutes on a laptop):

```bash
pip install -r forecaster/requirements.txt
python -m forecaster.build      # download and boil down the readings
python -m forecaster.train      # train the three models
python -m forecaster.evaluate   # score them on the unseen months
python -m forecaster.web        # write everything the site reads
```

The cities, if you want to change or add one:

```bash
pip install bpy
python scripts/cities/export.py delhi
```

## What is where

| Folder | What it holds |
|---|---|
| `forecaster/` | Data, inputs, training, scoring and export |
| `models/` | The trained trees |
| `lib/globe/` | The globe: engine, shaders, dust |
| `lib/`, `components/`, `app/` | The site |
| `scripts/cities/` | The miniatures and the globe's textures |
| `public/data/` | Past forecasts, inputs and the packed model |

## Credits

- Readings by the [Central Pollution Control Board](https://airquality.cpcb.gov.in/), collected by [Vonter/india-cpcb-aqi](https://github.com/Vonter/india-cpcb-aqi) under the [Open Database License](https://opendatacommons.org/licenses/odbl/1-0/). What is derived from them, in `public/data/`, is shared under the same licence.
- Lettering in [Anek](https://github.com/EkType/Anek) by Ek Type, [Noto Nastaliq Urdu](https://github.com/notofonts/nastaliq) and [Bricolage Grotesque](https://github.com/ateliertriay/bricolage), all under the SIL Open Font License.
- Code by [Vedant Gadage](https://github.com/Vedantsg23) under the [MIT License](LICENSE).
