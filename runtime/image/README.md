# Gamer guest image (first draft)

Status: first draft, 2026-12-13. It builds in CI; nothing below is tested on a host until the "Tested" section says so.

This folder defines the one Linux userspace that every Gamer runtime machine runs. The design is in [docs/runtime-architecture.md](../../docs/runtime-architecture.md), and the evidence behind it is in [docs/research/](../../docs/research/). Linux hosts run the image as a container. Mac and Windows hosts boot the same files as a VM, because their GPU and encoder are reached through a virtual GPU device. The only build difference is the CPU architecture.

## What is in the image

| Part | Source | Why |
|---|---|---|
| Arch Linux (x86-64) or Arch Linux ARM (arm64) | Official `archlinux:base` image; Arch Linux ARM's own root filesystem tarball | Both test guests ran Arch, and it ships the Mesa, Hyprland and kernel versions that were tested. |
| Mesa with Gamer's patches | The distribution's own Mesa package build, with the series in [docs/research/patches/mesa/](../../docs/research/patches/mesa/README.md) applied, installed in place of the stock packages | The patches fix the colours of encoded video on the virtual GPU. Building the distribution's package keeps every driver and every package dependency as the distribution has them. |
| Punktfunk, unmodified | `github.com/punktfunk/punktfunk` at `348fb290`, built with default features | Virtual displays, capture, hardware encode and transport. Runs as the `gamer` user's `punktfunk-host.service`. |
| vkSlang | `github.com/Ataraxsys/vkSlang` at `061ebe2f`, installed as an implicit Vulkan layer that stays off until `ENABLE_VKSLANG=1` | Shaders. |
| Hyprland, XWayland, PipeWire, WirePlumber | Distribution packages | The compositor Punktfunk adds its outputs to, and audio. |
| rclone, FUSE, uv, libfaketime | Distribution packages | The session WebDAV mount, the script runner, and in-game clocks. |
| OpenSSH server, QEMU guest agent | Distribution packages | How a VM host reaches into the guest. No key is baked in (see "Booting as a VM"). |
| A kernel and an initramfs | Distribution kernel; `/boot/initramfs-gamer.img` built with the virtio disk modules | Used only when the image boots as a VM. |

Emulators and games are not in the image. They come from the session WebDAV.

The user is `gamer` (uid 1000) with passwordless sudo. In a VM, `gamer` is logged in on tty1 automatically and its shell starts Hyprland there. Hyprland's config (`hyprland.lua`) exports Hyprland's socket names to the user's systemd and then starts `punktfunk-host.service`, so Punktfunk always starts after the compositor it captures.

## Files

| File | Purpose |
|---|---|
| `Dockerfile` | The image definition for both architectures. Build it from the repository root. |
| `rootfs/` | Files copied over the root filesystem: the tty1 login, DHCP, the initramfs module list, the Hyprland config, and the Punktfunk service. |
| `build-disk.sh` | Converts a built image into `rootfs.qcow2`, `vmlinuz` and `initramfs.img` for VM hosts. |
| `../../.github/workflows/gamer-image.yml` | Builds both architectures on native runners, pushes `ghcr.io/nyc-design/gamer-image:draft-<run>-<arch>`, and publishes the VM files as prerelease `gamer-image-draft-<run>`. |

## Building

```sh
docker buildx build -f runtime/image/Dockerfile -t gamer-image:dev --load .
bash runtime/image/build-disk.sh gamer-image:dev out/
```

The Mesa build takes most of the time. CI caches each build stage, so a change to `rootfs/` rebuilds only the last stage.

## Booting as a VM

The VM files are booted with direct kernel boot, so the disk needs no bootloader or partition table:

```
-kernel vmlinuz -initrd initramfs.img -append "root=/dev/vda rw net.ifnames=0"
-drive file=rootfs.qcow2,format=qcow2,if=virtio
```

The host passes its SSH public key as a systemd credential on QEMU's command line, and systemd installs it for `root` at boot:

```
-smbios type=11,value=io.systemd.credential:ssh.authorized_keys.root=<public key line>
```

Release assets are limited to 2 GiB, so CI splits the disk. Join the parts with `cat gamer-<arch>-rootfs.qcow2.part* > rootfs.qcow2` (`copy /b` on Windows).

## Not pinned yet

The Punktfunk and vkSlang commits and the x86-64 Mesa package tag (`1-26.3.2-1`) are pinned. Every other package is whatever the distribution's rolling repositories hold on the build day, and `/usr/share/gamer-image-packages.txt` records what that was. Arch Linux ARM's Mesa package build is taken from its `master` branch, so the arm64 Mesa version can differ from x86-64. Pinning the repositories to a dated snapshot comes after the first working draft.

## Not done yet

- **Running as a container on a Linux host.** The image has no container entry point, and a container has no tty1 or display device for Hyprland to own. Punktfunk has never been run in a container. This needs a Linux machine with a GPU to test.
- **The Runtime agent, the WebDAV mount and session scripts.** None of them exist yet. The research scripts in `scripts/research/` stand in for them.
- **Moving a game window onto Punktfunk's output.** The research scripts do this by hand; it belongs in a session script.
- **Host launchers.** `scripts/research/windows-guest/gamer-launch.ps1` boots a hand-built disk; a launcher for this image on Windows and one for the Mac are the next step.

## Tested

**Windows, 2026-12-13, x86-64, `gamer-image-draft-4` plus the service changes that followed it.** Booted with `scripts/research/windows-guest/image-boot.ps1` on the Gamer-built TryOmarchy runtime (`r31g5`). The guest reached SSH about 10 seconds after QEMU started. `vainfo` listed H.264 and HEVC encode on the virtual GPU without `LIBVA_DRIVER_NAME`, and `vulkaninfo` listed the Venus device. Hyprland started on tty1 with `hyprland.lua`, and Punktfunk started from it and listened on port 9777. No client has connected to this image yet.

Nothing is tested on the Mac or on a Linux host.
