import { airKml, trafficKml, satelliteKml, kmlResponse } from "./kml.js";
import { pages } from "./pages.js";
import { airPages, cityApi } from "./air.js";
import { ogUrl, ogSlot } from "./og.js";
import { serveFilm } from "./film.js";
import films from "./films.json";
// Hamari Hawa: serves the static site and the fire feed.
// The feed itself is built every 15 minutes by scripts/build-feed.py (GitHub Actions)
// and stored in KV, because naming every fire after its village is too much work
// for one request on the free Workers plan. Satellites only pass a few times a day anyway.

const WINDOWS = new Set(["24", "48", "168"]);

// GitHub's runners can't reach NASA FIRMS directly, so the feed builder fetches the
// public CSVs through here. Only these exact files are allowed, cached for 10 minutes.
const FIRMS = "https://firms.modaps.eosdis.nasa.gov/data/active_fire/";
const FIRMS_FILES = new Set(
  ["suomi-npp-viirs-c2/csv/SUOMI_VIIRS_C2", "noaa-20-viirs-c2/csv/J1_VIIRS_C2", "noaa-21-viirs-c2/csv/J2_VIIRS_C2", "modis-c6.1/csv/MODIS_C6_1"]
    .flatMap((p) => ["24h", "48h", "7d"].map((w) => `${p}_South_Asia_${w}.csv`))
);

export default {
  // Backup trigger: GitHub's own cron is unreliable, so every 15 minutes the Worker asks GitHub
  // to run the feed workflow. Needs a GH_TOKEN secret (fine-grained, Actions: write on this repo).
  // The workflow exits early when NASA hasn't published anything new.
  async scheduled(event, env, ctx) {
    if (!env.GH_TOKEN) return;
    const r = await fetch("https://api.github.com/repos/hammadtq/hamarihawa/actions/workflows/feed.yml/dispatches", {
      method: "POST",
      headers: { authorization: `Bearer ${env.GH_TOKEN}`, accept: "application/vnd.github+json", "user-agent": "hamarihawa-worker" },
      body: JSON.stringify({ ref: "main" }),
    });
    if (!r.ok) console.log("feed dispatch failed", r.status, await r.text());
  },

  async fetch(request, env, ctx) {
    NOCACHE = env.NOCACHE === "1";
    const url = new URL(request.url);
    // Always HTTPS, always the bare domain.
    // `wrangler dev --var DEV:1` serves plain http locally, so the redirect is skipped there.
    if ((url.protocol === "http:" && !env.DEV) || url.hostname === "www.hamarihawa.org") {
      url.protocol = "https:";
      if (url.hostname === "www.hamarihawa.org") url.hostname = "hamarihawa.org";
      return Response.redirect(url.toString(), 301);
    }
    const res = await handle(request, env, url, ctx);
    // The data the pages fetch (JSON, KML, PNG) isn't meant to appear in search results on its own.
    const data = url.pathname.startsWith("/api/") || url.pathname.endsWith(".kml");
    if (url.hostname !== "hamarihawa.org" && !data) return res;
    const r = new Response(res.body, res);
    if (data) r.headers.set("x-robots-tag", "noindex");
    if (url.hostname === "hamarihawa.org") r.headers.set("strict-transport-security", "max-age=31536000; includeSubDomains");
    return r;
  },
};

async function handle(request, env, url, ctx) {
  if (url.pathname.startsWith("/films/")) return serveFilm(request, env, url.pathname, films);
  {
    // Approximate visitor location from Cloudflare's IP lookup, so the page can show "your air".
    // Computed per request, never stored or logged by us.
    if (url.pathname === "/api/where") {
      const cf = request.cf || {};
      const body = cf.latitude ? { city: cf.city || "", region: cf.region || "", country: cf.country || "", lat: +cf.latitude, lon: +cf.longitude } : {};
      return new Response(JSON.stringify(body), { headers: { "content-type": "application/json", "cache-control": "private, no-store" } });
    }
    if (url.pathname.startsWith("/api/firms/")) {
      const file = url.pathname.slice("/api/firms/".length);
      if (!FIRMS_FILES.has(file) || !["GET", "HEAD"].includes(request.method)) return new Response("not found", { status: 404 });
      const r = await fetch(FIRMS + file, { method: request.method, cf: { cacheTtl: 600, cacheEverything: true } });
      const h = new Headers({ "content-type": "text/csv; charset=utf-8", "cache-control": "public, max-age=600" });
      if (r.headers.get("last-modified")) h.set("last-modified", r.headers.get("last-modified"));
      return new Response(request.method === "HEAD" ? null : r.body, { status: r.status, headers: h });
    }
    if (url.pathname === "/api/city") {
      if (!["GET", "HEAD"].includes(request.method)) return new Response("method not allowed", { status: 405 });
      return cityApi(url, env, ctx, edgeCached);
    }
    if (url.pathname === "/api/no2.png" || url.pathname === "/api/no2.json") {
      const png = url.pathname.endsWith(".png");
      const body = await env.FEED.get(png ? "no2-png" : "no2-json", { type: png ? "arrayBuffer" : "text", cacheTtl: 300 });
      if (!body) return new Response("not built yet", { status: 503 });
      return new Response(body, { headers: { "content-type": png ? "image/png" : "application/json", "cache-control": "public, max-age=900" } });
    }
    // The fire feed as KML for Google Earth / My Maps (built with the JSON feed, in the GitHub Action).
    if (url.pathname === "/fires.kml") {
      const hours = WINDOWS.has(url.searchParams.get("hours")) ? url.searchParams.get("hours") : "24";
      const body = await env.FEED.get(`kml-${hours}`, { type: "arrayBuffer", cacheTtl: 120 });
      if (!body) return new Response("The KML feed hasn't been built yet. Try again in a few minutes.", { status: 503 });
      return new Response(body, { headers: {
        "content-type": "application/vnd.google-earth.kml+xml; charset=utf-8",
        "content-disposition": `inline; filename="hamarihawa-fires-${hours}h.kml"`,
        "cache-control": "public, max-age=300", "access-control-allow-origin": "*" } });
    }
    if (url.pathname === "/api/no2-geo.png") {
      const body = await env.FEED.get("no2-geo-png", { type: "arrayBuffer", cacheTtl: 300 });
      if (!body) return new Response("not built yet", { status: 503 });
      return new Response(body, { headers: { "content-type": "image/png", "cache-control": "public, max-age=900", "access-control-allow-origin": "*" } });
    }
    // Wind right now on a 1° grid over the plains (Open-Meteo, one request for all points, cached at the edge).
    // Daily archive: the index of per-day totals, and each Pakistan-time day's distinct fire spots.
    if (url.pathname === "/api/days") {
      return edgeCached(ctx, "/api/days", 300, async () => {
        const body = await env.FEED.get("days");
        return body ? json(body, 200, 300) : json(JSON.stringify({}), 200, 60);
      });
    }
    // The busiest districts per day, one KV key per year (dist-YYYY). ?y=YYYY gives one year; without it
    // the years are joined as strings, so the Worker never parses the whole archive.
    if (url.pathname === "/api/districts") {
      const y = url.searchParams.get("y") || "", last = new Date().getUTCFullYear();
      if (y && !(/^\d{4}$/.test(y) && +y >= 2019 && +y <= last)) return json(JSON.stringify({ error: "Use ?y=YYYY, 2019 or later" }), 400, 3600);
      return edgeCached(ctx, y ? `/api/districts?y=${y}` : "/api/districts", 900, async () => {
        const years = y ? [+y] : Array.from({ length: last - 2018 }, (_, i) => 2019 + i);
        const parts = (await Promise.all(years.map((k) => env.FEED.get(`dist-${k}`)))).filter((b) => b && b.length > 2);
        if (parts.length) return json(`{${parts.map((b) => b.slice(1, -1)).join(",")}}`, 200, 900);
        const old = y ? null : await env.FEED.get("dist");  // before the split into years
        // A 404 isn't kept in the edge cache, so a year that appears later is served at once.
        return old ? json(old, 200, 900) : json(JSON.stringify({}), 404, 60);
      });
    }
    if (url.pathname === "/api/day") {
      const d = url.searchParams.get("d") || "";
      if (!/^\d{4}-\d{2}-\d{2}$/.test(d)) return json(JSON.stringify({ error: "Use ?d=YYYY-MM-DD" }), 400, 3600);
      return edgeCached(ctx, `/api/day?d=${d}`, 900, async () => {
        const body = await env.FEED.get(`day-${d}`);
        return body ? json(body, 200, 900) : json(JSON.stringify({ error: "No archive for that day" }), 404, 300);
      });
    }

    if (url.pathname === "/api/wind") {
      // A 2-degree grid over the whole region, refreshed hourly by .github/workflows/wind.yml.
      return edgeCached(ctx, "/api/wind", 600, async () => {
        const body = await env.FEED.get("wind");
        return body ? json(body, 200, 600) : new Response("wind unavailable", { status: 503 });
      });
    }
    if (url.pathname === "/kml/air.kml") {
      const body = await airKml();
      return body ? kmlResponse(body, 1800) : new Response("City air is unavailable right now.", { status: 503 });
    }
    if (url.pathname === "/kml/traffic.kml") {
      const meta = await env.FEED.get("no2-json", { type: "json", cacheTtl: 300 });
      return meta ? kmlResponse(trafficKml(meta), 3600) : new Response("not built yet", { status: 503 });
    }
    if (url.pathname === "/kml/satellite.kml") return kmlResponse(satelliteKml(), 3600);
    // Link-preview images drawn every hour by scripts/build-og-live.py, all in one KV value.
    const og = url.pathname.match(/^\/og\/live\/([a-z0-9-]{1,40})\.jpg$/);
    // Cached per hour and design revision, set here; the ?v= a visitor sends is ignored, so made-up
    // values can't force KV reads.
    if (og) return edgeCached(ctx, `${url.pathname}?slot=${ogSlot()}`, 1800, () => liveOg(env, og[1], url));
    if (url.pathname !== "/api/fires") {
      // City pages, and the daily fire and district pages, rendered from KV.
      let res = (await airPages(url, env, ctx, edgeCached)) || (await pages(url, env, ctx, edgeCached)) || (await env.ASSETS.fetch(request));
      // The live map's link preview is today's map, not the fixed picture in index.html.
      if ((url.pathname === "/" || url.pathname === "/index.html") && res.status === 200) {
        const img = ogUrl("main");
        res = new HTMLRewriter()
          .on('meta[property="og:image"], meta[name="twitter:image"]', { element: (e) => e.setAttribute("content", img) })
          .on('meta[property="og:image:width"]', { element: (e) => e.before(`<meta property="og:image:secure_url" content="${img}">\n<meta property="og:image:type" content="image/jpeg">\n`, { html: true }) })
          .transform(res);
      }
      // hamarihawa.org is the canonical site; keep the workers.dev copy out of search results.
      if (url.hostname.endsWith(".workers.dev")) {
        const r = new Response(res.body, res);
        r.headers.set("x-robots-tag", "noindex");
        return r;
      }
      return res;
    }

    const hours = WINDOWS.has(url.searchParams.get("hours")) ? url.searchParams.get("hours") : "24";
    // Only the compact v2 feed (names stored once) is published. The v1 feed was retired on 25 October 2026;
    // its rows had the same key names laid out differently, so old requests get a clear error, not v2 data.
    if (url.searchParams.get("v") !== "2") {
      return json(JSON.stringify({ error: "The v1 fire feed was retired on 25 October 2026. Add &v=2 to this URL for the current feed: names are stored once in dict, and points and events are rows described by fields and event_fields.",
        url: `${url.origin}/api/fires?hours=${hours}&v=2`, docs: `${url.origin}/data/#json` }), 410, 3600);
    }
    return edgeCached(ctx, `/api/fires?hours=${hours}&v=2`, 120, async () => {
      const body = await env.FEED.get(`fires-${hours}-v2`, { cacheTtl: 120 });
      if (!body) {
        return json(JSON.stringify({ error: "The fire feed hasn't been built yet. Try again in a few minutes." }), 503, 30);
      }
      return json(body, 200, 120);
    });
  }
}

// "og-live" is b"HHOG1", a 4-byte big-endian header length, a JSON header {generated, items: {id: [offset, length]}},
// then the JPEGs. Until it exists (or for an id it lacks), answer with the fixed picture.
async function liveOg(env, id, url) {
  const fallback = () => Response.redirect(`${url.origin}/og/map-v3.png`, 302);
  const buf = await env.FEED.get("og-live", { type: "arrayBuffer", cacheTtl: 600 });
  if (!buf || buf.byteLength < 9 || new TextDecoder().decode(new Uint8Array(buf, 0, 5)) !== "HHOG1") return fallback();
  const n = new DataView(buf).getUint32(5);
  const head = JSON.parse(new TextDecoder().decode(new Uint8Array(buf, 9, n)));
  const it = head.items?.[id];
  if (!it) return id === "main" ? fallback() : new Response("not found", { status: 404 });
  return new Response(buf.slice(9 + n + it[0], 9 + n + it[0] + it[1]), {
    headers: { "content-type": "image/jpeg", "cache-control": "public, max-age=1800", "access-control-allow-origin": "*" } });
}

// Answer from this data centre's cache when we can, so repeat requests (and scrapers adding junk
// query strings) don't each cost a KV read. Only successful answers are kept, for `ttl` seconds.
// `wrangler dev --remote --var NOCACHE:1` shares production's edge cache, so local renders must skip it.
let NOCACHE = false;
async function edgeCached(ctx, path, ttl, make) {
  if (NOCACHE) return make();
  const key = new Request(`https://cache.hamarihawa.org${path}`);
  const cache = caches.default;
  const hit = await cache.match(key);
  if (hit) return hit;
  const res = await make();
  if (res.status === 200) {
    const copy = new Response(res.clone().body, res);
    copy.headers.set("cache-control", `public, max-age=${ttl}`);
    ctx.waitUntil(cache.put(key, copy));
  }
  return res;
}

function json(body, status, maxAge) {
  return new Response(body, {
    status,
    headers: {
      "content-type": "application/json; charset=utf-8",
      "cache-control": `public, max-age=${maxAge}`,
      "access-control-allow-origin": "*",
    },
  });
}
