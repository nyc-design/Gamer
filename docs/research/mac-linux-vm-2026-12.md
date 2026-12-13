# Gamer on a Mac: Linux VM viability test

Test dates: 2026-12-11 to 2026-12-12. Hardware: the user's M4 MacBook Pro on macOS 27.2, on Wi-Fi. This test overturns the macOS part of [runtime-environment-2026-12.md](runtime-environment-2026-12.md), which said that no Linux guest on a Mac can reach a hardware video encoder. The OmacVM runtime does reach one.

Claims are tagged as in that document: **[tested]** was run on the Mac, **[user]** was seen and confirmed by the user, **[source]** was read in code, and **[estimate]** is inference.

## 1. Result

The full chain works end to end on the Mac [user]:

1. Pokémon Colosseum (USA) runs in Dolphin 2609b (the pkgforge-dev aarch64 AppImage, extracted and run in place from an rclone mount) inside an arm64 Omarchy guest of OmacVM 3.7.0 (MIT licence; source checked out on the Mac at `~/gamer-shader-test/omacvm`). The VM had 6 vCPUs and 12 GB of memory.
2. Dolphin renders with Vulkan through Venus and KosmicKrisp onto Metal, with the vkSlang Vulkan layer applying the shader at Dolphin's present.
3. The guest compositor is Hyprland. Punktfunk (unmodified `main`, built in the guest, run as `punktfunk-host serve --gamestream`) creates a virtual output for each client and captures it.
4. Punktfunk encodes through VA-API in the guest. OmacVM's virglrenderer forwards VA-API encode to VideoToolbox on the Mac, so the encode is in hardware.
5. The stream played on Moonlight on the user's Android tablet with a controller, on Moonlight on the iPhone, and in Punktfunk's web player on the tablet and on iPhone Safari.

The web player stuttered on a 2–3 second beat on the iPhone and played less smoothly on the tablet. The host logged no packet loss, and both client devices were on Wi-Fi next to a Mac that was also on Wi-Fi. The user does not count Wi-Fi-only runs as a network test, because a real host is on Ethernet. Moonlight reported about 9–10 ms network latency and 10 ms host processing time [user].

Selkies (GStreamer WebRTC) also streamed the same guest to the iPhone and to Chrome on the Mac [user]. It was used as a second streamer to rule Punktfunk in or out while debugging, and Punktfunk remains the streamer.

## 2. Measurements

Dolphin ran uncapped while Punktfunk streamed HEVC at 2400×1504 to Moonlight on the tablet, with Dolphin's render-time log on (14,206 frames over 108 s). The raw numbers are in `~/gamer-shader-test/results-vm-2026-12-12.md` on the Mac [tested].

| Measure | Value |
|---|---|
| Average frame rate | 131 fps (1% low 94 fps) |
| Median frame time | 7.45 ms |
| 99th-percentile frame time | 10.7 ms |
| Frames over 33 ms | 23 |
| Frames over 100 ms | 19; the longest was 893 ms. The user attributes these to shader compilation [user]; this was not measured |
| QEMU process CPU | 231% of the Mac's 1000% |
| QEMU process memory | 7.2–7.3 GB |
| Mac GPU utilisation | 68% (59–70%) |
| Inside the guest | Dolphin about one vCPU, guest CPU 19% busy, 2.7 of 11.9 GB used |

A comparison against Dolphin and Sunshine running natively on the Mac was deferred, because the user judged the VM numbers good enough.

## 3. Bugs found

### 3.1 Wrong colours in the encoded stream (fixed in the guest)

Mesa's `vl_compositor` converts RGB to YUV before encode, and its graphics path used the wrong colour-space matrix, so the stream's colours were off. The RGB-to-YUV matrix was computed into `proc->cstate.rgb2yuv`, but the graphics compositor uploads only `proc->cstate.csc_matrix`. A three-line change in `src/gallium/auxiliary/vl/vl_compositor_proc.c` also computes the matrix into `csc_matrix`. The user confirmed correct colours with the change [user]. The code is generic Mesa, not OmacVM-specific, so it may be an upstream Mesa bug [estimate]. The patch is [patches/mesa/0001-vl-compositor-rgb-to-yuv-csc.patch](patches/mesa/0001-vl-compositor-rgb-to-yuv-csc.patch), tested on Mesa 26.3.1 (`fec8830e`) and part of the guest patch series shared with Windows ([patches/mesa/README.md](patches/mesa/README.md)), and it has to be carried in the guest image.

### 3.2 Encode feedback read before the host has written it (open; test stopgap only)

Encoded frames came back with no bitstream under both Selkies and Punktfunk [tested]. Early runs lost 5–25% of frames. In the final Punktfunk run, 33,133 of 44,196 frames (75%) read the feedback as not started on the first read. Mesa's `virgl_video_encode_bitstream` reads the encode feedback buffer while it still holds the `NOT_STARTED` value. Mesa writes that value into one of ten feedback buffers before each encode, and the host writes the real feedback only into the buffer's guest memory.

Reading the host code (`virgl_video_vt.c` job close and delivery, vrend fence creation and `fence_wait_video`) found no ordering error [source]. The next step is host tracing keyed by fence ID, job sequence number and feedback resource, covering encode registration, fence creation, fence wait, feedback write, job retirement and fence signal.

The stopgap used for testing is a guest Mesa change behind `VIRGL_FB_RETRY=1`. It is not a fix and must not go into an image. It re-reads the feedback buffer every 1 ms, up to 500 times. In the final run every retried frame then succeeded. Most needed 3 retries, and the most needed was 12, so the stopgap adds roughly 3 ms of latency to most frames and up to 12 ms. Before the retry, the normal wait on the feedback buffer took a median 4.1 ms and a 99th percentile 8.9 ms.

The driver that ran is `~/gst/va-trace/virtio_gpu_drv_video.so` in the guest, built from [patches/test-only/mesa-virgl-video-feedback-retry-and-trace.patch](patches/test-only/mesa-virgl-video-feedback-retry-and-trace.patch). That patch also contains test switches (`VIRGL_EF_FENCE`, `VIRGL_FB_NEWFENCE`, and the trace switches), which were tried and did not fix the bug. The guest's `~/mesa` tree now holds a later ftrace-marker build instead, so the patch file is the record. The patch is kept out of the guest patch series. The real fix belongs in OmacVM's virglrenderer patches, in the VA-API-to-VideoToolbox encode path (`virgl_video_vt.c`) that OmacVM adds. Gamer would carry it as its own patch on top of the OmacVM runtime. It has not been written yet.

### 3.3 Faint ghost trail on very fast motion (open)

A faint trail follows very fast motion. Raising the bitrate does not change it. It has not been investigated.

## 4. Networking findings

- **DSCP marking on Wi-Fi.** Punktfunk marks video and audio packets with DSCP values (TOS `0xa0` and `0xc0`). On the test Wi-Fi path those packets were dropped, and setting `PUNKTFUNK_DSCP=0` fixed it [tested]. This was not tested on Ethernet.
- **Reaching the guest.** For the final test, the VM used OmacVM's Fast Network (a bridged network that needs a root helper service installed on the Mac), and a `pf` redirect on the Mac forwarded Punktfunk's and GameStream's ports to the guest. The production design must not install a root service, so it would use QEMU's user-mode network (slirp, which OmacVM patches for UDP) with port forwards instead.
- **Slirp UDP forwards are not usable as they are.** Before Fast Network, streaming went through slirp port forwards and a test relay (`~/gamer-shader-test/relay.py` on the Mac). Two problems showed up [tested]. A QEMU user-mode UDP forward locks onto the first sender it sees, so every client had to arrive from one fixed socket. The guest's replies also come back from a different source port than the forward. The relay worked around both, but production needs a real answer. That could be a fix in OmacVM's slirp patches, or a different guest network that needs no root service. Stream smoothness over slirp was never measured.
- **Web player inside the guest.** The Punktfunk web client container (`git.unom.io/unom/punktfunk-client-web`, arm64) ran in the guest with host networking and served HTTPS on port 8443. Punktfunk needs `webtransport=true` for it.

## 5. Punktfunk on Hyprland

Punktfunk creates a new Hyprland output (named `PF-…`) for each client connection and captures that output. It also disables the VM's own screen, so the game is left on a workspace that is not shown. The game window has to be moved to the new output's workspace and made fullscreen. Hyprland in this guest takes Lua dispatch commands, for example `hyprctl dispatch 'hl.dsp.focus({ window = "class:dolphin-emu" })'`. In the test a small script followed Punktfunk's outputs and moved Dolphin onto each new one. In production the launch or stream script has to do this, or the guest compositor has to be one that Punktfunk drives directly, such as headless gamescope.

## 6. Versions and test files

| Component | Version |
|---|---|
| OmacVM | 3.7.0 app, guest Omarchy |
| Guest Mesa | 26.3.1 (`fec8830e`) with patch 0001 and the test-only retry patch from section 3. The production guest series targets 26.3.2 ([patches/mesa/README.md](patches/mesa/README.md)), which the Mac guest has not run yet |
| Punktfunk | `main` at `348fb290` (2026-12-12), unmodified, settings `webtransport=true` |
| vkSlang | `061ebe2f`, unmodified on Linux |
| Dolphin | 2609b aarch64 AppImage |
| Shader | `scanlines/scanline.slangp` from the RetroArch slang-shaders, with `VKSLANG_SOURCE_RES=320x240` |

The guest test bench is in `~/gst` in the VM: `guest-setup.sh` builds a mock session WebDAV (rclone `serve webdav` read-only, under an rclone union with a writable scratch folder, mounted with `--links --file-perms 0777 --vfs-cache-mode full`). `dolphin-session.sh` launches Dolphin from the mount with vkSlang, `pf-run.sh` starts Punktfunk and Dolphin with the patched driver, and `pf-follow.py` moves Dolphin onto Punktfunk's output. Copies of the setup scripts are in `~/gamer-shader-test` on the Mac.

## 7. Production shape on the Mac

The OmacVM app is a desktop UI and is not used. Gamer uses only OmacVM's runtime folder, `OmacVM.app/Contents/Resources/runtime` (67 MB). It holds OmacVM's patched QEMU, virglrenderer (129 patches, including Venus and VA-API to VideoToolbox), KosmicKrisp and their libraries [source]. The app's `OmacVM-VM` binary is signed with a Developer ID and the Hypervisor.framework entitlement (`app/runtime/qemu-hvf.entitlements` in the OmacVM repository).

The build scripts in the OmacVM repository are `build-qemu-gpu-runtime.sh`, `bundle-macho-dependencies.sh` and `build-kosmickrisp.sh`. Its patch sets in `app/runtime/patches` are virglrenderer 129, OmacVM 103 (mostly the Cocoa UI), QEMU 60, libslirp 4, SPIRV 3, Mesa 1 and EDK2 2.

The intended shape:

- The Gamer Runtime agent starts the VM headless. The runtime folder and the guest image are served from the session WebDAV, so nothing is installed on the Mac beforehand.
- The guest image is minimal: Mesa with Gamer's fixes, a headless compositor, Punktfunk, rclone and the script runner.
- Networking needs a guest network without a root service; slirp as tested has the UDP problems in section 4.

Not yet verified:

1. That OmacVM's QEMU runs headless outside the app, and how it must be signed to keep the Hypervisor.framework entitlement.
2. Which of OmacVM's guest-side pieces are needed, such as `/usr/local/share/omacvm` and SMBIOS flags like `omacvm.vaexport`.
3. A guest network without a root service that handles UDP correctly (section 4), and stream smoothness on Ethernet.
4. The real fix for the encode feedback bug in section 3.2.
5. The cause of the 893 ms stalls.
