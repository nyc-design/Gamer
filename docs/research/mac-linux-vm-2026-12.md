# Gamer on a Mac: Linux VM viability test

Test dates: 2026-12-11 to 2026-12-12. Hardware: the user's M4 MacBook Pro on macOS 27.2, on Wi-Fi. This test overturns the macOS part of [runtime-environment-2026-12.md](runtime-environment-2026-12.md), which said that no Linux guest on a Mac can reach a hardware video encoder. The OmacVM runtime does reach one.

Claims are tagged as in that document: **[tested]** was run on the Mac, **[user]** was seen and confirmed by the user, **[source]** was read in code, and **[estimate]** is inference.

## 1. Result

The full chain works end to end on the Mac [user]:

1. Pokémon Colosseum (USA) runs in Dolphin 2609b inside an arm64 Linux guest of OmacVM (MIT licence; source checked out on the Mac at `~/gamer-shader-test/omacvm`).
2. Dolphin renders with Vulkan through Venus and KosmicKrisp onto Metal, with the vkSlang Vulkan layer applying the shader at Dolphin's present.
3. The guest compositor is Hyprland. Punktfunk (unmodified `main`, built in the guest, run as `punktfunk-host serve --gamestream`) creates a virtual output for each client and captures it.
4. Punktfunk encodes through VA-API in the guest. OmacVM's virglrenderer forwards VA-API encode to VideoToolbox on the Mac, so the encode is in hardware.
5. The stream played on Moonlight on the user's Android tablet with a controller, on Moonlight on the iPhone, and in Punktfunk's web player on the tablet and on iPhone Safari.

The web player stuttered on a 2–3 second beat on the iPhone and played less smoothly on the tablet. The host logged no packet loss, and both client devices were on Wi-Fi next to a Mac that was also on Wi-Fi. The user does not count Wi-Fi-only runs as a network test, because a real host is on Ethernet. Moonlight reported about 9–10 ms network latency and 10 ms host processing time [user].

Selkies (GStreamer WebRTC) also streamed the same guest to the iPhone and to Chrome on the Mac [user]. It was used as a second streamer to rule Punktfunk in or out while debugging, and Punktfunk remains the streamer.

## 2. Measurements

Dolphin ran uncapped while streaming, with Dolphin's render-time log on. The raw numbers are in `~/gamer-shader-test/results-vm-2026-12-12.md` on the Mac [tested].

| Measure | Value |
|---|---|
| Average frame rate | 131 fps |
| Median frame time | 7.45 ms |
| 99th-percentile frame time | 10.7 ms |
| Frames over 100 ms | 19, during shader compilation [user] |
| QEMU process CPU | 231% (Dolphin itself used about one vCPU) |
| QEMU process memory | 7.2 GB |
| Mac GPU utilisation | 68% |

A comparison against Dolphin and Sunshine running natively on the Mac was deferred, because the user judged the VM numbers good enough.

## 3. Bugs found

### 3.1 Wrong colours in the encoded stream (fixed in the guest)

Mesa's `vl_compositor` converts RGB to YUV before encode, and its graphics path used the wrong colour-space matrix, so the stream's colours were off. A three-line change in `src/gallium/auxiliary/vl/vl_compositor_proc.c` loads `vl_csc_get_rgbyuv_matrix` into `proc->cstate.csc_matrix`. The user confirmed correct colours with the change [user]. This is a patch to the guest's Mesa and has to be carried in the guest image.

### 3.2 Encode feedback read before the host has written it (worked around)

Between 5% and 25% of encoded frames came back with no bitstream, under both Selkies and Punktfunk [tested]. Mesa's `virgl_video_encode_bitstream` reads the encode feedback buffer while it still holds the `NOT_STARTED` value. Mesa writes that value into one of ten feedback buffers before each encode, and the host writes the real feedback only into the buffer's guest memory.

Reading the host code (`virgl_video_vt.c` job close and delivery, vrend fence creation and `fence_wait_video`) found no ordering error [source]. The next step is host tracing keyed by fence ID, job sequence number and feedback resource, covering encode registration, fence creation, fence wait, feedback write, job retirement and fence signal.

The workaround is a guest Mesa change behind `VIRGL_FB_RETRY=1` that re-reads the feedback buffer for at most 8 ms. With it, no frames were lost. The real fix belongs in OmacVM's virglrenderer, carried as Gamer's own patch on top of the runtime.

### 3.3 Faint ghost trail on very fast motion (open)

A faint trail follows very fast motion. Raising the bitrate does not change it. It has not been investigated.

## 4. Networking findings

- **DSCP marking on Wi-Fi.** Punktfunk marks video and audio packets with DSCP values (TOS `0xa0` and `0xc0`). On the test Wi-Fi path those packets were dropped, and setting `PUNKTFUNK_DSCP=0` fixed it [tested]. This was not tested on Ethernet.
- **Reaching the guest.** For the test, the VM used OmacVM's Fast Network (a bridged network that needs a root helper service installed on the Mac), and a `pf` redirect on the Mac forwarded Punktfunk's and GameStream's ports to the guest. The production design must not install a root service, so it uses QEMU's user-mode network (slirp, which OmacVM patches for UDP) with port forwards instead. Stream smoothness over slirp has not been measured.
- **Web player inside the guest.** The Punktfunk web client container (`git.unom.io/unom/punktfunk-client-web`, arm64) ran in the guest with host networking and served HTTPS on port 8443. Punktfunk needs `webtransport=true` for it.

## 5. Punktfunk on Hyprland

Punktfunk creates a new Hyprland output (named `PF-…`) for each client connection and captures that output. The game window has to be moved to that output and made fullscreen. In the test a small script followed Punktfunk's outputs and moved Dolphin onto each new one. In production the launch or stream script has to do this, or the guest compositor has to be one that Punktfunk drives directly, such as headless gamescope.

## 6. Production shape on the Mac

The OmacVM app is a desktop UI and is not used. Gamer uses only OmacVM's runtime folder, `OmacVM.app/Contents/Resources/runtime` (67 MB). It holds OmacVM's patched QEMU, virglrenderer (129 patches, including Venus and VA-API to VideoToolbox), KosmicKrisp and their libraries [source]. The app's `OmacVM-VM` binary is signed with a Developer ID and the Hypervisor.framework entitlement (`app/runtime/qemu-hvf.entitlements` in the OmacVM repository).

The build scripts in the OmacVM repository are `build-qemu-gpu-runtime.sh`, `bundle-macho-dependencies.sh` and `build-kosmickrisp.sh`. Its patch sets in `app/runtime/patches` are virglrenderer 129, OmacVM 103 (mostly the Cocoa UI), QEMU 60, libslirp 4, SPIRV 3, Mesa 1 and EDK2 2.

The intended shape:

- The Gamer Runtime agent starts the VM headless. The runtime folder and the guest image are served from the session WebDAV, so nothing is installed on the Mac beforehand.
- The guest image is minimal: Mesa with Gamer's fixes, a headless compositor, Punktfunk, rclone and the script runner.
- Networking is slirp with port forwards, as described in section 4.

Not yet verified:

1. That OmacVM's QEMU runs headless outside the app, and how it must be signed to keep the Hypervisor.framework entitlement.
2. Which of OmacVM's guest-side pieces are needed, such as `/usr/local/share/omacvm` and SMBIOS flags like `omacvm.vaexport`.
3. Stream smoothness over slirp, and on Ethernet.
4. The real fix for the encode feedback bug in section 3.2.
