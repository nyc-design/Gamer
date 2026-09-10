import { test } from "node:test";
import assert from "node:assert/strict";
import { mkdtemp, mkdir, writeFile, symlink, rm } from "node:fs/promises";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { createServer } from "../server.mjs";
test("serves only viewer routes and selected assets; rejects traversal and symlink escapes", async () => {
  const base = await mkdtemp(join(tmpdir(), "gamer-model-tester-"));
  let server;
  try {
    await mkdir(join(base, "public"), { recursive: true });
    await writeFile(join(base, "public/index.html"), "viewer");
    await mkdir(join(base, "node_modules/three/build"), { recursive: true });
    await writeFile(
      join(base, "node_modules/three/build/three.module.js"),
      "export {};",
    );
    await writeFile(join(base, "secret.js"), "private");
    await symlink(
      join(base, "secret.js"),
      join(base, "node_modules/three/build/escape.js"),
    );
    server = createServer({ base });
    await new Promise((resolve) => server.listen(0, "127.0.0.1", resolve));
    const url = `http://127.0.0.1:${server.address().port}`;
    assert.equal(await (await fetch(url)).text(), "viewer");
    assert.equal(
      (await fetch(url + "/three/build/three.module.js")).status,
      200,
    );
    for (const path of [
      "/server.mjs",
      "/assets.lock.json",
      "/.local-assets/",
      "/three/%2e%2e/secret.js",
      "/three/build/escape.js",
      "/%ZZ",
    ])
      assert.equal((await fetch(url + path)).status, 404, path);
    assert.equal((await fetch(url, { method: "POST" })).status, 405);
    assert.equal(
      (await fetch(url, { method: "HEAD" })).headers.get("content-type"),
      "text/html; charset=utf-8",
    );
  } finally {
    if (server) await new Promise((resolve) => server.close(resolve));
    await rm(base, { recursive: true, force: true });
  }
});
