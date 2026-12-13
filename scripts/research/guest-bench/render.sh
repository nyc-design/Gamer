# Render-only: how fast vkcube and a GL client run under Hyprland with no stream and no capture.
export XDG_RUNTIME_DIR=/run/user/1000 WAYLAND_DISPLAY=wayland-1
sig=$(ls -t /run/user/1000/hypr | head -1)
H="sudo -u gamer env XDG_RUNTIME_DIR=/run/user/1000 WAYLAND_DISPLAY=wayland-1 HYPRLAND_INSTANCE_SIGNATURE=$sig"
$H hyprctl monitors | grep -E '^Monitor|@' | tr '\n' ' '; echo
timeit() { s=$(date +%s.%N); "$@" >/dev/null 2>&1; e=$(date +%s.%N); echo "$s $e"; }
for mode in 2 0; do   # 2 is FIFO (paced by the compositor), 0 is immediate (uncapped)
  read s e < <(timeit timeout 60 $H vkcube --wsi wayland --c 1500 --present_mode $mode --width 1920 --height 1080)
  awk -v s=$s -v e=$e -v m=$mode 'BEGIN { printf "vkcube present_mode %s: %.0f fps (1500 frames in %.1f s)\n", m, 1500/(e-s), e-s }'
done
printf 'eglgears_wayland, swap interval 0: '; timeout 12 $H env vblank_mode=0 eglgears_wayland 2>&1 | grep -E 'FPS' | tail -2 | tr '\n' ' '; echo
printf 'eglgears_wayland, default swap interval: '; timeout 12 $H eglgears_wayland 2>&1 | grep -E 'FPS' | tail -2 | tr '\n' ' '; echo
