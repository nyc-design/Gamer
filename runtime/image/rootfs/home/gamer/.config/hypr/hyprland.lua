-- Gamer guest compositor config. Punktfunk adds one headless output per client; this only
-- sets the default for any output and leaves everything else at Hyprland's defaults.
hl.monitor({
    output   = "",
    mode     = "preferred",
    position = "auto",
    scale    = "auto",
})

-- Punktfunk needs Hyprland's socket names, so Hyprland hands them to systemd and starts it.
hl.on("hyprland.start", function ()
    hl.exec_cmd("systemctl --user import-environment WAYLAND_DISPLAY HYPRLAND_INSTANCE_SIGNATURE XDG_CURRENT_DESKTOP DISPLAY && systemctl --user restart punktfunk-host.service")
end)
