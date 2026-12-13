# Gamer on Windows: Linux guest viability test

Test dates: 2026-12-13 onward, in progress. Goal: run the same Linux guest image as on the Mac ([mac-linux-vm-2026-12.md](mac-linux-vm-2026-12.md)) on the user's Windows machine, with hardware encode, Dolphin with vkSlang, and unmodified Punktfunk.

Tags as in the other research documents: **[tested]** was run on the Windows machine, **[docs]** is a project's own claim, **[source]** was read in code, **[estimate]** is inference.

## 1. Test machine

Ryzen 7 5800H with Vega graphics, 13 GB of memory, Windows 11 Pro build 26300. WSL 2.4.13 (kernel 5.15.167) was already installed, and the hypervisor was already running, so no Windows feature had to be turned on. Docker Desktop's WSL distribution and a SudoMaker virtual display adapter are also installed.

The AMD driver was an OEM driver from March 2023 (31.0.12027.9001). On 2026-12-13 the user installed AMD Adrenalin 26.12.1 (31.0.21927.6001), because the old driver offered no D3D12 video encode (section 3).

Later on 2026-12-13 the user approved updating WSL so the guest could run Arch, like the Mac. WSL is now 3.0.5 with kernel 6.18.58.1. The update did not change WSL's D3D12 runtime (`libd3d12core.so`, still dated October 2023), and the new kernel still lacks `CONFIG_UHID`.

## 2. Routes researched

| Route | Guest Vulkan | Guest hardware encode | State |
|---|---|---|---|
| WSL2, or a Hyper-V VM with GPU partitioning, through `dxgkrnl` | Mesa Dozen: Vulkan 1.2, not conformant, no tessellation, transform feedback or robustness2 [docs] | Mesa's d3d12 VA-API driver over D3D12 video. Microsoft supports AMD from Ryzen 4000 [docs] | Chosen first, because it needs no new host tooling |
| WINQ-EMU: QEMU with WHPX and Venus on Windows (alpha 10, April 2026) | Real Venus Vulkan onto the host's Vulkan driver; its author measured about 1.8× WSL2 in one Vulkan game [docs] | Decode only, through D3D11. Encode would need our own virglrenderer backend, the Windows counterpart of OmacVM's VideoToolbox patch | Fallback and parallel probe. Its external-memory shim was written against Intel's Vulkan driver |
| crosvm with gfxstream | Not demonstrated for Linux guests on Windows | None | Not pursued |

The freestream project (AGPL, November 2026) brought a Hyper-V GPU-partitioned Linux guest to AMD VA-API encode. It needed a shim in front of AMD's `amdxc64.so` and Mesa patches, including one for WSL's D3D12 runtime miscounting HEVC reference lists [docs]. Because of its licence, it serves only as a pointer to bugs.

The advisor's main point: hardware encode alone is not enough. The decisive gate is whether unmodified Punktfunk can pass a captured frame to the encoder without a CPU copy. WSL has no real render node; `/dev/dri/renderD128` is `vgem`, and the GPU is reached through `/dev/dxg`.

## 3. Results so far

- **WSL images.** WSL 2.4.13 could not start the current Arch or Ubuntu 26.04 images (`Wsl/Service/E_UNEXPECTED`), while Ubuntu 24.04 started [tested]. The first tests therefore ran in `gamer-test`, which is Ubuntu 24.04 with Mesa 26.3.2 from the kisak PPA. After the update to WSL 3.0.5, the official `archlinux` image installs and starts as the distro `gamer-arch` [tested], which is now the test guest. Installing with `--no-launch` skips pacman's keyring setup, so `pacman-key --init` and `pacman-key --populate archlinux` must run first. Each test distro is removed with `wsl --unregister <name>`.
- **Graphics.** OpenGL is the D3D12 driver on the AMD GPU (OpenGL 4.2). Vulkan is Dozen 1.2.363 with conformance version 0.0.0.0 [tested].
- **Encode with the 2023 driver.** VA-API listed decode only. The Mesa build contains the D3D12 encoder, and native AMF encode on Windows worked, so the driver was the cause [tested].
- **Encode with Adrenalin 26.12.1.** H.264 and HEVC encode entry points appear. H.264 passes: 600 frames at 1080p60 encoded at about 170 fps and decode cleanly, and 6,000 frames at 720p ran with no crash and no growth in open file handles [tested]. HEVC fails on the first frame, even without B-frames and with one reference frame (`Failed to end picture encode`) [tested]. This matches the HEVC reference-list bug above, so it should be fixable with our own Mesa patch carried in the guest image [estimate].

### What unmodified Punktfunk needs from the guest [source]

Read in Punktfunk at commit 348fb29. Punktfunk opens VA-API with `vaGetDisplayDRM` on a render node. It takes the node from its GPU pick, then `PUNKTFUNK_RENDER_NODE`, then `/dev/dri/renderD128`. It never sets `LIBVA_DRIVER_NAME`, so the guest environment must set `LIBVA_DRIVER_NAME=d3d12`. The VA-API encoder runs inside the Punktfunk process, so that variable reaches it even though the separate encode worker filters its environment.

The encoder needs an EncSlice entry point for H.264 High or HEVC, the CBR rate-control mode, packed sequence and slice headers, and VideoProc. Punktfunk converts RGB to NV12 in VA's video processing. It imports captured frames with `vaCreateSurfaces` and `DRM_PRIME_2`, which means as dmabufs (Linux shareable GPU buffers).

Capture goes through PipeWire and the desktop portal, or directly through `ext-image-copy-capture`. Supported compositors are KWin, wlroots-based ones, Mutter, gamescope, Hyprland, niri, Umbriel and mango. Gamescope is the only one Punktfunk launches itself (`gamescope --backend headless`). WSLg's Weston is not supported.

If the compositor does not accept the dmabuf-only offer, Punktfunk falls back to copying frames through the CPU, which Gamer does not allow. If a dmabuf import fails, Punktfunk resets the encoder and ends the session after five resets. The log line `capture pipeline resolved: dmabuf-passthrough → amd-intel` shows the zero-copy path, and `cpu → amd-intel` or `never accepted the dmabuf-only offer` shows the copy path. On AMD, Punktfunk tries Vulkan Video first for HEVC and AV1, which needs `VK_EXT_physical_device_drm`; Dozen probably lacks it, so Punktfunk should fall through to VA-API [estimate].

### Shareable buffers on the d3d12 driver [docs]

freestream's root-cause notes report that Mesa's d3d12 driver on a WSL or GPU-partitioned render node cannot export or import dmabufs. `gbm_bo_get_fd` returns -1, `vaExportSurfaceHandle` fails, and EGL offers no dmabuf import. freestream fixed this with a Mesa patch that keeps D3D12 shared heaps and exports the D3D12 shared handle as a file descriptor, after which VA export, EGL import, GL drawing and VA encode worked together. That patch removed a shared-heap flag in an earlier patch of its own, so whether stock Mesa 26.3.2 fails the same way had to be tested here.

### Gate A3 on stock Mesa 26.3.2 [tested]

The probes are `dmabuf_probe.c` and `share_probe.c` in the Windows test folder. Their results on stock kisak Mesa 26.3.2 differ from freestream's report:

- `gbm_bo_get_fd` succeeds. The fd is `anon_inode:dxgresource`, which is a D3D12 shared resource in GPU memory, not a vgem system-memory buffer. This matches the stock code: Mesa's d3d12 driver exports an fd by creating a D3D12 shared handle (`d3d12_resource_get_handle`) and imports one with `OpenSharedHandle` (`d3d12_resource_from_handle`).
- EGL on the GBM platform offers `EGL_EXT_image_dma_buf_import` with modifiers. GL can import that fd as an EGLImage and render into it, and the framebuffer is complete.
- VA-API accepts the same fd through `vaCreateSurfaces` with `DRM_PRIME_2`, which is the call Punktfunk uses.
- `vaExportSurfaceHandle` fails. Punktfunk does not need VA export.
- The d3d12 VA driver offers CBR and packed sequence, picture and slice headers for H.264 High and HEVC Main, so Punktfunk's encoder requirements are met.
- VPP, which Punktfunk uses to convert RGB to NV12, works on native VA surfaces, and `ffmpeg` with `scale_vaapi` converts and encodes. But VPP from the **imported** GBM buffer segfaults inside `vaEndPicture`, in WSL's D3D12 runtime `/usr/lib/wsl/lib/libd3d12core.so` (dated October 2023, shipped with WSL 2.4.13). The cause is in Mesa and is explained below.

The crash also happens when GL never touches the buffer, and with both XRGB and ARGB formats [tested]. GBM refuses linear buffers [tested]. The leading cause, from reading Mesa [source]: Mesa's d3d12 driver gives ordinary render-target textures the unordered-access flag and a TYPELESS format (`d3d12_resource.cpp`, around line 307). Its own comment there says TYPELESS formats are not valid video-processor input. The VA frontend avoids this only for its own surfaces, by passing `PIPE_BIND_CUSTOM`. The import check accepts the TYPELESS format, so the video processor is asked to read B8G8R8A8_TYPELESS. Processor creation then fails behind an `assert` that release builds compile out, and `ProcessFrames1` runs with no processor. A debug build of Mesa 26.3.2 confirmed this [tested]. The imported input arrives as DXGI format 90 (`B8G8R8A8_TYPELESS`), the driver reports no video-processing support for it, `CreateVideoProcessor` returns `E_INVALIDARG`, and the debug build stops at the `assert` in `d3d12_video_proc.cpp:169`. Mesa only makes the format TYPELESS when the device lacks `RelaxedFormatCastingSupported`, so this AMD driver with WSL 2.4.13's D3D12 runtime lacks relaxed casting.

### Fix for the VPP crash [tested]

The fix is guest Mesa patch [0002-d3d12-video-proc-typed-copy-of-typeless-input.patch](patches/mesa/0002-d3d12-video-proc-typed-copy-of-typeless-input.patch). It belongs to the one patch series that every guest builds ([patches/mesa/README.md](patches/mesa/README.md)). When the video processor's input has a TYPELESS format, the patch copies the input on the GPU into a typed texture of the same size and feeds that texture to the processor. The copy is GPU to GPU, so it adds no CPU frame copy. The typed textures sit in a ring of four slots, and a slot is reused only after the frame that last read it has finished. The patch also makes a failed processor creation fail the frame, instead of recording work that crashes the D3D12 runtime.

Changing the allocation instead, so that shared textures stay typed, was rejected. Mesa's compositor and GL paths may rely on the current TYPELESS allocation, so that change could break them.

The first version of the copy relied on the context flush that `d3d12_video_processor_flush` already performs. Rounds then intermittently read back black, so the video queue sometimes read the copy before it had landed. An explicit fence after the copy, which the video queue waits on, fixed this. Why the existing flush did not order the copy is not understood.

Results with the final patch on a debug build of Mesa 26.3.2 in `gamer-test`: five runs of `share_probe` with 4 frames each, and two runs with 40 frames each, all read back the expected BT.709 values (for example Y=118 U=162 V=97 for RGB 0.25/0.5/0.75), with no crash.

The same patch then ran in a release build on Arch (`gamer-arch`), built with the shared guest configuration and the full production series from [patches/mesa/README.md](patches/mesa/README.md). Five runs of 4 frames and two runs of 200 frames all read back the expected values, with no crash [tested]. The VA driver in that test came from this build. The probe waits for each frame before drawing the next. Frames therefore never overlap, and the ring's wait on an earlier frame has not been tested under load.

### Differences from the Mac guest

The user's rule is to keep the Windows and Mac guests as close as possible. After the WSL update, two differences remain. The GPU transport is forced by the host, and the Arch flavour is an open choice:

- **Guest distribution.** Both guests now run Arch. The Mac guest is Omarchy, which is Arch with Omarchy's desktop setup, while the Windows guest is the plain WSL Arch image. Whether Gamer's guest image should be plain Arch on both is not decided yet.
- **GPU transport.** The Mac guest reaches the GPU through virtio-gpu (virgl for GL and video, Venus for Vulkan). The WSL guest reaches it through dxgkrnl (the d3d12 driver for GL and video, Dozen for Vulkan). Both drivers are built from the same Mesa with the same patch series, so only the driver loaded at run time differs.

Punktfunk, vkSlang, Dolphin and the session scripts are the same on both. Builds differ only by CPU architecture.

### Headless compositor on the d3d12 driver [tested]

Hyprland 0.57 cannot start in the WSL guest. Its backend library, aquamarine, creates its buffer allocator only from a DRM display backend. WSL's DRM devices are vgem nodes with no display, so that backend fails and Hyprland aborts with `CBackend::create() failed!`. The Mac guest runs Hyprland, so this is a compositor difference between the guests.

Headless sway 1.12, set up as in Punktfunk's own `scripts/headless/env.sh`, renders on the d3d12 driver (`GL renderer: D3D12 (AMD Radeon(TM) Graphics)`). It offers `zwp_linux_dmabuf_v1`, `ext_image_copy_capture_manager_v1` and `zwlr_screencopy_manager_v1`. Its first run failed to allocate output buffers. wlroots asks GBM for `SCANOUT | RENDERING` buffers, and Mesa's d3d12 driver turns any scanout buffer into a ROW_MAJOR texture, which D3D12 refuses as a render target. A probe (`gbm_usage_probe.c`) confirmed that `RENDERING` alone allocates while `SCANOUT`, `SCANOUT | RENDERING` and `LINEAR | RENDERING` fail. Upstream Mesa still has the same code.

Patch [0003-d3d12-keep-default-layout-for-scanout-render-targets.patch](patches/mesa/0003-d3d12-keep-default-layout-for-scanout-render-targets.patch) keeps the default layout for a scanout buffer that is also a render target, and keeps ROW_MAJOR for explicitly linear buffers. Nothing scans out on WSL. With the patch, scanout allocations succeed, linear ones still fail, and sway allocates its 1280x720 output buffers.

The Gamer guest Mesa is installed as the system Mesa (`/usr`) in `gamer-arch`. A copy in `/opt` was not enough, because GBM loads `libgallium` through its own search path.

Building Mesa for WSL tests: VA reaches d3d12 on the vgem node only through `vl_vgem_drm_screen_create`, which needs `HAVE_DRISW_KMS`. That flag requires the DRI frontend and a software driver, so the build needs `-Dgallium-drivers=d3d12,softpipe -Dopengl=true -Dgbm=enabled -Degl=enabled`. Build script: `build-mesa.sh` in the Windows test folder; it takes a few minutes.

`vainfo` on WSL tries WSLg's Wayland display first and can segfault in `libva-wayland`. Use `vainfo --display drm --device /dev/dri/renderD128`, which matches what Punktfunk opens.

## 4. Next gates

1. **Zero-copy capture to encode, end to end.** The probe-level path now works with patch 0002. Next, run a headless compositor (gamescope or sway) on the d3d12 driver with unmodified Punktfunk and `LIBVA_DRIVER_NAME=d3d12`, and check that Punktfunk's log reports `dmabuf-passthrough`.
2. **Dolphin with vkSlang on Dozen.** Check the Vulkan features Dolphin and vkSlang actually need, then run Colosseum.
3. **HEVC encode.** It fails on the first frame.
4. **WINQ-EMU probe.** Check Venus device enumeration on the AMD driver, and Dolphin with vkSlang. Installing WINQ-EMU changes the host, so it needs the user's approval.
5. **Input.** The stock WSL kernel lacks `CONFIG_UHID`.

Test scripts are in `C:\Users\neil\gamer-shader-test\wsl` on the Windows machine, and the production patch series is copied to its `series` folder. `arch-build.sh` builds and installs the guest Mesa in `gamer-arch`, and `arch-probe.sh` runs the probes against it. Inline bash passed through PowerShell breaks quoting, so tests are written as script files and run with `wsl -d gamer-test -u root --exec /bin/bash -c "tr -d '\r' < /mnt/c/Users/neil/gamer-shader-test/wsl/<name>.sh > /root/x.sh; bash /root/x.sh"`. WSL stops between calls and clears `/tmp`, so test artifacts live in `/root`. `share_probe` takes `PROBE_ROUNDS` to set the number of frames.
