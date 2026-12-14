# Candidate guest Mesa patches

Patches here are not built into any image. A patch moves to `../mesa/` only when it has been tested on both hosts, and moving it there starts a Mesa build (`.github/workflows/gamer-mesa.yml`), so `MESA_BUILD` in `runtime/image/Dockerfile` must be raised in the same commit.

To try one, copy it into a running guest as `/tmp/candidate-<name>.patch` and run `scripts/research/guest-bench/build-test-mesa.sh` there. It builds a virgl-only Mesa into `/opt/mesa-test`, and `LIBVA_DRIVERS_PATH=/opt/mesa-test/lib/dri` selects its VA-API driver.

| Patch | What it does | State |
|---|---|---|
| `0005-virgl-video-encode-fence.patch` | The virgl video driver returns the fence of an encode's submission, so `vaSyncBuffer` with a zero timeout reports whether the host has finished the frame. Without it the call always reports "done" and `vaMapBuffer` blocks. | Tested on Windows on 2026-12-14: Punktfunk's stream rose from about 58 to about 82 source frames per second, none mismatched. Not tested on the Mac. It does not reach native speed alone; see "Why the stream stops near 60 fps" in [gpu-substrate-checkpoint.md](../../gpu-substrate-checkpoint.md). It will change when video encode gets its own fence ring. |
