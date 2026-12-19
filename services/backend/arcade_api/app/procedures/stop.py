# /// script
# requires-python = ">=3.12"
# ///
"""stop: asks the session's emulator to close, so that it can write its saves, and waits for it.

It closes the emulator's windows the way a user would, which is the only request to quit that
every emulator understands. Parameter: `timeout_seconds`, how long to wait (default 20).

The result is `exited` when the emulator ended, or when none was running, and `running` when it
is still there after the wait. In both cases the backend then cancels the `launch` command, which
ends whatever is left.
"""

from gamer_lib import *

values, current = parameters(), session()

try:
    emulator_pid = json.loads((current.work / "emulator.json").read_text())["pid"]
except (OSError, ValueError, KeyError):
    emulator_pid = None


def emulator_runs() -> bool:
    return emulator_pid is not None and Path(f"/proc/{emulator_pid}").exists()


if emulator_runs():
    for window in windows():
        if descends_from(window["pid"], emulator_pid):
            try:
                hyprland(f"return hl.dispatch(hl.dsp.window.close({{window='address:{window['address']}'}}))")
            except RuntimeError as error:
                mark("progress", stage="not_closed", window=window["title"], detail=str(error))
    wait_until(lambda: not emulator_runs(), values.get("timeout_seconds", 20))

mark("result", status="running" if emulator_runs() else "exited")
