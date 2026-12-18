# /// script
# requires-python = ">=3.12"
# ///
"""action: does one thing in the running session that the user asked for from the app.

Parameters: `action`, and for some actions more:

- `screenshot`: saves a PNG of the stream's picture.
- `save_replay`: saves what the replay buffer holds as a video. `apply` must have started it.
- `shortcut`: presses a key in the emulator's window. `key` is the key, such as `"F1"`; `mods`
  the modifiers held with it, such as `"SHIFT"` (default none); `window` selects the window in
  Hyprland's form, such as `"class:dolphin-emu"`.
- `list_windows`: reports the devices' screens and the open windows, as `screens` and `windows`
  in the result. Every connected device has its own screen; screen 0 connected first.
- `place_window`: puts one window on one screen. `window` is a window's `window` value from
  `list_windows`; `screen` is a screen number; `layout` is `"fullscreen"` (the default),
  `"left"` or `"right"`, where the last two fill that half of the screen.

A file an action makes goes into `/outputs/captures/` on the session mount, which uploads it. The
result names it as `file`, relative to the mount.
"""

import shutil

from gamer_lib import *

values, current = parameters(), session()
environment = display_environment()
captures = current.mount / "outputs" / "captures"
replays = current.work / "replays"
stamp = time.strftime("%Y%m%d-%H%M%S")


def desktop(*command: str) -> subprocess.CompletedProcess:
    return subprocess.run(command, env=environment, capture_output=True, text=True)


def hand_over(local_file: Path) -> str:
    """Moves `local_file` into the captures folder of the mount and returns its path relative to the mount."""
    captures.mkdir(parents=True, exist_ok=True)
    shutil.move(local_file, captures / local_file.name)
    # The mount uploads a file only after its quiet period. A capture is finished, so make it due now.
    try:
        for item in pending_uploads(current):
            if item["name"].endswith(local_file.name) and not item.get("uploading"):
                rclone_rc(current, "vfs/queue-set-expiry", id=item["id"], expiry=-1)
    except (subprocess.SubprocessError, OSError, ValueError):
        pass
    return str((captures / local_file.name).relative_to(current.mount))


action = values["action"]
if action == "screenshot":
    monitors = json.loads(desktop("hyprctl", "-j", "monitors").stdout or "[]")
    output = next((monitor["name"] for monitor in monitors if monitor["name"].startswith("PF-")), None)
    if output is None:
        fail("no client is connected, so there is no picture to capture")
    shot = current.work / f"screenshot-{stamp}.png"
    taken = desktop("grim", "-o", output, str(shot))
    if taken.returncode != 0:
        fail("the screenshot failed", detail=taken.stderr[-500:])
    mark("result", status="done", file=hand_over(shot))
elif action == "save_replay":
    before = set(replays.glob("replay-*.mp4"))
    signalled = systemctl("kill", "--kill-whom=main", "--signal=USR1", f"gamer-replay-{current.session_id}.service", check=False)
    if signalled.returncode != 0:
        fail("the replay buffer is not running", detail=signalled.stderr[-500:])
    if not wait_until(lambda: set(replays.glob("replay-*.mp4")) - before, 20):
        fail("the replay buffer did not write a file")
    mark("result", status="done", file=hand_over((set(replays.glob("replay-*.mp4")) - before).pop()))
elif action == "shortcut":
    try:
        hyprland(f"return hl.dispatch(hl.dsp.send_shortcut({{mods={json.dumps(values.get('mods', ''))}, key={json.dumps(values['key'])}, window={json.dumps(values['window'])}}}))")
    except RuntimeError as error:
        fail("the key was not pressed", detail=str(error))
    mark("result", status="done")
elif action in ("list_windows", "place_window"):
    # The image's gamer-screens does the work, so that a pad hotkey can run the same command.
    command = ["list"] if action == "list_windows" else [
        "place", "--window", str(values["window"]), "--screen", str(values["screen"]), "--layout", values.get("layout", "fullscreen")]
    answer = desktop("/usr/lib/gamer/gamer-screens", *command)
    if answer.returncode != 0:
        fail("the window was not placed" if action == "place_window" else "the windows could not be listed", detail=answer.stderr[-500:])
    mark("result", status="done", **json.loads(answer.stdout))
else:
    fail(f"unknown action {action!r}")
