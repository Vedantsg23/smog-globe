import type { City } from "./cities";

const YELLOW = "#ffc51f", BLACK = "#15130f";
export const LATIN = "'Anek Latin Variable'";
export const boardFont = (script: string) => `'Board ${script}'`;

/** The yellow station board, drawn the way Indian Railways does it: local name, Hindi, English. */
export async function drawSign(city: City): Promise<HTMLCanvasElement> {
  const big = `800 150px ${LATIN}`, hindi = `700 118px ${boardFont("devanagari")}`;
  const urdu = city.script === "urdu";
  const local = city.script ? `700 ${urdu ? 100 : 118}px ${boardFont(city.script)}` : hindi;
  await Promise.all([
    document.fonts.load(big, city.name),
    document.fonts.load(hindi, city.hi),
    city.local ? document.fonts.load(local, city.local) : null,
  ]).catch(() => null);

  const cv = document.createElement("canvas");
  cv.width = 1200;
  cv.height = 330;
  const c = cv.getContext("2d")!;
  c.fillStyle = YELLOW;
  c.beginPath();
  c.roundRect(0, 0, 1200, 330, 30);
  c.fill();
  c.strokeStyle = BLACK;
  c.lineWidth = 7;
  c.beginPath();
  c.roundRect(18, 18, 1164, 294, 20);
  c.stroke();
  c.fillStyle = BLACK;
  c.textBaseline = "alphabetic";
  c.textAlign = "center";

  const fit = (text: string, x: number, y: number, room: number) => {
    const w = c.measureText(text).width, k = Math.min(1, room / w);
    c.save();
    c.translate(x, y);
    c.scale(k, 1);
    c.fillText(text, 0, 0);
    c.restore();
    return w * k;
  };
  c.font = hindi;
  if (city.local) {
    const wh = Math.min(500, c.measureText(city.hi).width);
    c.font = local;
    const wl = Math.min(500, c.measureText(city.local).width), gap = 76, left = 600 - (wl + gap + wh) / 2;
    fit(city.local, left + wl / 2, urdu ? 134 : 144, 500);
    c.font = hindi;
    fit(city.hi, left + wl + gap + wh / 2, 144, 500);
  } else {
    fit(city.hi, 600, 144, 1000);
  }
  c.font = big;
  fit(city.name.toUpperCase(), 600, 284, 1080);
  return cv;
}
