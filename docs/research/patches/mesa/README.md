# Guest Mesa patch series

Every Gamer guest image, on Mac and on Windows, is meant to build the same Mesa with this one patch series. The target is Mesa 26.3.2. Each patch touches a different part of Mesa, so a patch for a driver that a host does not load has no effect there. For example, patch 0002 changes only the d3d12 driver, which the Mac guest never loads.

On 2026-12-13 both patches applied in order, without fuzz, to a clean Mesa 26.3.2 tree.

| Patch | Driver | Needed on | Tested |
|---|---|---|---|
| `0001-vl-compositor-rgb-to-yuv-csc.patch` | `vl_compositor` (shared video layer) | Mac (virgl); harmless elsewhere | On Mesa 26.3.1 in the OmacVM guest; the user confirmed correct colours. See [mac-linux-vm-2026-12.md](../../mac-linux-vm-2026-12.md) section 3.1. |
| `0002-d3d12-video-proc-typed-copy-of-typeless-input.patch` | d3d12 | Windows (WSL) | On Mesa 26.3.2 in WSL with a debug build. See [windows-linux-guest-2026-12.md](../../windows-linux-guest-2026-12.md) section 3. |

Patch 0001 has not yet been rebuilt and run on 26.3.2 in the Mac guest. That rebuild is needed before the Mac guest moves from 26.3.1 to 26.3.2.

The encode-feedback retry used in the Mac tests is not part of this series and must not go into an image. It was a stopgap for testing, and the real fix belongs in OmacVM's virglrenderer on the host. The patch is kept only as a record in [../test-only/](../test-only/).

A single build configuration covers both guests. It enables the virgl driver for the Mac's virtio-gpu, the d3d12 driver for WSL, and softpipe. The WSL test build showed that softpipe is required, because VA reaches d3d12 on WSL's vgem render node only through `vl_vgem_drm_screen_create`, which needs the DRI software path (`HAVE_DRISW_KMS`). The Vulkan drivers are Venus for the Mac guest and Dozen (`microsoft-experimental`) for WSL. This combined configuration has not been built yet; the WSL test build used `-Dgallium-drivers=d3d12,softpipe`.
