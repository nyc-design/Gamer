# Gamer Runtime architecture

Status: agreed design, 2026-12-10. Nothing here is implemented yet. The research behind the execution-environment decision is in [research/runtime-environment-2026-12.md](research/runtime-environment-2026-12.md). The LikeC4 model for this design is the Runtime API in `.likec4/models/backend/runtime-api/` and the host in `.likec4/models/host/runtime-host.c4`, with flows in `.likec4/views/flows/`.

## Summary

The Gamer Runtime is a small Rust agent that runs on every machine that plays games. It holds no Gamer business logic. The Runtime API decides everything and sends the agent signed Python scripts to run. The scripts report their own progress and results through marker lines that the agent forwards.

Files reach the machine through one rclone mount of a **session WebDAV** that the backend presents for each session. The WebDAV lists exactly the files a session needs: emulators, games, firmware, configs and saves. File reads redirect to presigned storage URLs, so game bytes never pass through the backend. Save writes go to the Save API through the same mount, so Sigil runs on the server.

The loop on the machine is:

1. Redis tells the agent that work is waiting, or the agent's periodic check finds it.
2. The agent claims its released commands from the Runtime API.
3. The agent verifies each script's signature and runs it.
4. The script prints progress and result markers, and the agent forwards them to the Runtime API.
5. The Runtime API records the result and releases the commands that depended on it.

## Execution environment per host OS

| Host | Where the runtime runs | Streaming |
|---|---|---|
| Linux PCs, mini PCs and cloud GPU VMs | A container per session, holding the agent's script runner, rclone, Punktfunk, a headless gamescope and the emulator | Punktfunk inside the container, with NVENC, VA-API or Vulkan Video |
| Windows | Natively on the host | Punktfunk's Windows host, with its own virtual display driver and NVENC, AMF or QSV |
| macOS (Apple silicon) | Natively on the host, with native arm64 emulator builds | Punktfunk's macOS host, with VideoToolbox |

A Linux VM on Windows or macOS was ruled out. On Windows, Linux guests get Vulkan only through Mesa's non-conformant Dozen layer, and the stock WSL kernel has no `CONFIG_UHID` for virtual DualSense and Switch Pro pads. On macOS, no Linux guest can reach a hardware video encoder. Guesthouse was ruled out as too young and too narrow. The research document has the evidence.

Running natively does not take over the user's screen, because Punktfunk creates a virtual display for each session. It does need a logged-in user on Windows and macOS, and game windows share that user's desktop session.

## Components on a runtime machine

| Component | Role |
|---|---|
| **Gamer Runtime agent** (Rust) | Listens for Redis notifications, fetches commands, verifies signatures, runs scripts, forwards markers, cancels scripts. |
| **uv** with a managed Python | Runs command scripts. `uv python install` provides the same self-contained Python on all three OSes, so the user's own Python never matters. |
| **rclone** | Mounts the session WebDAV with a full local cache, and exposes its remote-control API for flushing and refreshing. |
| **Punktfunk** | Virtual displays, virtual input, capture, encode and transport. |
| **Emulators and games** | Run from the mount's cache, or from local extracted copies for archived games. |

The agent's Linux build runs on the host and starts per-session containers through scripts. The same agent binary is built for Windows, macOS and Linux, on x86-64 and arm64.

## The session WebDAV

### Namespace

Each session sees one directory tree, built by the Runtime API from the session's records:

```
/emulators/<emulator>/<version>/   emulator package for this OS and architecture (read-only)
/tools/<tool>/<version>/            tool package for this OS and architecture (read-only)
/games/<game>/                      ROM, disc image or archive (read-only)
/firmware/<platform>/               user-provided BIOS, firmware and keys (read-only)
/configs/<emulator>/                generated and user config files (read-write)
/users/<emulator>/                  the emulator's user directory, such as Azahar's sdmc/ and nand/, with tool files placed in it; writes last only for the session (read-write)
/saves/<game>/<slot>/               the checked-out save slot (read-write)
/saves/<game>/<slot>/states/        where the emulator writes save states; a state slot serves its current state here, named after the slot (read-write)
/scripts/                           helper files that scripts import (read-only)
```

### Who serves it

The proposal is that the Runtime API serves the WebDAV, because it already owns sessions and resolved configurations. It delegates to the other APIs per request:

| Request | Handled by |
|---|---|
| `PROPFIND` on any path | Runtime API, from the session's records |
| `GET` / `HEAD` on read-only files | Runtime API asks the Storage API for a presigned URL and answers `302` to it |
| `GET` on configs and saves | Served directly (small files) |
| `PUT`, `MOVE`, `DELETE`, `MKCOL` under `/saves` | Save API records a working file of the slot's checkout |
| `PUT`, `MOVE`, `DELETE`, `MKCOL` under `/configs` | Runtime API stores the user's config change |
| `PUT`, `MOVE`, `DELETE`, `MKCOL` under `/users` | Runtime API keeps the file until the session ends, then deletes it |
| Writes anywhere else | Refused with `403` |

Emulators often save by writing a temporary file and renaming it over the old one. The server therefore has to support `MOVE` and `DELETE` under `/saves` and `/configs`, not just `PUT`.

Everything an emulator touches lives in the WebDAV, but only saves and configs outlive the session. Writes under `/users`, such as shader caches and logs, still have to be kept for the session. rclone re-lists directories every `--dir-cache-time`, and a file the server had already dropped would disappear from the emulator mid-session.

A tool's `FilePlacement` (Runtime database models) is served by the WebDAV Route at its destination under `/users/<emulator>/`, so nothing is copied. PokeReader appears at `/users/azahar/sdmc/luma/plugins/default.3gx`. Emulator settings that a tool needs, such as Azahar's 3GX plugin loader, are not managed by Gamer. The user enables them in a config of their own or once on the host.

**Tested on 2026-12-10.** A stub server answered `PROPFIND` itself and answered `GET` with a `302` to a separate storage server. rclone 1.76 listed the files, a 4,096-byte read at offset 10,000,000 returned the right bytes, and a full copy of a 64 MB file matched its checksum. The storage server received the request at the right offset, so rclone keeps the byte range across the redirect. The stub never sent file bytes. A real `rclone mount` on top of this was not tested, because the test machine has no FUSE.

### Authentication

Each session gets a short-lived bearer token scoped to that session's tree. rclone's WebDAV backend fetches it through `bearer_token_command`, which runs a small agent subcommand that returns a fresh token. The agent never holds credentials for R2, GCS, Google Drive or any other storage provider; only presigned URLs reach the machine.

### Mount settings

```
rclone mount gamer-session: <mountpoint> \
  --vfs-cache-mode full \
  --vfs-cache-max-age 720h \
  --vfs-cache-max-size <per-machine budget> \
  --vfs-write-back 1s \
  --dir-cache-time 5m \
  --cache-dir <runtime cache dir> \
  --rc --rc-addr 127.0.0.1:<port>
```

- `--vfs-cache-mode full` lets emulators seek and write normally, and keeps every byte read on local disk.
- `--vfs-cache-max-age` defaults to 1 hour. That would evict a pre-cached emulator overnight, so it is raised. Open files are never evicted.
- `--vfs-write-back` defaults to 5 seconds and controls how soon a closed save file uploads.

| Host | Mount command | Prerequisite |
|---|---|---|
| Linux container | `rclone mount` | `/dev/fuse` and `CAP_SYS_ADMIN` in the container, or a host mount shared into the container |
| Windows | `rclone mount` | WinFsp, installed once with admin rights |
| macOS | `rclone nfsmount` | None. It mounts through macOS's built-in NFS client, so macFUSE and its kernel extension are not needed |

## Saves

Saves are read and written through `/saves` on the mount, and Sigil runs on the server.

- **During play.** The emulator writes to rclone's local cache, so a slow network never blocks the game. rclone uploads a file once it is closed and has not been touched for `--vfs-write-back`. Each upload reaches the Save API as a working file of the slot's checkout, one per path, so a temporary file renamed over the save ends as a single row. Pending uploads survive an rclone restart because they live in the cache directory.
- **At session end.** A flush script waits until `rclone rc vfs/queue` lists no pending upload under `/saves`, and reports what is still pending as progress. It ignores pending files elsewhere, such as a shader cache under `/users`, because those are deleted at session end anyway. Only then does the Runtime API ask the Save API to finalize the save. Finalizing runs Sigil over the working files, makes them one new save version, and releases the checkout lock. If Sigil's clock-free identity hash shows no progress since the parent version, no version is made. If a runtime dies, its checkout lease expires and the Save API finalizes what was uploaded.
- **Server-side restores.** If the server changes a save during a session, a script runs `rclone rc vfs/refresh` so the machine does not keep a stale directory listing for up to 5 minutes.

rclone uploads on **close**, not on each write. An emulator that keeps its save file open for the whole session would upload nothing until it exits. Each emulator's save behaviour must be checked before it is supported.

## Emulators and large games

**Pre-caching.** Before launching, a script reads each needed file all the way through the mount, which fills rclone's cache. rclone has no "cache this file" command (its VFS commands are `vfs/forget`, `vfs/list`, `vfs/queue`, `vfs/refresh` and `vfs/stats`), so reading the file is the mechanism. The emulator then runs from the cache like any local program.

**Archived games.** PC games, Steam libraries and large games such as Switch titles are delivered as archives, because WebDAV pays a round trip for every directory and thousands of small files would be slow. A script pre-caches the archive, extracts it to local disk, and then calls `vfs/forget` on the archive so the game is not stored twice. rclone 1.76 also has an `archive` backend that reads inside archives without extracting; its supported formats and random-read speed have not been tested.

## Commands

### Command loop

The MongoDB command queue in the Runtime API is the source of truth. Redis carries only a nudge, because Redis pub/sub drops messages sent while a subscriber is disconnected.

1. The agent subscribes to its runtime's Redis channel. It also asks the Runtime API for work on startup, after every reconnect, and every 60 seconds.
2. On a nudge or a check, the agent calls `POST /api/runtimes/{runtime_id}/commands/claim`. The claim moves every released command to claimed in one step. It returns all the commands this runtime holds claimed, plus the commands whose cancellation was requested, so an agent that lost a response gets its work back. An agent that sees a claimed command it is not running, because it restarted, reports the command as lost instead of running it again. This follows RomM's device install queue (see [romm-reference.md](romm-reference.md)).
3. For each new command, the agent verifies the signature and starts the script. Commands released together run concurrently. Ordering comes from the queue's dependencies, which the server enforces by releasing a command only after the commands it depends on finish.
4. The agent forwards each marker line to `POST /api/runtimes/{runtime_id}/commands/{command_id}/markers` as it appears.
5. When the script exits, the agent calls `POST /api/runtimes/{runtime_id}/commands/{command_id}/finished` with the exit code and the end of the log. A `404` means the command no longer exists, and the agent treats the report as already handled.
6. For a cancellation, the agent kills the script and all of its child processes, and reports the command as cancelled.

These endpoint paths are proposals. Their Pydantic request and response contracts come next.

### Script contract

Scripts are Python files run with `uv run --script`. Each script declares its own dependencies in a PEP 723 header, which uv installs into a cache the first time.

The agent passes context as environment variables:

| Variable | Value |
|---|---|
| `GAMER_COMMAND_ID` | The command being run |
| `GAMER_SESSION_ID` | The session the command belongs to, if any |
| `GAMER_MOUNT` | Path of the session WebDAV mount |
| `GAMER_RCLONE_RC` | Address of rclone's remote-control API |
| `GAMER_WORK_DIR` | A local working directory for this session |

A script reports through marker lines on standard output. A marker line is `::<kind>:: <json>`, and every other line is log output.

| Kind | Meaning |
|---|---|
| `progress` | A stage or percentage, for example `{"stage": "caching", "percent": 40}` |
| `result` | The script's outcome. The last `result` marker is the command's result. |

The result comes from the script. The agent adds only what a script cannot report about itself: the exit code, and a "finished without a result" outcome when a script exits or crashes before printing a `result` marker.

A launch script builds the emulator's command from the release's launch spec in the Runtime database (`LaunchSpec` in `services/backend/runtime_api/app/models/database_models.py`). The spec holds argument groups and environment variables with placeholders such as `{rom}` and `{state}`, optional setup arguments, and a stop method. The script fills the placeholders, drops any group whose placeholder has no value, and starts the process without a shell. A launch script keeps running while the emulator runs. It waits for the emulator to exit and then prints its result. Stopping a session cancels the launch script, and the agent's cancellation kills the emulator with it. On Windows the agent puts each script in a job object so that killing it reaches every child process.

```python
# /// script
# requires-python = ">=3.12"
# ///
import json, os, subprocess

def mark(kind, **data):
    print(f"::{kind}:: {json.dumps(data)}", flush=True)

mount = os.environ["GAMER_MOUNT"]
mark("progress", stage="launching")
emulator = subprocess.Popen([f"{mount}/emulators/azahar/2125/azahar", f"{mount}/games/pokemon-x/game.3ds"])
mark("progress", stage="running", pid=emulator.pid)
exit_code = emulator.wait()
mark("result", status="exited", exit_code=exit_code)
```

### Script signing

Running whatever the server sends is remote code execution by design. If Redis or the Runtime API were compromised, every user's machine would be too. So every command is signed:

- The Runtime API signs each command with an Ed25519 private key that only the signing code can reach.
- The agent has the matching public key built in, and refuses any command whose signature fails.
- The signature covers the command ID, the runtime ID, the SHA-256 of the script, and an expiry time. This stops a captured command from being replayed later or on another machine.

## Flows

The sequence views are `Flow: Session start` and `Flow: Session end` in the LikeC4 model.

### Session start

1. The user presses Play. The Client API asks the Runtime API to start a session.
2. The Runtime API checks out the save slot through the Save API, builds the session's WebDAV tree, and queues the session's commands with their dependencies:
   1. **mount**: start the rclone mount of the session WebDAV (on Linux, start the session container first).
   2. **cache**: pre-cache the emulator package and the game; for archives, extract and forget.
   3. **configure**: write generated configs into `/configs`.
   4. **stream**: prepare the Punktfunk session.
   5. **launch**: start the emulator and wait for it to exit.
3. The Runtime API publishes a nudge to the runtime's Redis channel.
4. The agent runs each command as the queue releases it, forwarding progress markers that the frontend shows as loading stages.

### During play

- Each closed save file uploads through the mount, and the Save API records it as a working file of the checkout.
- Commands such as a save-state request or a stop request arrive through the same loop.

### Session end

1. The session ends because the user stopped it or the launch script reported that the emulator exited.
2. The Runtime API queues:
   1. **stop**: end the emulator with its release's stop method (a signal, or closing its window) so it writes unsaved data, then cancel the launch script if it is still running.
   2. **flush**: wait for rclone's upload queue to drain.
   3. **unmount**: unmount the session WebDAV (on Linux, stop the session container).
3. After the flush command's result arrives, the Runtime API asks the Save API to finalize the save. Sigil turns the working files into one save version on the server, and the checkout lock is released.

## Open questions

- **Who serves the WebDAV.** This document proposes the Runtime API. A separate WebDAV service is the alternative, if WebDAV handling turns out to be large.
- **Per-emulator save behaviour.** Each emulator must be checked to see whether it closes its save files promptly.
- **Write volume under `/users`.** rclone uploads every closed file, and its write-back delay applies to the whole mount, so session-only files such as shader caches still cross the user's upload link. The flush ignores them, so they do not delay the end of a session. How much each emulator writes still has to be measured, to see whether the bandwidth or the server's temporary storage is a problem.
- **Executables on mounts.** Running emulators from a WinFsp mount on Windows and an NFS mount on macOS needs a check, including Gatekeeper behaviour for `.app` bundles.
- **Linux session containers.** Punktfunk has never been run in a container. Wolf is the fallback if it cannot be.
- **Multiple sessions per machine.** Two simultaneous sessions, such as a Pokémon trade between two Azahar instances, get two mounts and two working directories. On Windows and macOS they share one Punktfunk host, which supports up to 4 concurrent sessions.
- **In-game clocks.** libfaketime works only on Linux in practice. The emulators' own clock settings (Dolphin's custom RTC, Azahar's fixed start time, melonDS's RTC offset) should be checked as the replacement on every OS.
