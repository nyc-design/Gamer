#!/bin/bash
# Gamer Windows test path, guest side: serve unmodified Punktfunk (348fb290) until ~/gateE/stop exists or
# arg 1 seconds pass. Arms pairing for 10 minutes (PIN in ~/gateE/pin) and starts Dolphin with vkSlang
# on each Punktfunk output; a session's Dolphin is stopped when its output goes away, and a new one starts
# for the next session. Arg 2 "vkcube" adds a spinning Vulkan cube as moving content for soak tests.
LIMIT=${1:-3600}; EXTRA=${2:-}
G=~/gateA; O=~/gateE; mkdir -p $O; rm -f $O/*
PF=~/punktfunk/target/release
export XDG_RUNTIME_DIR=/run/user/$(id -u)
# The launcher can run this right after boot, before Hyprland has created its Wayland socket.
for i in $(seq 60); do
  WAYLAND_DISPLAY=$(ls $XDG_RUNTIME_DIR 2>/dev/null | grep -m1 '^wayland-[0-9]*$')
  [ -n "$WAYLAND_DISPLAY" ] && ls $XDG_RUNTIME_DIR/hypr/*/.socket.sock >/dev/null 2>&1 && break; sleep 2
done
export WAYLAND_DISPLAY
export HYPRLAND_INSTANCE_SIGNATURE=$(ls -t $XDG_RUNTIME_DIR/hypr | head -1)
export DISPLAY=:$(ls /tmp/.X11-unix 2>/dev/null | head -1 | tr -dc 0-9)
export DBUS_SESSION_BUS_ADDRESS=unix:path=$XDG_RUNTIME_DIR/bus
log() { echo "$(date +%H:%M:%S) $*" | tee -a $O/serve.log; }
log "wayland=$WAYLAND_DISPLAY after ${i}x2s; clocksource $(cat /sys/devices/system/clocksource/clocksource0/current_clocksource) of $(cat /sys/devices/system/clocksource/clocksource0/available_clocksource)"
systemctl --user start pipewire wireplumber pipewire-pulse 2>&1 | tail -2
pkill -f 'punktfunk-host serve'; sleep 1
# Only the streaming process needs the guest build with corrected shader constants.
LIBVA_DRIVERS_PATH="$HOME/gate-csc/candidate/lib/dri" LIBVA_DRIVER_NAME=virtio_gpu \
  RUST_LOG=info setsid $PF/punktfunk-host serve --gamestream > $O/host.log 2>&1 < /dev/null &
for i in $(seq 30); do $PF/punktfunk-host ctl pair status >/dev/null 2>&1 && break; sleep 1; done
PIN=$($PF/punktfunk-host ctl pair arm --ttl 600 2>&1 | sed -n 's/^pin *\([^ ]*\).*/\1/p')
echo "$PIN" > $O/pin.tmp && mv $O/pin.tmp $O/pin
log "punktfunk serving; pairing armed for 600 s: ${PIN:+yes}"
sed "s#\"library_path\": *\"[^\"]*\"#\"library_path\": \"$HOME/vkSlang/target/release/libvkslang.so\"#" ~/vkSlang/layer/vkslang.json > $G/layer/vkslang.json
sessions=0; active=0; start=$(date +%s); last_stat=0
# Dolphin can ignore SIGTERM while shutting down, which left two Dolphins running after a reconnect.
stop_apps() {
  pkill -f 'dolphin-emu -u'; pkill vkcube
  for i in $(seq 10); do pgrep -f 'dolphin-emu -u' >/dev/null || pgrep vkcube >/dev/null || return; sleep 0.5; done
  log "apps ignored SIGTERM; killing"; pkill -9 -f 'dolphin-emu -u'; pkill -9 vkcube
}
while [ ! -e $O/stop ] && [ $(( $(date +%s) - start )) -lt $LIMIT ]; do
  if hyprctl monitors | grep -q 'PF-'; then
    if [ $active = 0 ]; then
      active=1; sessions=$((sessions + 1)); log "session $sessions started"; sleep 1
      setsid env VK_ADD_IMPLICIT_LAYER_PATH=$G/layer ENABLE_VKSLANG=1 VKSLANG_SOURCE_RES=320x240 VKSLANG_PRESET=$G/shaders/scanlines/scanline.slangp \
        dolphin-emu -u $G/dolphin-user -b -e $G/240p.dol >> $O/dolphin.log 2>&1 < /dev/null &
      [ "$EXTRA" = vkcube ] && { sleep 4; setsid vkcube --wsi wayland >> $O/vkcube.log 2>&1 < /dev/null & }
    fi
  elif [ $active = 1 ]; then
    active=0; log "session $sessions ended"; stop_apps
  fi
  if [ $(( $(date +%s) - last_stat )) -ge 30 ]; then
    last_stat=$(date +%s)
    log "stat host_rss_kb=$(ps -o rss= -C punktfunk-host | head -1) dolphin=$(pgrep -c dolphin-emu) vkcube=$(pgrep -c vkcube) mem_avail_mb=$(free -m | awk '/Mem/{print $7}')"
  fi
  sleep 1
done
log "stopping after $sessions sessions"
stop_apps; pkill -f 'punktfunk-host serve'; sleep 1
echo --- host warnings and errors
sed 's/\x1b\[[0-9;]*m//g' $O/host.log | grep -aE ' (WARN|ERROR) ' | grep -avE 'sleep_watch|portal.Inhibit|Moonlight compat' | head -20
echo --- host sessions
sed 's/\x1b\[[0-9;]*m//g' $O/host.log | grep -aE 'handshake complete|session open|bringup|session ended|disconnect' | cut -c1-220 | head -20
sync; echo serve-done
# A clean QEMU exit flushes virglrenderer's buffered log.
(sleep 2; sudo -n systemctl poweroff) > /dev/null 2>&1 &
# PowerShell appends a CRLF when it pipes this script to ssh; stop before bash reads it.
exit 0
