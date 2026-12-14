#!/bin/bash
# Boots the Gamer guest image (runtime/image, arm64) on OmacVM's runtime without the OmacVM app,
# with direct kernel boot, and waits until root can log in over SSH on 127.0.0.1:2224.
# Punktfunk's UDP port 9777 is forwarded from 127.0.0.1 as well, for image-stream.sh.
# Usage: image-boot.sh <image-dir> [tag]
#   image-dir  holds vmlinuz, initramfs.img and rootfs.qcow2 as written by runtime/image/build-disk.sh
#   tag        names the log files written to image-dir (default: image)
# QEMU runs with -snapshot, so every boot starts from the unchanged image.
# Stop the guest with:  ssh -p 2224 -i <image-dir>/vmkey root@127.0.0.1 poweroff
set -euo pipefail
image_dir=$(cd "$1" && pwd)
tag=${2:-image}
runtime=${OMACVM_RUNTIME:-$HOME/Applications/OmacVM.app/Contents/Resources/runtime}
[ -f "$image_dir/vmkey" ] || ssh-keygen -q -t ed25519 -N '' -f "$image_dir/vmkey"
# systemd installs this credential as root's authorized key. It goes on the kernel command line
# because a direct kernel boot of the arm64 virt machine has no firmware to carry SMBIOS strings.
key=$(base64 < "$image_dir/vmkey.pub" | tr -d '\n')

# OMACVM_COCOA_HIDDEN keeps OmacVM's QEMU window off the screen; its display still provides the
# GL context that the virtual GPU needs.
OMACVM_COCOA_HIDDEN=1 OMACVM_VULKAN_DRIVER=kosmickrisp OMACVM_LOGS="$image_dir" \
nohup "$runtime/bin/OmacVM" -name "Gamer image $tag" \
  -machine virt,gic-version=3 -accel hvf -cpu host,pmu=off -smp "${CPUS:-6}" -m "${MEMORY_MB:-6144}M" -nodefaults \
  -kernel "$image_dir/vmlinuz" -initrd "$image_dir/initramfs.img" \
  -append "root=/dev/vda rw net.ifnames=0 console=ttyAMA0 loglevel=6 systemd.set_credential_binary=ssh.authorized_keys.root:$key" \
  -drive "if=virtio,file=$image_dir/rootfs.qcow2,format=qcow2" -snapshot \
  -device virtio-gpu-gl-pci,xres=1920,yres=1080,romfile=,blob=true,venus=true,hostmem=4096M \
  -display cocoa,gl=on \
  -device virtio-keyboard-pci,romfile= -device virtio-tablet-pci,romfile= \
  -netdev "user,id=net0,hostfwd=tcp:127.0.0.1:2224-:22,hostfwd=udp:127.0.0.1:9777-:9777" -device virtio-net-pci,netdev=net0,romfile= \
  -serial "file:$image_dir/serial-$tag.log" -monitor none \
  > "$image_dir/qemu-$tag.log" 2>&1 &
qemu_pid=$!
echo "QEMU started (pid $qemu_pid); waiting for the guest"
for attempt in $(seq 40); do
  sleep 3
  kill -0 "$qemu_pid" 2>/dev/null || { echo "QEMU exited; see $image_dir/qemu-$tag.log"; exit 1; }
  if ssh -p 2224 -i "$image_dir/vmkey" -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null \
       -o ConnectTimeout=3 -o BatchMode=yes -o LogLevel=ERROR root@127.0.0.1 'echo up' 2>/dev/null | grep -q up; then
    echo "guest is up after about $((attempt * 3)) s"; exit 0
  fi
done
echo "Guest did not come up; see $image_dir/serial-$tag.log"; exit 1
