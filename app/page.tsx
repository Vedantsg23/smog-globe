import { readFileSync } from "node:fs";
import { join } from "node:path";
import { IndiaYear } from "@/components/IndiaYear";
import { Scores, type Accuracy } from "@/components/Scores";
import { Site } from "@/components/Site";
import { airColor } from "@/lib/aqi";
import type { CityData } from "@/lib/forecast";

const read = <T,>(name: string): T => JSON.parse(readFileSync(join(process.cwd(), "public", "data", name), "utf8"));
const REPO = "https://github.com/Vedantsg23/smog-globe";

export default function Page() {
  const delhi = read<CityData>("city/delhi.json"), scores = read<Accuracy>("accuracy.json");
  const first = delhi.mid[0].at(-1) ?? 120;
  return (
    <>
      <style>{`:root{--air:${airColor(first)}}`}</style>
      <header className="top">
        <a className="name" href="/">Smog Globe</a>
        <nav aria-label="Page">
          <a href="#accuracy">Accuracy</a>
          <a href="#how">How it works</a>
          <a href={REPO}>GitHub</a>
        </nav>
      </header>
      <main>
        <Site start={delhi}>
          <div className="sheet">
            <section id="year">
              <IndiaYear />
            </section>

            <section id="accuracy">
              <h2>How close does it get?</h2>
              <p className="intro">Tested on July 2025 to November 2026, {scores.rows.toLocaleString("en-IN")} forecasts for days the model had never seen.</p>
              <Scores data={scores} />
            </section>

            <section id="how">
              <h2>How it works</h2>
              <ol className="steps">
                <li>
                  <h3>It reads the air</h3>
                  <p>Every afternoon at 4, India’s Central Pollution Control Board publishes an AQI for each city. The model grew up on those numbers and on 31 million hourly readings from 512 stations, going back to 2018.</p>
                </li>
                <li>
                  <h3>It reads the weather</h3>
                  <p>Wind, rain, heat, humidity and pressure for the days ahead, plus what cities within 500 km are breathing today. Smog drifts, so one city’s bad day is often a warning for the next.</p>
                </li>
                <li>
                  <h3>It grows decision trees</h3>
                  <p>Hundreds of small ones, each fixing what the trees before it got wrong. The method is called gradient boosting. Three sets of them give the low, middle and high numbers.</p>
                </li>
                <li>
                  <h3>It fills the globe</h3>
                  <p>The haze thickens with the fine dust that AQI stands for, and the page behind takes the colour of that sky.</p>
                </li>
              </ol>
            </section>

            <section id="limits">
              <h2>What it can’t do</h2>
              <ul className="limits">
                <li>The weather it was tested with is what the stations measured, made as wrong as a real forecast usually is. With real weather forecasts the results could differ a little.</li>
                <li>It can’t see a fire, a festival night or a dust storm coming unless the weather or the season hints at it.</li>
                <li>One AQI stands for a whole city. The air on your street can be much better or worse.</li>
                <li>It is a student project. For health decisions, follow CPCB and local advice.</li>
              </ul>
            </section>
          </div>
        </Site>
      </main>
      <footer>
        <p>Made by <a href="https://vedant-gadage.vercel.app">Vedant Gadage</a>. The <a href={REPO}>code, the model and the 3D cities</a> are on GitHub.</p>
        <p>Readings come from the Central Pollution Control Board, collected by <a href="https://github.com/Vonter/india-cpcb-aqi">Vonter/india-cpcb-aqi</a> under the Open Database License. The lettering is Anek by Ek Type.</p>
      </footer>
    </>
  );
}
