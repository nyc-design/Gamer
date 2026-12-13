# Gamer patches for TryOmarchy's Windows runtime (virglrenderer)

These patches apply on top of TryOmarchy's `runtime-v1-r31` virglrenderer series (patches 0001-0009 in `omacom/try-omarchy-windows/runtime-build/patches/virglrenderer/`). Gamer builds them itself until Gamer is settled; then they go upstream to TryOmarchy so Gamer can consume their runtime again (user decision, 2026-12-13).

- `0010` fixes a whole-VM freeze. When creating a Venus blob resource failed, the in-process render server replied without the fd count that the proxy always reads, so QEMU waited forever while holding its global lock.
- `0011` probes which host-visible memory types accept an imported Windows file mapping (`VK_EXT_external_memory_host`) and logs them. With `GAMER_VKR_HIDE_UNIMPORTABLE=1` it advertises the other types (on AMD, the device-local BAR heap) without host visibility, keeping type indices. Without this, the guest's asynchronous `vkAllocateMemory` succeeds, the host allocation fails, and the later map fails.
- `0012` writes Venus log messages to `GAMER_VKR_LOG_FILE` (the in-process server dropped them) and logs the resource-creation and host-memory-import failure paths.
- `0013` makes VA-API encode GPU-only. It copies the guest picture's GL plane textures through `WGL_NV_DX_interop2` into shared D3D11 textures, draws them into an NV12 texture, and feeds that to the asynchronous hardware Media Foundation encoder. It replaces WINQ's `glGetTexImage` readback, and a frame without GPU input fails.
- `0014` gives the encoder the guest's cropped frame size (1080p arrives padded to 1088 lines) and the guest's IDR period as its GOP, so the stream has the size and key frames the guest asked for.

Build: the fork `nyc-design/try-omarchy-windows`, branch `gamer/venus-map-fix`, adds these files and their hashes to `runtime-build/sources.lock.json`. Run its `Runtime` workflow with `renderer_only=true`; the artifact's `renderer-bin.zip` holds `libvirglrenderer-1.dll`, which replaces the one in the r31 portable runtime. Test builds are published as prereleases on the fork (`gamer-renderer-r31-g4` is the current one, with `0010`-`0014`). Encode is advertised to the guest only with `WINQ_VAAPI=1`.

Results are in `../../gpu-substrate-checkpoint.md`.
