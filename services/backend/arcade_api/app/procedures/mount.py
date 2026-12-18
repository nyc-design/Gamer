# /// script
# requires-python = ">=3.12"
# ///
"""mount: lays a local scratch folder over the session WebDAV and mounts the result.

Parameters: `webdav_url`; `synced_folders`, the folders whose files go to the server, such as
["/users/dolphin/GC", "/outputs/captures"]; `write_back_seconds`, how long a closed file waits
before it uploads. Secret: `webdav_token`.
"""

from gamer_lib import *

values, current = parameters(), session()
synced = ["/" + folder.strip("/") for folder in values["synced_folders"]]

if systemctl("is-active", "--quiet", current.rclone_unit, check=False).returncode == 0:
    mark("result", status="mounted", mount=str(current.mount), already=True)
    sys.exit(0)

mark("progress", stage="preparing")
for folder in (current.mount, current.scratch, current.cache, current.work):
    folder.mkdir(parents=True, exist_ok=True)
current.rclone_config.touch(mode=0o600)
current.rclone_config.write_text(
    "[dav]\ntype = webdav\nvendor = other\n"
    f"url = {values['webdav_url']}\nbearer_token = {secrets()['webdav_token']}\n\n"
    "[session]\ntype = union\n"
    f"upstreams = {current.scratch} dav:\n"
    "create_policy = epff\nsearch_policy = ff\naction_policy = epall\n"
)

# A new file goes to the first upstream that has its parent folder. Copying the server's folders
# into the scratch folder, except the synced ones, therefore keeps every new file local unless it
# is inside a synced folder.
listing = run("rclone", "--config", current.rclone_config, "lsf", "-R", "--dirs-only", "dav:", check=False, timeout=120)
if listing.returncode != 0:
    fail("the session WebDAV could not be listed", detail=listing.stderr[-500:])
for line in listing.stdout.splitlines():
    folder = "/" + line.strip("/")
    if not any(folder == one or folder.startswith(one + "/") for one in synced):
        (current.scratch / folder.lstrip("/")).mkdir(parents=True, exist_ok=True)

mark("progress", stage="mounting")
# rclone runs as a unit of its own, so it outlives this script and ends with the session's slice.
# Type=notify makes systemd-run return only when the mount is ready.
started = run(
    "systemd-run", *(["--user"] if os.geteuid() != 0 else []),
    "--unit", current.rclone_unit, "--slice", current.slice, "--collect",
    "-p", "Type=notify", "-p", "Restart=on-failure", "-p", "RestartSec=2", "-p", "TimeoutStartSec=60",
    # An rclone that was killed leaves a dead mount and its socket behind, which would block its restart.
    "-p", f"ExecStartPre=-/usr/bin/fusermount3 -uz {current.mount}",
    "-p", f"ExecStartPre=/usr/bin/rm -f {current.rclone_socket}",
    "rclone", "--config", current.rclone_config, "mount", "session:", current.mount,
    # Keep the disk cache, but avoid a separate RAM buffer for every open file during game loading.
    "--vfs-cache-mode", "full", "--buffer-size", "0", "--vfs-cache-max-age", "720h",
    "--vfs-write-back", f"{values.get('write_back_seconds', 60)}s",
    "--dir-cache-time", "5m", "--cache-dir", current.cache,
    "--rc", "--rc-addr", f"unix://{current.rclone_socket}", "--rc-no-auth",
    check=False, timeout=90,
)
if started.returncode != 0:
    fail("rclone did not mount the session", detail=started.stderr[-500:])
mark("result", status="mounted", mount=str(current.mount))
