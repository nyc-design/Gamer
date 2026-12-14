# Deferred tasks

These tasks tidy up or confirm work that already functions. None of them changes what the product does, so they wait until the runtime works on every host, and a less costly model can do them. The user asked for this list on 2026-12-14.

## Instructions for whoever picks a task up

Read `docs/research/gpu-substrate-checkpoint.md` first, from "Clean baseline and what is parked" to "The Mac with the same two fixes". Those sections describe the current builds, the test workload and the measured figures. Read the project memories `gamer-stream-perf-state-2026-12-14` and `gamer-user-working-rules-2026-12-12` as well.

Follow these rules for every task.

- Work in a git worktree on the branch named in the task, and never in the main checkout.
- Take measurements only on an idle machine, with no browser or other GPU user, and run each build at least three times. The workload is vkcube at 2400×1504 and 165 Hz with HEVC, measured with Punktfunk's probe.
- Ask the user before opening an application on their Mac or PC, and before deleting a release.
- Do not open issues or pull requests in any upstream project (OmacVM, TryOmarchy, Mesa, QEMU, Punktfunk).
- When a task is done, delete its entry here and record the result in the checkpoint document.

## Tasks

### 1. Native streaming baselines

The guest's figures are compared with the display mode's limit of 165 frames a second, not with a native stream. Measure a native Punktfunk host with the same probe on the Mac (VideoToolbox) and on the Windows PC, so latency can be stated as a share of native. First check whether Punktfunk's host builds for macOS and for Windows at all; the source is at `~/gamer-build/punktfunk` on the Mac. If Punktfunk has no native host on one system, say so in the checkpoint document and use the encoder-only figure. A native capture shows a window on the user's desktop and needs the screen-recording permission on the Mac, so ask first.

### 2. Reproducible Mac runtime build

The two patches in `docs/research/patches/omacvm-runtime/` are applied by hand in a kept build tree on the Mac. Write a script under `scripts/research/mac-guest/` that runs OmacVM's pinned `build-qemu-gpu-runtime.sh`, applies both patches, rebuilds, fixes the library references and signs the result. The commands are in that folder's README and in the checkpoint document. Then rerun OmacVM's own virgl video regression tests (`app/runtime/Tests/virgl/`) on the patched build and record the result. Branch: `runtime/guest-image`.

### 3. One source for the Windows renderer patches

`docs/research/patches/winq-virglrenderer/` holds copies of patches 0010–0015, while the fork `nyc-design/try-omarchy-windows` (branch `gamer/venus-map-fix`) holds 0010–0017 and is what gets built. Remove the copies and leave a README that points to the fork, so the two cannot drift apart. Branch: `docs/mac-vm-runtime`.

### 4. Old releases

Only these prereleases are in use: `gamer-renderer-r31-g12` and `gamer-runtime-r31-g13` on the fork, and the newest `gamer-mesa-*` and `gamer-image-draft-*` on `nyc-design/Gamer`. List the older ones (`gamer-renderer-r31-g1` to `g6`, `gamer-probe-*`, `gamer-pf-probe-1`, earlier image drafts, `gamer-mesa-26.3.2-g1`), check that no script or document names them, and ask the user before deleting them.

### 5. Stale documents

- `docs/research/mac-linux-vm-2026-12.md` and `docs/research/patches/test-only/` still describe the encode feedback retry as the way the Mac stream works. Mesa patch 0005 replaced it. Rewrite those passages, and delete the test-only patch if nothing else needs it.
- The table under "Mac and Windows parity" in the checkpoint document is the state on 2026-12-13. Replace it with the current state.
- `docs/research/patches/wlroots/` is an untracked folder from the abandoned WSL route. Confirm that nothing uses it and delete it.
- `CLAUDE.md` still describes the Wolf design that `docs/runtime-architecture.md` superseded. Shorten it to a pointer once the runtime design is final.
- Pull requests #25 (documents) and #26 (image) both edit `docs/runtime-architecture.md` and the Mesa patch README. Reconcile them before either merges. PR #25 must not be merged without the user's word.

### 6. Two encoders at once

The renderer's encode sequence number is shared by all encoders, on Windows and on the Mac. With two encoders, a ring fence can wait for the other encoder's newest frame, which is slower but not wrong. Give each encoder its own sequence only if a feature needs two streams from one guest.

### 7. Upstreaming

When the user says Gamer has settled, prepare the Mesa series, the renderer patches and the QEMU fence patch for their upstream projects. Do not send anything before then.
