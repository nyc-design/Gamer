# Gamer runtime: container or bare host?

Research date: 2026-12-10. Sources are the upstream repositories cloned under `/workspaces/research` (Guesthouse at Linux 0.19.2 / Windows 0.17.0 / mac nightly, Punktfunk 0.49.0 at `eb3d718`, steamac, krun-gaming, libkrun, Wolf, easy-gpu-pv-linux), Microsoft's WSL2 kernel configs, Gamer's own February 2026 PoC branches, and web research. No GPU hardware was available, so nothing here was run on a GPU. Each claim is tagged:

- **[tested]**: I ran it in this workspace.
- **[source]**: read in the code.
- **[docs]**: the project says so; not confirmed in code or on hardware.
- **[estimate]**: my inference, with the reasoning given.

> **Superseded in part (2026-12-12).** The decision below was replaced by one Linux guest image on every host OS. The Mac test in [mac-linux-vm-2026-12.md](mac-linux-vm-2026-12.md) showed a Linux guest reaching VideoToolbox through OmacVM's runtime, which section 3 said was impossible. The Windows findings in section 2 still stand as the risks to test.

## 1. Decision

Gamer cannot use one Linux execution environment on every host OS today. Use a **Linux container** runtime on Linux hosts and cloud VMs, and run the runtime **natively** on Windows and macOS hosts.

That is less painful than it sounds, because Punktfunk already ships a native host for all three OSes. Punktfunk owns the hardest OS-specific parts: virtual displays, virtual gamepads, capture, hardware encode and transport. Gamer's own Rust runtime is left with downloads, installs, config files, process launch and save watching, and those are mostly portable Rust. Emulator differences per OS belong in server-side package definitions, which matches the "generic execution" principle already in the service architecture.

Guesthouse should **not** be Gamer's virtualization layer. It is five weeks old, its Linux-guest GPU is labelled a preview in its own code, and on the user's Mac it refuses to start. Section 4 has the detail.

| Host | Runtime shape | Streaming | Why |
|---|---|---|---|
| Linux (home PC, mini PC, cloud GPU VM) | Docker container per session: Gamer runtime + Punktfunk + headless gamescope + emulator | Punktfunk in the container, NVENC / VA-API / Vulkan Video | Containers are native speed and give per-session isolation. Wolf and Gamer's own 2026 PoC prove the device model. |
| Windows | Native Gamer runtime + Punktfunk Windows host | Punktfunk's own virtual display driver, NVENC / AMF / QSV | Linux guests on Windows only get Vulkan through Mesa Dozen, and the stock WSL kernel lacks gamepad support. |
| macOS (Apple silicon) | Native Gamer runtime + Punktfunk macOS host + native arm64 emulators | VideoToolbox through Punktfunk's macOS host | No Linux guest on a Mac can reach a hardware video encoder, and native emulators skip a double graphics translation. |

## 2. Why the Linux-guest route fails on Windows

**Vulkan.** On a Windows host, every route into a Linux guest (WSL2, WSL containers, Hyper-V GPU-PV, Guesthouse's Windows host) goes through `dxgkrnl` and Mesa. OpenGL comes from Mesa's `d3d12` driver and works on all three vendors [docs]. Vulkan comes only from Dozen, which reports Vulkan 1.2 with conformance version 0.0.0.0 and lacks tessellation, transform feedback, robustness2 and maintenance4 [docs, community reports from Nov 2026]. RPCS3, Switch emulators, Cemu and DXVK depend on several of those [estimate]. NVIDIA ships no Linux Vulkan driver for WSL.

**Speed where it works.** Ika's patched Dozen kept 79–110% of native on integrated GPUs but only 31–59% on an RTX 4080 Laptop in 3DMark [docs, ~1 month old]. CPU-bound emulation under WSL2 should run at about 85–95% of native [estimate, from Phoronix's 13% WSL2 deficit, which was mostly I/O].

**Gamepads and displays.** I read Microsoft's current kernel config (`linux-msft-wsl-6.18.y`, release 6.18.64.2 published 2026-12-11) [tested]:

| Option | Stock WSL kernel | Needed for |
|---|---|---|
| `CONFIG_UHID` | not set | DualSense / Switch Pro virtual pads (Punktfunk and Wolf) |
| `CONFIG_INPUT_JOYSTICK` | not set | joystick drivers such as xpad |
| `CONFIG_DRM_VKMS` | not set | a virtual KMS display |
| `CONFIG_DRM_VIRTIO_GPU`, `CONFIG_UDMABUF` | not set | Venus-style GPU and dmabuf sharing |
| `CONFIG_INPUT_UINPUT`, `CONFIG_INPUT_EVDEV` | module | Xbox-style pads (should load) |
| `CONFIG_DXGKRNL` | built in | the D3D12 GPU path |

A custom WSL kernel fixes the input gap. However, all WSL2 distributions share one kernel, so Gamer would be replacing the kernel under the user's own distributions.

**Encode.** NVENC works inside WSL2, but rendered frames reach it only through a CPU readback, because CUDA–GL interop is unsupported on WSL [docs]. AMD and Intel encode works only with patched Mesa [community reports]. Wolf's own docs call WSL2 experimental, and a June 2026 Wolf discussion found its compositor falling back to llvmpipe [docs].

**Guesthouse's Windows host** uses the same `dxgkrnl` + Dozen path, demonstrates no encode in a Linux guest, and is a preview [source].

Native Windows avoids all of this. Punktfunk's Windows host has its own signed virtual display driver, virtual HID gamepads, and NVENC (well trodden) plus AMF and QSV [docs: `support-matrix.md:405`].

## 3. Why the Linux-guest route fails on macOS

**Graphics exists.** Linux guests on Apple silicon do get usable Vulkan through Venus or KosmicKrisp onto Metal. steamac ran Stellar Blade's demo at 60 FPS on an M4 Max, and krun-gaming passed 554 of 588 vkd3d-proton tests on an M1 Pro [docs, author-measured]. Guesthouse's Kosmodrom KosmicKrisp reports Vulkan 1.4 with geometry and tessellation shaders, but its OpenGL level through Zink is documented as both GL 2.1 and GL 4.6 in different files [source].

**Encode does not.** No stack exposes a hardware video encoder to a Linux guest. Guesthouse's KosmicKrisp has no `VK_KHR_video_*` extensions, libkrun has no video device, and mainline Linux has no merged virtio-video [source]. Inside a Mac guest, Punktfunk could only open its software encoder, openh264 H.264 Baseline, which its docs call "a fallback rather than a daily driver" [source: `pf-encode/src/enc/sw.rs`].

**A host-side bridge is possible but would be custom work.** Guesthouse's `mac/rmframes` already exports guest frames as IOSurfaces with no CPU copy, and `mac/rmhost` already encodes them with VideoToolbox [source]. Punktfunk's macOS host encodes IOSurface-backed buffers with VideoToolbox and captures with ScreenCaptureKit [source]. Joining them means a new Punktfunk capture source plus input and audio routing into the guest. Punktfunk's `RemoteEncoder` seam (ADR 0001) is the right shape, but its only implementation is Windows-only. I estimate 1.5–3k lines of Rust held as a fork, since Punktfunk plugins are TypeScript and cannot touch the media path [estimate].

**Guesthouse's Mac host refuses the user's Mac.** Its guard compares `kern.osversion` with exactly one build, `26B131` (macOS 27.2.1) [source: `mac/pvg-sys/src/profile.rs:460-468`]. The user's Mac runs macOS 27.2, build `26B5086k` [tested: read from the Mac]. A default install would therefore fail. It also uses undeclared ParavirtualizedGraphics classes, so every macOS update can break it [source].

**Punktfunk's Linux host is not packaged for arm64,** which a Mac guest needs. The packaging READMEs say there is no arm64 host package. However, I type-checked `punktfunk-host` with default features on aarch64 Linux and it passed (`cargo check --locked -p punktfunk-host`, Rust 1.96, 13 min) [tested]. So an ARM build is plausible but has never been run by anyone.

**Native is simply better here.** mGBA, melonDS, Azahar, Dolphin, Cemu, PCSX2 and RPCS3 all ship native Apple silicon builds that talk to Metal directly or through one MoltenVK layer [estimate, from my knowledge of their releases]. A Linux guest would add a second translation (guest Vulkan → Venus/Kosmodrom → Metal), virtualization, and a CPU-only encoder. The only workloads that justify a Mac Linux guest are Linux-only ones, such as Proton games, and those can be a later optional "Linux sandbox" add-on.

## 4. Guesthouse verdict

**Strengths.** On a Linux host with NVIDIA, a Linux guest runs NVIDIA's real driver at near-host compute speed, with NVENC and Vulkan Video [docs: `docs/performance.md:70`]. It leaves the host's GPU and display to the host user. Its out-of-process control (CLI and Windows named pipe) lets a program drive it without GPL linkage, which is how RUXN's own `ruxn-mcp` does it.

**Blockers for Gamer:**
- **Young and narrow.** The repository was created 2026-11-05, with 44 releases in 33 days and one dominant author. The Linux NVIDIA route "has run on my 5090 ... and nothing else" [docs].
- **Vendor gaps.** Linux-guest acceleration on a Linux host is NVIDIA (proven), AMD (two iGPUs), and Intel (none) [source: `docs/install.md:27`].
- **Wrong shape for streaming.** A Linux/NVIDIA guest has one fixed 1920×1080 monitor [source: `guest/linux/kapi/standin.h:55-56`]. There is no gamepad facility, and app-installed Ubuntu guests are SSH-only NAT [source].
- **Latency.** Key-press-to-picture in a guest is 20–30 ms against 11.5 ms on the host [docs].
- **Licence.** GPL-2.0-or-later with a CLA. Driving the installed binaries is fine; linking its crates is not.

On Linux hosts, plain containers already give native performance without a VM. On Windows and macOS, Guesthouse inherits the same platform limits as everyone else. So it solves no problem Gamer has. Revisit it in about six months if a Mac Linux-guest sandbox becomes a goal.

## 5. The Linux container design

This is Gamer's 2026 PoC model (Wolf, Docker, inputtino), with Punktfunk replacing Wolf and moonlight-web-stream.

- **One container per session** holds the Gamer runtime, Punktfunk, a headless gamescope (`PUNKTFUNK_COMPOSITOR=gamescope`), PipeWire and the emulator. Two Azahar sessions for a Pokémon trade are two containers.
- **Host devices passed in:** `/dev/dri` (or the NVIDIA container toolkit), `/dev/uinput`, `/dev/uhid`, optionally `vhci_hcd` for Steam Deck-class pads, and a `c 13:* rmw` cgroup rule for hotplugged input nodes. This mirrors Wolf's documented requirements [docs: `wolf/docs/.../quickstart.adoc:23-34`].
- **Ports:** Punktfunk's ports are configurable per instance (UDP 9777, 9778, TCP 47990 by default). GameStream ports are fixed, so leave Moonlight compatibility off in multi-container setups [source: `pf-host-config/src/listen.rs`].
- **Not yet proven:** Punktfunk publishes no container image and explains that its host is unsandboxed because it needs zero-copy encode, `/dev/uinput`, PipeWire and privileged compositor protocols [docs: `packaging/README.md:35-40`]. Nobody has run it in Docker. That is the first spike below.
- **Fallback:** if Punktfunk-in-a-container fails, Wolf is a proven containerized alternative (MIT, monthly releases, per-session compositor, zero-copy NVENC/VA-API).

Expected performance is native, because containers share the host kernel and GPU driver [estimate, high confidence].

## 6. What "native on Windows and macOS" costs

**It does not take over the host.** Punktfunk creates a virtual display per session on Windows and macOS, so the user's real monitor is not used. However, the host must have a logged-in user. The Windows host runs in the signed-in console session, and the macOS host is an app in the login session [docs: `support-matrix.md` notes 1 and 15]. Game windows live in that user's desktop session, so isolation is weaker than with containers.

**Multiple sessions.** Punktfunk serves up to 4 concurrent sessions, each with its own virtual display [source: `punktfunk-host/src/native.rs:252`]. `pf-seats` has a Windows backend for separate seats. Two emulator instances need separate data directories, which most emulators support through portable mode or a user-dir flag. That is package-definition data, not runtime code.

**OS-specific runtime code.** The parts that differ per OS are process supervision (Windows job objects against process groups), install formats (zip, dmg, AppImage), paths, and clock spoofing. That is a few modules behind traits, not a per-OS runtime.

**Clock spoofing is the one real gap.** libfaketime is Linux-only in practice. It works on macOS only for binaries not protected by SIP or the hardened runtime, and Windows has no equivalent. Emulators' built-in clock settings are the better route on every OS. Dolphin has a custom RTC, Azahar has a fixed initial clock, and melonDS has an RTC offset setting [estimate, from my knowledge; verify per emulator]. This also fits server-generated configs better than an injected library.

## 7. Hardware tests to run next

None of these could run here, because this workspace has no GPU, KVM or input devices.

1. **Linux container spike (most important).** On an NVIDIA box and an AMD box: one Docker container with Punktfunk + gamescope + Azahar, streamed to the browser client and a native client. Then two containers at once. Measure latency, encoder used (zero-copy or not), and gamepad hotplug.
2. **Windows native spike.** On the Legion Go: the Punktfunk Windows host with two Azahar instances on two virtual displays. Check input isolation between sessions and AMF encode latency.
3. **macOS native spike.** On the M4 MacBook Pro: the Punktfunk macOS host with native Dolphin and Azahar. Check how a game window is placed on the session's virtual display, and that game input arrives (Punktfunk notes that games reading Apple's GameController framework do not see posted events, but its virtual controllers are signed to appear as real pads).
4. **Optional, only if Linux-only workloads matter on Mac:** measure an emulator in a krun-gaming or Guesthouse Kosmodrom guest. Updating the Mac to macOS 27.2.1 (build 26B131) is required for Guesthouse.

## 8. Cross-checks of the earlier chatbot summary

- The crate names `pf-capture`, `pf-encode`, `pf-encode-core` and `pf-inject` are correct; they are nested under `crates/host/`.
- "Guesthouse provides GPU virtualization across all three OSes" is true for Windows guests. Linux guests are a preview on Linux hosts, use Dozen on Windows hosts, and are nightly on Macs.
- "FX Steam Launcher implements hardware-accelerated streaming" is true, but its path is not zero-copy (libkrun copies the scanout to CPU memory) and it sets bitrate only once per session [source: steamac `StreamCapture.swift`, `StreamVideo.swift:280`].
- "Kosmodrom versus PVG": Linux guests now use a Kosmodrom-only device that never touches Apple's ParavirtualizedGraphics device, which also skips the build guard [source: `mac/host/src/graphics_device.rs:45-54`]. That path is unproven on unprofiled builds.
- Gamer's `ARCHITECTURE.md` still describes Wolf + moonlight-web-stream on cloud VMs. It should be rewritten around this decision once the spikes confirm it.
