// node --test scripts/test-report-film.mjs
import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { serveFilm } from "../site/src/film.js";

const films = { example: { version: "12345678abcd" } };
const path = "/films/example.12345678abcd.mp4";
function request(headers = {}, method = "GET", pathname = path) {
  const env = { FEED: { async get(key) {
    assert.equal(key, "film:example:12345678abcd");
    return new TextEncoder().encode("0123456789").buffer;
  } } };
  return serveFilm(new Request("https://hamarihawa.org" + pathname, { method, headers }), env, pathname, films);
}

test("Play, seek, request the last bytes, or probe before playing", async () => {
  assert.equal(await (await request()).text(), "0123456789");
  const head = await request({}, "HEAD");
  assert.equal(head.headers.get("Content-Type"), "video/mp4");
  assert.equal(head.headers.get("Content-Length"), "10");
  assert.equal(head.body, null);
  for (const [spec, result, offsets] of [
    ["0-1", "01", "0-1"], ["4-6", "456", "4-6"], ["7-", "789", "7-9"], ["-2", "89", "8-9"], ["9-30", "9", "9-9"]
  ]) {
    const r = await request({ Range: "bytes=" + spec });
    assert.equal(r.status, 206);
    assert.equal(r.headers.get("Content-Range"), "bytes " + offsets + "/10");
    assert.equal(await r.text(), result);
  }
});

test("Reject an unknown film, unsupported method or impossible byte range", async () => {
  assert.equal((await request({}, "GET", "/films/other.12345678abcd.mp4")).status, 404);
  assert.equal((await request({}, "GET", path.replace("abcd", "abce"))).status, 404);
  assert.equal((await request({}, "POST")).status, 405);
  for (const range of ["bytes=10-", "bytes=5-3", "bytes=-0"]) {
    const r = await request({ Range: range });
    assert.equal(r.status, 416);
    assert.equal(r.headers.get("Content-Range"), "bytes */10");
  }
});

test("The catalog, all three articles and timed text agree", () => {
  const read = file => readFileSync(new URL("../site/" + file, import.meta.url), "utf8");
  const catalog = JSON.parse(read("src/films.json"));
  const index = read("public/reports/index.html");
  const seconds = t => t.split(":").reduce((v, s) => v * 60 + Number(s), 0);
  for (const [slug, film] of Object.entries(catalog)) {
    const dir = "public/report/" + slug + "/";
    const page = read(dir + "index.html");
    assert.equal(page.split('href="/films/' + slug + "." + film.version + '.mp4"').length, 4);
    for (const lang of ["en", "ur", "hi"]) {
      const id = lang === "en" ? "film" : "film-" + lang;
      assert.ok(page.includes('id="' + id + '"'));
      assert.ok(index.includes('/report/' + slug + '/?lang=' + lang + '#' + id + '"'));
      const [header, ...cues] = read(dir + "film." + lang + ".vtt").trim().split(/\n\n+/);
      assert.equal(header, "WEBVTT");
      let last = 0;
      for (const cue of cues) {
        const [times, text] = cue.split("\n");
        const [a, b] = times.split(" --> ").map(seconds);
        assert.ok(text && last <= a && a < b && b <= film.seconds, lang + " " + times);
        last = b;
      }
      assert.ok(last >= film.seconds - 5);
    }
  }
});
