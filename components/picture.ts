import { airColor, level } from "@/lib/aqi";
import type { City } from "@/lib/cities";
import { LATIN } from "@/lib/sign";
import { stillOf, type StageHandle } from "./Stage";

/** The ready-made picture, laid out like the 3D one. */
async function still(city: City) {
  const im = new Image(), cv = document.createElement("canvas");
  im.src = stillOf(city);
  await im.decode();
  cv.width = cv.height = 1080;
  cv.getContext("2d")!.drawImage(im, 60, -22, 960, 960);
  return cv;
}

/** Saves a square picture of the globe with the city, the day and the number on it. */
export async function savePicture(stage: StageHandle | null, city: City, aqi: number | null, kind: string, when: string) {
  const size = 1080;
  if (aqi === null) return;
  const globe = stage?.picture(size, { x: 110, y: 8, w: 860, h: 862 }) ?? (await still(city));
  await Promise.all([`800 64px ${LATIN}`, `500 34px ${LATIN}`].map((f) => document.fonts.load(f)));
  const cv = document.createElement("canvas");
  cv.width = cv.height = size;
  const c = cv.getContext("2d")!;
  c.fillStyle = airColor(aqi);
  c.fillRect(0, 0, size, size);
  c.drawImage(globe, 0, 0);
  c.fillStyle = "#15130f";
  c.textAlign = "center";
  c.font = `800 64px ${LATIN}`;
  c.fillText(`${level(aqi).air}, AQI ${Math.round(aqi)}`, size / 2, 950);
  c.font = `500 34px ${LATIN}`;
  c.fillText(`${city.name}, ${when} (${kind})`, size / 2, 1004);
  c.font = `500 26px ${LATIN}`;
  c.globalAlpha = 0.75;
  c.fillText(location.host, size / 2, 1048);
  const blob = await new Promise<Blob | null>((r) => cv.toBlob(r, "image/png"));
  if (!blob) return;
  const name = `smog-globe-${city.id}.png`;
  // on a phone, hand it straight to the apps people share pictures with
  const file = new File([blob], name, { type: "image/png" });
  if (matchMedia("(pointer: coarse)").matches && navigator.canShare?.({ files: [file] })) {
    try {
      await navigator.share({ files: [file] });
      return;
    } catch (e) {
      if ((e as Error).name === "AbortError") return; // changed their mind
    }
  }
  const a = document.createElement("a");
  a.href = URL.createObjectURL(blob);
  a.download = name;
  a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 5000);
}
