# GPU substrate checkpoint (Windows guest)

This is the working checkpoint for choosing the Windows GPU substrate, meaning the GPU layer that the Linux guest sits on. Read it first after a context reset. Update it after every decisive experiment. Detailed results stay in [windows-linux-guest-2026-12.md](windows-linux-guest-2026-12.md) and [mac-linux-vm-2026-12.md](mac-linux-vm-2026-12.md).

## Requirements (fixed by the user)

- One Linux guest image on Mac, Linux and Windows hosts. The only build difference allowed is x86 versus ARM.
- Unmodified upstream Punktfunk: no fork, no patches.
- Hardware encode for every client, with no CPU copies of raw frames. A GPU-to-GPU copy is allowed.
- Emulators such as Dolphin run with the vkSlang shader layer at present.
- The Windows and Mac guests stay as close as possible.

## Known-good reference: Mac

The Mac guest runs on OmacVM's virtio-gpu device (virgl plus VideoToolbox patches) with Hyprland as the compositor. The user confirmed end-to-end streaming works. That guest has a normal Linux DRM device with real dma-bufs, which are the standard Linux handles for sharing GPU memory between processes.

## Candidate: WSL (current)

The guest is `gamer-arch` on WSL 3.0.5, with Mesa 26.3.2 plus patches 0001-0003. GL runs on d3d12, Vulkan runs on Dozen, and `/dev/dri/renderD128` is a vgem node with no display (KMS). GPU buffers in WSL are Windows resource handles (`anon_inode:dxgresource`), not dma-bufs.

The Punktfunk end-to-end test delivers 0 frames. Sway rejects Punktfunk's GBM buffers in `wlr_linux_dmabuf_v1.c:219`, because `drmPrimeFDToHandle` fails with EINVAL on these handles. An env-gated wlroots patch to skip that check (`patches/wlroots/`, unproven) did not change the error. On 2026-12-13 compositor patching stopped, at the user's request after advisor review, until the gates below settle the substrate.

## Gates

| Gate | Question | Mac | WSL | Windows virtio-gpu |
|---|---|---|---|---|
| A | Does Dolphin with vkSlang render on the guest's Vulkan driver? | Pass | In progress: layer builds and loads on Dozen; game not yet seen rendering | Pass: the user saw the scanlines on the tablet (2026-12-13) |
| B | Can one process allocate a GBM buffer the way Punktfunk does, another render into it through EGL, and the first hardware-encode it via VAAPI? | Pass (implied by e2e) | Not run | Pass (implied by e2e after Mesa 0004) |
| C | Does the encoder take the frame without a CPU copy of raw pixels? | Pass | Not run | Pass (D4.2: GPU-only route, no CPU fallback) |
| D | Could OmacVM's virtio-gpu host layer run with a Windows (D3D12) backend, and at what cost? | n/a | n/a | Yes, through TryOmarchy's WINQ runtime with Gamer's renderer patches `0010`–`0014` |
| E | Unmodified Punktfunk end-to-end stream that the user checks visually | Pass | Fail (0 frames) | The user confirmed the picture and the scanlines on the tablet after the Mesa fix. Controls and native parity still need verification. With `0015` the stream keeps up with 60 Hz content, but uncapped content reaches only 66–68 fps because of the encoder settings (see below). |

## Decision rules

- If gate A fails on WSL, WSL is out as the substrate. The sway outcome does not matter in that case.
- If gate B passes and only wlroots' PRIME check blocks, a narrow wlroots patch is justified. Prove first that sway loads the patched library.
- If gate B fails below the compositor, patching compositors cannot help. Weigh fixes at the Mesa level against gate D.
- The common compositor is chosen only after the substrate is proven. The Mac guest keeps Hyprland as the reference until then.

## Current experiment

Gate D (started 2026-12-13, after the user pointed out that the advisor's step-back advice had not been followed). WSL work is paused.

The Mac runtime is OmacVM's patched QEMU plus virglrenderer (Venus for Vulkan; a VA-API-to-VideoToolbox video backend, `virgl_video_vt.c`) plus KosmicKrisp (Vulkan on Metal). The Windows equivalent of that stack already exists as a public project: **WINQ-EMU** (github.com/cmspam/winq-emu, QEMU fork cmspam/winq-emu-qemu, virglrenderer fork winq-emu-virglrenderer). It is QEMU 11.0.0 on Windows using the Windows Hypervisor Platform (WHPX) as the accelerator, with virglrenderer 1.3.0 ported to Windows and Venus Vulkan forwarding to the host GPU's own Vulkan driver (`-device virtio-vga-gl,blob=on,hostmem=4G,venus=on`). It also has experimental VA-API *decode* through D3D11. It has no hardware *encode* backend. The guest would then run the same Mesa virtio-gpu and Venus drivers as the Mac guest.

Open questions for gate D: whether WINQ-EMU runs headless; whether a Wayland compositor (Hyprland) gets KMS from its virtio-gpu; what a Windows encode backend for virglrenderer's video protocol would take (D3D11/D3D12 video encode or Media Foundation, the counterpart of `virgl_video_vt.c`); and whether it needs the WHPX Windows feature enabled on the host.

### Code reading (2026-12-13, WINQ-EMU alpha10, released 2026-04-27)

- Host GL for vrend is ANGLE (GLES on D3D11) through QEMU's SDL display. Venus runs on the host's own Vulkan driver (AMD's, not Dozen) through a Win32 shim that maps fd handles to `OPAQUE_WIN32` handles. It also synthesizes `VK_EXT_external_memory_dma_buf` and `VK_EXT_image_drm_format_modifier`, so guest Wayland compositors and Zink can import buffers.
- `src/vrend/virgl_video_win32.c` (about 4,900 lines) decodes H.264, HEVC, VP9 and AV1 through D3D11 DXVA. It returns pictures to the guest through a CPU staging readback.
- Encode is scaffolded on a Media Foundation hardware encoder (MFT), takes its input through a `glGetTexImage` CPU readback, and does not work yet. The commit message records that hardware MFTs reject `SetInputType`.
- For comparison, OmacVM's `virgl-videotoolbox-encode.patch` GPU-blits the guest's NV12 plane textures into an IOSurface-backed `CVPixelBuffer` each frame, and falls back to a CPU readback only on failure. Gamer's Windows patch would do the same into a D3D11 NV12 texture on ANGLE's own D3D11 device.

### Gate D sub-gates (advisor, 2026-12-13)

| Sub-gate | Question | Status |
|---|---|---|
| D1 | Does a pinned, unmodified WINQ-EMU alpha10 boot an Arch guest under WHPX (TCG fallback disabled) with Venus on the AMD driver, virgl GL working, Hyprland running, and Dolphin with vkSlang rendering? Does it also run without a window? | Passes with the Gamer-built r31 renderer and `GAMER_VKR_HIDE_UNIMPORTABLE=1` (2026-12-13), pending the user's look at screenshots; stock alpha10 and r31 freeze. Window-less run not tested |
| D2 | Can a compositor-produced frame reach a virgl video resource on the host GPU without CPU copies? Check guest VA encode entrypoints, dma-buf import into VA, RGB-to-NV12 conversion on the GPU, and synchronization. Test with a diagnostic sink, separately from the encoder. | Not run |
| D3 | Can a standalone Windows program on this machine hardware-encode a D3D11 NV12 texture? Try AMD AMF first; Media Foundation is the vendor-neutral option. | Pass with Media Foundation (2026-12-13) |
| D4 | Can ANGLE's D3D11 device hand vrend's plane textures to the encoder with a GPU copy? | Pass: D4.1 standalone, D4.2 in the guest through virglrenderer (2026-12-13). vrend uses native WGL GL here, not ANGLE |
| D5 | Does the result meet the same guest-visible contract as the Mac: stock guest Mesa VA-API, hardware only, correct Annex B, IDR, feedback, colour, and sustained capture? | Not run |

Decision rule: write Gamer's Windows encode patch only after D1 shows rendering works and D2 shows a credible GPU-resident capture path. If D2 fails, fix resource sharing first, because changing the encoder API cannot help.

### D1 results (2026-12-13)

Setup: the WINQ-EMU alpha10 installer was unpacked with 7-Zip into `C:\Users\neil\gamer-shader-test\winq\dist`, not installed. The guest is the official `Arch-Linux-x86_64-basic.qcow2` (sha256 2313138f…, login arch/arch) resized to 40 GB, at `winq\vm\disk.qcow2`. QEMU ran with the release's `launch-vm.bat` options (`accel=whpx`, `-cpu host`, `virtio-vga-gl,blob=on,hostmem=4G,venus=on`, `-display sdl,gl=on`), 6 GB of RAM, 8 vCPUs and SSH on port 2223. Key login uses `winq\vmkey`. Scripts: `winq\d1-setup.sh`, `d1-desktop.sh` and `d1-dolphin.sh`, piped over SSH.

- WHPX started on this machine. The guest kernel is Arch `linux` 7.3.8 with stock Arch Mesa 26.3.1 and `vulkan-virtio`, and no Gamer patches.
- virtio-gpu features: `+virgl +edid +resource_blob +host_visible +context_init`, with 3 capsets. The guest has a KMS card (`/dev/dri/card1`) and a render node.
- Vulkan: `Virtio-GPU Venus (AMD Radeon(TM) Graphics)`, conformance 1.4.0.0. GL: `virgl (AMD Radeon(TM) Graphics)`, OpenGL 4.3 core.
- Hyprland 0.57.2 starts from tty1 autologin on `/dev/dri/card1` with DRM syncobj timelines. This is the compositor that cannot start on WSL. Hyprland 0.57 `hyprctl dispatch` takes Lua syntax.
- Dolphin 2609 (Arch package) runs as an XWayland client with the vkSlang layer inserted and its control socket started. Its warning, read by the user once fonts were installed (the basic image has none), is "Failed to create texture upload buffer". It appears with and without vkSlang, so the layer is not the cause.
- A standalone probe (`winq\vkmap.c`: create a Vulkan device, then allocate, map and write host-visible memory step by step, printing before each step) froze the whole VM twice. In the second run, with 4 GB guest RAM, `WINQ_DIAG=1` and nothing else running in the guest, not even the first step's line arrived. QEMU's CPU time stopped advancing, the guest stopped answering SSH, and `virglrenderer.log` recorded nothing past start-up. A third run with 3 GB RAM and `hostmem=1G` froze the same way. The freeze therefore happens at or before the first allocation. The host had only about 2.5-3.5 GB free and 15-16 GB committed of a 17.5 GB commit limit, so memory pressure has not been ruled out.
- WINQ-EMU's open issue #2 reports the same symptom on an RTX 3070 Ti host: running vkcube freezes the guest. The project is alpha, maintained by one developer, last released 2026-04-27.
- Killing a frozen VM loses guest writes that were not yet flushed, such as a package install, so run `sync` after setup steps.
- Not yet tested: running without a window, and sustained gameplay.

### Reassessment after D1: TryOmarchy (2026-12-13)

The D1 freeze may be caused by our setup rather than by virtio-gpu on Windows. We tested the stock alpha10 runtime on a host with WSL2 installed, which makes Windows a Hyper-V root partition. Both conditions have known fixes elsewhere, so the cause is not established.

- [omacom/try-omarchy-windows](https://github.com/omacom/try-omarchy-windows) (TryOmarchy, checked at a84df56, 2026-12-11) is the Omarchy team's maintained Windows app. It runs an Arch guest under QEMU + WHPX on a source-built WINQ-EMU runtime, `runtime-v1-r31` (`winq-emu-alpha10-portable.zip`, sha256 `c8207fc4…`, pinned in `guest-build/runtime.lock.json`). Its README reports validation on a physical AMD Windows 11 laptop.
- The runtime carries 34 QEMU patches and 9 virglrenderer patches in `runtime-build/patches/`. Three of the virglrenderer patches touch the Venus memory path that the vkmap probe exercises: 0002 imports Windows host memory for internal resources, 0003 preserves device-local resources until memory binding, and 0009 joins Venus workers without the workers lock.
- `docs/FINDINGS.md` lists traps: VBS/Memory Integrity or WSL2 turn Windows into a Hyper-V root, virtio-sound without `-audiodev` hangs, in-guest reboot or poweroff wedges WHPX, and early QMP can deadlock. `docs/WSL-GPU-EXPERIMENT.md` independently found that Hyprland cannot run on WSL.
- TryOmarchy's GPU launch arguments (`scripts/launch-omarchy.ps1`) match ours: `q35,accel=whpx`, `-cpu host`, `virtio-vga-gl,blob=on,hostmem=4G,venus=on`, `sdl,gl=on`. It adds `-no-reboot` and a serial log.
- Chainfire/omarchy-windows-hyperv-gpu binary-patches WINQ alpha10 for interrupt problems on Hyper-V-root hosts. TryOmarchy supersedes it.

Next experiment (advisor): run the same guest, arguments and vkmap probe on the r31 runtime, unpacked into its own folder and not installed. Use cold boots, a heartbeat over serial and SSH, and the order alpha10, r31, alpha10. If r31 passes, the runtime bundle is implicated, not necessarily one patch. If r31 fails, compare with TryOmarchy's own guest image and launch before blaming WHPX or changing host security settings. Record the last Vulkan call that succeeds.

First swap runs (2026-12-13, `winq\run-probe.ps1`, 4 GB RAM, `-snapshot`, `-no-reboot`): r31's QEMU and virglrenderer DLLs differ from alpha10's, while SDL2 and libepoxy are identical. On both r31 and alpha10, vkmap allocated, mapped, wrote and unmapped memory type 1 (host-visible and coherent) at 1, 16, 64 and 128 MiB, then produced no more output within 90 seconds. The earlier alpha10 freeze before the first line did not reproduce. The SSH heartbeat run beside the probe failed in both runs (connection refused), so it is not yet known whether the guest or only the probe stalled. Venus in the guest also lists two Dozen devices ("Microsoft Direct3D12 (AMD…)" and "Basic Render Driver") besides the AMD device, because the host Vulkan loader sees the Dozen ICD that WSL installed. An application could pick the wrong device.

Second r31 run, with `vkmap2.c` printing one line per Vulkan call: the AMD Venus device exposes heap 0 (2816 MiB, device-local), heap 1 (6361 MiB, system) and heap 2 (256 MiB, device-local, the BAR). Memory type 1 (heap 1, host-visible and coherent) passes every step up to 128 MiB. Memory type 2 (heap 2, device-local, host-visible and coherent) allocates successfully, and then `vkMapMemory` never returns. QEMU's CPU time stayed flat for 150 seconds. The serial heartbeat failed again because of shell quoting, so a stall of the whole guest is likely but not proven. Dolphin's upload buffer would use this kind of memory, so this may explain "Failed to create texture upload buffer". Venus can do deferred work at map time, so the blocking host call is not yet known.

Advisor's next steps: capture QEMU thread stacks during the hang; map 4 KiB of type 2 in a fresh process; test each host-visible type alone; test a type-1 staging buffer with a real transfer; restrict the QEMU process's Vulkan loader to the AMD ICD with `VK_DRIVER_FILES` as a control for Dozen; and search TryOmarchy's issues and upstream Venus for the same hang. A stopgap should change which memory type the application prefers, not hide type 2 from the driver.

Mac comparison (2026-12-13): OmacVM's runtime README says its build scripts and patches started from omacom/try-omarchy at 82927e9. try-omarchy (Mac, checked at 68742e9) builds virglrenderer with `-Dvideo=false`, and its `docs/vm-issues.md` lists guest Vulkan through Venus as future work. OmacVM has Venus with KosmicKrisp and VideoToolbox decode and encode. So OmacVM is the more advanced Mac path, and try-omarchy cannot contain a fix for the encode feedback bug.

Capture runs (2026-12-13, `run-probe.ps1` with a ttyS0 heartbeat, the QEMU monitor on TCP 4445 and a minidump when the heartbeat goes stale):

- Memory type 2, 4 KiB, fresh process: the guest froze. QEMU's monitor stopped answering, so QEMU's main loop was blocked, not just the guest. This is the same signature as TryOmarchy issue #407, where the main loop waited on the Venus render server while holding QEMU's global lock. #407 was a deadlock at Vulkan context teardown, fixed by patch 0009, which r31 already carries, so this hang is probably a different bug. The last line received was `vkCreateDevice 0`. Output written just before a freeze can be lost with the guest's network, so the hang may be in the type 2 allocation or map rather than in device creation.
- Same test with QEMU limited to the AMD Vulkan driver (`VK_DRIVER_FILES`) and no implicit layers (the host has Steam's overlay and Fossilize layers registered): identical freeze. The Dozen devices and the Steam layers are therefore not the cause.
- Minidumps of the stalled QEMU are in `winq\qemu-r31-t2-4k.dmp` and `winq\qemu-r31-amdonly.dmp`. `winq\dumpstacks.py` lists their stacks with export and COFF symbols, without a debugger.

Root cause of the freeze (stacks plus source, 2026-12-13): a QEMU thread is in `virgl_renderer_resource_create_blob` → `proxy_context_get_blob` → `proxy_socket_receive_reply_with_fds`, blocked in `recv`. The context's render worker is idle in `server_worker_transfer`, waiting for the next command. The cause is a protocol mismatch in the Windows in-process render server (`src/proxy/proxy_server.c`, case `RENDER_CONTEXT_OP_CREATE_RESOURCE`). When `vkr_renderer_create_resource` fails, the worker replies with `server_send_reply`, which sends only the reply struct. The proxy's `proxy_socket_receive_reply_with_fds` then waits for a 4-byte fd count that never comes. The waiting thread holds QEMU's global lock, so the whole VM stops. r31's patch 0009 keeps the same failure path, so TryOmarchy has this bug too.

There are therefore two bugs:

1. The hang: the failure reply must also send an fd count of 0 (`server_send_reply_with_fds(..., NULL, 0)` in alpha10, the equivalent helper in r31). The guest would then get an error instead of a frozen VM.
2. The trigger: `vkr_renderer_create_resource` fails to export a blob for device-local host-visible (BAR) memory on this AMD Windows host. Fixing bug 1 alone would turn Dolphin's freeze into an allocation failure, so bug 2 is the one that matters for Dolphin.

### Gamer-built runtime fix (2026-12-13)

The user decided that Gamer builds TryOmarchy's runtime with its own fixes until Gamer is settled, and upstreams them afterwards. The patches are in `patches/winq-virglrenderer/` (see its README for the build). They are built by the fork `nyc-design/try-omarchy-windows`, branch `gamer/venus-map-fix`, with the `Runtime` workflow in renderer-only mode. On the test PC, `winq\r31g` is the r31 runtime with the rebuilt `libvirglrenderer-1.dll` (release `gamer-renderer-r31-g2`).

Results on the AMD Windows PC, with the same Arch disk under `-snapshot`:

- Patch 0010 alone (memory type 2, 4 KiB): `vkMapMemory` returns `VK_ERROR_MEMORY_MAP_FAILED` (-5) and the VM keeps running. The freeze is fixed.
- The Venus log (patch 0012) shows the mechanism. AMD's `vkGetMemoryHostPointerPropertiesEXT` reports types 1, 3, 5, 7, 9, 11, 13 and 15 (system heap) as importable and the BAR types 2, 6, 10 and 14 as not importable. The host's `vkAllocateMemory` for type 2 fails with `VK_ERROR_INVALID_EXTERNAL_HANDLE`, the guest's asynchronous allocation has already returned success, and the later blob creation finds no memory.
- With `GAMER_VKR_HIDE_UNIMPORTABLE=1` (patch 0011), the guest sees types 2, 6, 10 and 14 as device-local only. vkmap allocates, maps, writes and frees every remaining host-visible type at 1 to 128 MiB.
- Dolphin 2609 then boots the 240p test suite on Vulkan (window title "Dolphin 2609 | JIT64 SC | Vulkan | HLE"), with and without vkSlang. With vkSlang, its log shows `scanline.slangp` compiled and processing Dolphin's swapchains. Screenshots for the user are in `winq\shots\g2-dolphin-nolayer` and `winq\shots\g2-dolphin-layer`. Not yet checked: the picture itself, frame rate, sustained play.
- Cost: guest uploads go through system memory instead of the 256 MiB BAR. The BAR is a small share of memory on this APU, but a discrete GPU may lose more.
- `vulkaninfo` ends with "vkDestroyDevice resulted in CS error" in the Venus log. This was not investigated.

D1 on Windows therefore passes with the Gamer-built runtime and `GAMER_VKR_HIDE_UNIMPORTABLE=1`, pending the user's look at the screenshots.

### Video encode baseline on Windows (2026-12-13)

Without `WINQ_VAAPI`, the guest's `vainfo` lists only `VAProfileNone`, so there is no hardware encode at all. With `WINQ_VAAPI=1`, the runtime advertises H.264 Constrained Baseline, Main and High and HEVC Main and Main10, each as both decode (VLD) and encode (EncSlice), plus VP9 decode. The Venus log line "fill_caps advertised 16 profiles" confirms the source.

The advertised encode does not work. `guest-encode.sh` runs `ffmpeg -c:v h264_vaapi` for 120 frames and produced 0 bytes. The renderer log shows "input enum empty, hand-constructing NV12 type" followed by "SetInputType failed 0xc00d6d77", so WINQ's Media Foundation encoder scaffold fails at setup. The error code 0xC00D6D77 is `MF_E_TRANSFORM_ASYNC_LOCKED`. Hardware encoders in Media Foundation (Windows' built-in media framework, which wraps AMD's, NVIDIA's and Intel's encoders) are asynchronous and must be unlocked with `MF_TRANSFORM_ASYNC_UNLOCK` before their types are set, so the scaffold most likely skipped that step. The scaffold also reads frames back to the CPU, which Gamer does not allow, so the scaffold itself is not worth keeping. Media Foundation remains the preferred encoder API.

Next (advisor, gate D3): a standalone Windows probe that encodes 120 frames of H.264 through a Media Foundation hardware encoder bound to a D3D11 device, from NV12 textures made on the GPU, built in the fork's CI. Media Foundation is vendor-neutral and is the Windows counterpart of VideoToolbox, which OmacVM uses on Mac. AMD's AMF SDK is the fallback only if the Media Foundation encoder cannot take D3D11 input or cannot be controlled well enough. A passing probe shows that Gamer's code keeps frames on the GPU. It does not show that the driver makes no internal copies. If the probe passes, gate D4 joins it to the renderer's video planes through GL and D3D11 interop. Gamer's launcher keeps `WINQ_VAAPI` off until a working backend exists, so the guest never advertises encode that fails.

### Gates D3 and D4.1 on Windows (2026-12-13)

Both probes live in the fork `nyc-design/try-omarchy-windows`, branch `gamer/mf-encode-probe`, folder `gamer-probes/mf-encode`. The `Gamer probes` workflow builds them with MSVC and publishes `mf_encode_probe.exe` and `check_pattern.py` as a prerelease named `gamer-probe-N`. On the test PC they run from `winq\d3`.

D3 passes. `mf_encode_probe.exe out.h264 1280 720 60 vp` finds AMD's hardware encoder (`AMDh264Encoder`, asynchronous, D3D11-aware) on the D3D11 adapter. It unlocks the encoder, feeds it 120 NV12 textures made by the D3D11 video processor, and forces a key frame at frame 60. All 120 frames come back, at 190 frames a second for 720p. ffprobe reports H.264 Main, 1280x720, no B-frames and I-frames at frames 0 and 60.

D4.1 passes. The "gl" sources take the frame the way virglrenderer holds it: as two GL textures, one for the Y plane and one for the interleaved UV plane, rendered by a native WGL context. GL copies them into D3D11 textures that both APIs share. D3D11 then draws them into the two planes of an NV12 texture for the same encoder, and no pixel reaches the CPU. `check_pattern.py` decodes the stream and checks every frame for the background level, the moving bar, a marker that must stay at the top, and the two chroma halves. AMD's GL driver (26.12.1) reports the device LUID that matches the D3D11 adapter. It offers `GL_EXT_memory_object_win32`, `GL_EXT_semaphore_win32` and `WGL_NV_DX_interop2`, but not `GL_EXT_win32_keyed_mutex`.

| Sharing route | Result |
|---|---|
| `WGL_NV_DX_interop2` (source `gldx`) | Pass at 720p60 and 1080p60. GL copy and sync about 1.0 to 1.3 ms a frame, D3D11 plane draw 0.5 to 0.9 ms. |
| `GL_EXT_memory_object_win32`, KMT handle (`glkmt`) | Pass at 720p60. |
| `GL_EXT_memory_object_win32`, NT handle (`gl`) | Fails. The AMD GL driver faults inside `atio6axx.dll` while importing the texture, and the process dies shortly afterwards. |

The probes wait for each frame's GPU work to finish before handing the frame on. A pipelined version, as on the Mac, is part of the renderer integration. The probe releases the GL context while it creates the encoder. That was added while chasing the NT-handle crash, and it is not known to be needed.

### Gate D4.2: guest VA-API encode on Windows (2026-12-13)

Gamer's renderer patches `0013` and `0014` (in `patches/winq-virglrenderer/`) replace WINQ's CPU readback with the D4.1 route inside virglrenderer. The guest's two GL plane textures are copied through `WGL_NV_DX_interop2` into shared D3D11 textures, drawn into an NV12 texture, and handed to AMD's asynchronous Media Foundation encoder. A frame with no GPU input fails, because there is no CPU fallback. The encode is still synchronous, with one frame in flight.

The test is `guest-encode.sh` in the Windows test folder, run by `run-probe.ps1` with `WINQ_VAAPI=1` on the `gamer-renderer-r31-g4` build. The guest's ffmpeg encodes 300 frames of `testsrc2` at 60 fps through `h264_vaapi` (CBR 8 Mbit/s, GOP 60, no B-frames). The script checks each stream with ffprobe, counts IDR slices, decodes it in software, and compares it with the same source by PSNR.

D4.2 passes. Both sizes give 300 frames of H.264 Main, with IDR frames at 0, 60, 120, 180 and 240. 720p averages 44.7 dB and 1080p averages 40.4 dB, with the worst 1080p frame at 39.0 dB. The 1080p stream decodes as 1920x1080. The host log shows the hardware encoder (`async=1 d3d11_aware=1`), the interop route, and matching D3D11 and GL adapter LUIDs. The first build (`g3`, patch `0013` alone) gave key frames every 30 frames and a 1920x1088 stream, because WINQ's encoder ignored the guest's GOP and cropping; `0014` fixes both.

### Gate E: Punktfunk end to end on Windows (2026-12-13)

Unmodified Punktfunk (`main` at `348fb290`, as on the Mac) is built in the guest. It captures Hyprland's `PF-0` output as a dma-buf and encodes it through Mesa's `virtio_gpu` VA-API driver, so frames reach the host Media Foundation encoder through the D4.2 route. The client is Punktfunk's unmodified headless reference client `punktfunk-probe`. The fork's `gamer-pf-probe` workflow builds the Windows version.

**The original test measured transport, not a usable picture.** The tablet showed green. Independent decoding of frames 300 and 650 from the earlier H.264 recordings also found zero luma and chroma. The probe's mismatch counter did not detect this. The following rates and timings describe a broken stream and are not performance baselines.

The tested path is the launcher in [`scripts/research/windows-guest/`](../../scripts/research/windows-guest/README.md). `gamer-launch.ps1` boots the guest with QEMU forwarding UDP 9777 from the PC's wired address, and `guest-pfserve.sh` serves Punktfunk and starts Dolphin with vkSlang for each session. `soak.ps1` ran it from a cold boot with Dolphin and a spinning `vkcube` as moving content. The client was `punktfunk-probe.exe` on the same Windows PC, connecting to the wired address.

| Run | Frames | Rate | Capture to received, p50 / p95 |
|---|---|---|---|
| 180 s at 720p60 | 10171, 0 mismatched | about 56 fps | 9.8 ms / 15.2 ms |
| Reconnect 1, 20 s | 1046, 0 mismatched | about 52 fps | 11.4 ms / 15.0 ms |
| Reconnect 2, 20 s | 1051, 0 mismatched | about 52 fps | 11.7 ms / 14.1 ms |

Audio arrived in every run. In a later run the probe split its figure into host capture-to-sent p50 9.8 ms, of which encode was 7.2 ms, and network p50 4.4 ms. The latency is the probe's own estimate. The probe corrects for the guest clock, which runs about 350 ms apart from Windows (`hyperv_clocksource_tsc_page`), but that correction has not been checked independently. Decode, display and input are not included, so glass-to-glass latency is still unmeasured. Capture attached after about 10 s on the first session and about 2 s on later sessions. This did not establish time to first usable picture.

`gamer-launch.ps1 -Stop` during an active stream ended the session, and the guest powered off; the launcher exited 11–17 s later in two runs. The soak found three launcher bugs, now fixed. The serve script started before Hyprland's Wayland socket existed, so Dolphin and vkcube failed on a cold boot. A PIN from the previous boot could be printed. Dolphin ignores SIGTERM, which left two Dolphins after a reconnect, so the script now kills it after 5 s.

### Green output and native parity (2026-12-13)

The tablet used HEVC, but both H.264 and HEVC failed without a client or network. The D4.2 NV12 upload bypassed the failing operation: Punktfunk gives the encoder packed BGRA, which needs GPU conversion to NV12. In the Windows guest, FFmpeg's `format=bgra,hwupload,scale_vaapi=format=nv12` produced 30 all-zero decoded frames per codec with stock Mesa 26.3.1 and again with patch 0001 alone.

The Mac and Windows renderers handle shader constants differently. OmacVM's `virgl-const-buffer0-resource.patch` handles constants bound as a buffer in slot zero. The Windows renderer did not supply the matrix that way. With the matrix unchanged, sending the constants inline restored both codecs. Shared Mesa patch 0004 uses Gallium's `pipe_upload_constant_buffer0` so virgl sends the matrix inline and other drivers can request a real buffer. Only shader parameters change; no raw frames return to the CPU for conversion. This does not fix other users of buffer-backed slot zero.

The [decoded color bar check](../../scripts/research/windows-guest/check-csc.sh) rejected stock Mesa (6.01 dB). With 0001 and 0004 the worst of 60 frames was 47.50 dB for H.264 and 47.54 dB for HEVC at 720p. A separate moving `testsrc2` check averaged 35.76 and 35.86 dB respectively. HEVC color bars also decoded at both tablet sizes: 30 frames each at 2400×1504 and 2560×1440, averaging 47.50 and 47.56 dB. The requested 165 Hz was metadata, not measured throughput. These are synthetic conversion checks, not a pass for captured dma-bufs. See the subsequent Punktfunk recordings below.

**Acceptance is parity with native Windows on the same hardware**, not a fixed fps. Compare the same game, scene, shader, output mode, codec, bitrate, wired network and client. Measure native and guest game frame times (including slow frames), stream cadence, capture, encode, input-to-display latency, picture quality and resource use. Compare each against its own unstreamed baseline. The tablet reported 26.7 ms host time. Two guest log samples at a requested 165 Hz showed 33 and 40 source fps and roughly 17 ms median encode-chain time. These samples do not isolate the cost of virtualization. In `gamer_encode_async`, the renderer waits for output before returning from each submission despite the asynchronous Media Foundation interface. Compare against OmacVM's `virgl-videotoolbox-encode-async.patch` before changing scheduling.

### Patched Windows stream checkpoint (2026-12-13)

After restarting with `gamer-launch.ps1 -Tag csc4`, `/proc/<punktfunk-host PID>/maps` showed `~/gate-csc/candidate/lib/dri/libgallium_drv_video.so`. The Windows probe received Dolphin sessions via the wired address on the same PC. FFmpeg decoded the saved H.264 and HEVC streams without errors. Sampling every 30th frame showed varying luma and chroma, unlike the all-zero originals. This rules out the earlier constant green output for those recordings, not tablet decoding or input issues.

| Recording under `winq/pfprobe` | Frames / requested duration | Host median / p95 (ms) | Queue / encode medians (ms) |
|---|---:|---:|---:|
| `csc4-hevc.hevc` (720p60) | 618 / 22 s | 51.35 / 90.85 | 21.70 / 24.87 |
| `csc4-h264.h264` (720p60) | 710 / 22 s | 40.19 / 91.74 | 18.07 / 24.28 |
| `csc4-load.hevc` (720p60) | 1636 / 30 s | 11.20 / 14.24 | 2.34 / 7.57 |
| `csc4-1440.hevc` (1440p165) | 1401 / 30 s | 35.81 / 49.40 | 15.33 / 18.31 |

Sunshine used 62–63% of the video engine and 59–69% of 3D in two samples **after** the first two streams. The user disconnected Apollo. No Sunshine engine activity appeared in the later 1440p sample. All 55 and 47 sampled frames in the later recordings respectively had nonzero peak luma. The native `d3/mf_encode_probe.exe` H.264 `vp` test (120 frames) changed from 72.5/62.5/41.9 to 156.6/102.5/59.4 fps at 720p/1440p/4K. These were not controlled concurrent measurements. The native probe neither runs the game nor matches the HEVC stream, so these numbers do not measure the virtualization penalty.

The user confirmed the picture on a RedMagic Astra and reported 43 fps over HEVC at 2400×1504, 165 Hz. Hyprland reported scale 2.1333 and Dolphin presented at 1125×705. vkSlang reported that `scanline.slangp` was active, but the launcher omitted the Mac test's `VKSLANG_SOURCE_RES=320x240`. The live `set_source` command changed the shader input from 1125×705 to 320×240 without changing the output size. The launcher now matches that setting for this test ROM. Visual confirmation of the effect is separate from verifying the input size.

Over 60 seconds after that change, 31 vkSlang samples showed a median 59.84 presents/s. Eleven Punktfunk cadence log entries reported 41–44 source fps and a median of 16.45 ms for the reported encode-chain medians. PipeWire reported a 23.09 ms frame period (about 43 fps). The shortfall is visible before tablet decode. This does not distinguish compositor cost from encoder backpressure. The 165 Hz request is not evidence that this game produces 165 distinct frames.

Next, compare 60 Hz with 165 Hz at the same 2400×1504 resolution, then compare native Windows and guest with the same workload and no competing stream. Record per-process engine use throughout. Separate capture cadence from the renderer's blocking wait before changing scheduling. The Mac throughput run used uncapped Dolphin; do not compare that directly with the current test.

### Why the Windows stream stops at about 43 fps (2026-12-13)

The measurements below were taken during the user's live tablet session (HEVC, 2400×1504 at 165 Hz, Punktfunk source about 44 fps, encode chain median about 17 ms against a 22.8 ms frame budget). Apollo was idle.

- **The encoder is not the limit.** `mf_encode_probe` (fork branch `gamer/mf-encode-probe`, release `gamer-probe-9`, now with `GAMER_CODEC=hevc`, `GAMER_FRAMES` and `GAMER_MAX_INFLIGHT`) encoded 300 HEVC frames at 2400×1504 natively at 78–80 fps, with a submit-to-output median of 11.8 ms, while the guest stream was running. Allowing 1, 2, 4 or unlimited frames in flight changed nothing, because AMD's encoder asks for one input at a time.
- **The GPU is not saturated.** Over 10 s, QEMU used 51% of the 3D engine and 27% of the video engine.
- **QEMU's main thread is.** The thread that started with the process (the main loop) used about 80% of a core. The renderer's `gamer_encode_async` spun there for each frame's output (12–17 ms), and the same thread runs all of the guest's GL work, including Hyprland's compositing and the capture copies.

OmacVM recorded the same problem on the Mac, with the main loop 93% busy and the display at 12 fps, and fixed it with `virgl-videotoolbox-encode-async.patch`. The advisor agreed that this justifies porting that design to Windows before running the 60 Hz versus 165 Hz and capture-only tests. Renderer patch `0015` (see [the patch README](patches/winq-virglrenderer/README.md)) is that port, and it keeps the Mac and Windows renderers structurally alike.

The next step is to build `0015` (fork `Runtime` workflow, `renderer_only=true`), place its `libvirglrenderer-1.dll` in a copy of `winq\r31g4\rt\bin` (for example `r31g5`), and restart QEMU with `gamer-launch.ps1 -Runtime r31g5`. Then repeat the tablet session and check these against the figures above:

- the main thread's CPU use,
- the renderer log's 300-frame timing line,
- Punktfunk's `src_fps` and encode-chain time,
- the picture, which the user checks.

`GAMER_ENCODE_SYNC=1` restores the old behaviour for an A/B comparison. Only after this should the native Windows comparison and the 60 Hz versus 165 Hz test run.

#### First result with `0015` (2026-12-13)

The fork's `Runtime` run 49142973504 built `0015`, published as prerelease `gamer-renderer-r31-g5`. QEMU ran from `winq\r31g5` (`gamer-launch.ps1 -Runtime r31g5 -Tag async1`). The client was the Windows `punktfunk-probe`, not the tablet, for 40 s at HEVC 2400×1504, 165 Hz. Dolphin ran the 240p test ROM with vkSlang during the session (`serve.log` reports `dolphin=1` while the session was open).

- QEMU's main thread fell from about 80% to about 31% of a core. The GPU's video engine was 36% busy and its 3D engine 44%.
- The renderer's 300-frame line reported 1.1–1.9 ms per frame on the renderer thread, a mean MFT time of about 9 ms, and at most one frame in flight. There were no stuck or failed encodes.
- The probe received 2,069 frames with no mismatches, about 52 fps including start-up. Host-side latency was p50 17.0 ms and p95 27.3 ms, against 35.8 ms p50 before (at 1440p). Encode p50 was 13.5 ms and capture-to-received p50 was 20.1 ms.
- Punktfunk's steady state was `src_fps` 59–61 with encode-chain medians of 13.3–13.6 ms (p90 about 15 ms). Punktfunk still logged "encode behind cadence" against a 16.5 ms budget.

So `0015` removed the main-loop stall, and the stream now carries every frame the game draws. The test ROM runs at 60 Hz, and Hyprland only produces a new frame when something on screen changes, so 60 fps is the content's rate rather than a pipeline limit. This test therefore does not show how far the pipeline can go above 60. A 165 fps stream needs about 6 ms per frame, and the native encoder probe managed only 78–80 fps at this size with one frame in flight. The user has not yet checked this build's picture on the tablet.

#### 165 Hz with uncapped content: the encoder is the limit (2026-12-13)

The same session was repeated with `vkcube` running beside Dolphin, so the screen changes on every 165 Hz refresh (`winq\hzrun.ps1 -Tag hz165`, 40 s, Windows `punktfunk-probe`).

- Punktfunk's `src_fps` rose only to 66–68. Its encode-chain median was 14.6–15.3 ms (p90 about 17–18 ms) against a 15 ms budget.
- The probe received 2,246 frames with no mismatches. Encode p50 was 15.1 ms, and frames waited for the encoder: queue p50 18.5 ms, p95 27.2 ms. Host-side latency was therefore p50 35.4 ms and p95 44.9 ms, and capture-to-received was p50 42.2 ms.
- QEMU used about 4 cores in total (vCPUs included). The GPU's 3D engine was 62% busy and its video engine 40%.

The guest can produce frames faster than they are encoded, and the encoder handles one frame at a time, so frames queue and latency grows. The encoder settings, not the hardware, set that rate. FFmpeg 7.1.1 on the same PC encoded 2400×1504 NV12 at 161 fps with `hevc_mf` (Media Foundation, default settings) and at 190–205 fps with AMD's own AMF API (`hevc_amf` and `h264_amf`, `-usage ultralowlatency` or `lowlatency`, frames uploaded to D3D11 first). Gamer's probe and renderer both set `MF_LOW_LATENCY` and `CODECAPI_AVLowLatencyMode`. In that mode AMD's Media Foundation encoder asks for one input at a time and reaches only 78–80 fps at this size. FFmpeg's `hevc_mf` does not set low-latency mode, so its 161 fps probably comes from keeping several frames in the encoder, which costs latency. Apollo and Sunshine encode through AMF on AMD, so a native Windows stream on this PC uses AMF too.

Native parity on AMD (this PC and the Legion Go) therefore probably needs the renderer to encode through AMF, fed with the same D3D11 texture that `0013` already produces. Media Foundation would stay as the fallback for other vendors. Before writing that backend, two measurements are needed: AMF's per-frame latency at this size in ultra-low-latency mode, and native Apollo's frame rate and host processing latency at the same mode, read from the client's statistics overlay.

#### Native encoder baseline on the desktop (2026-12-13)

`encode_latency_probe.exe` (fork branch `gamer/mf-encode-probe`, release `gamer-probe-13`, AMF headers v1.5.3) encodes the same moving, detailed D3D11 NV12 frames through either AMD AMF or Media Foundation and times each frame from just before rendering to the moment its bitstream comes back. `GAMER_PACE=1` submits one frame per 1/165 s, and `GAMER_DEPTH` sets how many frames may be inside the encoder at once. `winq\encbase.ps1` runs the set below and samples the probe's GPU engine use. All runs were HEVC at 2400×1504 (H.264 where noted), 1,200 frames, 40 Mbit/s CBR, with the guest running but not streaming. The PC's AMF runtime is 1.4.31.

| Run | fps | Latency p50 / p99 (ms) | Video engine | 3D engine | CPU (% of a core) |
|---|---|---|---|---|---|
| AMF, ultra-low-latency, depth 1, unpaced | 120 | 8.2 / 10.3 | 60% | 23% | 7 |
| AMF, depth 1, paced at 165 | 121 | 8.2 / 10.3 | 61% | 24% | 9 |
| AMF, depth 2, unpaced | 203 | 9.8 / 11.7 | 100% | 44% | 12 |
| **AMF, depth 2, paced at 165** | **165** | **8.2 / 10.1** | not sampled | not sampled | 16 |
| AMF H.264, depth 1, paced at 165 | 128 | 7.7 / 10.3 | 59% | 26% | 9 |
| Media Foundation, low latency (renderer settings), depth 1 | 106 | 9.4 / 11.4 | 65% | 21% | 9 |
| Media Foundation, low latency, depth 2 | no output: the encoder never asks for a second frame | | | | |
| Media Foundation, low latency off, depth 3 | 165 | 18.1 / 20.0 | 100% | 37% | 15 |

One frame of this size takes about 8 ms in AMD's encoder, so no backend reaches 165 fps with one frame at a time. AMF with two frames in flight reaches 165 fps paced and keeps each frame's latency at 8.2 ms. Media Foundation either takes one frame at a time in low-latency mode (106 fps) or doubles the latency when it may queue frames. Media Foundation also overshot the 40 Mbit/s target (77–120 Mbit/s), while AMF held 28–47 Mbit/s.

The native target for the guest's encode stage on this desktop is therefore 165 fps at about 8 ms per frame (p99 about 10 ms), using AMF with two frames in flight. The guest currently reaches 66–68 fps with Punktfunk's encode stage at 15 ms. Two gaps add up to that. First, Media Foundation is slower than AMF and cannot overlap frames in low-latency mode. Second, the guest path adds about 5–6 ms per frame on top of Media Foundation's native 9.4 ms; the renderer itself logged a mean MFT time of about 9 ms during the stream.

#### Encoder backend policy and order of work (2026-12-13)

The user pointed out that an AMF backend would be specific to AMD, which conflicts with one runtime that works on every host. The policy that follows from that concern is below.

- The guest contract is VA-API through `virtio-gpu` on every host. The guest image never knows which host encoder serves it.
- The host side already differs per OS: VideoToolbox on the Mac, VA-API on Linux, Media Foundation on Windows. Media Foundation stays the Windows baseline because Windows ships it for AMD, NVIDIA and Intel GPUs.
- AMF is not required and is not being built now. The table above shows that AMF is faster on this desktop, but it does not show that Media Foundation cannot reach native. A vendor backend would only ever be an optional host-side choice, selected by probing what the host offers, with Media Foundation as the fallback.
- If Media Foundation proves insufficient, Direct3D 12 Video Encode is evaluated before AMF, because Direct3D 12 Video Encode also covers all three GPU vendors.

The comparison above has known weaknesses. Subtracting the renderer's mean Media Foundation time from Punktfunk's median encode time is not a valid per-frame measurement. Media Foundation's bitrate overshoot means the two encoders did different amounts of work. The content was synthetic, each run lasted about 10 seconds, and the desktop is not the Legion Go.

The order of work after the first draft of the production guest image (`runtime/image/` on branch `runtime/guest-image`) is:

1. Trace single frames by ID through the whole path from the guest's VA-API call to the host's bitstream, to find where the guest path adds time and whether the guest submits only one frame at a time.
2. Run a bounded sweep of Media Foundation settings: the two low-latency flags, rate control mode, quality versus speed, and B-frames.
3. Compare with native Apollo streaming only after per-frame latency, throughput and resource use match the native encoder.
4. Evaluate Direct3D 12 Video Encode, then AMF, only if Media Foundation is still short.

#### First stream from the production guest image (2026-12-13)

Draft 5 of the guest image (`runtime/image/` on branch `runtime/guest-image`, pull request #26, prerelease `gamer-image-draft-5`) booted unmodified on the `r31g5` runtime and streamed to the probe. `runtime/image/README.md` has the functional results. The numbers below come from `image-stream.ps1`: HEVC at 2400×1504 and 165 Hz for 40 seconds, with `vkcube` as the only content.

| Run | Frames received | `src_fps` | Encode p50 / p95 (ms) | Queue p50 (ms) | Host p50 (ms) | QEMU CPU | 3D engine | Video engine |
|---|---|---|---|---|---|---|---|---|
| `vkcube`, default present mode | 2,104 | 59–60 | 16.4 / 19.9 | 16.4 | 34.8 | 2.9 cores | 71% | 37% |
| `vkcube --present_mode 0` (no vertical sync) | 1,911 | 58–60 | 16.6 / 19.8 | 16.8 | not kept | 2.9 cores | 73% | 37% |

Three things follow from these runs, and each is weaker than a conclusion.

- The image is in the same range as the hand-built guest (66–68 fps, 15.1 ms encode), but the two are not shown to be equal. The content differed, and each guest had one or two runs. A fair comparison needs the same content and several alternating runs.
- The rate is not a 60 Hz cap. Punktfunk's `budget_us` moved between 16.6 and 17.2 ms with the measured rate, turning off vertical sync changed nothing, and each frame waited about one encode time in the queue. So frames are encoded one at a time and the rate is one divided by the encode time.
- QEMU used 71–73% of the GPU's 3D engine during the stream. The native encoder runs used 23–44%. Rendering, composition and colour conversion in the guest may therefore be slowing the encoder on the shared GPU. Frame tracing has to separate that from time spent in the guest-to-host path.

The desktop has one GPU: the integrated Radeon of a Ryzen 7 5800H. QEMU's rendering, the guest's encode and the native encoder baseline therefore all ran on the same adapter. Apollo was running, and it used no GPU when sampled between the two runs.

For the immediate comparison, the matched native control is Media Foundation in low-latency mode (106 fps at 9.4 ms), because the guest uses Media Foundation with one frame at a time. AMF with two frames in flight (165 fps at 8.2 ms) is the product target, not a like-for-like control.

#### Why the stream stops near 60 fps: one frame in flight (2026-12-14)

Measured on the guest image (PR 26) on both hosts, at 2400×1504 HEVC and 20 Mbit/s. The scripts are in `scripts/research/guest-bench/` on the `runtime/guest-image` branch.

| Measurement | Windows guest | Mac guest | Native on the same machine |
|---|---|---|---|
| Render only: vkcube on a 165 Hz Hyprland headless output, one frame per refresh | about 140 fps | about 158 fps | not measured |
| Render only: vkcube uncapped, same output | 369 fps | 748 fps | not measured |
| Encode only, one frame in flight (ffmpeg `hevc_vaapi`, the same GPU surface encoded again and again) | 80 fps | 127 fps | Windows Media Foundation low latency: 106 fps |
| Encode only, two frames in flight | 148 fps | 217 fps | Mac VideoToolbox through ffmpeg: 211 fps |
| Encode only, four frames in flight | 155 fps | 216 fps | Windows AMF, two in flight: 165 fps |
| Real Punktfunk stream, source frames per second | 52–61 | not streamed | |

Rendering is not the limit, and neither is the encoder's throughput. With two frames in flight both guests encode about as fast as the native encoder on the same machine. The stream is slow because only one frame is ever in flight.

**Cause.** Punktfunk notices that encoding cannot keep the cadence and switches to "pipelined retrieve". In that mode it probes the encoder with `vaSyncBuffer` and a zero timeout, and submits the next frame while the previous one is still encoding. A libva trace (`LIBVA_TRACE`) of Punktfunk during a stream showed that probe returning at once and the thread then blocking about 13 ms per frame, 76% of its time. Mesa's virgl video driver gives the VA-API layer no fence for an encode (`virgl_video_end_frame` sets no `out_fence`, and the codec has no `fence_wait`). So `vaSyncBuffer` reports "done" immediately, and the real wait happens in `vaMapBuffer`, where it cannot be skipped.

**First fix, tested.** A 25-line Mesa patch makes `end_frame` return the fence of its submission and sets `fence_wait` and `destroy_fence` (`docs/research/patches/mesa-candidates/0005-virgl-video-encode-fence.patch` on the `runtime/guest-image` branch). It was built inside the running Windows guest with `scripts/research/guest-bench/build-test-mesa.sh` and loaded through `LIBVA_DRIVERS_PATH`. The probe stopped blocking, and the stream's source rate rose from about 58 to about 82 frames per second with no mismatched frames.

**Second blocker, not fixed.** With the patch, the wait moved to the colour conversion of the next frame. Punktfunk converts each captured RGB frame to NV12 with a VA-API video-processing pass and then calls `vaSyncSurface`, which waits on the fence of that pass. `strace` showed the encode thread in `poll` on a sync file for 10 to 11 ms per frame. The conversion itself is fast. Its fence is late because our host renderer holds every fence created after an encode was queued until that encode has finished (the Windows change "finish Windows encodes beside QEMU's main loop", modelled on OmacVM's asynchronous VideoToolbox patch).

The host has to hold them. All virgl contexts in the guest share one fence timeline: the guest kernel and QEMU both treat a signalled fence as signalling every earlier fence. If a later fence were let through, the guest would read the encode's result before it existed. The cost is that every fence wait in the guest queues behind the encode in flight, including the compositor's and the game's, not only Punktfunk's.

**Direction.** Give video encode its own fence timeline. virtio-gpu already has per-context fence rings, which Venus uses. The guest's virgl driver would create its context with a second ring and submit `end_frame` on it. The host would retire that ring's fences when the encode finishes and never hold a fence on the ordinary ring. This needs a guest Mesa patch, a change in our Windows virglrenderer, and the same change in a virglrenderer that we build for the Mac runtime, which today is OmacVM's stock binary. It replaces fence holding on both hosts, so it is one shared mechanism and not a Windows workaround. Polling the feedback buffer from the guest would be smaller, but that is the retry loop already ruled out for production.

Before that work starts, three things need a small proof on Windows: that a held fence on the second ring does not delay a later fence on the first ring for a virgl context, that two encode fences retire in order, and that the kernel's implicit waits on shared buffers do not bring the queueing back.

**Ruled out.** Hiding QEMU's window does not slow its timers on Windows 11 (58 fps hidden and shown). The Windows QEMU fork already raises the timer resolution and polls fences every millisecond. A 60 Hz cap is not involved.

#### The encode fence ring on Windows (2026-12-14)

The second fence timeline is built and tested on Windows. The guest side is the Mesa candidate patch `0005` (unchanged name, now with the ring). The host side is renderer patch `0016` in the `nyc-design/try-omarchy-windows` fork, branch `gamer/venus-map-fix`, published as `gamer-renderer-r31-g6`.

All runs below are 2400×1504 HEVC at 20 Mbit/s with vkcube as load, measured in steady state. A 30-second session has about 9 seconds without video at the start, while the virtual display comes up, so dividing the client's frame count by 30 understates the rate. Use Punktfunk's `PUNKTFUNK_PERF=1` lines (`new_fps`, `immediate_frames`) for the steady rate.

| Build | Steady stream rate | Colour-conversion wait | Notes |
|---|---|---|---|
| No fence (start) | about 58 fps | – | one frame in flight |
| Patch `0005` without the ring | about 82 fps | about 12 ms | ordinary fences wait for the encode |
| Ring (`r31g6`) | 101–112 fps | 0.05 ms | 0 mismatched, 0 dropped, 0 lost |
| Ring, encoder low-latency mode off (`r31g8`) | 109–125 fps | 0.05 ms | encoder overlaps two frames |

**What the ring fixed.** Ordinary fences no longer wait for the encoder. Punktfunk's stream thread spends about 30% of its time in short fence waits (mean 1.07 ms) and the rest working or waiting for the next captured frame.

**The encoder was the next limit.** The renderer's own timing line (in the Venus log file, because Venus replaces the log handler) reports 9.2–9.5 ms per frame inside the Media Foundation encoder with never more than one frame encoding. That is 108 fps, the same as the native probe. AMD's HEVC encoder asks for the next frame only after the previous one is out while its low-latency property is on. Native probe, same GPU, uncapped:

| Media Foundation mode | Frames in flight | Frame rate | Encode time (median) |
|---|---|---|---|
| Low-latency on | 1 | 106 fps | 9.3 ms |
| Low-latency on | 2 | fails: no second input request | – |
| Low-latency off | 1 | 107 fps | 9.3 ms |
| Low-latency off | 2 | 165 fps | 12.0 ms |
| Low-latency off | 3 | 165 fps | 18.1 ms |
| AMF, for reference only | 2 | 201 fps | 9.9 ms |

The property that matters is `CODECAPI_AVLowLatencyMode` set through `ICodecAPI`. Setting only the `MF_LOW_LATENCY` attribute on the transform changes nothing on this driver. These measurements used a test switch, `GAMER_MF_LOW_LATENCY=0`, which the encoder qualification described below has replaced.

**Shipping policy (built on 2026-12-14, see "Renderer branch cleaned" below).** Low-latency off must not become a blind default: another vendor's encoder might hold a frame back until more input arrives. The plan is to qualify the encoder once per adapter and driver on a throwaway transform (one input must give one output with no further input; two inputs must be accepted and come back in order), keep at most two frames in flight, and fall back to low-latency on if the check fails.

**What limits the stream now (about 118 fps), not yet proven.** QEMU's main thread is at about 52% of a core, so it is not saturated, but it spends 2.4–2.7 ms per frame preparing each encode. Two other QEMU threads run at 83–96% during a stream. The host GPU shows 74–85% 3D load. Render-only vkcube reached about 140 fps on this guest before any encode work, so rendering through Venus has its own gap to 165.

**Latency.** Capture to received is about 31 ms at the median, of which Punktfunk reports about 20 ms as encode. The encoder itself takes 9–12 ms. Punktfunk's VA-API backend has no completion wake, so in pipelined mode it collects a finished frame only at its next tick. Its Vulkan Video and VideoToolbox backends do have that wake. Punktfunk is not to be patched, so this needs a different answer (for example Vulkan Video encode through Venus), and it does not apply to a 60 fps source, where Punktfunk stays in its blocking mode.

**Open items.** One first connection after a boot spent 13 seconds in Punktfunk's encoder capability probe and timed out; it did not repeat on later cold boots. QEMU's fence handler still lets a ring fence retire older ordinary fences (fixed by qemu patch 0035, see below). Ring fences retire on QEMU's 1 ms poll. The Mac has no equivalent host change yet.

#### After the ring: the capture is the limit, not the encoder (2026-12-14)

This replaces the unproven guess above that QEMU's main thread holds the stream back. Test machine: Ryzen 7 5800H, integrated Radeon graphics. Renderer builds `gamer-renderer-r31-g9` to `g11` add test statistics behind `GAMER_MAIN_STATS=1` (patches `0018` and `0019`): time on QEMU's main thread per guest context, and how long each context's fences take from request to retire.

**The encoder gets fewer frames than the compositor makes.** During a stream, vkcube commits 164 frames a second, so Hyprland runs at 165 Hz. Punktfunk logs `src_fps` 105–124 and `repeat_fps` 0: it encodes every frame it receives, and it receives about 105. The encoder at depth 2 is no longer the cap.

**Why frames are lost.** Punktfunk captures with `ext-image-copy-capture`, one frame at a time: it asks for a frame, waits for `ready`, then asks for the next. A trace of its capture thread shows `ready` arriving 2.5 to 7.7 ms after `presentation_time`. A frame at 165 Hz lasts 6.06 ms. When `ready` is late, the next request misses the next frame and the period becomes two frames. The mix of one-frame and two-frame periods gives about 105 fps.

**Why `ready` is late.** Hyprland sends `ready` after the fence of its own rendering signals. On the host that fence takes this long from request to retire:

| Case (2400×1504, 165 Hz) | Hyprland fence, mean | QEMU GPU 3D |
|---|---|---|
| Stream, vkcube | 4.4 ms (92% take 3 ms or more) | 74–85% |
| Stream, vkcube, Hyprland effects off | 4.1 ms | – |
| No stream: capture only (wl-mirror), vkcube | 2.9 ms | 50% |
| No stream, no capture, vkcube | 2.9–3.0 ms | 52% |
| No stream, no capture, vkcube, Hyprland effects off | 3.0 ms | 33% |
| No stream, no capture, es2gears (GL client) | 2.1 ms | 21% |

So rendering alone, with nothing captured or encoded, already costs half of this GPU and 3 ms per compositor fence. Streaming adds about 1.5 ms. No fence was ever found finished but held behind an unfinished one, so the order of retirement is not the cause. QEMU polls fences about 1,400 times a second during a stream and 650 times a second with a light GL client.

**Smaller facts.** Hyprland's default blur, shadows, gaps and animations cost about 20 points of GPU but do not change the stream frame rate. The imported-image pitch copy is off on this host, so it is not the cost of the Vulkan client. In the encode preparation, `wglDXLockObjectsNV` takes 2.0 ms and the unlock 0.7 ms per frame; the copies and draws between them take 0.01 ms each to issue.

**Not yet known.** Why a Vulkan client through Venus costs about 30 points of GPU more than a GL client, and what the host GPU is doing while a fence waits. A GPU scheduler trace (ETW) answers the second question and needs an elevated shell.

**Tools.** `scripts/research/guest-bench/capture-only.sh` (PR #26) makes a 2400×1504 165 Hz headless output and measures content and capture rates without encoding.

#### Correction: a browser on the test PC took about 40 fps (2026-12-14)

Every stream figure above from 2026-12-13 and 2026-12-14 was measured while a Chrome window (the Coder Agents chat) was open on the test PC. Chrome used about 11% of the GPU's 3D engine while the guest used about 81%, so the integrated GPU was saturated. With no browser open, the same build (`r31-g11`, fence ring, encoder depth 2, low-latency off) streams 2400×1504 at 141–157 new frames a second, against 101–110 with the browser open. Hyprland's fence time drops from 4.4 ms to 3.0 ms.

Comparisons between builds still hold, because the browser was open for all of them. Absolute figures were about 40 fps too low. The capture cadence described above is still the mechanism that loses the remaining frames: at 3.0 ms per fence, some `ready` events still arrive too late for the next 6.06 ms frame.

With the GPU uncontended, Hyprland's blur, shadows, gaps and animations make no measurable difference to the stream (about 152 fps with them on and off, QEMU's 3D engine at about 90% both times).

**Rule for measurements on the PC:** no browser or other GPU user open, and print GPU use per process with each run, so that a contended run shows in its own output.

#### Clean baseline and what is parked (2026-12-14)

With no other GPU user on the PC, build `r31-g11` gives 144–153 new frames a second in steady state at 2400×1504 (the encoder alone reaches 165 natively). Capture to received is 25 ms at the median and 33 ms at the 95th percentile. Punktfunk's split of the host part: queue 4.3 ms, encode 16.7 ms, pace 2.3 ms; the network adds 1.8 ms. QEMU uses about 90% of the 3D engine and 92% of the video engine, so this integrated GPU is close to full.

165 fps is an encoder-only reference. A native streaming baseline measured with the same probe does not exist yet, so no percent-of-native figure for latency can be stated.

**Parked: Hyprland on Zink.** With `MESA_LOADER_DRIVER_OVERRIDE=zink`, Hyprland does not start: Mesa reports "DRI2: failed to create screen" on the virtio-gpu node and `eglinfo` falls back to llvmpipe, although Venus offers the DRM modifier, physical-device DRM and dma-buf extensions. This is a device-selection problem, not a performance result. Reopen only if another host shows a compositor bottleneck with GPU headroom to spare.

**Decision.** Frame rate on this PC is close enough to stop tuning it here. Next are the Mac and the Legion Go, after the Windows renderer branch is cleaned of its test patches.

**Renderer branch cleaned (2026-12-14, build `gamer-renderer-r31-g12`).** The fork branch `gamer/venus-map-fix` now carries two video patches after 0015: the fence ring (0016) and the encoder qualification (0017). The environment switch `GAMER_MF_LOW_LATENCY` and both statistics patches are gone.

The qualification (`gamer_encoder_overlaps` in `virgl_video_win32_gpu_input.h`) runs once per process and output format. It creates a second Media Foundation encoder with low-latency mode off, feeds it four blank frames of the stream's size, and destroys it. The encoder passes when a key frame and the frame after it each come out without further input, and when the encoder asks for and takes a frame while the previous one is still encoding. Only then does the real encoder run with low-latency mode off. Any failure or timeout leaves low-latency mode on, which is the behaviour before this work. On the AMD test PC the log reads "encoder takes a second frame while the first encodes; low-latency mode off", and the timing lines show two frames in flight at 8.9–9.0 ms each.

Three streams on the cleaned build gave 141–148, 141–146 and 146–157 new frames a second; the previous test build, run between them, gave 151–157. Boots differ by about 5% on this PC, so a comparison needs at least three runs per build.

**QEMU fence fix (qemu 0035, tested in `gamer-runtime-r31-g13`).** `virtio_gpu_virgl_async_fence_bh` answered every waiting command without a ring index whose fence id was not above the signalled id, whichever timeline signalled. The guest numbers both timelines from one counter, so an encode fence on a context's ring could answer a compositor or game fence before its rendering had finished. The patch makes a ring fence answer only commands of its own context and ring. Three fresh-boot streams on the full runtime build with this patch gave 141–154, 147–155 and 142–153 new frames a second, capture to received 25, 25 and 30 ms at the median, and no mismatched frames. That is the same range as before, so the fix costs nothing measurable.

**Known limit.** The renderer's encode sequence number is shared by all encoders. With two encoders running, a ring fence can wait for the other encoder's newest frame. That is slower but not wrong, and only one encoder runs today.

#### Second Windows machine: Legion Go (2026-12-14)

The Legion Go (Ryzen Z1 Extreme, Radeon 780M, AMD driver 32.0.23044.19, Windows 11 Home) ran the same runtime (`gamer-runtime-r31-g13`) and the same image (draft 15, x86-64, Mesa `0005` built in) as the desktop PC, with nothing changed for the device. It is the first check that the Windows work is not tuned to one PC, and it showed that the core was not but the launcher was.

**What worked unchanged.** The guest booted, Venus and virgl came up, and the encoder qualification passed ("encoder takes a second frame while the first encodes; low-latency mode off"). With enough host memory, three streams in one boot delivered 157–163 new frames a second in steady state at 2400×1504 and 165 Hz. The encoder took 6.0–6.1 ms a frame with two in flight (the PC takes about 9 ms), QEMU used about 63% of the 3D engine and 63% of the video engine, and no frame timed out.

**What failed, and why.** The launcher gave every guest 6 GB. The Legion Go has 16 GB, its BIOS reserves 6 GB for the GPU, so Windows sees 9.7 GB and idles with only 4.1–4.8 GB available. WHPX commits the guest's memory at start. With the fixed 6 GB guest the host fell to 78 MB available, and everything that followed came from that: the frame rate dropped to about 90 for seconds at a time, QEMU used 286% of a core, the renderer logged "frame 4537 not back after 1000 ms; failing its encoder's frames", and a later boot came up without a GPU device. None of these recurred once the guest fitted the host.

Three more prerequisites failed silently on the way: CPU virtualization (AMD SVM) was off in the BIOS, the Windows feature "Windows Hypervisor Platform" was off, and Modern Standby suspended QEMU with every other desktop program when the display timed out.

**Changes (image branch, `scripts/research/windows-guest/`).** `host-settings.ps1` now derives what was fixed. Guest memory is the host's available memory minus 1.5 GB, rounded down to 512 MB, at most 6 GB; below 3 GB the launcher refuses with a message instead of starting. The stream address comes from the adapter with the default route, the guest gets one virtual CPU per physical core up to 8, and a preflight check reports a missing hypervisor or a non-desktop session. `image-boot.ps1` hides QEMU's window whenever it appears. `image-test.ps1` runs independent boots, keeps the machine awake, and records host facts and the lowest available memory, so every machine produces the same report.

**The reserve was tested.** With 4.1 GB available, a forced 3 GB guest left about 0.8 GB, and the host paged so hard that QEMU did not finish starting in two minutes. So 1.5 GB is the reserve, and the launcher's refusal at that level is correct.

**Open on Windows.**

- The Legion Go, as its owner configures it, is at the edge: the guest starts when about 4.6 GB is available and is refused otherwise. Whether guest memory can be given back to the host while the guest runs (virtio-balloon or free page reporting under WHPX) is not investigated. It matters only if many target machines are this tight.
- A product launcher must do what the test script does: check prerequisites, size the guest, and hold a power request while a session runs.
- One encoder timeout still ends the stream. Recreating the encoder is not written; the timeout has not recurred since the memory fix.
- No NVIDIA or Intel GPU has run the Windows path. `GAMER_VKR_HIDE_UNIMPORTABLE=1` is a workaround for a memory type that AMD cannot import, and it is always set.
- Latency on the Legion Go is not measured yet; the probe's report was not captured until the last script change.

#### The Mac with the same two fixes (2026-12-14)

The Mac was measured with the same workload as the PC: image draft 14, vkcube, 2400×1504 at 165 Hz, HEVC, Punktfunk's probe on the Mac itself over the VM's loopback forward. The Mac is an M4 MacBook Pro with 16 GB, with no window open, running OmacVM 3.7.0.

| Guest VA driver | Host runtime | New frames a second | Capture to received, median / 95th | Notes |
|---|---|---|---|---|
| Image as built (Mesa 0001–0004) | OmacVM 3.7.0 as installed | about 16 delivered | 19.6 / 50.9 ms | Broken: 209 "encode stall detected" lines in 40 s |
| plus Mesa `0005` | OmacVM 3.7.0 as installed | 108–120 | 23.9 / 34.6 ms | No stalls, no mismatched frames |
| plus Mesa `0005` | OmacVM 3.7.0 rebuilt from source, unchanged | 107–120 | 24.1 / 34.7 ms | Shows the rebuild equals the installed runtime |
| plus Mesa `0005` | rebuilt, plus the fence ring | 155–159 (three runs) | 19.0 / 22.1, 18.6 / 21.9, 19.2 / 22.5 ms | No stalls, no mismatched frames; encode 13.5 ms, queue 4.1 ms; GPU about 70% |

Two conclusions follow. First, Mesa patch `0005` is a correctness fix on the Mac, not only a speed-up. Without it the guest reads the encoder's feedback before the frame is finished, which is the bug the test-only feedback retry used to hide. Second, the fence ring is worth about 45 frames a second on the Mac, as it was on Windows. With both, the Mac delivers about 157 of the 165 frames the display mode allows, which is 95%. Rendering alone, without a stream, reached about 158 in the same guest, so the stream now costs almost nothing.

The ring patch for OmacVM's renderer is in [patches/omacvm-runtime/](patches/omacvm-runtime/). The build used for the table was made as follows, in the OmacVM 3.7.0 source:

```sh
cd app/runtime
PATH=$PATH:/opt/homebrew/bin CC=cc CXX=c++ OBJC=cc OMACVM_RUNTIME_KEEP_WORK=1 \
  OMARCHY_RUNTIME_BUILD_JOBS=6 OMACVM_FIRMWARE=qemu ./build-qemu-gpu-runtime.sh
```

`CC=cc` is needed because meson otherwise picks Homebrew's `ccache`, which breaks OmacVM's regression script. Homebrew must stay on `PATH` for `pkg-config`. The result in `.build/qemu-gpu-runtime` lacks KosmicKrisp, so `libvulkan_kosmickrisp.dylib` and `kosmickrisp_mesa_icd.json` were copied from the installed app, and `bin/qemu-system-aarch64` was copied to `bin/OmacVM`. The ring build is that runtime with a new `lib/libvirglrenderer.1.dylib`, built by applying the patch in the kept tree's `source/virglrenderer-1.3.0` and running `ninja` in its `build` directory. The new library needs `install_name_tool -change '@@HOMEBREW_PREFIX@@/opt/libepoxy/lib/libepoxy.0.dylib' '@loader_path/libepoxy.0.dylib'` and `codesign -f -s -`. `scripts/research/mac-guest/image-boot.sh` starts a guest on such a runtime when `OMACVM_RUNTIME` names its directory, and `image-stream.sh` runs the measurement.

**QEMU fence fix on the Mac.** OmacVM's QEMU has the same cross-timeline code in `virtio_gpu_virgl_async_fence_bh` that qemu patch 0035 fixes on Windows, and the same patch applies. Three streams on the ring runtime with the patched QEMU gave 151–157, 155–158 and 156–158 new frames a second in steady state, capture to received 19.2, 19.4 and 19.4 ms at the median, no stalls and no mismatched frames. The fix costs nothing measurable on the Mac either.

**Image with Mesa `0005` built in.** Image draft 15 was built on the Mac from the image branch with `MESA_SOURCE=build`, so patch `0005` is in the image's own Mesa packages and nothing is injected into the guest. On the ring runtime with the patched QEMU, three streams gave 154–160, 158–160 and 158–159 new frames a second in steady state, capture to received 18.8, 18.8 and 18.9 ms at the median and 22.1–22.2 ms at the 95th percentile, no stalls and no mismatched frames.

**Open on the Mac.** OmacVM's virgl video regression tests have not been rerun with the ring. Both Gamer patches are applied by hand in a kept build tree, not by a reproducible step. A native Punktfunk stream with VideoToolbox, measured with the same probe, does not exist yet, so the 95% figure compares against the display mode's limit and not against a native stream.

### Prior art check (2026-12-13)

The user asked whether an open-source project already runs a Linux guest on Windows and Mac hosts with full GPU acceleration and host hardware encode. A search in December 2026 found none, so each project below supplies one layer and Gamer adds the missing Windows encode path.

- **Omarchy** is the guest desktop (Arch plus Hyprland). It contains no virtualization.
- **TryOmarchy and WINQ-EMU** (Windows) provide QEMU with WHPX and a Windows port of virglrenderer with Venus. WINQ-EMU's video backend is Media Foundation *decode* only. Both target a local desktop window, so nobody upstream exercises guest-to-host encode.
- **OmacVM** (Mac) adds VideoToolbox encode and decode to virglrenderer. Gamer's `0013` and `0015` follow its design.
- **UTM's Neptune** (Direct3D over virglrenderer) runs only on Linux hosts so far. **gfxstream** with rutabaga or kumquat on macOS is early work. **crosvm**'s virtio-video and **virtio-media** encode run only on Linux hosts. **haol666/virgl-video-windows** forwards encode from a Windows guest to a Linux KVM host, which is the reverse direction.

For encoding, reuse should come from subsystems instead: FFmpeg's `amfenc`, AMD's AMF samples, and Sunshine's or Apollo's AMF settings for low-latency streaming.

### What it took to get a working Windows stream (2026-12-13)

This is the short list of changes between "nothing works on Windows" and "the user sees Dolphin with scanlines on the tablet". The details are in the sections above.

1. **Leaving WSL.** WSL gives the guest Windows resource handles instead of dma-bufs, and it has no KMS device, so Hyprland cannot start and sway rejects Punktfunk's buffers. Compositor patches did not help. The substrate moved to QEMU with virtio-gpu, which is what the Mac uses.
2. **TryOmarchy's WINQ runtime, built by Gamer.** Stock WINQ-EMU alpha10 and TryOmarchy's r31 froze the whole VM when the guest mapped device-local host-visible memory. Gamer's fork (`nyc-design/try-omarchy-windows`, branch `gamer/venus-map-fix`) builds r31 with renderer patches `0010`–`0014` from `patches/winq-virglrenderer/`. Patch `0010` turns the freeze into an error, `0011` hides the memory types that AMD cannot import (`GAMER_VKR_HIDE_UNIMPORTABLE=1`), `0012` logs Venus memory, and `0013`–`0014` replace WINQ's broken, CPU-readback encoder with a GPU-only route into AMD's Media Foundation encoder.
3. **Shared Mesa patch 0004.** The stream was green because the virgl renderer on Windows does not read the colour-conversion constants when Mesa binds them as a buffer. Patch 0004 sends them inline instead, and it applies to every guest, not only Windows.
4. **vkSlang source size.** The launcher now sets `VKSLANG_SOURCE_RES=320x240` like the Mac test, so the scanline shader works on the game's real resolution rather than on the scaled window.
5. **No competing stream.** Apollo (Sunshine) streaming the Windows desktop took about 60% of the video and 3D engines. Every measurement now needs Apollo idle and per-process engine counters recorded.
6. **Launcher fixes.** `guest-pfserve.sh` waits for Hyprland's Wayland socket, prints only the current boot's PIN, kills Dolphin when it ignores SIGTERM, and points only `punktfunk-host` at the patched VA driver. `soak.ps1` now fails on an all-zero picture, so a green stream can no longer pass.

### Mac and Windows parity (2026-12-13)

The table below is the state on 2026-12-13 and is kept as a record. Since then one image (`runtime/image`) builds for both architectures, the Windows encoder runs asynchronously with the fence ring, and the Mac feedback bug is fixed by Mesa `0005`. The current figures are in "Clean baseline and what is parked" and "The Mac with the same two fixes".

The goal is one Linux runtime and one Gamer image on every host, with only a thin virtualization layer per OS. The architecture now matches that goal: both hosts run QEMU with a virtio-gpu device, virgl for GL, Venus for Vulkan, and a host-side video encode backend behind the guest's standard VA-API driver. The guest software is the same: Hyprland, Dolphin 2609 with vkSlang, unmodified Punktfunk at `348fb290`, and the guest Mesa patch series. Nothing in the guest knows which host it runs on.

The implementation does not yet match the goal. The differences below are what remains, ordered by how much they matter.

| Layer | Mac | Windows | Gap |
|---|---|---|---|
| Guest image | Omarchy, aarch64, set up by OmacVM | Arch basic image, x86_64, set up by hand | No shared, reproducible build yet |
| Guest Mesa | 26.3.1 with 0001 (plus the test-only feedback retry) | Stock 26.3.1 system-wide; 0001 + 0004 only in a private VA driver for `punktfunk-host` | Neither runs the target 26.3.2 with 0001–0004 system-wide; 0004 is untested on the Mac |
| Host runtime | OmacVM 3.7.0 (QEMU, virglrenderer with 129 patches, KosmicKrisp) | TryOmarchy WINQ r31 plus Gamer patches 0010–0014 | Different upstream bases; fixes are not shared |
| Host Vulkan | KosmicKrisp on Metal | AMD's own Vulkan driver | Expected per-OS difference |
| Host encoder | VideoToolbox, asynchronous with up to 4 frames in flight | Media Foundation, waits for each frame before returning | Windows scheduling is behind the Mac |
| Known host bugs | Encode feedback read too early (stopgap retry is test-only) | Constant buffer in slot 0 ignored (worked around by 0004); BAR memory not importable | Each OS has an unfixed renderer bug |
| Launcher | OmacVM runtime with Gamer's scripts | `gamer-launch.ps1` and `guest-pfserve.sh` | Separate scripts, same role |

The per-OS layer that should remain is small: the hypervisor (HVF or WHPX), the host graphics API (Metal or the host's Vulkan and GL), the host encoder (VideoToolbox or Media Foundation), and a launcher. Everything else should converge. Three pieces of work close most of the gap. First, build one guest image from one script for aarch64 and x86_64, with Mesa 26.3.2 and patches 0001–0004 installed system-wide. Second, bring the Windows encoder to the Mac's asynchronous scheduling. Third, fix each host's renderer bug in the renderer so the guest needs no host-specific workaround.

Performance parity is further away than functional parity. The tablet stream ran at about 43 fps while vkSlang presented about 60 frames a second, and native Windows on the same PC has not been measured with the same workload yet.

### Gate A on WSL (paused)

Script `gateA-run.sh` in the Windows test folder (runs as `gamer`, output in `/home/gamer/gateA/out`). Findings (2026-12-13):

- vkSlang (commit 061ebe2) builds in the guest, and `vulkaninfo` lists its layer on Dozen.
- The Arch `dolphin-emu` 2609 package has no Wayland Qt plugin installed, so Dolphin runs through XWayland. Removing WSLg's read-only `/tmp/.X11-unix` mount lets sway start its own XWayland.
- XWayland presents through `zwp_linux_dmabuf`, so it hits the same wlroots PRIME check as Punktfunk. The earlier wlroots patch test was invalid: `/usr/bin/sway` has the file capability `cap_sys_nice`, so the dynamic loader ignores `LD_LIBRARY_PATH`. Starting sway through `/usr/lib64/ld-linux-x86-64.so.2 --library-path /opt/gamer-wlroots/lib` loads the patched wlroots. With `WLR_DMABUF_ALLOW_NON_PRIME=1`, sway logs "not a PRIME buffer; renderer import decides", EGL import does not fail, and XWayland no longer crashes.
- In 30 seconds Dolphin inserted the vkSlang layer only once and then unloaded it. The user saw Dolphin's dialog "Failed to create Vulkan instance." The cause is our Mesa build, not WSL. Dozen in that build offers only `VK_KHR_surface`, with no `VK_KHR_xlib_surface`, `VK_KHR_xcb_surface` or `VK_KHR_wayland_surface`, because the build did not enable the X11 and Wayland Vulkan platforms. Next: rebuild with `-Dplatforms=x11,wayland`.
