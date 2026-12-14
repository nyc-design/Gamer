# Guest Mesa patch series

Every Gamer guest image, on Mac and on Windows, is meant to build the same Mesa with this one patch series. The target is Mesa 26.3.2. Each patch touches a different part of Mesa, so a patch for a driver that a host does not load has no effect there. For example, patches 0002 and 0003 change only the d3d12 driver, which the Mac guest never loads.

On 2026-12-13 patches 0001–0004 applied in order to a clean Mesa 26.3.2 index (`959338a`).

| Patch | Driver | Needed on | Tested |
|---|---|---|---|
| `0001-vl-compositor-rgb-to-yuv-csc.patch` | `vl_compositor` (shared video layer) | Mac and Windows (virgl) | On Mesa 26.3.1 in the OmacVM guest; the user confirmed correct colours. See [mac-linux-vm-2026-12.md](../../mac-linux-vm-2026-12.md) section 3.1. |
| `0002-d3d12-video-proc-typed-copy-of-typeless-input.patch` | d3d12 | Windows (WSL) | On Mesa 26.3.2 in WSL with a debug build. See [windows-linux-guest-2026-12.md](../../windows-linux-guest-2026-12.md) section 3. |
| `0003-d3d12-keep-default-layout-for-scanout-render-targets.patch` | d3d12 | Windows (WSL) | On Mesa 26.3.2 in the Arch WSL guest: GBM scanout buffers now allocate, and headless sway starts. See the Windows doc, section 3. |
| `0004-vl-compositor-upload-constants.patch` | `vl_compositor` graphics path | Shared virgl guest | Windows guest Mesa 26.3.1 with 0001. See the [decoded color tests](../../gpu-substrate-checkpoint.md#green-output-and-native-parity-2026-12-13). |
| `0005-virgl-video-encode-fence.patch` | virgl video | Shared virgl guest | On Mesa 26.3.2 on both hosts on 2026-12-14, as an injected VA-API driver. The driver returns the fence of an encode's submission, so `vaSyncBuffer` reports whether the host has finished the frame. On the Mac the stream is broken without the patch (Punktfunk logs "encode stall detected"). The host's fence ring builds on this patch. See "The Mac with the same two fixes" in [gpu-substrate-checkpoint.md](../../gpu-substrate-checkpoint.md) (PR 25). |

The image built from `runtime/image` runs Mesa 26.3.2 with patches 0001–0004 on both hosts. Patch 0005 joins the packaged series with `MESA_BUILD=26.3.2-g2`.

Patch 0005 replaces the encode-feedback retry used in the first Mac tests. That retry was a stopgap and must not go into an image; it is kept only as a record in [../test-only/](../test-only/).

To try a new patch before adding it here, copy it into a running guest as `/tmp/candidate-<name>.patch` and run `scripts/research/guest-bench/build-test-mesa.sh` there. The script builds a virgl-only Mesa with this series plus the candidate into `/opt/mesa-test`, and `LIBVA_DRIVERS_PATH=/opt/mesa-test/lib/dri` selects its VA-API driver. A patch joins this folder only when it has been tested on both hosts. Adding it starts a Mesa build (`.github/workflows/gamer-mesa.yml`), so `MESA_BUILD` in `runtime/image/Dockerfile` must be raised in the same commit.

The QEMU Windows guest and OmacVM both use virgl and Venus. The earlier WSL build also enabled d3d12 and softpipe. The WSL test build showed that softpipe is required, because VA reaches d3d12 on WSL's vgem render node only through `vl_vgem_drm_screen_create`, which needs the DRI software path (`HAVE_DRISW_KMS`). The Vulkan drivers are Venus for the Mac guest and Dozen (`microsoft-experimental`) for WSL.

On 2026-12-13 this configuration was built as a release build in the Arch WSL guest, with both patches, and installed to `/opt/gamer-mesa`. The meson options were `-Dbuildtype=release -Db_ndebug=true -Dgallium-drivers=virgl,d3d12,softpipe -Dvulkan-drivers=virtio,microsoft-experimental -Dgallium-va=enabled -Dvideo-codecs=all -Dplatforms=wayland -Dglx=disabled -Degl=enabled -Dgbm=enabled -Dopengl=true -Dgles2=enabled -Dllvm=disabled -Dgallium-rusticl=false`. It produced both VA drivers (`d3d12_drv_video.so` and `virtio_gpu_drv_video.so`) and both Vulkan drivers (Dozen and Venus). The d3d12 side passed the probe test on WSL. The virgl side of this build has not run on the Mac yet, and the build was for x86_64 only.
