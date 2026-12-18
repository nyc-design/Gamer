# /// script
# requires-python = ">=3.12"
# ///
"""apply: makes the running session use its controller mapping, hotkeys and replay buffer.

Runs once after `stream`, and again whenever the user changes one of them during play. A parameter
that is absent leaves that part as it is. Parameters:

- `pad`: the mapping for the pad broker (`image/rootfs/usr/lib/gamer/gamer-pad-broker` describes
  the format). `{}` passes every pad through unchanged. The game's pad stays plugged in.
- `replay_seconds`: how many seconds the replay buffer holds. 0 stops it.
- `appearance`: the shader pass. `enabled` switches it on or off without unloading it; `presets`
  is a list of .slangp paths that replace the current ones (several are chained), and may hold
  the placeholders of `launch`; `parameters` sets preset parameters by name. It works only on an
  emulator that `launch` started with an appearance.
- `audio`: the session's sound, which every connected device hears. `volume` is 0.0 to 1.0 on the
  scale of a desktop volume slider, where 0.5 is about 18 dB quieter, and `muted` is true or false.
"""

from gamer_lib import *

values, current = parameters(), session()
replay_unit = f"gamer-replay-{current.session_id}.service"

if "pad" in values:
    mapping_file = Path("/run/gamer/pad.json")
    mapping_file.write_text(json.dumps(values["pad"]))
    # The broker is a system service, because it hides Punktfunk's pads from the game's user.
    reloaded = run("sudo", "systemctl", "reload", "gamer-pad-broker.service", check=False)
    if reloaded.returncode != 0:
        fail("the pad broker did not take the mapping", detail=reloaded.stderr[-500:])

if "replay_seconds" in values:
    systemctl("stop", replay_unit, check=False)
    if values["replay_seconds"] > 0:
        environment = display_environment()
        started = run(
            "systemd-run", "--user", "--unit", replay_unit, "--slice", current.slice, "--collect",
            "-p", "Restart=always", "-p", "RestartSec=2",
            *[f"--setenv={name}={environment[name]}" for name in ("WAYLAND_DISPLAY", "HYPRLAND_INSTANCE_SIGNATURE") if name in environment],
            "/usr/lib/gamer/gamer-replay", "--saved", current.work / "replays", "--seconds", values["replay_seconds"],
            check=False,
        )
        if started.returncode != 0:
            fail("the replay buffer did not start", detail=started.stderr[-500:])

if "appearance" in values:
    appearance, answered = values["appearance"], 0
    for layer in shader_layers():
        try:
            if "presets" in appearance:
                shader_request(layer, cmd="load_presets", paths=[fill(current, path) for path in appearance["presets"]])
            for name, value in appearance.get("parameters", {}).items():
                shader_request(layer, cmd="set_param", name=name, value=value)
            if "enabled" in appearance:
                shader_request(layer, cmd="set_enabled", enabled=appearance["enabled"])
            answered += 1
        except ConnectionRefusedError:
            # A program that was killed leaves its socket file behind, and nothing listens on it.
            layer.unlink(missing_ok=True)
        except OSError as error:
            fail("the shader pass did not take the change", detail=str(error))
    if not answered:
        fail("no running program has the shader pass; launch the emulator with an appearance first")

if "audio" in values:
    audio, changes = values["audio"], []
    if "volume" in audio:
        changes.append(("set-volume", f"{min(max(float(audio['volume']), 0.0), 1.0):.2f}"))
    if "muted" in audio:
        changes.append(("set-mute", "1" if audio["muted"] else "0"))
    for command, value in changes:
        changed = run("wpctl", command, "@DEFAULT_AUDIO_SINK@", value, check=False)
        if changed.returncode != 0:
            # Punktfunk makes the session's sink when the first device connects.
            fail("the sound did not take the change; it exists only while a device is connected", detail=changed.stderr[-500:])

mark("result", status="applied")
