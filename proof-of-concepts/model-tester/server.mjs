import http from "node:http";
import { createReadStream } from "node:fs";
import { stat, realpath } from "node:fs/promises";
import { resolve, relative, extname, isAbsolute } from "node:path";
import { fileURLToPath } from "node:url";
import { parseArgs } from "node:util";
const root = fileURLToPath(new URL(".", import.meta.url));
const pages = new Set([
  "index.html",
  "unboxing.html",
  "unboxing.css",
  "unboxing.js",
  "material-viewer.js",
]);
const assets = new Set([
  "samples/gba_translucent_emerald.glb",
  "models/gameboyadvance_box/gameboyadvance_box.glb",
  "models/gameboyadvance_manual/gameboyadvance_manual.glb",
]);
const mime = {
  ".html": "text/html; charset=utf-8",
  ".js": "text/javascript; charset=utf-8",
  ".css": "text/css; charset=utf-8",
  ".glb": "model/gltf-binary",
};
export function createServer({ base = root } = {}) {
  return http.createServer(async (req, res) => {
    try {
      if (!["GET", "HEAD"].includes(req.method)) {
        res.writeHead(405, { Allow: "GET, HEAD" });
        res.end();
        return;
      }
      const route = decodeURIComponent(
        new URL(req.url, "http://localhost").pathname,
      );
      let directory, file;
      if (route === "/" || pages.has(route.slice(1))) {
        directory = resolve(base, "public");
        file = resolve(
          directory,
          route === "/" ? "index.html" : route.slice(1),
        );
      } else if (route.startsWith("/assets/") && assets.has(route.slice(8))) {
        directory = resolve(base, ".local-assets");
        file = resolve(directory, route.slice(8));
      } else if (route.startsWith("/three/") && route.endsWith(".js")) {
        directory = resolve(base, "node_modules/three");
        file = resolve(directory, route.slice(7));
      } else {
        res.writeHead(404);
        res.end("Not found");
        return;
      }
      const actual = await realpath(file),
        allowed = await realpath(directory),
        rel = relative(allowed, actual);
      if (rel.startsWith("..") || isAbsolute(rel))
        throw new Error("outside root");
      const info = await stat(actual);
      if (!info.isFile()) throw new Error("not a file");
      res.writeHead(200, {
        "Content-Type": mime[extname(actual)] || "application/octet-stream",
        "Content-Length": info.size,
        "Cache-Control": "no-cache",
        "X-Content-Type-Options": "nosniff",
      });
      if (req.method === "HEAD") res.end();
      else
        createReadStream(actual)
          .on("error", () => res.destroy())
          .pipe(res);
    } catch {
      if (!res.headersSent) res.writeHead(404);
      res.end("Not found. For missing models, run npm run setup:assets.");
    }
  });
}
if (
  process.argv[1] &&
  resolve(process.argv[1]) === fileURLToPath(import.meta.url)
) {
  const { values } = parseArgs({
    options: {
      host: { type: "string", default: "127.0.0.1" },
      port: { type: "string", default: "8767" },
    },
  });
  const port = Number(values.port);
  if (!Number.isInteger(port) || port < 1 || port > 65535)
    throw new Error("Port must be between 1 and 65535");
  const server = createServer();
  server.on("error", (e) => {
    console.error(e.message);
    process.exitCode = 1;
  });
  server.listen(port, values.host, () =>
    console.log(
      `Model tester: http://${values.host}:${port}/\nUnboxing: http://${values.host}:${port}/unboxing.html`,
    ),
  );
}
