# /// script
# requires-python = ">=3.12"
# ///
"""shutdown: stops the Gamer environment's virtual machine and removes environment.json.

Refuses while a session's rclone still runs, because that session has not been unmounted.
Parameter `force` (default false) shuts down anyway. On a Linux machine that is itself the
environment, shutdown only removes environment.json.
"""

import platform

from gamer_lib import *

values = parameters()
state = Path(os.environ["GAMER_STATE_DIR"])
descriptor_file = state / "environment.json"
if not descriptor_file.exists():
    mark("result", status="stopped", already=True)
    sys.exit(0)
descriptor = json.loads(descriptor_file.read_text())
if descriptor["transport"] == "local":
    descriptor_file.unlink()
    mark("result", status="stopped")
    sys.exit(0)

windows = platform.system() == "Windows"


def guest(command: str) -> subprocess.CompletedProcess:
    return run(
        "ssh", "-p", descriptor["port"], "-i", descriptor["identity_file"], "-o", f"UserKnownHostsFile=\"{state / 'vm' / 'known_hosts'}\"",
        "-o", "ConnectTimeout=5", "-o", "BatchMode=yes", "-o", "LogLevel=ERROR", f"{descriptor['user']}@{descriptor['host']}", command, check=False, timeout=20,
    )


def process_runs(pid: int) -> bool:
    if windows:
        return str(pid) in run("tasklist", "/FI", f"PID eq {pid}", "/NH", check=False).stdout
    try:
        os.kill(pid, 0)
        return True
    except OSError:
        return False


if not process_runs(descriptor["pid"]):
    if windows:
        remove_windows_snapshots(state)
    descriptor_file.unlink()
    mark("result", status="stopped", already=True)
    sys.exit(0)

mounted = guest("systemctl --user list-units --plain --no-legend --state=active 'gamer-rclone-*.service'")
if mounted.returncode and not values.get("force"):
    fail("could not check pending mounts; keeping the environment running")
if mounted.stdout.strip() and not values.get("force"):
    fail("a session is still mounted in the environment")

mark("progress", stage="stopping")
# Only trim the persistent mount, after uploads and outside gameplay. Not every runtime can reclaim blocks.
if mounted.returncode == 0 and not mounted.stdout.strip():
    try:
        trimmed = guest("mountpoint -q /var/lib/gamer && sudo -n fstrim /var/lib/gamer")
        mark("progress", stage="trim", status="completed" if trimmed.returncode == 0 else "unavailable")
    except subprocess.TimeoutExpired:
        mark("progress", stage="trim", status="timeout")
guest("sudo systemctl poweroff")
pid = descriptor["pid"]
if not wait_until(lambda: not process_runs(pid), timeout_seconds=60, interval_seconds=1):
    run("taskkill", "/F", "/PID", pid, check=False) if windows else os.kill(pid, 9)
    if not wait_until(lambda: not process_runs(pid), timeout_seconds=10):
        fail("QEMU did not exit; keeping its descriptor and snapshot")
if windows:
    remove_windows_snapshots(state)
descriptor_file.unlink()
mark("result", status="stopped")
