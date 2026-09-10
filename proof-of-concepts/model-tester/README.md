# Browser model tester

Two standalone Three.js experiments using the current GBA assets:

- `/`: rotate/pan the detailed cartridge, edit shell color, translucency and metallic, and inspect basic frame/render counters.
- `/unboxing.html`: scroll to open the box, lift the tray, remove the manual and cartridge, and reverse the sequence. Inspect each item independently with mouse or touch controls.

The original tests worked on the user's Mac and iPhone. This package preserves their behavior, including the latest frosting/translucency coupling. It is not connected to Gamer's game library, authentication, streaming services, or production build.

## Requirements

Node.js 22+, npm, Git LFS, and authenticated access to the private `nyc-design/Gamer-Assets` repository. No cloud deployment or API keys are needed. This public repository intentionally contains no model binaries, game artwork, PDFs, or private-repository credentials.

## Setup

Clone Gamer-Assets beside Gamer. Use LFS's selective fetch to download only the three model files needed by this tester:

```sh
git lfs install
GIT_LFS_SKIP_SMUDGE=1 gh repo clone nyc-design/Gamer-Assets ../Gamer-Assets
GIT_LFS_SKIP_SMUDGE=1 git -C ../Gamer-Assets checkout 5c3e067c7e34ba39d8c7ea3ecf4f0d0ebce0c037
git -C ../Gamer-Assets lfs pull --include='material-examples/gba_translucent_emerald.glb,final-models/game-boy-advance/boxes/gameboyadvance_box/gameboyadvance_box.glb,final-models/game-boy-advance/manuals/gameboyadvance_manual/gameboyadvance_manual.glb'
cd proof-of-concepts/model-tester
npm ci
npm run setup:assets
npm start
```

Run the clone commands from Gamer's root. For a different asset location:

```sh
npm run setup:assets -- --assets-dir /absolute/path/to/Gamer-Assets
```

The setup script validates GLB headers and SHA-256 hashes against `assets.lock.json`, then copies about 14 MB into ignored `.local-assets/`. It fails clearly for missing files, LFS pointers or mismatched versions. Asset downloads/authentication happen through your local Git/GitHub tools; the web server never receives credentials or fetches private files from GitHub.

Open [the material test](http://127.0.0.1:8767/) or [the unboxing test](http://127.0.0.1:8767/unboxing.html).

## Test on a phone

```sh
npm run start:lan
```

Connect the phone to the Mac/PC's local network, then open `http://YOUR_LAN_IP:8767/` or `http://YOUR_LAN_IP:8767/unboxing.html`. Keep the host awake. The server shares only the viewer routes, selected GLBs and installed Three.js modules. It has no authentication and is intended for a trusted local network; do not port-forward it or deploy it publicly with private assets.

The default `npm start` binds only to `127.0.0.1`. To avoid a port conflict:

```sh
npm start -- --port 8768
npm run start:lan -- --port 8768
```

## Controls

| Surface | Control |
|---|---|
| Material test | Drag rotates; right-drag pans; mouse wheel zooms; touch uses one finger to rotate and two to pan/zoom |
| Unboxing timeline | Page scroll, progress slider, or Unpack / Pack away buttons |
| Extracted items | Drag the item to rotate; Shift-drag or right-drag pans |
| Unboxing selection | Move menu selects cartridge, manual, box & tray, or whole view; clicking an item selects it |
| Phone unboxing | Scroll mode permits page scrolling; Inspect mode uses one finger to rotate and two to pan |
| Reset view | Clears inspection offsets/rotations; it does not change the finish or timeline |

Unboxing item inspection activates after extraction has progressed far enough. Inspection offsets fade while packing so the model returns to the original seated pose.

## Materials

Both pages edit only materials with `userData.appearance_role === 'shell'`. Labels, paper, hardware, batteries and boards retain their assignments. The current UI exposes color, translucency and metallic. Lower translucency also increases roughness/frosting:

```js
roughness = 0.08 + 0.72 * (1 - transmission) ** 0.8;
```

This softens transmitted board details and surface reflections. It is an intentional linked control for the experiment; the broader asset recipe system retains independent roughness, translucency, speckle amount and speckle size. Those additional recipe sliders are not implemented in this tester. Physical transmission is used, with opaque material alpha; USDZ rendering is outside this test.

## Validation

```sh
npm run check
npm test
```

The automated test covers the static routes, module serving, method restrictions, missing paths, encoded traversal and symlink escapes. `setup:assets` verifies all three private input hashes. Browser checks should cover both routes, slider changes, forward/reverse scroll, independent rotation/pan, and narrow phone layouts. Frame interval counters are diagnostic observations, not a production benchmark.

## Updating the model snapshot

Update the asset repository first, then change the revision, source paths and hashes in `assets.lock.json` and the revision in this README. Run setup again and repeat browser checks. Do not commit `.local-assets/` or substitute older prototypes without updating the documented snapshot.

See [implementation notes](IMPLEMENTATION.md) for the animation and rendering boundaries.
