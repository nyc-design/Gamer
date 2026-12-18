# /// script
# requires-python = ">=3.12"
# ///
"""unmount: stops the session's rclone and removes the session's folder.

Refuses while files are still waiting to upload, because rclone's cache is then the only copy of
a save. Parameter `discard_pending` (default false) removes them anyway, for a session the user
chose to abandon.
"""

import shutil

from gamer_lib import *

values, current = parameters(), session()
if not current.folder.exists():
    mark("result", status="unmounted", already=True)
    sys.exit(0)

running = systemctl("is-active", "--quiet", current.rclone_unit, check=False).returncode == 0
if running and not values.get("discard_pending"):
    waiting = pending_uploads(current)
    if waiting:
        fail("files are still waiting to upload", pending=[item["name"] for item in waiting])
if not running and not values.get("discard_pending") and any((current.cache / "vfsMeta").rglob("*")):
    # Without rclone the queue cannot be read. Its metadata folder holds one file per cached file,
    # so the cache is kept unless the caller says the saves may go.
    fail("rclone is not running and its cache may hold saves that were not uploaded")

if running:
    systemctl("stop", current.rclone_unit, check=False)
run("fusermount3", "-uz", current.mount, check=False)
shutil.rmtree(current.folder)
mark("result", status="unmounted")
