# Implementation notes

## Files

- `public/index.html` and `public/material-viewer.js`: original detailed GBA material experiment, with mobile camera framing and load-error guidance.
- `public/unboxing.html`, `unboxing.css`, and `unboxing.js`: responsive sticky canvas, scroll timeline, model picking and touch modes.
- `server.mjs`: dependency-free Node HTTP server with an explicit file/asset route allowlist and symlink containment check.
- `scripts/setup-assets.mjs`: local copy from the private asset checkout, with a pinned hash check.
- `assets.lock.json`: exact asset source paths, byte counts, hashes, and private-repository revision.
- `tests/server.test.mjs`: server regression tests; no private assets required.

Three.js is pinned to 0.186.0 in the package lock. Modules are served locally from node_modules, so phones need no CDN access.

## Animation

The package GLB's `Package_Extraction_PoC` animation is scrubbed from approximately 0.033334 to 12.033334 seconds. It is never played through its later return leg; reversing scroll samples the same outward poses in reverse. The legacy package's embedded leaf meshes are hidden, and its `Manual_Reveal` bone positions a separately loaded articulated manual. `Tray` drives cartridge seating during the initial lift. The detailed cartridge then moves toward the viewer before sliding aside.

The authored GLBs are not rewritten. Runtime parent groups center each item, add inspection translation/rotation, and fade those offsets while repacking. The manual source has an articulated page rig, but page turning is not part of these two tests. The box and manual retain their blank artwork.

## Rendering and performance

The material test uses OrbitControls, RoomEnvironment/PMREM, and a pixel-ratio cap of 1.5. It continuously renders to measure frame intervals. The unboxing test uses the same environment family, capped pixel ratio and demand-driven redraws; it redraws on scroll, resize, material edits and gestures. Both retain the detailed shell/PCB geometry.

The source GBA sample is roughly 11.4 MB and has hundreds of mesh sections. A production library still needs mesh batching, texture/LOD policies and lazy-loaded interiors. Full metallic response suppresses physical transmission. Frosting uses the existing material roughness path and does not add a separate full-screen blur pass.

## Scope and limitations

This is an isolated asset-evaluation prototype. It does not implement console insertion, game launching, streaming, the production material composer, or final cartridge-to-tray collision validation. Preserve the original shell shape, label surfaces, screw materials, optional battery groups and page bones when integrating later.
