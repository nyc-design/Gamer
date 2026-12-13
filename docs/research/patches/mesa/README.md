# Guest Mesa patch series

Every Gamer guest image, on Mac and on Windows, is meant to build the same Mesa with this one patch series. The target is Mesa 26.3.2. Each patch touches a different driver, so a patch that a host does not use is inert there. For example, patch 0003 changes only the d3d12 driver, which the Mac guest never loads.

On 2026-12-13 all three patches applied in order, without fuzz, to a clean Mesa 26.3.2 tree.

| Patch | Driver | Needed on | Tested |
|---|---|---|---|
| `0001-vl-compositor-rgb-to-yuv-csc.patch` | `vl_compositor` (shared video layer) | Mac (virgl); harmless elsewhere | On Mesa 26.3.1 in the OmacVM guest; the user confirmed correct colours. See [mac-linux-vm-2026-12.md](../../mac-linux-vm-2026-12.md) section 3.1. |
| `0002-virgl-video-feedback-retry-and-trace.patch` | virgl | Mac | On Mesa 26.3.1 in the OmacVM guest. It still holds test switches and must be reduced to the `VIRGL_FB_RETRY` retry before it goes into an image. See section 3.2 of the same doc. |
| `0003-d3d12-video-proc-typed-copy-of-typeless-input.patch` | d3d12 | Windows (WSL) | On Mesa 26.3.2 in WSL with a debug build. See [windows-linux-guest-2026-12.md](../../windows-linux-guest-2026-12.md) section 3. |

Patches 0001 and 0002 have not yet been rebuilt and run on 26.3.2 in the Mac guest. That rebuild is needed before the Mac guest moves from 26.3.1 to 26.3.2.

A single build configuration covers both guests. It enables the virgl driver for the Mac's virtio-gpu, the d3d12 driver for WSL, and softpipe. The WSL test build showed that softpipe is required, because VA reaches d3d12 on WSL's vgem render node only through `vl_vgem_drm_screen_create`, which needs the DRI software path (`HAVE_DRISW_KMS`). The Vulkan drivers are Venus for the Mac guest and Dozen (`microsoft-experimental`) for WSL. This combined configuration has not been built yet; the WSL test build used `-Dgallium-drivers=d3d12,softpipe`.
