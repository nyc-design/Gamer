"""Helpers shared by every procedure. `build.py` copies this file into each procedure in place of
its `from gamer_lib import *` line, so the script the backend signs is one self-contained file."""

import json
import os
import re
import subprocess
import sys
import time
from dataclasses import dataclass
from pathlib import Path


def mark(kind: str, **data) -> None:
    """Prints one marker line, which the Arcade Agent forwards to the backend. `kind` is "progress" or "result"."""
    print(f"::{kind}:: {json.dumps(data)}", flush=True)


def fail(message: str, **data) -> None:
    """Reports a failed result and ends the script with exit code 1."""
    mark("result", status="failed", error=message, **data)
    sys.exit(1)


def read_json_file(variable: str) -> dict:
    """Returns the JSON object in the file that environment variable `variable` names, or {} when the variable is unset."""
    path = os.environ.get(variable)
    return json.loads(Path(path).read_text()) if path else {}


def remove_windows_snapshots(state: Path) -> None:
    """Remove QEMU scratch files under `state`. Windows refuses to unlink an open snapshot."""
    folder = state / "vm" / "snapshots"
    if folder.resolve() != state.resolve() / "vm" / "snapshots":
        fail("the QEMU snapshot folder must not be redirected")
    for snapshot in folder.glob("vl.??????"):
        if re.fullmatch(r"vl\.[a-zA-Z0-9]{6}", snapshot.name) and snapshot.is_file() and not snapshot.is_symlink():
            snapshot.unlink(missing_ok=True)


def parameters() -> dict:
    return read_json_file("GAMER_PARAMETERS")


def secrets() -> dict:
    return read_json_file("GAMER_SECRETS")


def run(*command: str, check: bool = True, timeout: float | None = None) -> subprocess.CompletedProcess:
    """Runs `command` without a shell and returns it with its output as text. Raises when it fails, unless `check` is False."""
    return subprocess.run([str(part) for part in command], check=check, timeout=timeout, capture_output=True, text=True)


@dataclass
class Session:
    """Where one session's things are inside the environment. Every procedure derives them the same way."""

    session_id: str
    folder: Path  # everything of the session; removed when it ends cleanly
    mount: Path  # the rclone mount of the session WebDAV
    scratch: Path  # the local folder laid over the WebDAV
    cache: Path  # rclone's cache, which holds saves that are not uploaded yet
    work: Path  # a local working folder for procedures
    rclone_config: Path
    rclone_socket: Path  # rclone's remote-control API
    rclone_unit: str  # the systemd unit that runs rclone
    slice: str  # the systemd slice of everything the session starts


def session() -> Session:
    session_id = os.environ["GAMER_SESSION_ID"]
    folder = Path(os.environ.get("GAMER_STATE_DIR", "/var/lib/gamer")) / "sessions" / session_id
    return Session(
        session_id=session_id,
        folder=folder,
        mount=folder / "mount",
        scratch=folder / "scratch",
        cache=folder / "cache",
        work=folder / "work",
        rclone_config=folder / "rclone.conf",
        rclone_socket=folder / "rclone.sock",
        rclone_unit=f"gamer-rclone-{session_id}.service",
        slice=f"gamer-{session_id}.slice",
    )


def rclone_rc(current: Session, command: str, **arguments) -> dict:
    """Calls rclone's remote-control command `command` (such as "vfs/stats") of the session's rclone and returns its answer."""
    result = run("rclone", "rc", "--unix-socket", current.rclone_socket, command, "--json", json.dumps(arguments), timeout=60)
    return json.loads(result.stdout or "{}")


def pending_uploads(current: Session) -> list[dict]:
    """Returns the files that the session's rclone still has to upload, each with its "name" and whether it is "uploading"."""
    return rclone_rc(current, "vfs/queue").get("queue", [])


def systemctl(*arguments: str, check: bool = True) -> subprocess.CompletedProcess:
    """Runs systemctl against the user manager when the script runs in one, and the system manager otherwise."""
    scope = ["--user"] if os.geteuid() != 0 else []
    return run("systemctl", *scope, *arguments, check=check)


def wait_until(condition, timeout_seconds: float, interval_seconds: float = 0.5) -> bool:
    """Calls `condition` until it returns a true value or `timeout_seconds` have passed. Returns whether it became true."""
    deadline = time.monotonic() + timeout_seconds
    while time.monotonic() < deadline:
        if condition():
            return True
        time.sleep(interval_seconds)
    return bool(condition())


def display_environment() -> dict:
    """Returns the process environment with the compositor's sockets named, because a systemd unit does not inherit them."""
    environment = dict(os.environ)
    runtime_folder = Path(environment.setdefault("XDG_RUNTIME_DIR", f"/run/user/{os.getuid()}"))
    displays = sorted(file.name for file in runtime_folder.glob("wayland-[0-9]*") if not file.name.endswith(".lock"))
    if displays:
        environment.setdefault("WAYLAND_DISPLAY", displays[0])
    # A program that only speaks X11 reaches the compositor through its Xwayland socket.
    x_sockets = sorted(int(file.name[1:]) for file in Path("/tmp/.X11-unix").glob("X[0-9]*") if file.name[1:].isdigit())
    if x_sockets:
        environment.setdefault("DISPLAY", f":{x_sockets[0]}")
    instances = sorted((runtime_folder / "hypr").glob("*"), key=lambda folder: folder.stat().st_mtime) if (runtime_folder / "hypr").is_dir() else []
    if instances:
        environment.setdefault("HYPRLAND_INSTANCE_SIGNATURE", instances[-1].name)
    return environment


def fill(current: Session, text: str) -> str:
    """Returns `text` with the placeholders {mount}, {work} and {package:<sha256>} replaced by the session's paths.

    {package:<sha256>} names a package that the cache procedure stored: its extracted folder, or the file itself.
    """
    store = Path(os.environ.get("GAMER_STATE_DIR", "/var/lib/gamer")) / "packages"

    def package_path(match) -> str:
        folder = store / match.group(1)
        if not (folder / ".complete").exists():
            fail(f"package {match.group(1)} is not in the package store")
        if (folder / "content").is_dir():
            return str(folder / "content")
        return str(next(file for file in folder.iterdir() if file.name != ".complete"))

    text = text.replace("{mount}", str(current.mount)).replace("{work}", str(current.work))
    return re.sub(r"\{package:([0-9a-f]{64})\}", package_path, text)


def shader_layers() -> list[Path]:
    """Returns the control sockets of the running programs that the image's shader layer or hook draws the session's appearance in."""
    return sorted((Path(os.environ.get("XDG_RUNTIME_DIR", f"/run/user/{os.getuid()}")) / "gamer-shader").glob("*.sock"))


def shader_request(control_socket: Path, **request) -> dict:
    """Sends one request to a shader control socket and returns its answer, which holds the layer's whole state."""
    import socket

    with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as connection:
        connection.settimeout(10)
        connection.connect(str(control_socket))
        connection.sendall((json.dumps(request) + "\n").encode())
        answer = connection.makefile().readline()
    return json.loads(answer or "{}")


def hyprland(lua: str) -> str:
    """Runs one line of Lua in the compositor and returns what it printed. Raises RuntimeError when the compositor reports an error.

    The image configures Hyprland in Lua, where a dispatcher is called as hl.dispatch(hl.dsp.<name>({...})).
    """
    answer = subprocess.run(["hyprctl", "repl", lua], env=display_environment(), capture_output=True, text=True)
    if answer.returncode != 0 or answer.stdout.startswith("error"):
        raise RuntimeError((answer.stdout + answer.stderr).strip()[-500:])
    return answer.stdout


def windows() -> list[dict]:
    """Returns the compositor's windows, each with its "pid", "address", "class" and "title"."""
    listing = subprocess.run(["hyprctl", "-j", "clients"], env=display_environment(), capture_output=True, text=True)
    return json.loads(listing.stdout) if listing.returncode == 0 and listing.stdout.strip() else []


def descends_from(process_id: int, ancestor_id: int) -> bool:
    """Returns whether `process_id` is `ancestor_id` or was started, directly or not, by it."""
    while process_id > 1:
        if process_id == ancestor_id:
            return True
        try:
            # The fourth field of /proc/<pid>/stat is the parent; the name before it may hold spaces.
            process_id = int(Path(f"/proc/{process_id}/stat").read_text().rsplit(")", 1)[1].split()[1])
        except (OSError, IndexError, ValueError):
            return False
    return False
