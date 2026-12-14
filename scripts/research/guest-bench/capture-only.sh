# Capture-only baseline for the stream frame rate: makes a 2400x1504 165 Hz headless output in
# Hyprland, runs vkcube on it, and has wl-mirror capture that output over ext-image-copy-capture
# into GPU buffers, one frame at a time, as Punktfunk does. Nothing is encoded. Prints the frames
# vkcube commits and the frames the capture gets each second, and how long Hyprland takes from
# presenting a frame to handing the copy over. Run as root in the guest.
# Usage: capture-only.sh [nocapture]   (nocapture runs the content alone)
# CONTENT=<command> replaces vkcube. PLAIN=1 turns off Hyprland's blur, shadows, gaps, border
# and animations for the run.
pacman -Q wl-mirror >/dev/null 2>&1 || pacman -S --noconfirm wl-mirror >/dev/null 2>&1
G="sudo -u gamer env XDG_RUNTIME_DIR=/run/user/1000"
H="$G hyprctl -i 0"
$H output create headless T165 >/dev/null; sleep 1
$H keyword monitor T165,2400x1504@165,auto,1 >/dev/null 2>&1; sleep 1
$H monitors | grep -A1 '^Monitor T165' | grep -q 2400x1504 || { $H eval 'hl.monitor{ output = "T165", mode = "2400x1504@165", position = "auto", scale = 1 }'; sleep 1.5; }
$H monitors | grep -A1 '^Monitor' | grep -vE '^--' | tr '\n' ' '; echo
rm -f /tmp/vkc2.log /tmp/mirror.log; $G touch /tmp/vkc2.log /tmp/mirror.log
# Hyprland's Lua configuration: focus an output, then start a program there.
start_on() {
  $H eval "hl.dispatch(hl.dsp.focus({ monitor = \"$1\" }))" >/dev/null; sleep 0.3
  $H eval "hl.exec_cmd(\"sh -c 'WAYLAND_DEBUG=1 $2 > $3 2>&1'\")" >/dev/null
}
plain() {
  $H eval "hl.config({ decoration = { blur = { enabled = $1 }, shadow = { enabled = $1 } }, animations = { enabled = $1 }, general = { gaps_in = $2, gaps_out = $3, border_size = $4 } })" >/dev/null
}
[ -n "$PLAIN" ] && plain false 0 0 0
start_on T165 "${CONTENT:-vkcube --wsi wayland}" /tmp/vkc2.log
sleep 3
# MIRROR_ON picks the output the mirror window sits on: its own frame rate follows that output.
[ "$1" = nocapture ] || start_on "${MIRROR_ON:-T165}" "wl-mirror --backend extcopy-dmabuf T165" /tmp/mirror.log
sleep 12
# By program name, not by command line: the command line of this script's own shell can hold CONTENT.
content_program=${CONTENT:-vkcube}; content_program=${content_program%% *}
pkill wl-mirror; pkill "${content_program:0:15}"
[ -n "$PLAIN" ] && plain true 5 20 1
echo "content commits/s: $(grep -F '.commit(' /tmp/vkc2.log | cut -c2-9 | uniq -c | awk '{printf "%s ", $1}')"
echo "capture ready/s:  $(grep -F '.ready(' /tmp/mirror.log | grep -F image_copy | cut -c2-9 | uniq -c | awk '{printf "%s ", $1}')"
# Gap from presentation_time to ready, in ms, as a histogram.
grep -E 'image_copy_capture_frame_v1#[0-9]+\.(presentation_time|ready)\(' /tmp/mirror.log | awk '
  { split(substr($1, 2, 15), t, ":"); now = (t[2] * 60 + t[3]) * 1000 }
  /presentation_time/ { shown = now; next }
  /ready/ { if (shown) { gap = now - shown; n++; s += gap; b = gap<1 ? 1 : gap<2 ? 2 : gap<3 ? 3 : gap<4 ? 4 : gap<6 ? 5 : 6; h[b]++ }
            if (last) { p = now - last; pn++; pb = p<7.5 ? 1 : p<13.5 ? 2 : 3; ph[pb]++ } last = now }
  END { if (n) printf "presentation->ready: mean %.2f ms | <1:%d 1-2:%d 2-3:%d 3-4:%d 4-6:%d >6:%d\n", s/n, h[1], h[2], h[3], h[4], h[5], h[6]
        if (pn) printf "ready->ready period: one refresh %d, two refreshes %d, more %d\n", ph[1], ph[2], ph[3] }'
grep -m3 -iE 'error|fail|backend' /tmp/mirror.log | cut -c1-160
$H output remove T165 >/dev/null
