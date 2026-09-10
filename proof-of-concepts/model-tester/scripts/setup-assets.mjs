import { readFile, mkdir, copyFile } from "node:fs/promises";
import { createHash } from "node:crypto";
import { resolve, dirname } from "node:path";
import { fileURLToPath } from "node:url";
import { parseArgs } from "node:util";
const root = fileURLToPath(new URL("..", import.meta.url));
const { values } = parseArgs({ options: { "assets-dir": { type: "string" } } });
const source = resolve(
  values["assets-dir"] || resolve(root, "../../../Gamer-Assets"),
);
const lock = JSON.parse(
  await readFile(resolve(root, "assets.lock.json"), "utf8"),
);
// Validate the complete set before copying anything. LFS pointer stubs fail this check.
const checked = [];
for (const asset of lock.files) {
  const file = resolve(source, asset.source);
  let bytes;
  try {
    bytes = await readFile(file);
  } catch {
    throw new Error(
      `Missing ${file}. Clone ${lock.repository}, fetch its LFS files, and pass --assets-dir /path/to/Gamer-Assets.`,
    );
  }
  if (bytes.subarray(0, 4).toString() !== "glTF")
    throw new Error(
      `${file} is not a GLB. Run git lfs pull in Gamer-Assets; it may still be an LFS pointer.`,
    );
  if (createHash("sha256").update(bytes).digest("hex") !== asset.sha256)
    throw new Error(
      `${file} differs from the reviewed model snapshot (${lock.revision}). Use the documented asset revision.`,
    );
  checked.push({
    file,
    destination: resolve(root, ".local-assets", asset.destination),
  });
}
for (const { file, destination } of checked) {
  await mkdir(dirname(destination), { recursive: true });
  await copyFile(file, destination);
  console.log(`Ready: ${destination}`);
}
