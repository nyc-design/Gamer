# /// script
# requires-python = ">=3.12"
# ///
"""flush: makes every waiting upload of the session due now and waits until rclone has sent them.

Parameter: `timeout_seconds` (default 600). Fails, and changes nothing, when files are still
waiting at the end, so the unmount procedure keeps them on disk.
"""

from gamer_lib import *

values, current = parameters(), session()
if systemctl("is-active", "--quiet", current.rclone_unit, check=False).returncode != 0:
    fail("the session is not mounted")


def expire_and_count() -> int:
    """Makes each waiting upload due now and returns how many files are waiting or uploading."""
    waiting = pending_uploads(current)
    for item in waiting:
        if not item.get("uploading"):
            rclone_rc(current, "vfs/queue-set-expiry", id=item["id"], expiry=-1)
    return len(waiting)


total = expire_and_count()
mark("progress", stage="flushing", pending=total)
deadline = time.monotonic() + values.get("timeout_seconds", 600)
while (remaining := expire_and_count()) > 0 and time.monotonic() < deadline:
    mark("progress", stage="flushing", pending=remaining)
    time.sleep(1)

waiting = pending_uploads(current)
if waiting:
    fail("files are still waiting to upload", pending=[item["name"] for item in waiting])
mark("result", status="flushed", files=total)
