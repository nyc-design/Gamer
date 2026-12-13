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
| A | Does Dolphin with vkSlang render on the guest's Vulkan driver? | Pass | In progress: layer builds and loads on Dozen; game not yet seen rendering | Not studied |
| B | Can one process allocate a GBM buffer the way Punktfunk does, another render into it through EGL, and the first hardware-encode it via VAAPI? | Pass (implied by e2e) | Not run | Not studied |
| C | Does the encoder take the frame without a CPU copy of raw pixels? | Pass | Not run | Not studied |
| D | Could OmacVM's virtio-gpu host layer run with a Windows (D3D12) backend, and at what cost? | n/a | n/a | Not studied |
| E | Unmodified Punktfunk end-to-end stream that the user checks visually | Pass | Fail (0 frames) | Not studied |

## Decision rules

- If gate A fails on WSL, WSL is out as the substrate. The sway outcome does not matter in that case.
- If gate B passes and only wlroots' PRIME check blocks, a narrow wlroots patch is justified. Prove first that sway loads the patched library.
- If gate B fails below the compositor, patching compositors cannot help. Weigh fixes at the Mesa level against gate D.
- The common compositor is chosen only after the substrate is proven. The Mac guest keeps Hyprland as the reference until then.

## Current experiment

Gate D (started 2026-12-13, after the user pointed out that the advisor's step-back advice had not been followed). WSL work is paused.

The Mac runtime is OmacVM's patched QEMU plus virglrenderer (Venus for Vulkan; a VA-API-to-VideoToolbox video backend, `virgl_video_vt.c`) plus KosmicKrisp (Vulkan on Metal). The Windows equivalent of that stack already exists as a public project: **WINQ-EMU** (github.com/cmspam/winq-emu, QEMU fork cmspam/winq-emu-qemu, virglrenderer fork winq-emu-virglrenderer). It is QEMU 11.0.0 on Windows using the Windows Hypervisor Platform (WHPX) as the accelerator, with virglrenderer 1.3.0 ported to Windows and Venus Vulkan forwarding to the host GPU's own Vulkan driver (`-device virtio-vga-gl,blob=on,hostmem=4G,venus=on`). It also has experimental VA-API *decode* through D3D11. It has no hardware *encode* backend. The guest would then run the same Mesa virtio-gpu and Venus drivers as the Mac guest.

Open questions for gate D: whether WINQ-EMU runs headless; whether a Wayland compositor (Hyprland) gets KMS from its virtio-gpu; what a Windows encode backend for virglrenderer's video protocol would take (D3D11/D3D12 video encode or Media Foundation, the counterpart of `virgl_video_vt.c`); and whether it needs the WHPX Windows feature enabled on the host.

### Gate A on WSL (paused)

Script `gateA-run.sh` in the Windows test folder (runs as `gamer`, output in `/home/gamer/gateA/out`). Findings (2026-12-13):

- vkSlang (commit 061ebe2) builds in the guest, and `vulkaninfo` lists its layer on Dozen.
- The Arch `dolphin-emu` 2609 package has no Wayland Qt plugin installed, so Dolphin runs through XWayland. Removing WSLg's read-only `/tmp/.X11-unix` mount lets sway start its own XWayland.
- XWayland presents through `zwp_linux_dmabuf`, so it hits the same wlroots PRIME check as Punktfunk. The earlier wlroots patch test was invalid: `/usr/bin/sway` has the file capability `cap_sys_nice`, so the dynamic loader ignores `LD_LIBRARY_PATH`. Starting sway through `/usr/lib64/ld-linux-x86-64.so.2 --library-path /opt/gamer-wlroots/lib` loads the patched wlroots. With `WLR_DMABUF_ALLOW_NON_PRIME=1`, sway logs "not a PRIME buffer; renderer import decides", EGL import does not fail, and XWayland no longer crashes.
- In 30 seconds Dolphin inserted the vkSlang layer only once and then unloaded it. The user saw Dolphin's dialog "Failed to create Vulkan instance." The cause is our Mesa build, not WSL. Dozen in that build offers only `VK_KHR_surface`, with no `VK_KHR_xlib_surface`, `VK_KHR_xcb_surface` or `VK_KHR_wayland_surface`, because the build did not enable the X11 and Wayland Vulkan platforms. Next: rebuild with `-Dplatforms=x11,wayland`.
