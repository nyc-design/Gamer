#!/bin/bash
# Turns the Gamer guest image (a container image) into what a VM host boots: a root disk plus
# the kernel and initramfs for direct kernel boot. Mac and Windows hosts use these three files.
# Usage: build-disk.sh <image> <output-dir> [disk-size]
#   image        container image name, already built or pulled for the wanted architecture
#   output-dir   receives rootfs.qcow2, vmlinuz and initramfs.img
#   disk-size    size of the root filesystem (default 24G); the qcow2 only stores used blocks
# Boot it with: -kernel vmlinuz -initrd initramfs.img -append "root=/dev/vda rw" and the qcow2
# attached as a virtio disk.
set -euo pipefail
image=$1
output_dir=$(mkdir -p "$2" && cd "$2" && pwd)
disk_size=${3:-24G}

container=$(docker create "$image")
trap 'docker rm -f "$container" > /dev/null' EXIT

# A root container unpacks the export, so file owners and capabilities survive without sudo here.
docker export "$container" | docker run --rm -i -v "$output_dir":/out alpine:3.22 sh -euc '
  apk add --no-cache e2fsprogs tar qemu-img > /dev/null
  mkdir /rootfs
  tar --xattrs --xattrs-include="*" -xpf - -C /rootfs
  # docker export leaves these two as empty files, because Docker mounts over them.
  echo gamer > /rootfs/etc/hostname
  ln -sf ../run/systemd/resolve/stub-resolv.conf /rootfs/etc/resolv.conf
  # An empty machine-id makes systemd create one at boot without treating the boot as a first
  # boot, which would reapply unit presets and ask setup questions on the console.
  : > /rootfs/etc/machine-id
  # x86-64 Arch names the kernel vmlinuz-linux; Arch Linux ARM ships an uncompressed Image.
  if [ -f /rootfs/boot/vmlinuz-linux ]; then cp /rootfs/boot/vmlinuz-linux /out/vmlinuz; else cp /rootfs/boot/Image /out/vmlinuz; fi
  cp /rootfs/boot/initramfs-gamer.img /out/initramfs.img
  mkfs.ext4 -q -L gamer-root -d /rootfs /tmp/rootfs.ext4 '"$disk_size"'
  qemu-img convert -O qcow2 -c /tmp/rootfs.ext4 /out/rootfs.qcow2
  chmod a+r /out/*
'
ls -l "$output_dir"
