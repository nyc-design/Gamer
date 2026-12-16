# arcade_api/app/services/shared/release_lookup.py

"""Finding a release and its package for an arcade. Emulators and tools both have releases (`Release` in `app/models/database/shared_models.py`), so both use these."""

from gamer_shared.contracts.arcade_contracts import HostArch, HostOS

from app.models.database.shared_models import Release, ReleasePackage


# IMPLEMENTED: find_release
def find_release(releases: list[Release], version: str) -> Release | None:
    """Returns the release with the given version, or None when there is none.

    `releases` are the releases of one emulator or one tool. `version` is the version to find, for example an emulator's `default_version`.
    """

    return next((release for release in releases if release.version == version), None)


# IMPLEMENTED: find_package
def find_package(release: Release, os: HostOS, arch: HostArch) -> ReleasePackage | None:
    """Returns the release's package that was built for the given OS and CPU, or None when the release has none.

    `release` is the release whose packages are searched. `os` and `arch` are what the arcade's sessions run on, which are the arcade's `os` and `arch` and not its `host_os`. A Mac that plays in the Gamer image is matched as "linux".
    """

    return next(
        (
            package
            for package in release.packages
            if package.os == os and package.arch == arch
        ),
        None,
    )
