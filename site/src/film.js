// A film lives in KV, outside the repository. Only the versions in films.json are addressable.
// Serve a single byte range so Safari can probe the file and all browsers can seek.
export async function serveFilm(request, env, pathname, films) {
  const match = /^\/films\/([a-z0-9-]+)\.([a-f0-9]{12})\.mp4$/.exec(pathname);
  if (!match || films[match[1]]?.version !== match[2]) return new Response("not found", { status: 404 });
  if (!["GET", "HEAD"].includes(request.method)) return new Response(null, { status: 405, headers: { Allow: "GET, HEAD" } });
  const key = `film:${match[1]}:${match[2]}`;
  const data = await env.FEED.get(key, { type: "arrayBuffer", cacheTtl: 86400 });
  if (!data) return new Response("Film unavailable", { status: 404, headers: { "Cache-Control": "no-store" } });

  const size = data.byteLength;
  const etag = `"${match[2]}"`;
  const headers = new Headers({
    "Content-Type": "video/mp4", "Accept-Ranges": "bytes", "Content-Length": String(size),
    "Cache-Control": "public, max-age=31536000, immutable", ETag: etag,
  });
  if (request.headers.get("If-None-Match") === etag) return new Response(null, { status: 304, headers });
  if (request.method === "HEAD") return new Response(null, { headers });
  const range = /^bytes=(\d*)-(\d*)$/i.exec(request.headers.get("Range") || "");
  const condition = request.headers.get("If-Range");
  if (!range || (!range[1] && !range[2]) || (condition && condition !== etag)) return new Response(data, { headers });

  const start = range[1] ? Number(range[1]) : Math.max(0, size - Number(range[2]));
  const end = range[1] && range[2] ? Math.min(size - 1, Number(range[2])) : size - 1;
  if (start > end) return new Response(null, { status: 416, headers: { "Content-Range": `bytes */${size}` } });
  headers.set("Content-Range", `bytes ${start}-${end}/${size}`);
  headers.set("Content-Length", String(end - start + 1));
  return new Response(new Uint8Array(data, start, end - start + 1), { status: 206, headers });
}
