# arcade_api/scripts/fetch_retrobios.py

"""Downloads the RetroBIOS emulator profiles at one pinned commit into `app/data/retrobios/`, which `app/services/emulators/firmware_methods.py` reads. The image build runs this once, so a starting instance downloads nothing. Run it from `services/backend/arcade_api` with `uv run python scripts/fetch_retrobios.py`. It needs `git`.

To move to a newer RetroBIOS, change `RETROBIOS_COMMIT`, run the script and run the tests.
"""

import shutil
import subprocess
import tempfile
from pathlib import Path

RETROBIOS_REPOSITORY = "https://github.com/Abdess/retrobios.git"
RETROBIOS_COMMIT = "f51802ab31570675f8a5fd1d846b79d869538075"
DATA_DIR = Path(__file__).resolve().parent.parent / "app" / "data" / "retrobios"


def git(checkout: Path, *arguments: str) -> None:
    subprocess.run(["git", "-C", str(checkout), *arguments], check=True)


def main() -> None:
    profiles_dir = DATA_DIR / "emulators"

    # The repository holds about 17 GB of firmware files, so only the `emulators` folder of the one commit is fetched: a sparse checkout of a partial clone downloads no other file.
    with tempfile.TemporaryDirectory() as temporary:
        checkout = Path(temporary)

        git(checkout, "init", "--quiet")
        git(checkout, "remote", "add", "origin", RETROBIOS_REPOSITORY)
        git(checkout, "sparse-checkout", "set", "--no-cone", "/emulators/*.yml")
        git(
            checkout,
            "fetch",
            "--quiet",
            "--depth=1",
            "--filter=blob:none",
            "origin",
            RETROBIOS_COMMIT,
        )
        git(checkout, "checkout", "--quiet", "FETCH_HEAD")

        shutil.rmtree(profiles_dir, ignore_errors=True)
        shutil.copytree(checkout / "emulators", profiles_dir)

    (DATA_DIR / "COMMIT").write_text(RETROBIOS_COMMIT + "\n")
    print(f"{len(list(profiles_dir.glob('*.yml')))} profiles in {profiles_dir}")


if __name__ == "__main__":
    main()
