# /// script
# requires-python = ">=3.12"
# ///
"""configure: copies the session's config files to where the emulator reads them.

Parameter: `files`, a list of {"from": "/configs/dolphin/Dolphin.ini", "to":
"/users/dolphin/Config/Dolphin.ini"}, both paths inside the session's mount. The copy is a new
file outside the synced folders, so it is local and the emulator's own changes to it never reach
the server.
"""

import shutil

from gamer_lib import *

values, current = parameters(), session()
for file in values["files"]:
    source, target = current.mount / file["from"].lstrip("/"), current.mount / file["to"].lstrip("/")
    if not source.is_file():
        fail(f"{file['from']} is not in the session")
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, target)
mark("result", status="configured", files=len(values["files"]))
