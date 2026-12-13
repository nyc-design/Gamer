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

## 4. Next gates

1. **Zero-copy capture to encode.** Read how Punktfunk captures and imports frames, then test whether a headless compositor runs on the d3d12 driver with shareable GPU buffers that the d3d12 VA driver can import.
2. **Dolphin with vkSlang on Dozen.** Check the Vulkan features Dolphin and vkSlang actually need, then run Colosseum.
3. **WINQ-EMU probe.** Check Venus device enumeration on the AMD driver, and Dolphin with vkSlang.
4. **Input.** The stock WSL kernel lacks `CONFIG_UHID`.

Test scripts are in `C:\Users\neil\gamer-shader-test\wsl` on the Windows machine. Inline bash passed through PowerShell breaks quoting, so tests are written as script files and run with `wsl -d gamer-test -u root --exec /bin/bash -c "tr -d '\r' < /mnt/c/Users/neil/gamer-shader-test/wsl/<name>.sh > /tmp/x.sh; bash /tmp/x.sh"`.
