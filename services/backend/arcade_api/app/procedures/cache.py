# /// script
# requires-python = ">=3.12"
# ///
"""cache: copies the session's packages (emulator, tools, game) from the session WebDAV into the
arcade's package store, where they outlive the session and are shared by later sessions.

Parameters: `packages`, a list of {"path": "/emulators/dolphin/2509/dolphin.tar.zst",
"sha256": "…", "extract": true} (or "executable": true for a single program file); `store_budget_gb` (default 40). A package lands in
<state>/packages/<sha256>/, as the file itself or, with `extract`, as the folder `content`.
The launch procedure names a package by its SHA-256, so nothing depends on this script's output.
"""

import hashlib
import shutil

from gamer_lib import *

values, current = parameters(), session()
store = Path(os.environ.get("GAMER_STATE_DIR", "/var/lib/gamer")) / "packages"
store.mkdir(parents=True, exist_ok=True)
wanted = values["packages"]


def folder_size(folder: Path) -> int:
    return sum(file.stat().st_size for file in folder.rglob("*") if file.is_file())


for number, package in enumerate(wanted, start=1):
    folder = store / package["sha256"]
    name = package["path"].rsplit("/", 1)[-1]
    if (folder / ".complete").exists():
        (folder / ".complete").touch()  # its time is when the package was last used
        continue
    mark("progress", stage="caching", package=name, number=number, of=len(wanted))
    shutil.rmtree(folder, ignore_errors=True)
    folder.mkdir()
    # Straight from the WebDAV, not through the mount, so the bytes are not kept twice.
    copied = run("rclone", "--config", current.rclone_config, "copyto", "dav:" + package["path"].lstrip("/"), folder / name, "--multi-thread-streams", "4", check=False)
    if copied.returncode != 0:
        shutil.rmtree(folder, ignore_errors=True)
        fail(f"{name} could not be downloaded", detail=copied.stderr[-500:])
    with (folder / name).open("rb") as file:
        digest = hashlib.file_digest(file, "sha256").hexdigest()
    if digest != package["sha256"]:
        shutil.rmtree(folder, ignore_errors=True)
        fail(f"{name} does not match its SHA-256", expected=package["sha256"], got=digest)
    if package.get("extract"):
        mark("progress", stage="extracting", package=name, number=number, of=len(wanted))
        # bsdtar reads every archive format a package may use, and keeps file modes.
        (folder / "content").mkdir()
        extracted = run("bsdtar", "-xf", folder / name, "-C", folder / "content", check=False)
        if extracted.returncode != 0:
            shutil.rmtree(folder, ignore_errors=True)
            fail(f"{name} could not be extracted", detail=extracted.stderr[-500:])
        (folder / name).unlink()
    elif package.get("executable"):
        # A single-file emulator such as an AppImage; WebDAV carries no file modes.
        (folder / name).chmod(0o755)
    (folder / ".complete").touch()

# Remove the packages used longest ago until the store fits its budget. This session's stay.
budget = values.get("store_budget_gb", 40) * 2**30
keep = {package["sha256"] for package in wanted}
others = sorted((folder for folder in store.iterdir() if folder.name not in keep), key=lambda folder: (folder / ".complete").stat().st_mtime if (folder / ".complete").exists() else 0)
total = sum(folder_size(folder) for folder in store.iterdir())
while others and total > budget:
    oldest = others.pop(0)
    total -= folder_size(oldest)
    shutil.rmtree(oldest)
mark("result", status="cached", packages=len(wanted), store_bytes=total)
