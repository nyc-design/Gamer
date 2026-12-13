# Compositor pace on a headless output like the one Punktfunk streams: creates a 2400x1504@165
# headless output, runs vkcube on it in FIFO mode (one frame per compositor refresh) and reports
# the rate. Nothing is captured or encoded. Usage: headless-pace.sh [refresh_hz]
hz=${1:-165}
sig=$(ls -t /run/user/1000/hypr | head -1)
H="sudo -u gamer env XDG_RUNTIME_DIR=/run/user/1000 WAYLAND_DISPLAY=wayland-1 HYPRLAND_INSTANCE_SIGNATURE=$sig"
$H hyprctl output create headless BENCH-1 >/dev/null
$H hyprctl eval "hl.monitor({ output = \"BENCH-1\", mode = \"2400x1504@$hz\", position = \"auto\", scale = 1 })" >/dev/null
sleep 1
$H hyprctl dispatch 'hl.dsp.focus({ monitor = "BENCH-1" })' >/dev/null
$H hyprctl monitors | grep -A1 -E '^Monitor BENCH' | tr '\n' ' '; echo
for mode in 2 0; do
  s=$(date +%s.%N)
  timeout 60 $H vkcube --wsi wayland --c 1500 --present_mode $mode >/dev/null 2>&1 &
  sleep 2; [ $mode = 2 ] && $H hyprctl clients | grep -E 'monitor:|size:' | tr '\n' ' ' && echo
  wait; e=$(date +%s.%N)
  awk -v s=$s -v e=$e -v m=$mode 'BEGIN { printf "vkcube present_mode %s on BENCH-1: %.0f fps\n", m, 1500/(e-s) }'
done
$H hyprctl output remove BENCH-1 >/dev/null
