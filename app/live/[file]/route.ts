import { CITIES } from "@/lib/cities";
import { SAVED } from "@/lib/source";

const FILES = new Set([...CITIES.map((c) => c.id), "today", "india"].map((name) => name + ".json"));

/** Passes on what the daily job saved on the repository's data branch, so a new forecast needs no
 *  new build and visitors only ever talk to this site. */
export async function GET(_: Request, { params }: { params: Promise<{ file: string }> }) {
  const { file } = await params;
  if (!FILES.has(file)) return new Response("No such file", { status: 404 });
  const saved = await fetch(SAVED + file, { cache: "no-store", signal: AbortSignal.timeout(8000) }).catch(() => null);
  if (!saved?.ok) return new Response("GitHub didn't answer", { status: 502, headers: { "cache-control": "no-store" } });
  return new Response(await saved.text(), {
    // Vercel keeps a copy for five minutes, a browser for one
    headers: { "content-type": "application/json; charset=utf-8", "cache-control": "public, max-age=60, s-maxage=300" },
  });
}
