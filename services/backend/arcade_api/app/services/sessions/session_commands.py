# arcade_api/app/services/sessions/session_commands.py

"""Storing a new session and queuing the commands that start it. Version 1 of the arcade contract can address one Gamer environment on an arcade, so an arcade has one active session at a time. What happens after a command finishes is in `session_progress.py`."""

from dataclasses import dataclass

from app.models.database.session_models import Command, Session


@dataclass
class StoredSession:
    """What `store_new_session` found while it stored a session."""

    # False when the arcade already had a session that is "starting", "running" or "stopping", and the new session was therefore not stored.
    stored: bool
    # The arcade's "shutdown" command that has not reached a final status, which the new session's boot command must wait for. None when there is none.
    unfinished_shutdown: Command | None = None


# STUB: store_new_session
async def store_new_session(session: Session) -> StoredSession:
    """Stores a new session, unless its arcade already has an active one, and looks for a "shutdown" command of the arcade that has not reached a final status. Returns whether the session was stored, and that shutdown command.

    `session` is the complete Session record with the status "starting". The check, the insert and the lookup happen in one database transaction that also writes the arcade record, which is the same record `queue_shutdown_if_idle` writes. So two sessions that start on one arcade at the same moment cannot both be stored, and a shutdown that is queued at the same moment either sees this session and is not queued, or is found here.
    """

    raise NotImplementedError


# STUB: queue_start_commands
async def queue_start_commands(
    session: Session, unfinished_shutdown: Command | None
) -> list[Command]:
    """Queues the eight commands that start a session on its arcade, each with its procedure, such as "mount@1", and the session's values as that procedure's parameters (`app/models/contracts/procedure_contracts.py`). Returns the stored commands in the order boot, network, mount, cache, configure, stream, apply, launch.

    `session` is the stored session. The emulator, the release, the tools, the configurations and the save slot that the parameters are built from are read from the IDs on it. `unfinished_shutdown` is the arcade's "shutdown" command that has not reached a final status, from `store_new_session`. When it is None the boot command is stored as "released" with the `claim_deadline_at` that `claim_deadline_for` gives, and otherwise boot is stored as "queued" and waits until that shutdown ends.

    Every other command is stored as "queued" and depends on the commands before it: network and mount on boot, cache, configure and stream on mount, apply on stream, and launch on cache, configure and apply. Nothing depends on network.
    """

    # Build `BootParameters` with the release manifest's URL and SHA-256 from the settings, which is how the server decides which Gamer image and VM runtime the arcade runs.

    # Build `NetworkParameters` with the arcade's name as the tailnet host name.

    # Build `MountParameters` with the session's WebDAV URL, the emulator's save and state folders for the session's platform plus "/outputs/captures" as the synced folders, and the platform's `save_upload_delay_seconds` as the write-back time. The WebDAV token is not stored on the command. The claim endpoint adds it as a secret.

    # Build `CacheParameters` with one `CachePackage` for the emulator release's package for the arcade's `os` and `arch`, one for each selected tool's package, and one for each game file that is delivered as an archive. A package's `install` of "extract" sets `extract`, and "run_from_cache" sets `executable`.

    # Build `ConfigureParameters` with one file for each config file that the session's emulator configuration generates, from its path under /configs to the path where the emulator reads it under /users.

    # Build `StreamParameters` with the script's default pairing time.

    # Build `ApplyParameters` with the session's controller configuration and hotkeys configuration as one `PadMapping`, and `replay_buffer_seconds` from the settings as `replay_seconds`. The appearance is left out, because the launch command carries it.

    # Build `LaunchParameters` by filling the release's `LaunchSpec` for the session: each argument group and environment variable whose placeholders all have a value is kept, with paths written as {mount}/… and the emulator's package as {package:<sha256>}. A "wraps_emulator" tool's arguments go before the emulator's command. When the session has an appearance configuration, its shader preset becomes `appearance`, with `opengl` set for an emulator that presents with OpenGL.

    # Store the eight commands in one insert with the dependencies above, each with a new ID that fits `UNIT_SAFE_ID_PATTERN`, and return them in order.

    raise NotImplementedError
