# In a VM the compositor owns the virtual screen on tty1, where the gamer user is logged in automatically.
if [ -z "$WAYLAND_DISPLAY" ] && [ "$(tty)" = /dev/tty1 ]; then
  exec Hyprland > "$HOME/hyprland.log" 2>&1
fi
