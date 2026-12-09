/* VanDrishti SD2 portal server. Needs only Node.js 18 or newer: no packages to install.
   Serves the portal from ./public and keeps the shared works register in ./data/works.json.

   Settings (environment variables, all optional):
     PORT          port to listen on (default 8080)
     VD_USER       user name for the site-wide password (default "vandrishti")
     VD_PASSWORD   if set, the whole site asks for this password before opening
     VD_DATA_DIR   where the register is kept (default ./data)
*/
const http = require("http");
const fs = require("fs");
const path = require("path");
const zlib = require("zlib");
const crypto = require("crypto");

const ROOT = __dirname;
const PUBLIC = path.join(ROOT, "public");
const DATA_DIR = process.env.VD_DATA_DIR || path.join(ROOT, "data");
const DATA_FILE = path.join(DATA_DIR, "works.json");
const BACKUP_DIR = path.join(DATA_DIR, "backups");
const SEED_FILE = path.join(ROOT, "seed", "works.json");
const PORT = +process.env.PORT || 8080;
const USER = process.env.VD_USER || "vandrishti";
const PASSWORD = process.env.VD_PASSWORD || "";
const COLLECTION = "works";
const ID_RE = /^[A-Za-z0-9_.\-]{1,120}$/;
const MAX_BODY = 8 * 1024 * 1024;

/* ---------- register ---------- */
fs.mkdirSync(BACKUP_DIR, { recursive: true });
let works = new Map();
function load() {
  const file = fs.existsSync(DATA_FILE) ? DATA_FILE : SEED_FILE;
  const list = fs.existsSync(file) ? JSON.parse(fs.readFileSync(file, "utf8")) : [];
  works = new Map(list.map((d) => [d.id, d]));
  if (file === SEED_FILE) save();
  console.log(`Register: ${works.size} works loaded from ${path.relative(ROOT, file)}`);
}
function listJSON() {
  return JSON.stringify(Array.from(works.values()).sort((a, b) => (a.id < b.id ? -1 : a.id > b.id ? 1 : 0)));
}
function save() {
  const body = listJSON();
  const tmp = DATA_FILE + ".tmp";
  fs.writeFileSync(tmp, body);
  fs.renameSync(tmp, DATA_FILE);
  const daily = path.join(BACKUP_DIR, "works-" + new Date().toISOString().slice(0, 10) + ".json");
  fs.writeFileSync(daily, body); // one backup per day, overwritten through the day
}

/* ---------- helpers ---------- */
const TYPES = { ".html": "text/html; charset=utf-8", ".js": "application/javascript; charset=utf-8", ".json": "application/json; charset=utf-8",
  ".webp": "image/webp", ".jpg": "image/jpeg", ".png": "image/png", ".svg": "image/svg+xml", ".kml": "application/vnd.google-earth.kml+xml", ".css": "text/css; charset=utf-8" };
const cache = new Map();
function send(req, res, status, body, type, extra) {
  const headers = Object.assign({ "Content-Type": type || "application/json; charset=utf-8", "X-Content-Type-Options": "nosniff" }, extra || {});
  if (typeof body === "string") body = Buffer.from(body);
  if (body.length > 1024 && /\bgzip\b/.test(req.headers["accept-encoding"] || "") && !/image\//.test(headers["Content-Type"])) {
    body = zlib.gzipSync(body); headers["Content-Encoding"] = "gzip"; headers["Vary"] = "Accept-Encoding";
  }
  headers["Content-Length"] = body.length;
  res.writeHead(status, headers); res.end(body);
}
function authorised(req) {
  if (!PASSWORD) return true;
  const h = req.headers.authorization || "";
  if (!h.startsWith("Basic ")) return false;
  const given = Buffer.from(Buffer.from(h.slice(6), "base64").toString("utf8"));
  const want = Buffer.from(USER + ":" + PASSWORD);
  return given.length === want.length && crypto.timingSafeEqual(given, want);
}
function readBody(req) {
  return new Promise((resolve, reject) => {
    const chunks = []; let n = 0;
    req.on("data", (c) => { n += c.length; if (n > MAX_BODY) { reject(new Error("too large")); req.destroy(); } else chunks.push(c); });
    req.on("end", () => resolve(Buffer.concat(chunks).toString("utf8")));
    req.on("error", reject);
  });
}

/* ---------- requests ---------- */
async function handle(req, res) {
  if (!authorised(req)) return send(req, res, 401, "Password required", "text/plain", { "WWW-Authenticate": 'Basic realm="VanDrishti", charset="UTF-8"' });
  const url = new URL(req.url, "http://x");
  const p = decodeURIComponent(url.pathname);

  if (p === "/api/" + COLLECTION && req.method === "GET") return send(req, res, 200, listJSON(), null, { "Cache-Control": "no-store" });
  const m = p.match(/^\/api\/works\/([^/]+)$/);
  if (m) {
    const id = m[1];
    if (!ID_RE.test(id)) return send(req, res, 400, '{"error":"bad id"}');
    if (req.method === "PUT") {
      let doc;
      try { doc = JSON.parse(await readBody(req)); } catch (e) { return send(req, res, 400, '{"error":"bad body"}'); }
      if (!doc || typeof doc !== "object" || Array.isArray(doc)) return send(req, res, 400, '{"error":"bad body"}');
      doc.id = id; works.set(id, doc); save();
      return send(req, res, 200, '{"ok":true}');
    }
    if (req.method === "DELETE") { works.delete(id); save(); return send(req, res, 200, '{"ok":true}'); }
    return send(req, res, 405, '{"error":"method"}');
  }
  if (p.startsWith("/api/")) return send(req, res, 404, '{"error":"not found"}');

  if (req.method !== "GET" && req.method !== "HEAD") return send(req, res, 405, "Method not allowed", "text/plain");
  let file = path.normalize(path.join(PUBLIC, p === "/" ? "index.html" : p));
  if (!file.startsWith(PUBLIC + path.sep)) return send(req, res, 403, "Forbidden", "text/plain");
  if (!cache.has(file)) {
    if (!fs.existsSync(file) || !fs.statSync(file).isFile()) return send(req, res, 404, "Not found", "text/plain");
    cache.set(file, fs.readFileSync(file));
  }
  const ext = path.extname(file).toLowerCase();
  const cc = ext === ".html" ? "no-cache" : "public, max-age=3600";
  return send(req, res, 200, cache.get(file), TYPES[ext] || "application/octet-stream", { "Cache-Control": cc });
}

load();
http.createServer((req, res) => handle(req, res).catch((e) => { console.error(e); try { send(req, res, 500, '{"error":"server"}'); } catch (_) {} }))
  .listen(PORT, () => console.log(`VanDrishti SD2 running on http://localhost:${PORT}` + (PASSWORD ? " (site password on)" : "")));
