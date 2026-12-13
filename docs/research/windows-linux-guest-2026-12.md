# Gamer on Windows: Linux guest viability test

Test dates: 2026-12-13 onward, in progress. Goal: run the same Linux guest image as on the Mac ([mac-linux-vm-2026-12.md](mac-linux-vm-2026-12.md)) on the user's Windows machine, with hardware encode, Dolphin with vkSlang, and unmodified Punktfunk.

Tags as in the other research documents: **[tested]** was run on the Windows machine, **[docs]** is a project's own claim, **[source]** was read in code, **[estimate]** is inference.

## 1. Test machine

Ryzen 7 5800H with Vega graphics, 13 GB of memory, Windows 11 Pro build 26300. WSL 2.4.13 (kernel 5.15.167) was already installed, and the hypervisor was already running, so no Windows feature had to be turned on. Docker Desktop's WSL distribution and a SudoMaker virtual display adapter are also installed.

The AMD driver was an OEM driver from March 2023 (31.0.12027.9001). On 2026-12-13 the user installed AMD Adrenalin 26.12.1 (31.0.21927.6001), because the old driver offered no D3D12 video encode (section 3).

## 2. Routes researched

| Route | Guest Vulkan | Guest hardware encode | State |
|---|---|---|---|
| WSL2, or a Hyper-V VM with GPU partitioning, through `dxgkrnl` | Mesa Dozen: Vulkan 1.2, not conformant, no tessellation, transform feedback or robustness2 [docs] | Mesa's d3d12 VA-API driver over D3D12 video. Microsoft supports AMD from Ryzen 4000 [docs] | Chosen first, because it needs no new host tooling |
| WINQ-EMU: QEMU with WHPX and Venus on Windows (alpha 10, April 2026) | Real Venus Vulkan onto the host's Vulkan driver; its author measured about 1.8× WSL2 in one Vulkan game [docs] | Decode only, through D3D11. Encode would need our own virglrenderer backend, the Windows counterpart of OmacVM's VideoToolbox patch | Fallback and parallel probe. Its external-memory shim was written against Intel's Vulkan driver |
| crosvm with gfxstream | Not demonstrated for Linux guests on Windows | None | Not pursued |

The freestream project (AGPL, November 2026) brought a Hyper-V GPU-partitioned Linux guest to AMD VA-API encode. It needed a shim in front of AMD's `amdxc64.so` and Mesa patches, including one for WSL's D3D12 runtime miscounting HEVC reference lists [docs]. Because of its licence, it serves only as a pointer to bugs.

The advisor's main point: hardware encode alone is not enough. The decisive gate is whether unmodified Punktfunk can pass a captured frame to the encoder without a CPU copy. WSL has no real render node; `/dev/dri/renderD128` is `vgem`, and the GPU is reached through `/dev/dxg`.

## 3. Results so far

- **WSL images.** WSL 2.4.13 cannot start the current Arch or Ubuntu 26.04 images (`Wsl/Service/E_UNEXPECTED`), while Ubuntu 24.04 starts [tested]. Updating WSL would change the host and Docker Desktop, so the test distro `gamer-test` is Ubuntu 24.04 with Mesa 26.3.2 from the kisak PPA. It is removed with `wsl --unregister gamer-test`.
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
- VPP, which Punktfunk uses to convert RGB to NV12, works on native VA surfaces, and `ffmpeg` with `scale_vaapi` converts and encodes. But VPP from the **imported** GBM buffer segfaults inside `vaEndPicture`, in WSL's D3D12 runtime `/usr/lib/wsl/lib/libd3d12core.so` (dated October 2023, shipped with WSL 2.4.13). Whether our import parameters, Mesa, or that runtime is at fault is not yet known.

The crash also happens when GL never touches the buffer, and with both XRGB and ARGB formats [tested]. GBM refuses linear buffers [tested]. The leading cause, from reading Mesa [source]: Mesa's d3d12 driver gives ordinary render-target textures the unordered-access flag and a TYPELESS format (`d3d12_resource.cpp`, around line 307). Its own comment there says TYPELESS formats are not valid video-processor input. The VA frontend avoids this only for its own surfaces, by passing `PIPE_BIND_CUSTOM`. The import check accepts the TYPELESS format, so the video processor is asked to read B8G8R8A8_TYPELESS. Processor creation then fails behind an `assert` that release builds compile out, and `ProcessFrames1` runs with no processor. A debug build of Mesa 26.3.2 confirmed this [tested]. The imported input arrives as DXGI format 90 (`B8G8R8A8_TYPELESS`), the driver reports no video-processing support for it, `CreateVideoProcessor` returns `E_INVALIDARG`, and the debug build stops at the `assert` in `d3d12_video_proc.cpp:169`. Mesa only makes the format TYPELESS when the device lacks `RelaxedFormatCastingSupported`, so this AMD driver with WSL 2.4.13's D3D12 runtime lacks relaxed casting. The fix is a small guest Mesa patch that keeps shared (exported) textures typed.

Building Mesa for WSL tests: VA reaches d3d12 on the vgem node only through `vl_vgem_drm_screen_create`, which needs `HAVE_DRISW_KMS`. That flag requires the DRI frontend and a software driver, so the build needs `-Dgallium-drivers=d3d12,softpipe -Dopengl=true -Dgbm=enabled -Degl=enabled`. Build script: `build-mesa.sh` in the Windows test folder; it takes a few minutes.

`vainfo` on WSL tries WSLg's Wayland display first and can segfault in `libva-wayland`. Use `vainfo --display drm --device /dev/dri/renderD128`, which matches what Punktfunk opens.

## 4. Next gates

1. **Zero-copy capture to encode.** Read how Punktfunk captures and imports frames, then test whether a headless compositor runs on the d3d12 driver with shareable GPU buffers that the d3d12 VA driver can import.
2. **Dolphin with vkSlang on Dozen.** Check the Vulkan features Dolphin and vkSlang actually need, then run Colosseum.
3. **WINQ-EMU probe.** Check Venus device enumeration on the AMD driver, and Dolphin with vkSlang.
4. **Input.** The stock WSL kernel lacks `CONFIG_UHID`.

Test scripts are in `C:\Users\neil\gamer-shader-test\wsl` on the Windows machine. Inline bash passed through PowerShell breaks quoting, so tests are written as script files and run with `wsl -d gamer-test -u root --exec /bin/bash -c "tr -d '\r' < /mnt/c/Users/neil/gamer-shader-test/wsl/<name>.sh > /tmp/x.sh; bash /tmp/x.sh"`.
