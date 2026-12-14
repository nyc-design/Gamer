#!/bin/bash
# One probe stream from a guest booted with image-boot.sh, with moving content (vkcube), to measure
# the frame rate and latency of the Gamer guest image on a Mac. The Mac counterpart of
# ../windows-guest/image-stream.ps1. Pairs the probe first, because every boot starts from a clean
# disk and so has a new Punktfunk identity.
# Usage: image-stream.sh <image-dir> [tag] [seconds]
#   PROBE    path of punktfunk-probe (default: ~/gamer-build/punktfunk/target/release/punktfunk-probe)
#   MODE     stream mode (default 2400x1504x165)
#   CONTENT  command that draws in the guest (default: vkcube --wsi wayland)
set -uo pipefail
image_dir=$(cd "$1" && pwd)
tag=${2:-stream}
seconds=${3:-40}
probe=${PROBE:-$HOME/gamer-build/punktfunk/target/release/punktfunk-probe}
mode=${MODE:-2400x1504x165}
content=${CONTENT:-vkcube --wsi wayland}
export NO_COLOR=1

guest() {
  ssh -p 2224 -i "$image_dir/vmkey" -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null \
    -o BatchMode=yes -o LogLevel=ERROR root@127.0.0.1 'sudo -u gamer XDG_RUNTIME_DIR=/run/user/1000 bash'
}

pin=$(echo "punktfunk-host ctl pair arm --ttl 600 2>&1 | sed -n 's/^pin *\([^ ]*\).*/\1/p'" | guest | head -1)
[ -n "$pin" ] || { echo "could not arm pairing in the guest"; exit 1; }
fingerprint=$(echo "$pin" | "$probe" --connect 127.0.0.1:9777 --pair - 2>&1 | grep -oE -- '--pin [0-9a-f]{64}' | head -1 | cut -d' ' -f2)
[ -n "$fingerprint" ] || { echo "pairing failed"; exit 1; }

"$probe" --connect 127.0.0.1:9777 --pin "$fingerprint" --mode "$mode" --codec hevc \
  --seconds "$seconds" --out "$image_dir/$tag.hevc" 2> "$image_dir/$tag-probe.log" &
probe_pid=$!
sleep 8
guest <<EOF
export WAYLAND_DISPLAY=\$(ls \$XDG_RUNTIME_DIR | grep -m1 "^wayland-[0-9]*\$")
export HYPRLAND_INSTANCE_SIGNATURE=\$(ls -t \$XDG_RUNTIME_DIR/hypr | head -1)
hyprctl monitors | grep -E "^Monitor|@" | paste -sd" "
setsid $content > /tmp/content-$tag.log 2>&1 < /dev/null & sleep 2; pgrep -a vkcube
EOF
sleep 10
# QEMU's CPU and the Mac GPU's load, sampled five times over about 10 s.
qemu_pid=$(pgrep -f 'runtime/bin/OmacVM' | head -1)
for sample in 1 2 3 4 5; do
  echo "qemu cpu $(ps -o %cpu= -p "$qemu_pid" | tr -d ' ')%  gpu $(ioreg -r -d 1 -w 0 -c IOAccelerator | grep -oE '"Device Utilization %"=[0-9]+' | head -1 | cut -d= -f2)%"
  sleep 2
done
wait "$probe_pid"
guest <<'EOF'
pkill vkcube
journalctl _UID=1000 --since -60s --no-pager -o cat | sed "s/\x1b\[[0-9;]*m//g" > /tmp/j.txt
echo "new_fps: $(grep -aoE 'new_fps="?[0-9]+' /tmp/j.txt | grep -oE '[0-9]+$' | tr '\n' ' ')"
grep -a src_fps /tmp/j.txt | tail -2 | grep -oE "src_fps=[0-9]*|chain_us_p50=[0-9]*|chain_us_p90=[0-9]*|budget_us=[0-9]*" | paste -sd" "
grep -aE " (WARN|ERROR) " /tmp/j.txt | grep -avE "sleep_watch|portal.Inhibit|Moonlight compat" | tail -6 | cut -c1-260
EOF
grep -E 'stream complete|latency split|stage split' "$image_dir/$tag-probe.log" | sed -E 's/^.*(frames=|timing_samples=|stage_samples=)/\1/'
